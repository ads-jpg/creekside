// fireflies-webhook: ingests Fireflies.ai meeting transcripts into the brain.
//
// Flow: Fireflies POSTs { meetingId, eventType } when a transcript is ready ->
// we fetch the full transcript from the Fireflies GraphQL API -> one Claude call
// produces summary / action items / topics / sentiment / client mentions ->
// rows go into fathom_entries (source = 'fireflies'), raw_content and
// fathom_client_mentions, so every existing search, client-360, health-score
// and action-item agent picks Fireflies meetings up with no further changes.
//
// Secrets (Supabase > Edge Functions > Secrets):
//   FIREFLIES_API_KEY         required. Fireflies > Integrations > Fireflies API.
//   FIREFLIES_WEBHOOK_SECRET  recommended. Same value as the secret entered next
//                             to the webhook URL in Fireflies developer settings.
//   FIREFLIES_OWNER_USER_ID   optional. system_users.id the meetings are credited
//                             to. Defaults to Lindsey Bouffard.
//   ANTHROPIC_API_KEY         already set for fathom-webhook.
//
// Manual run / backfill: POST {"meetingId": "<fireflies id>"} with
// `Authorization: Bearer <service role key>`; this skips the webhook signature.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
import Anthropic from "npm:@anthropic-ai/sdk@1.15.0";

const SUPABASE_URL = Deno.env.get("SUPABASE_URL")!;
const SUPABASE_SERVICE_ROLE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const FIREFLIES_API_KEY = Deno.env.get("FIREFLIES_API_KEY") || "";
const WEBHOOK_SECRET = Deno.env.get("FIREFLIES_WEBHOOK_SECRET") || "";
const OWNER_USER_ID =
  Deno.env.get("FIREFLIES_OWNER_USER_ID") || "b44c25fa-114e-4db2-ba45-ddb52a242c87"; // Lindsey Bouffard

const FIREFLIES_GRAPHQL = "https://api.fireflies.ai/graphql";
const MODEL = "claude-opus-5-5";

const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);
const anthropic = new Anthropic(); // reads ANTHROPIC_API_KEY

const TEAM_DOMAINS = ["creeksidemarketingpros.com", "creeksidemarketing1.com"];

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

// ---------- Auth ----------

function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

async function hmacSha256Hex(secret: string, body: string): Promise<string> {
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(body));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function authorize(req: Request, rawBody: string): Promise<{ ok: boolean; reason: string }> {
  // Manual trigger / backfill with the service role key.
  const auth = req.headers.get("authorization") || "";
  if (auth.startsWith("Bearer ") && timingSafeEqual(auth.slice(7), SUPABASE_SERVICE_ROLE_KEY)) {
    return { ok: true, reason: "service role" };
  }

  if (!WEBHOOK_SECRET) {
    // Without a secret anyone could POST, but they can only make us ingest a
    // meeting that already exists in our own Fireflies account.
    console.warn("FIREFLIES_WEBHOOK_SECRET not set -- accepting unsigned request");
    return { ok: true, reason: "no secret configured" };
  }

  const header = req.headers.get("x-hub-signature") || req.headers.get("x-fireflies-signature");
  if (!header) return { ok: false, reason: "missing signature header" };

  const expected = await hmacSha256Hex(WEBHOOK_SECRET, rawBody);
  const given = header.replace(/^sha256=/i, "").trim().toLowerCase();
  return timingSafeEqual(given, expected)
    ? { ok: true, reason: "verified" }
    : { ok: false, reason: "signature mismatch" };
}

// ---------- Fireflies ----------

type Sentence = { speaker_name: string | null; text: string; start_time: number | null };
type Transcript = {
  id: string;
  title: string | null;
  date: number | string | null;
  duration: number | null;
  transcript_url: string | null;
  organizer_email: string | null;
  participants: string[] | null;
  meeting_attendees: { displayName: string | null; email: string | null; name: string | null }[] | null;
  sentences: Sentence[] | null;
};

const TRANSCRIPT_QUERY = `
query Transcript($id: String!) {
  transcript(id: $id) {
    id
    title
    date
    duration
    transcript_url
    organizer_email
    participants
    meeting_attendees { displayName email name }
    sentences { speaker_name text start_time }
  }
}`;

async function fetchTranscript(id: string): Promise<Transcript | null> {
  const resp = await fetch(FIREFLIES_GRAPHQL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${FIREFLIES_API_KEY}`,
    },
    body: JSON.stringify({ query: TRANSCRIPT_QUERY, variables: { id } }),
  });
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok || data.errors) {
    throw new Error(`Fireflies API error (${resp.status}): ${JSON.stringify(data.errors ?? data).slice(0, 400)}`);
  }
  return data.data?.transcript ?? null;
}

function hhmmss(seconds: number | null): string {
  const s = Math.max(0, Math.floor(seconds ?? 0));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  return [h, m, s % 60].map((n) => String(n).padStart(2, "0")).join(":");
}

// ---------- Team / client matching ----------

async function loadTeamNames(): Promise<Set<string>> {
  const names = new Set<string>();
  const { data } = await supabase.from("team_members").select("name").eq("status", "active");
  for (const m of data ?? []) {
    const lower = m.name.toLowerCase();
    names.add(lower);
    const parts = lower.split(" ");
    if (parts.length > 1) names.add(parts[parts.length - 1]);
  }
  return names;
}

function isTeamMember(teamNames: Set<string>, name: string, email?: string | null): boolean {
  const domain = email?.split("@")[1]?.toLowerCase();
  if (domain && TEAM_DOMAINS.includes(domain)) return true;
  const lower = name.toLowerCase();
  if (teamNames.has(lower)) return true;
  for (const tn of teamNames) if (tn.length >= 4 && lower.includes(tn)) return true;
  return false;
}

// ---------- Claude analysis ----------

const ANALYSIS_SCHEMA = {
  type: "object",
  additionalProperties: false,
  required: ["title", "summary", "action_items", "key_topics", "sentiment", "client_mentions"],
  properties: {
    title: { type: "string" },
    summary: { type: "string" },
    action_items: { type: "array", items: { type: "string" } },
    key_topics: { type: "array", items: { type: "string" } },
    sentiment: { type: "string", enum: ["positive", "neutral", "negative", "mixed"] },
    client_mentions: {
      type: "array",
      items: {
        type: "object",
        additionalProperties: false,
        required: ["client_name", "context_summary", "timestamp_start", "timestamp_end", "topics", "sentiment"],
        properties: {
          client_name: { type: "string" },
          context_summary: { type: "string" },
          timestamp_start: { type: "string" },
          timestamp_end: { type: "string" },
          topics: { type: "array", items: { type: "string" } },
          sentiment: { type: "string", enum: ["positive", "neutral", "negative", "mixed"] },
        },
      },
    },
  },
} as const;

type Analysis = {
  title: string;
  summary: string;
  action_items: string[];
  key_topics: string[];
  sentiment: "positive" | "neutral" | "negative" | "mixed";
  client_mentions: {
    client_name: string;
    context_summary: string;
    timestamp_start: string;
    timestamp_end: string;
    topics: string[];
    sentiment: string;
  }[];
};

const SYSTEM = `You analyze meeting transcripts for Creekside Marketing's knowledge base (the "brain"). AI agents later search these records to find meetings, so be specific.

Return:
- title: keep the original meeting title if it is descriptive; if it is generic (e.g. "Impromptu meeting", a bare calendar slug, or a person's name only), write a short descriptive title of 5-10 words.
- summary: a 100-300 word discovery summary (400 max for complex meetings), third person, past tense. Name participants and what each contributed, client-specific decisions and commitments, concrete facts (dollar amounts, dates, metrics, deadlines), and follow-ups with owners. Avoid filler such as "various topics were discussed".
- action_items: each a standalone sentence naming the owner where known. Empty list if none.
- key_topics: 3-7 short topics of 2-5 words.
- sentiment: overall tone of the meeting.
- client_mentions: only clients from the provided list that are substantively discussed (strategy, performance, decisions, action items), not passing mentions. Use the exact client name from the list, a 1-3 sentence context summary, the HH:MM:SS range where they are discussed, 2-4 topics, and the sentiment about that client. Empty list if none.`;

async function analyze(title: string, participants: string[], transcriptText: string, clientNames: string[]): Promise<Analysis> {
  const response = await anthropic.beta.messages.create({
    model: MODEL,
    max_tokens: 16000,
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    output_config: {
      effort: "low",
      format: { type: "json_schema", schema: ANALYSIS_SCHEMA as unknown as Record<string, unknown> },
    },
    system: SYSTEM,
    messages: [
      {
        role: "user",
        content:
          `Known Creekside clients:\n${clientNames.map((n) => `- ${n}`).join("\n")}\n\n` +
          `Meeting title: ${title}\nParticipants: ${participants.join(", ")}\n\n` +
          `Transcript:\n${transcriptText}`,
      },
    ],
  });

  if (response.stop_reason === "refusal") {
    throw new Error(`Claude declined to analyze this meeting: ${JSON.stringify(response.stop_details)}`);
  }
  if (response.stop_reason === "max_tokens") {
    throw new Error("Claude analysis hit max_tokens");
  }
  const text = response.content
    .flatMap((b) => (b.type === "text" ? [b.text] : []))
    .join("");
  return JSON.parse(text) as Analysis;
}

// ---------- Main ----------

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });

  try {
    const rawBody = await req.text();
    const auth = await authorize(req, rawBody);
    if (!auth.ok) {
      console.error("Rejected Fireflies webhook:", auth.reason);
      return json({ status: "unauthorized", reason: auth.reason }, 401);
    }
    if (!FIREFLIES_API_KEY) {
      return json({ status: "error", error: "FIREFLIES_API_KEY is not set" }, 500);
    }

    const payload = JSON.parse(rawBody || "{}");
    console.log("Fireflies webhook received:", rawBody.slice(0, 500));

    const eventType: string = payload.eventType || payload.event_type || payload.event || "";
    if (eventType && !/transcri/i.test(eventType)) {
      return json({ status: "skipped", reason: `ignored event ${eventType}` });
    }
    const meetingId: string | undefined =
      payload.meetingId || payload.meeting_id || payload.transcriptId || payload.data?.meetingId || payload.data?.meeting_id;
    if (!meetingId) return json({ status: "skipped", reason: "no meetingId in payload" }, 400);

    const t = await fetchTranscript(meetingId);
    if (!t) return json({ status: "skipped", reason: "transcript not found" }, 404);

    const sentences = (t.sentences ?? []).filter((s) => s.text?.trim());
    if (sentences.length === 0) return json({ status: "skipped", reason: "no transcript" });

    const recordingUrl = t.transcript_url || `https://app.fireflies.ai/view/${t.id}`;

    const { data: existing } = await supabase
      .from("fathom_entries")
      .select("id")
      .eq("fathom_recording_url", recordingUrl)
      .limit(1);
    if (existing && existing.length > 0) {
      return json({ status: "skipped", reason: "duplicate", id: existing[0].id });
    }

    const transcriptText = sentences
      .map((s) => `[${hhmmss(s.start_time)}] ${s.speaker_name || "Unknown"}: ${s.text}`)
      .join("\n");

    // Participants: speakers + attendee names (emails only when no name).
    const participants = new Set<string>();
    for (const s of sentences) if (s.speaker_name) participants.add(s.speaker_name);
    for (const a of t.meeting_attendees ?? []) {
      const name = a.displayName || a.name;
      if (name && !name.includes("@")) participants.add(name);
    }
    const participantList = [...participants].sort();
    const attendeeEmails = new Map<string, string>();
    for (const a of t.meeting_attendees ?? []) {
      const name = a.displayName || a.name;
      if (name && a.email) attendeeEmails.set(name, a.email);
    }

    // Classify meeting the same way fathom-webhook does.
    const teamNames = await loadTeamNames();
    const externals = participantList.filter((p) => !isTeamMember(teamNames, p, attendeeEmails.get(p)));
    let meetingType = externals.length === 0 ? "internal" : "discovery";
    let clientId: string | null = null;
    for (const ext of externals) {
      const { data: match } = await supabase.rpc("match_incoming_client", {
        p_raw_name: ext,
        p_source_connector: "fireflies",
      });
      if (match?.[0]?.matched_client_id && parseFloat(match[0].match_conf) >= 0.7) {
        clientId = match[0].matched_client_id;
        meetingType = "client_call";
        break;
      }
    }

    // Fireflies `date` is epoch milliseconds; `duration` is minutes.
    const meetingDate = t.date != null ? new Date(Number(t.date) || t.date).toISOString() : new Date().toISOString();
    const duration = t.duration != null ? Math.min(Math.max(1, Math.round(Number(t.duration))), 480) : null;

    const { data: clients } = await supabase.from("clients").select("id, name");
    const clientLookup = new Map<string, string>();
    for (const c of clients ?? []) clientLookup.set(c.name.toLowerCase(), c.id);

    const title = t.title || "Untitled";
    const analysis = await analyze(title, participantList, transcriptText, (clients ?? []).map((c) => c.name));

    const { data: inserted, error: insertErr } = await supabase
      .from("fathom_entries")
      .insert({
        source: "fireflies",
        meeting_title: analysis.title?.trim() || title,
        meeting_date: meetingDate,
        duration_minutes: duration,
        participants: participantList,
        summary: analysis.summary,
        action_items: analysis.action_items.length ? analysis.action_items : null,
        key_topics: analysis.key_topics.length ? analysis.key_topics : null,
        sentiment: analysis.sentiment,
        meeting_type: meetingType,
        client_id: clientId,
        fathom_recording_url: recordingUrl,
        user_id: OWNER_USER_ID,
      })
      .select("id")
      .single();
    if (insertErr) {
      console.error("Insert error:", insertErr);
      return json({ status: "error", error: insertErr.message }, 500);
    }

    const { error: rawErr } = await supabase.from("raw_content").insert({
      source_table: "fathom_entries",
      source_id: inserted.id,
      full_text: transcriptText,
      content_format: "plain_text",
      user_id: OWNER_USER_ID,
    });
    if (rawErr) console.error("raw_content insert error:", rawErr.message);

    let mentionCount = 0;
    for (const m of analysis.client_mentions) {
      const name = m.client_name.toLowerCase();
      let id = clientLookup.get(name);
      if (!id) {
        for (const [k, v] of clientLookup) {
          if (name.includes(k) || k.includes(name)) { id = v; break; }
        }
      }
      if (!id) continue;
      const { error } = await supabase.from("fathom_client_mentions").upsert(
        {
          fathom_entry_id: inserted.id,
          client_id: id,
          context_summary: m.context_summary,
          timestamp_start: m.timestamp_start || null,
          timestamp_end: m.timestamp_end || null,
          topics: m.topics,
          sentiment: m.sentiment || "neutral",
        },
        { onConflict: "fathom_entry_id,client_id" },
      );
      if (error) console.error("Client mention upsert error:", error.message);
      else mentionCount++;
    }

    console.log(`Processed Fireflies meeting ${t.id} -> ${inserted.id} (${mentionCount} client mentions)`);
    return json({
      status: "processed",
      id: inserted.id,
      fireflies_id: t.id,
      title: analysis.title,
      meeting_type: meetingType,
      client_mentions: mentionCount,
    });
  } catch (err) {
    // A 500 makes Fireflies retry the delivery.
    console.error("Fireflies webhook error:", err);
    return json({ status: "error", error: String(err) }, 500);
  }
});
