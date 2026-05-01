import os
import praw
import traceback
from scorer import score_post, find_keywords
from drafter import generate_dm_draft
from notifier import notify_opportunity
from database import post_exists, save_post, save_opportunity, mark_pushover_sent, log_scan

SUBREDDITS = [
    "povertyfinance", "legaladvice", "renting", "Debt", "antiwork",
    "scams", "LandlordLove", "CRedit", "Assistance",
]

SEARCH_QUERIES = [
    "landlord deposit",
    "security deposit",
    "debt collector",
    "robocall",
    "unpaid wages",
    "wage theft",
    "contractor dispute",
]


def get_reddit():
    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        username=os.environ["REDDIT_USERNAME"],
        password=os.environ["REDDIT_PASSWORD"],
        user_agent="LegalFireMonitor/1.0 (monitoring tool)",
    )


def scan_subreddit(reddit, subreddit_name):
    """Scan a single subreddit for relevant posts."""
    sub = reddit.subreddit(subreddit_name)
    posts_scanned = 0
    opportunities_found = 0

    try:
        # Grab newest posts
        for post in sub.new(limit=30):
            if post_exists(post.id):
                continue

            posts_scanned += 1
            title = post.title or ""
            selftext = post.selftext or ""
            combined = f"{title} {selftext}"

            # Quick keyword check before full scoring
            matched = find_keywords(combined)
            if not matched:
                continue

            opp_score, matched_kw, dollars = score_post(
                title, selftext, post.created_utc, post.score
            )

            post_data = {
                "id": post.id,
                "subreddit": subreddit_name,
                "title": title,
                "author": str(post.author) if post.author else "[deleted]",
                "url": f"https://reddit.com{post.permalink}",
                "selftext": selftext[:5000],
                "score": post.score,
                "opportunity_score": opp_score,
                "matched_keywords": matched_kw,
                "dollar_amount": ", ".join(dollars) if dollars else "",
                "created_utc": post.created_utc,
            }
            save_post(post_data)

            # High-scoring posts get a DM draft and notification
            if opp_score >= 5:
                opportunities_found += 1
                try:
                    draft = generate_dm_draft(
                        title, selftext, subreddit_name,
                        matched_kw, post_data["author"]
                    )
                    save_opportunity(post.id, draft)
                    notify_opportunity(
                        title, subreddit_name, opp_score, draft, post_data["url"]
                    )
                    mark_pushover_sent(post.id)
                    print(f"  [OPP] Score {opp_score}: {title[:60]}")
                except Exception as e:
                    print(f"  [ERR] Draft/notify failed for {post.id}: {e}")

    except Exception as e:
        print(f"[ERR] Failed scanning r/{subreddit_name}: {e}")
        traceback.print_exc()

    log_scan(subreddit_name, posts_scanned, opportunities_found)
    return posts_scanned, opportunities_found


def run_scan():
    """Run a full scan across all monitored subreddits."""
    print("\n--- Starting scan ---")
    reddit = get_reddit()
    total_posts = 0
    total_opps = 0

    for sub_name in SUBREDDITS:
        print(f"Scanning r/{sub_name}...")
        posts, opps = scan_subreddit(reddit, sub_name)
        total_posts += posts
        total_opps += opps
        print(f"  Scanned {posts} new posts, {opps} opportunities")

    print(f"--- Scan complete: {total_posts} posts, {total_opps} opportunities ---\n")
    return total_posts, total_opps
