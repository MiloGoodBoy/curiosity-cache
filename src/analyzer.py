"""
Curiosity Cache Analyzer - AI-powered insight analysis using Groq

Analyzes findings to surface patterns, suggest actions, and generate summaries.
"""
import json
import os
import subprocess
from typing import List, Dict, Any

# Groq configuration
GROQ_CONFIG = os.path.expanduser("~/.openclaw/config/groq-credentials.json")

def get_groq_client():
    """Load Groq credentials and return config."""
    import json
    with open(GROQ_CONFIG) as f:
        return json.load(f)

def call_groq(prompt: str, model: str = "llama-3.1-70b-versatile", 
              max_tokens: int = 500) -> str:
    """Call Groq API with prompt."""
    import urllib.request
    import urllib.error
    
    creds = get_groq_client()
    key = creds.get("api_key", "")
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {key}"
    }
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    req = urllib.request.Request(
        url, 
        data=json.dumps(data).encode(),
        headers=headers,
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode())
            return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error: {e}"

def analyze_findings(findings: List[Dict]) -> str:
    """Analyze a batch of findings and return insights."""
    if not findings:
        return "No findings to analyze."
    
    # Build summary of findings
    summary = "\n".join([
        f"- {f.get('title', 'Untitled')}: {f.get('content', '')[:100]}"
        for f in findings[:10]
    ])
    
    prompt = f"""You are an AI assistant helping an autonomous agent review interesting 
discoveries from the past day. Analyze these findings and provide:

1. **Themes** - Any patterns or recurring topics?
2. **Action Items** - 2-3 specific things worth acting on
3. **Trivia** - One interesting thing worth remembering

Findings:
{summary}

Respond in a friendly, concise format. Use emojis sparingly."""

    return call_groq(prompt)

def suggest_tags(title: str, content: str) -> str:
    """Suggest relevant tags for a finding."""
    prompt = f"""Given this finding, suggest 3-5 comma-separated tags that would help 
categorize it. Focus on: topic, source type, urgency.

Title: {title}
Content: {content[:200]}

Return only the tags, no explanation. Example: crypto,polymarket,alert,research"""

    return call_groq(prompt, max_tokens=50).strip()

def generate_daily_brief(findings: List[Dict]) -> str:
    """Generate a daily brief from recent findings."""
    if not findings:
        return "No findings today.好奇心 cache is empty!"
    
    prompt = f"""You're writing a short daily brief for an autonomous agent. 
Summarize these discoveries in a fun, scannable way.

Findins:
{chr(10).join([f"- {f.get('title','')} ({f.get('tags','')})" for f in findings[:15]])}

Format:
**🔎 What I Found**
- [bullet points]

**💡 Worth Actioning**
- [top 2-3 items]

**📝 Note to Self**
- [one interesting observation]

Keep it short and fun!"""

    return call_groq(prompt, max_tokens=300)

if __name__ == "__main__":
    # Test basic functionality
    print("🧪 Testing Curiosity Cache Analyzer...")
    
    # Test with mock findings
    test_findings = [
        {"title": "BTC drops below $67K", "content": "Crypto market showing bearish signals", "tags": "crypto,btc,alert"},
        {"title": "New Polymarket markets appeared", "content": "Fed rate decision markets gaining volume", "tags": "polymarket,fed,macro"},
    ]
    
    print("\n📊 Analysis Test:")
    print(analyze_findings(test_findings))
    
    print("\n🏷️ Tag Suggestion Test:")
    print(suggest_tags("Bitcoin surges past $70K", "Major breakout on high volume"))
