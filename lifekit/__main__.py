"""Top-level CLI entry point for `lifekit`.

Subcommands:
  lifekit ui   — start the feed API + Next.js app (localhost only)
  lifekit config — view/set LLM provider config

Other modules use `python -m lifekit.<submodule>` directly (store, mcp, etc).
"""

import sys


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(
            "LifeKit — usage:\n"
            "  lifekit ui        Start the feed API + web UI\n"
            "  lifekit config    View or set LLM provider config\n"
            "  python -m lifekit.store    Extract book chapters\n"
            "  python -m lifekit.mcp.server   Run the MCP server\n"
        )
        return 0

    cmd = args[0]

    if cmd == "eval":
        import os
        db_path = os.environ.get("LIFEKIT_DB") or str(__import__("pathlib").Path.home() / ".lifekit" / "lifekit.db")
        if "--db" in args:
            idx = args.index("--db")
            db_path = args[idx + 1]
        sub = args[1] if len(args) > 1 else ""
        if sub == "usefulness":
            u_sub = args[2] if len(args) > 2 else ""
            book_id = args[3] if len(args) > 3 else ""
            n = 60
            if "--n" in args:
                idx = args.index("--n")
                n = int(args[idx + 1])
            if u_sub == "label":
                from lifekit.evals.usefulness import label_items
                label_items(db_path, book_id, n=n)
                return 0
            if u_sub == "report":
                from lifekit.evals.usefulness import report
                res = report(db_path, book_id)
                print(res["report_path"], res["gate"])
                return 0 if res["gate"] == "PASS" else 1
        print("Usage: lifekit eval usefulness {label|report} <book_id> [--n N] [--db PATH]", file=sys.stderr)
        return 1

    if cmd == "ui":
        from lifekit.ui.serve import run as run_ui

        return run_ui()

    if cmd == "config":
        from lifekit.config.__main__ import main as run_config

        sys.argv = ["lifekit config"] + args[1:]
        return run_config()

    if cmd == "ingest":
        from lifekit.ingest import main as run_ingest
        sys.argv = ["lifekit ingest"] + args[1:]
        return run_ingest() or 0

    if cmd == "book":
        sub = args[1] if len(args) > 1 else ""
        if sub == "sections":
            bid = args[2]
            import sqlite3
            from pathlib import Path
            db = str(Path.home() / ".lifekit" / "lifekit.db")
            conn = sqlite3.connect(db)
            for r in conn.execute(
                "SELECT idx, parent_idx, depth, title, kind, page_start, page_end FROM sections WHERE book_id=? ORDER BY idx",
                (bid,),
            ):
                print(r)
            return 0
        if sub == "set-kind":
            bid, idx, kind = args[2], int(args[3]), args[4]
            import sqlite3
            from pathlib import Path
            db = str(Path.home() / ".lifekit" / "lifekit.db")
            conn = sqlite3.connect(db)
            conn.execute(
                "INSERT INTO section_kind_overrides (book_id, section_idx, kind) VALUES (?,?,?) "
                "ON CONFLICT(book_id, section_idx) DO UPDATE SET kind=excluded.kind",
                (bid, idx, kind),
            )
            conn.commit()
            print(f"set {bid} section {idx} -> {kind}")
            return 0
        print("Usage: lifekit book {sections|set-kind}", file=sys.stderr)
        return 1

    print(f"Unknown command: {cmd}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())