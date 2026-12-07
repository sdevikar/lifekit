"""Stage runner for `lifekit ingest`."""
from __future__ import annotations

import argparse
import sys

from lifekit.books.structure import ingest as structure_ingest


STAGES = ["structure", "items", "cards"]


def run_ingest(file_path, db_path=None, book_id=None, from_stage=None,
               replace=False, force=False):
    db_path = db_path or str(__import__("pathlib").Path.home() / ".lifekit" / "lifekit.db")
    if from_stage == "items":
        # assume structure already done; need book_id
        if book_id is None:
            # derive by hashing file
            import hashlib
            from pathlib import Path
            book_id = hashlib.sha256(Path(file_path).read_bytes()).hexdigest()[:16]
        from lifekit.items.stage import run_items_stage
        run_items_stage(db_path, book_id)
        return book_id
    if from_stage == "cards":
        if book_id is None:
            raise ValueError("--book is required for --from cards")
        from lifekit.cards.stage import run_cards_stage
        run_cards_stage(db_path, book_id, force=force)
        return book_id
    bid = structure_ingest(db_path, file_path, book_id, replace=replace)
    if from_stage is None or from_stage == "structure":
        pass
    return bid


def main(argv=None):
    parser = argparse.ArgumentParser(prog="lifekit ingest")
    parser.add_argument("file", nargs="?")
    parser.add_argument("--db", dest="db_path", default=None)
    parser.add_argument("--book-id", dest="book_id", default=None)
    parser.add_argument("--book", dest="book_id", default=None)
    parser.add_argument("--from", dest="from_stage", default=None)
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.from_stage in ("items", "cards"):
            bid = run_ingest(None, db_path=args.db_path, book_id=args.book_id,
                             from_stage=args.from_stage, replace=args.replace,
                             force=args.force)
        else:
            if not args.file:
                parser.error("file required")
            bid = run_ingest(args.file, db_path=args.db_path, book_id=args.book_id,
                             from_stage=args.from_stage, replace=args.replace)
    except ValueError as e:
        print(f"lifekit ingest: {e}", file=sys.stderr)
        return 1
    print(f"Ingested book: {bid}")
    return 0


if __name__ == "__main__":
    main()