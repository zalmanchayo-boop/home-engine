# HomeWorth setup (Render)

The existing HomeWorth pages keep working with sample data when these keys are unset.

## Render environment variables

| Variable | Purpose |
| --- | --- |
| `RENTCAST_API_KEY` | Live AVM + sold comps. Called only when a homeowner opens `/d/<token>` and this month's SQLite cache is empty. |
| `RESEND_API_KEY` | Sends the monthly click-to-reveal email. |
| `HOMEWORTH_FROM_EMAIL` | Verified Resend sender address, for example `HomeWorth <hello@myhomeequitynow.com>`. Homeowner emails use `HOMEWORTH_ADVISOR_NAME` as the display name and keep this mailbox. |
| `HOMEWORTH_ADVISOR_NAME` | Display name on homeowner-facing emails. Defaults to `Zalman Chayo`. |
| `HOMEWORTH_REPLY_TO` | Optional Reply-To override. When unset, homeowner mail replies to the same-domain sending address from `HOMEWORTH_FROM_EMAIL` (for example `hello@myhomeequitynow.com`). Set this only when replies should go to a different mailbox. |
| `HOMEWORTH_BASE_URL` | Defaults to `https://home-engine.onrender.com`. Used for absolute email links and photos. |
| `HOMEWORTH_ADMIN_TOKEN` | Bearer / query / cookie token for `/admin/homeworth` and `/api/homeworth/*`. |
| `GOOGLE_MAPS_API_KEY` | Optional. Used for Places autocomplete on `/start`. `HOMEWORTH_GOOGLE_MAPS_API_KEY` is accepted as an alias. When unset, `/start` uses the free `/api/homeworth/address-suggest` US typeahead. |
| `GOOGLE_STREET_VIEW_API_KEY` | Unused for HomeWorth comps. Comp photos come from Realtor.com MLS listing images, then a tight zoom-19 aerial of the lot. |
| `HOMEWORTH_RENTCAST_MONTHLY_BUDGET` | Optional admin budget display. Defaults to `50`. |
| `HOMEWORTH_RENTCAST_MARKET_STATS` | Optional. Set to `1` to fetch RentCast ZIP market stats at most once per ZIP per 30 days. Off by default so a new homeowner still uses one AVM request. |
| `LO_INSTANT_ALERT_COOLDOWN_MINUTES` | Minutes before the same homeowner can trigger another instant loan-officer email. Defaults to `15`. `ask_advisor` and `expert_opinion_requested` still send immediately. |
| `HOMEWORTH_LO_ALERT_EMAIL` | Inbox for default loan-officer instant alerts, daily/weekly recaps, and real-visitor interaction emails. Defaults to `zalman@wecanlendit.com`. Seeded demo profiles never send fake client alerts. |
| `VISITOR_ALERT_COOLDOWN_MINUTES` | Minutes before the same visitor session can trigger another interaction email. Defaults to `20`. |
| `RESEND_WEBHOOK_SECRET` | Optional Svix signing secret for `POST /api/homeworth/webhooks/resend`. When set, invalid signatures are rejected. |
| `HOMEWORTH_AUTO_SCHEDULER` | Set to `true` to run due HomeWorth jobs in-process every 15 minutes. Defaults to off. |

Local development can open `/admin/homeworth` with `HOMEWORTH_DEV_ADMIN=1` when `HOMEWORTH_ADMIN_TOKEN` is unset.

## Cost rules

- Sending a monthly email or mid-month ZIP market pulse never calls RentCast.
- Opening `/d/<token>` checks SQLite for `property_id + YYYY-MM`. A live pull happens at most once per property per month.
- Tune Value, refresh, and later opens that month reuse the cache.
- `api_usage_log` records each RentCast attempt so monthly spend is visible on `/admin/homeworth`.
- ZIP market pulse uses cached nearby sales from that monthly AVM. Optional market-stat calls are cached 30 days per ZIP.
- Refinance cards use Freddie Mac PMMS weekly averages from public FRED CSVs, cached in SQLite for 24 hours, with the last cache or on-file settings if the feed is down.
- Tune Value, PMI answers, check-ins, in-page notes, and `/start?ref=` referrals persist in SQLite and never call RentCast.

## Admin and Bigin

- Admin UI: `/admin/homeworth`
- Public opt-in: `/start`
- Personal invite: `/start/<token>`
- Upsert: `POST /api/homeworth/homeowners/upsert`
- Loan officer upsert: `POST /api/homeworth/loan-officers/upsert` with `loan_officer_email` or `loan_officer_id` and `lo_name`
- Intro contacts: `POST /api/homeworth/intro/contacts`
- Intro send: `POST /api/homeworth/intro/send` with `{"homeowner_id": 1, "dry_run": true}`
- Events: `GET /api/homeworth/events?since=<iso>&unsynced=1`
- Mark synced: `POST /api/homeworth/events/mark-synced` with `{"ids":[1,2]}`
- Send: `POST /api/homeworth/digests/send` with `{"dry_run": true}` and optional `homeowner_id` or `month_key`
- Mid-month ZIP pulse: `POST /api/homeworth/market-pulse/send` with `{"dry_run": true}` and optional `homeowner_id` or `month_key`
- Unsubscribe: `GET /unsubscribe/<token>` and one-click `POST /unsubscribe/<token>`
- Resend webhook: `POST /api/homeworth/webhooks/resend` for `email.bounced` and `email.complained`
- Cron runner: `POST /api/homeworth/cron/run` with `{"job":"all","dry_run":true}`

Pass `Authorization: Bearer $HOMEWORTH_ADMIN_TOKEN` or `X-Admin-Token`.

## Loan officer alerts and recaps

Each homeowner is assigned a loan officer. Existing rows default to Zalman Chayo (NMLS `#1775411`). Assign with `loan_officer_id` or `loan_officer_email` on `/admin/homeworth`, CSV import, or `POST /api/homeworth/homeowners/upsert`. Pass `lo_name` (or `loan_officer_name`) to update the stored display name, including when the officer was first created from an email handle such as `Zalmanchayo`.

When a genuine non-demo homeowner opens `/d/<token>` or takes a key action, HomeWorth emails that loan officer a short note. Default Zalman alerts and recaps go to `HOMEWORTH_LO_ALERT_EMAIL` (defaults to `zalman@wecanlendit.com`). A 15-minute cooldown keeps one browsing session to one email. Asking the advisor or requesting an expert opinion still sends immediately.

When a real human interacts with the public site — homepage calculator, `/start`, Book a call / phone / email, SEO pages, or a demo dashboard — HomeWorth emails `HOMEWORTH_LO_ALERT_EMAIL` a clean visitor-interaction note. The subject looks like `HomeWorth visitor interaction: <action> · <page>`. Crawlers, empty User-Agents, and plain page loads never send these emails. A per-session cooldown (`VISITOR_ALERT_COOLDOWN_MINUTES`, default 20) keeps one browsing session to one email.

Seeded sample homeowners (Rachel Klein, Daniel Okonkwo, Priya Shah, and any other demo profile) never trigger loan-officer alerts, recap entries, monthly digests, intro mail, or ZIP pulse emails, even when a visitor or crawler opens their dashboard. Visitor-interaction emails never present those sample names as the person on the site.

Preview the five introductory opt-in emails:

- `/admin/homeworth/intro-email-preview/1`
- `/admin/homeworth/intro-email-preview/2`
- `/admin/homeworth/intro-email-preview/3`
- `/admin/homeworth/intro-email-preview/4`
- `/admin/homeworth/intro-email-preview/5`

Preview the three loan-officer emails before turning Resend on:

- `/admin/homeworth/lo-email-preview/instant`
- `/admin/homeworth/lo-email-preview/daily`
- `/admin/homeworth/lo-email-preview/weekly`

### Schedule the recap emails

Daily recap (skip if nobody looked that day), 6:00 PM America/New_York:

```
POST /api/homeworth/lo-recaps/daily
Authorization: Bearer $HOMEWORTH_ADMIN_TOKEN
{"dry_run": false}
```

Weekly recap, Friday 5:00 PM ET or Monday 8:00 AM ET:

```
POST /api/homeworth/lo-recaps/weekly
Authorization: Bearer $HOMEWORTH_ADMIN_TOKEN
{"dry_run": false}
```

On Render, add two Cron Jobs that `curl` those endpoints. A bot routine can hit the same URLs. Optional JSON fields: `date=YYYY-MM-DD` (daily), `week_ending=YYYY-MM-DD` (weekly), and `loan_officer_id`. Dry-run with `"dry_run": true` to preview without sending. Running the same day or ISO week twice does not double-send.

The in-process scheduler (`HOMEWORTH_AUTO_SCHEDULER=true`) checks every 15 minutes in America/New_York and runs due jobs idempotently: loan-officer daily at/after 8:00 AM, weekly on Mondays at/after 8:15 AM, intro sequence daily at/after 9:00 AM, monthly digest on the 1st at/after 9:30 AM, and the ZIP market pulse on/after the 15th at/after 9:30 AM. You can also `POST /api/homeworth/cron/run`. Completed live runs are stored in SQLite `cron_runs` so restarts never double-send.

Market Temperature uses cached ZIP stats only: Hot / Seller's market when median days on market is 30 or fewer, Cool / Buyer's market at 60 or more, otherwise Balanced. If days on market is missing, a cached listing count of 12 or fewer is treated as Hot and 40 or more as Cool. Homeowner emails never print that homeowner's estimated value or equity.
