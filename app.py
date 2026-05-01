#!/usr/bin/env python3
"""
LegalFire Reddit Opportunity Monitor
Scans subreddits every 15 minutes, scores posts, drafts DMs, sends Pushover alerts.
NO auto-sending — all outreach is manual.
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

# Validate required env vars
REQUIRED_VARS = [
    "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET",
    "REDDIT_USERNAME", "REDDIT_PASSWORD",
    "ANTHROPIC_API_KEY",
]
missing = [v for v in REQUIRED_VARS if not os.environ.get(v)]
if missing:
    print(f"ERROR: Missing environment variables: {', '.join(missing)}")
    print("Copy .env.example to .env and fill in your credentials.")
    sys.exit(1)

from apscheduler.schedulers.background import BackgroundScheduler
from database import init_db
from scanner import run_scan
from dashboard import app


def main():
    # Initialize database
    init_db()
    print("Database initialized.")

    # Run initial scan
    print("Running initial scan...")
    try:
        run_scan()
    except Exception as e:
        print(f"Initial scan failed (will retry in 15 min): {e}")

    # Schedule recurring scans every 15 minutes
    scheduler = BackgroundScheduler()
    scheduler.add_job(run_scan, "interval", minutes=15, id="reddit_scan")
    scheduler.start()
    print("Scheduler started — scanning every 15 minutes.")

    # Start Flask dashboard
    print("Dashboard running at http://localhost:8183")
    app.run(host="0.0.0.0", port=8183, debug=False)


if __name__ == "__main__":
    main()
