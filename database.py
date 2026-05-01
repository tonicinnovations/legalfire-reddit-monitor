import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "monitor.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY,
            subreddit TEXT NOT NULL,
            title TEXT NOT NULL,
            author TEXT,
            url TEXT NOT NULL,
            selftext TEXT,
            score INTEGER DEFAULT 0,
            opportunity_score REAL DEFAULT 0,
            matched_keywords TEXT,
            dollar_amount TEXT,
            created_utc REAL,
            scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id TEXT NOT NULL,
            draft_dm TEXT,
            pushover_sent INTEGER DEFAULT 0,
            responded INTEGER DEFAULT 0,
            responded_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id)
        );

        CREATE TABLE IF NOT EXISTS scan_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subreddit TEXT NOT NULL,
            posts_scanned INTEGER DEFAULT 0,
            opportunities_found INTEGER DEFAULT 0,
            scanned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()


def post_exists(post_id):
    conn = get_db()
    row = conn.execute("SELECT 1 FROM posts WHERE id = ?", (post_id,)).fetchone()
    conn.close()
    return row is not None


def save_post(post_data):
    conn = get_db()
    conn.execute("""
        INSERT OR IGNORE INTO posts
        (id, subreddit, title, author, url, selftext, score,
         opportunity_score, matched_keywords, dollar_amount, created_utc)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        post_data["id"],
        post_data["subreddit"],
        post_data["title"],
        post_data["author"],
        post_data["url"],
        post_data["selftext"],
        post_data["score"],
        post_data["opportunity_score"],
        ",".join(post_data["matched_keywords"]),
        post_data.get("dollar_amount", ""),
        post_data["created_utc"],
    ))
    conn.commit()
    conn.close()


def save_opportunity(post_id, draft_dm):
    conn = get_db()
    conn.execute("""
        INSERT INTO opportunities (post_id, draft_dm)
        VALUES (?, ?)
    """, (post_id, draft_dm))
    conn.commit()
    conn.close()


def mark_pushover_sent(post_id):
    conn = get_db()
    conn.execute("""
        UPDATE opportunities SET pushover_sent = 1
        WHERE post_id = ?
    """, (post_id,))
    conn.commit()
    conn.close()


def mark_responded(opportunity_id):
    conn = get_db()
    conn.execute("""
        UPDATE opportunities SET responded = 1, responded_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (opportunity_id,))
    conn.commit()
    conn.close()


def log_scan(subreddit, posts_scanned, opportunities_found):
    conn = get_db()
    conn.execute("""
        INSERT INTO scan_log (subreddit, posts_scanned, opportunities_found)
        VALUES (?, ?, ?)
    """, (subreddit, posts_scanned, opportunities_found))
    conn.commit()
    conn.close()


def get_dashboard_stats():
    conn = get_db()
    today = datetime.utcnow().strftime("%Y-%m-%d")

    posts_today = conn.execute(
        "SELECT COUNT(*) FROM posts WHERE date(scanned_at) = ?", (today,)
    ).fetchone()[0]

    opportunities_today = conn.execute(
        "SELECT COUNT(*) FROM opportunities WHERE date(created_at) = ?", (today,)
    ).fetchone()[0]

    total_opportunities = conn.execute(
        "SELECT COUNT(*) FROM opportunities"
    ).fetchone()[0]

    total_responded = conn.execute(
        "SELECT COUNT(*) FROM opportunities WHERE responded = 1"
    ).fetchone()[0]

    response_rate = (
        round(total_responded / total_opportunities * 100, 1)
        if total_opportunities > 0 else 0
    )

    subreddit_stats = conn.execute("""
        SELECT p.subreddit,
               COUNT(DISTINCT p.id) as total_posts,
               COUNT(DISTINCT o.id) as opportunities
        FROM posts p
        LEFT JOIN opportunities o ON p.id = o.post_id
        GROUP BY p.subreddit
        ORDER BY opportunities DESC
    """).fetchall()

    recent_opportunities = conn.execute("""
        SELECT o.id, o.draft_dm, o.responded, o.created_at,
               p.title, p.subreddit, p.url, p.opportunity_score,
               p.author, p.matched_keywords
        FROM opportunities o
        JOIN posts p ON o.post_id = p.id
        ORDER BY o.created_at DESC
        LIMIT 50
    """).fetchall()

    keyword_stats = conn.execute("""
        SELECT matched_keywords, COUNT(*) as cnt
        FROM posts
        WHERE opportunity_score >= 5
        AND matched_keywords != ''
        GROUP BY matched_keywords
        ORDER BY cnt DESC
        LIMIT 15
    """).fetchall()

    conn.close()

    return {
        "posts_today": posts_today,
        "opportunities_today": opportunities_today,
        "total_opportunities": total_opportunities,
        "total_responded": total_responded,
        "response_rate": response_rate,
        "subreddit_stats": [dict(r) for r in subreddit_stats],
        "recent_opportunities": [dict(r) for r in recent_opportunities],
        "keyword_stats": [dict(r) for r in keyword_stats],
    }
