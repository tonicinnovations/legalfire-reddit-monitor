from flask import Flask, render_template_string, jsonify, redirect, url_for
from database import get_dashboard_stats, mark_responded

app = Flask(__name__)

DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LegalFire Reddit Monitor</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
               background: #0f0f0f; color: #e0e0e0; }
        .header { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                   padding: 24px 32px; border-bottom: 2px solid #e94560; }
        .header h1 { font-size: 24px; color: #fff; }
        .header h1 span { color: #e94560; }
        .header p { color: #888; margin-top: 4px; font-size: 14px; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                       gap: 16px; padding: 24px 32px; }
        .stat-card { background: #1a1a2e; border-radius: 12px; padding: 20px;
                     border: 1px solid #2a2a4a; }
        .stat-card .label { font-size: 12px; text-transform: uppercase;
                            color: #888; letter-spacing: 1px; }
        .stat-card .value { font-size: 36px; font-weight: 700;
                            color: #e94560; margin-top: 4px; }
        .section { padding: 0 32px 24px; }
        .section h2 { font-size: 18px; margin-bottom: 12px; color: #ccc; }
        table { width: 100%; border-collapse: collapse; background: #1a1a2e;
                border-radius: 8px; overflow: hidden; }
        th { background: #16213e; padding: 12px 16px; text-align: left;
             font-size: 12px; text-transform: uppercase; color: #888;
             letter-spacing: 0.5px; }
        td { padding: 12px 16px; border-top: 1px solid #2a2a4a; font-size: 14px; }
        tr:hover { background: #16213e; }
        a { color: #4fc3f7; text-decoration: none; }
        a:hover { text-decoration: underline; }
        .score-badge { display: inline-block; padding: 2px 10px; border-radius: 12px;
                       font-weight: 600; font-size: 13px; }
        .score-high { background: #e9456033; color: #e94560; }
        .score-mid { background: #ff980033; color: #ff9800; }
        .btn { display: inline-block; padding: 4px 12px; border-radius: 6px;
               font-size: 12px; cursor: pointer; border: none; text-decoration: none; }
        .btn-respond { background: #4caf50; color: #fff; }
        .btn-responded { background: #333; color: #666; cursor: default; }
        .draft-preview { max-width: 400px; font-size: 13px; color: #aaa;
                         white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .keywords { display: flex; gap: 4px; flex-wrap: wrap; }
        .kw-tag { background: #2a2a4a; padding: 2px 8px; border-radius: 4px;
                  font-size: 11px; color: #4fc3f7; }
        .sub-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                     gap: 8px; }
        .sub-card { background: #16213e; border-radius: 8px; padding: 12px 16px;
                    border: 1px solid #2a2a4a; display: flex; justify-content: space-between;
                    align-items: center; }
        .sub-card .name { font-weight: 600; color: #4fc3f7; }
        .sub-card .counts { text-align: right; font-size: 13px; color: #888; }
        .sub-card .counts strong { color: #e94560; }
        .refresh-note { text-align: center; padding: 16px; color: #555; font-size: 13px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Legal<span>Fire</span> Reddit Monitor</h1>
        <p>Monitoring 9 subreddits &middot; Scoring &amp; drafting opportunities &middot; Manual outreach only</p>
    </div>

    <div class="stats-grid">
        <div class="stat-card">
            <div class="label">Posts Scanned Today</div>
            <div class="value">{{ stats.posts_today }}</div>
        </div>
        <div class="stat-card">
            <div class="label">Opportunities Today</div>
            <div class="value">{{ stats.opportunities_today }}</div>
        </div>
        <div class="stat-card">
            <div class="label">Total Opportunities</div>
            <div class="value">{{ stats.total_opportunities }}</div>
        </div>
        <div class="stat-card">
            <div class="label">Response Rate</div>
            <div class="value">{{ stats.response_rate }}%</div>
        </div>
    </div>

    <div class="section">
        <h2>Subreddit Performance</h2>
        <div class="sub-stats">
            {% for sub in stats.subreddit_stats %}
            <div class="sub-card">
                <span class="name">r/{{ sub.subreddit }}</span>
                <span class="counts">{{ sub.total_posts }} posts &middot; <strong>{{ sub.opportunities }}</strong> opps</span>
            </div>
            {% endfor %}
        </div>
    </div>

    <div class="section">
        <h2>Recent Opportunities</h2>
        <table>
            <thead>
                <tr>
                    <th>Score</th>
                    <th>Subreddit</th>
                    <th>Post</th>
                    <th>Keywords</th>
                    <th>Draft Preview</th>
                    <th>Status</th>
                    <th>When</th>
                </tr>
            </thead>
            <tbody>
                {% for opp in stats.recent_opportunities %}
                <tr>
                    <td>
                        <span class="score-badge {% if opp.opportunity_score >= 7 %}score-high{% else %}score-mid{% endif %}">
                            {{ opp.opportunity_score }}
                        </span>
                    </td>
                    <td>r/{{ opp.subreddit }}</td>
                    <td><a href="{{ opp.url }}" target="_blank">{{ opp.title[:50] }}{% if opp.title|length > 50 %}...{% endif %}</a></td>
                    <td>
                        <div class="keywords">
                            {% for kw in opp.matched_keywords.split(',') %}
                            {% if kw %}<span class="kw-tag">{{ kw }}</span>{% endif %}
                            {% endfor %}
                        </div>
                    </td>
                    <td><div class="draft-preview">{{ opp.draft_dm[:80] if opp.draft_dm else 'N/A' }}...</div></td>
                    <td>
                        {% if opp.responded %}
                            <span class="btn btn-responded">Responded</span>
                        {% else %}
                            <a href="/respond/{{ opp.id }}" class="btn btn-respond">Mark Responded</a>
                        {% endif %}
                    </td>
                    <td>{{ opp.created_at[:16] if opp.created_at else '' }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>

    {% if stats.keyword_stats %}
    <div class="section">
        <h2>Top Performing Keywords</h2>
        <table>
            <thead><tr><th>Keyword(s)</th><th>Opportunities</th></tr></thead>
            <tbody>
                {% for kw in stats.keyword_stats %}
                <tr><td>{{ kw.matched_keywords }}</td><td>{{ kw.cnt }}</td></tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% endif %}

    <div class="refresh-note">Auto-refreshes every 60 seconds &middot; Scanner runs every 15 minutes</div>
    <script>setTimeout(() => location.reload(), 60000);</script>
</body>
</html>
"""


@app.route("/")
def index():
    stats = get_dashboard_stats()
    return render_template_string(DASHBOARD_HTML, stats=stats)


@app.route("/respond/<int:opportunity_id>")
def respond(opportunity_id):
    mark_responded(opportunity_id)
    return redirect(url_for("index"))


@app.route("/api/stats")
def api_stats():
    return jsonify(get_dashboard_stats())
