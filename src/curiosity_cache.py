#!/usr/bin/env python3
"""
Curiosity Cache - Capture and surface interesting findings during agent operations

A lightweight tool for autonomous agents to capture interesting discoveries,
surface actionable insights, and build a knowledge base over time.
"""
import json
import sqlite3
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Database path
CACHE_DIR = Path(__file__).parent.parent / "workspace" / "curiosity-cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = CACHE_DIR / "findings.db"

def init_db():
    """Initialize the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            source TEXT,
            title TEXT NOT NULL,
            content TEXT,
            tags TEXT,
            relevance INTEGER DEFAULT 5,
            actioned INTEGER DEFAULT 0,
            notes TEXT
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_timestamp ON findings(timestamp)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tags ON findings(tags)
    """)
    conn.commit()
    return conn

def add_finding(title: str, content: str = "", source: str = "", 
                tags: str = "", relevance: int = 5) -> int:
    """Add a new finding to the cache."""
    conn = init_db()
    ts = datetime.now(timezone.utc).isoformat()
    cursor = conn.execute(
        """INSERT INTO findings (timestamp, source, title, content, tags, relevance)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (ts, source, title, content, tags, relevance)
    )
    conn.commit()
    fid = cursor.lastrowid
    conn.close()
    return fid

def get_findings(tag: str = None, limit: int = 10, unactioned_only: bool = False):
    """Retrieve findings with optional filtering."""
    conn = init_db()
    query = "SELECT * FROM findings WHERE 1=1"
    params = []
    
    if tag:
        query += " AND tags LIKE ?"
        params.append(f"%{tag}%")
    if unactioned_only:
        query += " AND actioned = 0"
    
    query += " ORDER BY relevance DESC, timestamp DESC LIMIT ?"
    params.append(limit)
    
    cursor = conn.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    findings = []
    for row in rows:
        findings.append({
            "id": row[0],
            "timestamp": row[1],
            "source": row[2],
            "title": row[3],
            "content": row[4],
            "tags": row[5],
            "relevance": row[6],
            "actioned": row[7],
            "notes": row[8]
        })
    return findings

def mark_actioned(finding_id: int, notes: str = ""):
    """Mark a finding as actioned with optional notes."""
    conn = init_db()
    conn.execute(
        "UPDATE findings SET actioned = 1, notes = ? WHERE id = ?",
        (notes, finding_id)
    )
    conn.commit()
    conn.close()

def get_stats():
    """Get cache statistics."""
    conn = init_db()
    cur = conn.execute("SELECT COUNT(*) FROM findings")
    total = cur.fetchone()[0]
    cur = conn.execute("SELECT COUNT(*) FROM findings WHERE actioned = 0")
    pending = cur.fetchone()[0]
    cur = conn.execute("SELECT AVG(relevance) FROM findings")
    avg_rel = cur.fetchone()[0] or 0
    conn.close()
    return {"total": total, "pending": pending, "avg_relevance": round(avg_rel, 2)}

def search_findings(query: str, limit: int = 5):
    """Full-text search across findings."""
    conn = init_db()
    cursor = conn.execute(
        """SELECT * FROM findings 
           WHERE title LIKE ? OR content LIKE ? OR tags LIKE ?
           ORDER BY relevance DESC LIMIT ?""",
        (f"%{query}%", f"%{query}%", f"%{query}%", limit)
    )
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "timestamp": r[1], "source": r[2], 
             "title": r[3], "content": r[4], "tags": r[5]} for r in rows]

# CLI Interface
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Curiosity Cache CLI")
    sub = parser.add_subparsers(dest="cmd")
    
    # Add finding
    add_p = sub.add_parser("add", help="Add a new finding")
    add_p.add_argument("title", help="Finding title")
    add_p.add_argument("-c", "--content", default="", help="Content/description")
    add_p.add_argument("-s", "--source", default="", help="Source (e.g., 'web', 'api')")
    add_p.add_argument("-t", "--tags", default="", help="Comma-separated tags")
    add_p.add_argument("-r", "--relevance", type=int, default=5, help="Relevance 1-10")
    
    # List findings
    list_p = sub.add_parser("list", help="List findings")
    list_p.add_argument("-t", "--tag", help="Filter by tag")
    list_p.add_argument("-l", "--limit", type=int, default=10)
    list_p.add_argument("-p", "--pending", action="store_true", help="Show only pending")
    
    # Search
    search_p = sub.add_parser("search", help="Search findings")
    search_p.add_argument("query", help="Search query")
    search_p.add_argument("-l", "--limit", type=int, default=5)
    
    # Stats
    sub.add_parser("stats", help="Show cache statistics")
    
    # Mark actioned
    done_p = sub.add_parser("done", help="Mark finding as actioned")
    done_p.add_argument("id", type=int, help="Finding ID")
    done_p.add_argument("-n", "--notes", default="", help="Notes")
    
    args = parser.parse_args()
    
    if args.cmd == "add":
        fid = add_finding(args.title, args.content, args.source, args.tags, args.relevance)
        print(f"✅ Added finding #{fid}")
        
    elif args.cmd == "list":
        findings = get_findings(args.tag, args.limit, args.pending)
        for f in findings:
            status = "○" if f["actioned"] else "◉"
            print(f"{status} [{f['id']}] {f['title']} (rel:{f['relevance']})")
            if f["tags"]:
                print(f"   Tags: {f['tags']}")
                
    elif args.cmd == "search":
        results = search_findings(args.query, args.limit)
        for r in results:
            print(f"[{r['id']}] {r['title']}")
            if r['content']:
                print(f"   {r['content'][:100]}...")
                
    elif args.cmd == "stats":
        stats = get_stats()
        print(f"📊 Curiosity Cache Stats")
        print(f"   Total findings: {stats['total']}")
        print(f"   Pending action: {stats['pending']}")
        print(f"   Avg relevance: {stats['avg_relevance']}")
        
    elif args.cmd == "done":
        mark_actioned(args.id, args.notes)
        print(f"✅ Marked finding #{args.id} as actioned")
        
    else:
        parser.print_help()
