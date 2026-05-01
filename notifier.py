import os
import requests


def send_pushover(title, message):
    """Send a Pushover notification."""
    token = os.environ.get("PUSHOVER_TOKEN")
    user = os.environ.get("PUSHOVER_USER")

    if not token or not user:
        print("[Pushover] Missing PUSHOVER_TOKEN or PUSHOVER_USER, skipping notification")
        return False

    resp = requests.post(
        "https://api.pushover.net/1/messages.json",
        data={
            "token": token,
            "user": user,
            "title": title,
            "message": message[:1024],  # Pushover limit
            "priority": 0,
        },
        timeout=10,
    )

    if resp.status_code == 200:
        print(f"[Pushover] Notification sent: {title}")
        return True
    else:
        print(f"[Pushover] Failed ({resp.status_code}): {resp.text}")
        return False


def notify_opportunity(post_title, subreddit, score, draft_preview, url):
    """Send a formatted opportunity notification."""
    title = f"LegalFire Lead (Score: {score}) - r/{subreddit}"
    message = (
        f"{post_title}\n\n"
        f"Score: {score}/10\n"
        f"Draft preview: {draft_preview[:100]}...\n\n"
        f"{url}\n\n"
        f"Review on dashboard: http://localhost:8183"
    )
    return send_pushover(title, message)
