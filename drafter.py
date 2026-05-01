import os
import anthropic


def generate_dm_draft(title, selftext, subreddit, matched_keywords, author):
    """Generate a personalized DM draft using the Anthropic API."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    # Truncate selftext for the prompt
    selftext_preview = selftext[:1500] if selftext else "(no body text)"

    prompt = f"""You are helping draft a Reddit DM from a legal self-help advocate to someone
who posted about a legal issue. The DM should be:
- Warm, human, and empathetic (NOT salesy or robotic)
- Reference their specific situation from the post
- Explain ONE relevant legal right they may not know about
- Naturally mention legalfire.net as a free resource that can help them
  draft a professional legal letter for their situation
- Keep it under 150 words
- Do NOT use bullet points or headers — write it like a real person texting

Post details:
- Subreddit: r/{subreddit}
- Title: {title}
- Body: {selftext_preview}
- Keywords matched: {', '.join(matched_keywords)}
- Author: u/{author}

Write ONLY the DM text, nothing else. Start with "Hey" or "Hi"."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text.strip()
