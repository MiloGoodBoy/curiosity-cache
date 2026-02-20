# Curiosity Cache - OpenClaw Skill

Capture and surface interesting findings during agent operations.

## Setup

```bash
# Ensure directory exists
mkdir -p ~/.openclaw/workspace/curiosity-cache
cp -r ~/curiosity-cache/* ~/.openclaw/workspace/curiosity-cache/
```

## Usage

### Add Findings

```bash
python3 ~/.openclaw/workspace/curiosity-cache/src/curiosity_cache.py add \
  "Interesting crypto pattern" \
  -c "BTC up 3 consecutive hours" \
  -s "polymarket" \
  -t "crypto,btc,pattern" \
  -r 7
```

### List Findings

```bash
# All recent findings
python3 ~/.openclaw/workspace/curiosity-cache/src/curiosity_cache.py list

# Filter by tag
python3 ~/.openclaw/workspace/curiosity-cache/src/curiosity_cache.py list -t crypto

# Only pending action
python3 ~/.openclaw/workspace/curiosity-cache/src/curiosity_cache.py list -p
```

### Search

```bash
python3 ~/.openclaw/workspace/curiosity-cache/src/curiosity_cache.py search "bitcoin"
```

### Daily Brief (with AI)

```python
from analyzer import generate_daily_brief
from curiosity_cache import get_findings

findings = get_findings(limit=20)
brief = generate_daily_brief(findings)
print(brief)
```

## Integration

Add to heartbeat for capturing discoveries:

```python
# In your heartbeat check
from curiosity_cache import add_finding, get_stats

# Check stats occasionally
stats = get_stats()
if stats['pending'] > 10:
    print(f"⚠️ {stats['pending']} findings need review!")
```

## Files

- `src/curiosity_cache.py` - Main CLI and database
- `src/analyzer.py` - AI-powered insights (Groq)
- `data/` - SQLite database (auto-created)
