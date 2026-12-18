"""Store compact review cards outside the checkout."""
import argparse
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("review")
    save = actions.add_parser("save")
    save.add_argument("topic")
    save.add_argument("level", choices=["guided", "independent", "unresolved"])
    save.add_argument("next_check")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error("Expected a project directory")
    key = hashlib.sha256(str(root).encode()).hexdigest()
    folder = (Path.home() / ".grill-my-repo").resolve()
    db = folder / "practice.db"
    if folder == root or root in folder.parents or db.is_symlink():
        parser.error("History must stay outside the repository")
    if args.action == "review" and not db.exists():
        print("[]")
        return
    folder.mkdir(mode=0o700, exist_ok=True)
    with sqlite3.connect(db) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS cards
            (project TEXT, created TEXT, topic TEXT, level TEXT, next_check TEXT)""")
        if args.action == "save":
            if not 0 < len(args.topic.strip()) <= 80 or not 0 < len(args.next_check.strip()) <= 200:
                parser.error("Use a short topic and next check")
            conn.execute("INSERT INTO cards VALUES (?, ?, ?, ?, ?)",
                         (key, datetime.now(timezone.utc).isoformat(), args.topic,
                          args.level, args.next_check))
        else:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""SELECT created, topic, level, next_check FROM cards
                WHERE project=? AND rowid IN
                (SELECT MAX(rowid) FROM cards WHERE project=? GROUP BY topic)
                ORDER BY level='independent', rowid DESC LIMIT 10""", (key, key))
            print(json.dumps([dict(r) for r in rows]))


if __name__ == "__main__":
    main()
