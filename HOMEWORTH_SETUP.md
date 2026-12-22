# HomeWorth setup (Render)

The existing HomeWorth pages keep working with sample data when these keys are unset.

## Render environment variables

| Variable | Purpose |
| --- | --- |
| `RENTCAST_API_KEY` | Live AVM + sold comps. Called only when a homeowner opens `/d/<token>` and this month's SQLite cache is empty. |
| `RESEND_API_KEY` | Sends the monthly click-to-reveal email. |
| `HOMEWORTH_FROM_EMAIL` | Verified Resend sender, for example `HomeWorth <digest@yourdomain.com>`. |
| `HOMEWORTH_REPLY_TO` | Defaults to `zchayo@mfmbankers.com`. |
| `HOMEWORTH_BASE_URL` | Defaults to `https://home-engine.onrender.com`. Used for absolute email links and photos. |
| `HOMEWORTH_ADMIN_TOKEN` | Bearer / query / cookie token for `/admin/homeworth` and `/api/homeworth/*`. |
| `GOOGLE_MAPS_API_KEY` | Optional Street View photo fallback when a live comp has no listing photo. |
| `HOMEWORTH_RENTCAST_MONTHLY_BUDGET` | Optional admin budget display. Defaults to `50`. |

Local development can open `/admin/homeworth` with `HOMEWORTH_DEV_ADMIN=1` when `HOMEWORTH_ADMIN_TOKEN` is unset.

## Cost rules

- Sending a monthly email never calls RentCast.
- Opening `/d/<token>` checks SQLite for `property_id + YYYY-MM`. A live pull happens at most once per property per month.
- Tune Value, refresh, and later opens that month reuse the cache.
- `api_usage_log` records each RentCast attempt so monthly spend is visible on `/admin/homeworth`.

## Admin and Bigin

- Admin UI: `/admin/homeworth`
- Upsert: `POST /api/homeworth/homeowners/upsert`
- Events: `GET /api/homeworth/events?since=<iso>&unsynced=1`
- Mark synced: `POST /api/homeworth/events/mark-synced` with `{"ids":[1,2]}`
- Send: `POST /api/homeworth/digests/send` with `{"dry_run": true}` and optional `homeowner_id` or `month_key`

Pass `Authorization: Bearer $HOMEWORTH_ADMIN_TOKEN`.
