-- Applied to the Creekside Database (brain) on 2026-12-01 as
-- fathom_entries_add_source_for_fireflies.
ALTER TABLE public.fathom_entries
  ADD COLUMN IF NOT EXISTS source text NOT NULL DEFAULT 'fathom';
ALTER TABLE public.fathom_entries
  ADD CONSTRAINT fathom_entries_source_check CHECK (source IN ('fathom', 'fireflies'));
COMMENT ON COLUMN public.fathom_entries.source IS
  'Meeting recorder that produced this row: fathom (default) or fireflies. Fireflies rows come from the fireflies-webhook edge function; fathom_recording_url then holds the Fireflies transcript URL.';

INSERT INTO public.system_registry (entry_type, name, description)
VALUES
  ('pipeline', 'fireflies-webhook',
   'Edge function. Fireflies.ai "transcription completed" webhook -> fetches transcript via Fireflies GraphQL API -> Claude summary/action items/topics/sentiment/client mentions -> fathom_entries (source=fireflies), raw_content, fathom_client_mentions. Credited to FIREFLIES_OWNER_USER_ID (default Lindsey Bouffard). Secrets: FIREFLIES_API_KEY, FIREFLIES_WEBHOOK_SECRET.'),
  ('column', 'fathom_entries.source',
   'Recorder that produced the meeting row: fathom (default) or fireflies.');
