# LegalFire Reddit Opportunity Monitor

Monitors 9 subreddits for people with legal issues that LegalFire can help with. Scores posts, drafts personalized DM suggestions using Claude, and sends Pushover notifications for review. **All outreach is manual** — this tool finds opportunities, you decide how to engage.

## Setup

### 1. Install dependencies

```bash
cd legalfire-reddit-monitor
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Create a Reddit app

1. Go to https://www.reddit.com/prefs/apps
2. Click "create another app"
3. Select **script** type
4. Set redirect URI to `http://localhost:8080`
5. Note the client ID (under app name) and secret

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

- **REDDIT_CLIENT_ID** / **REDDIT_CLIENT_SECRET** — from step 2
- **REDDIT_USERNAME** / **REDDIT_PASSWORD** — your Reddit account
- **ANTHROPIC_API_KEY** — from console.anthropic.com
- **PUSHOVER_TOKEN** / **PUSHOVER_USER** — from pushover.net (optional, notifications will be skipped if missing)

### 4. Run

```bash
python app.py
```

Dashboard: http://localhost:8183

## How it works

1. Every 15 minutes, scans `new` posts in 9 subreddits
2. Filters posts matching legal keywords (landlord deposit, debt collector, TCPA, etc.)
3. Scores each post 0-10 based on:
   - Keyword matches (0-3 pts)
   - Urgency language (0-2 pts)
   - Dollar amounts mentioned (0-2 pts)
   - Post recency (0-2 pts)
   - Engagement/upvotes (0-1 pt)
4. Posts scoring 5+ get a personalized DM draft via Claude API
5. Pushover notification sent with post details and draft preview
6. Everything logged to SQLite for the dashboard

## Dashboard

- **Posts Scanned Today** — total new posts processed
- **Opportunities Today** — posts scoring 5+ with drafted DMs
- **Response Rate** — percentage of opportunities you've marked as responded
- **Subreddit Performance** — which subs generate the most opportunities
- **Recent Opportunities** — full list with score, keywords, draft preview, and respond button
- **Top Keywords** — which keyword combos find the best leads

## Monitored Subreddits

povertyfinance, legaladvice, renting, Debt, antiwork, scams, LandlordLove, CRedit, Assistance

## Files

| File | Purpose |
|------|---------|
| `app.py` | Entry point — scheduler + Flask server |
| `scanner.py` | Reddit scanning with PRAW |
| `scorer.py` | Post scoring algorithm |
| `drafter.py` | DM draft generation via Anthropic API |
| `notifier.py` | Pushover notifications |
| `database.py` | SQLite schema and queries |
| `dashboard.py` | Flask dashboard UI |
