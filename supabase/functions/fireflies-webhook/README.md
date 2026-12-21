# fireflies-webhook

Sends Fireflies.ai meeting transcripts into the brain (Creekside Database Supabase project).

When Fireflies finishes a transcript it calls this function, which:

1. Fetches the full transcript from the Fireflies GraphQL API.
2. Makes one Claude call for the summary, action items, key topics, sentiment, a better title if the original is generic, and which clients were discussed.
3. Writes the meeting to `fathom_entries` with `source = 'fireflies'`, the full transcript to `raw_content`, and client mentions to `fathom_client_mentions`.

Because Fireflies meetings land in the same tables as Fathom meetings, everything that already reads meetings picks them up: search, embeddings, client 360, health scores, action-item agents, the confidential flag and cross-recorder dedup. To query only Fireflies meetings, filter on `source = 'fireflies'`.

Meetings are credited to Lindsey Bouffard (`system_users.id b44c25fa-…`), the same way her Fathom calls are. Change this with the `FIREFLIES_OWNER_USER_ID` secret.

## Setup

1. **Fireflies API key.** In Fireflies, go to Integrations → Fireflies API and copy the API key.
2. **Webhook secret.** Make up a long random string, for example with `openssl rand -hex 32`.
3. **Supabase secrets.** In the Supabase dashboard, open Creekside Database → Edge Functions → Secrets and add:
   - `FIREFLIES_API_KEY`: the key from step 1.
   - `FIREFLIES_WEBHOOK_SECRET`: the string from step 2.
4. **Fireflies webhook.** In Fireflies, go to Settings → Developer settings → Webhooks and set:
   - Webhook URL: `https://suhnpazajrmfcmbwckkx.supabase.co/functions/v1/fireflies-webhook`
   - Secret: the same string from step 2.
5. **Test.** Record a short meeting. Within a few minutes of the transcript finishing, it should appear here:

   ```sql
   select meeting_title, meeting_date, meeting_type, summary
   from fathom_entries where source = 'fireflies' order by created_at desc;
   ```

   If nothing shows up, check the logs: Edge Functions → fireflies-webhook → Logs.

## Manual run or backfill

To import an existing meeting, POST its Fireflies ID with the service role key. The ID is the last part of the meeting URL, `app.fireflies.ai/view/<id>`.

```bash
curl -X POST https://suhnpazajrmfcmbwckkx.supabase.co/functions/v1/fireflies-webhook \
  -H "Authorization: Bearer $SUPABASE_SERVICE_ROLE_KEY" \
  -H "Content-Type: application/json" \
  -d '{"meetingId": "<fireflies id>"}'
```

Meetings that are already in the brain are skipped, so re-running is safe.
