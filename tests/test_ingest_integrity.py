"""Ingest integrity: FTS triggers, structure re-ingest guard, section refs."""
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lifekit.books.structure import ingest as structure_ingest
from lifekit.db.schema import init_db
from lifekit.ingest import main as ingest_main


def _make_pdf(path: Path):
    import fitz

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Chapter one body text. " * 40)
    doc.set_toc([[1, "Chapter One", 1]])
    doc.save(str(path))
    doc.close()
    return path


def _insert_item(conn, section_idx=0):
    conn.execute("INSERT INTO runs (book_id, stage, status) VALUES ('b','items','ok')")
    run_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.execute(
        """INSERT INTO items (book_id, run_id, section_idx, position, kind, card_type,
                              stance, title, quote, content, status, item_key)
           VALUES ('b', ?, ?, 1000, 'idea', 'insight', 'author_states', 'T', 'q', '{}', 'kept', 'k')""",
        (run_id, section_idx),
    )


def _search(conn, table, term):
    return conn.execute(f"SELECT rowid FROM {table} WHERE {table} MATCH ?", (term,)).fetchall()


def test_passage_fts_survives_insert_update_delete(tmp_path):
    db = str(tmp_path / "t.db")
    init_db(db).close()
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO books (id, title, file_path) VALUES ('b','B','/tmp/b.pdf')")
    conn.execute("INSERT INTO sections (book_id, idx, depth, title) VALUES ('b',0,0,'Ch1')")
    conn.execute(
        "INSERT INTO passages (id, book_id, section_idx, n, text) VALUES ('p','b',0,0,'alpha unique')"
    )
    assert len(_search(conn, "passages_fts", "alpha")) == 1

    conn.execute("UPDATE passages SET text='beta unique' WHERE id='p'")
    assert _search(conn, "passages_fts", "alpha") == []
    assert len(_search(conn, "passages_fts", "beta")) == 1

    conn.execute("DELETE FROM passages WHERE id='p'")
    assert _search(conn, "passages_fts", "beta") == []
    conn.close()


def test_chunk_fts_survives_insert_update_delete(tmp_path):
    db = str(tmp_path / "t.db")
    init_db(db).close()
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO books (id, title, file_path) VALUES ('b','B','/tmp/b.pdf')")
    conn.execute(
        "INSERT INTO book_chunks (book_id, chunk_index, content, page_number) VALUES ('b',0,'gamma unique',1)"
    )
    assert len(_search(conn, "book_chunks_fts", "gamma")) == 1

    conn.execute("UPDATE book_chunks SET content='delta unique' WHERE book_id='b'")
    assert _search(conn, "book_chunks_fts", "gamma") == []
    assert len(_search(conn, "book_chunks_fts", "delta")) == 1

    conn.execute("DELETE FROM book_chunks WHERE book_id='b'")
    assert _search(conn, "book_chunks_fts", "delta") == []
    conn.close()


def test_init_db_keeps_rows_and_replaces_triggers(tmp_path):
    db = str(tmp_path / "t.db")
    init_db(db).close()
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO books (id, title, file_path) VALUES ('b','B','/tmp/b.pdf')")
    conn.execute("INSERT INTO sections (book_id, idx, depth, title) VALUES ('b',0,0,'Ch1')")
    conn.execute(
        "INSERT INTO passages (id, book_id, section_idx, n, text) VALUES ('p','b',0,0,'alpha unique')"
    )
    conn.commit()
    before = conn.execute("SELECT id, text FROM passages").fetchall()
    conn.close()

    init_db(db).close()
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT id, text FROM passages").fetchall() == before
    sql = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='trigger' AND name='passages_ad'"
    ).fetchone()[0]
    assert "DELETE FROM passages_fts WHERE rowid = old.rowid" in sql
    conn.close()


def test_structure_reingest_aborts_when_items_exist(tmp_path):
    pdf = _make_pdf(tmp_path / "b.pdf")
    db = str(tmp_path / "t.db")
    structure_ingest(db, pdf, "b")
    conn = sqlite3.connect(db)
    _insert_item(conn)
    conn.commit()
    before = tuple(
        conn.execute(f"SELECT COUNT(*) FROM {t} WHERE book_id='b'").fetchone()[0]
        for t in ("items", "passages", "sections")
    )
    conn.close()

    with pytest.raises(ValueError, match="has 1 items; pass --replace"):
        structure_ingest(db, pdf, "b")

    conn = sqlite3.connect(db)
    after = tuple(
        conn.execute(f"SELECT COUNT(*) FROM {t} WHERE book_id='b'").fetchone()[0]
        for t in ("items", "passages", "sections")
    )
    conn.close()
    assert after == before


def test_ingest_cli_replace_deletes_items_and_exits_zero(tmp_path):
    pdf = _make_pdf(tmp_path / "b.pdf")
    db = str(tmp_path / "t.db")
    structure_ingest(db, pdf, "b")
    conn = sqlite3.connect(db)
    _insert_item(conn)
    conn.commit()
    conn.close()

    args = [str(pdf), "--db", db, "--book-id", "b"]
    assert ingest_main(args) == 1
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT COUNT(*) FROM items WHERE book_id='b'").fetchone()[0] == 1
    conn.close()

    assert ingest_main(args + ["--replace"]) == 0
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT COUNT(*) FROM items WHERE book_id='b'").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM passages WHERE book_id='b'").fetchone()[0] > 0
    conn.close()


def test_orphan_item_and_passage_rejected(tmp_path):
    db = str(tmp_path / "t.db")
    init_db(db).close()
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO books (id, title, file_path) VALUES ('b','B','/tmp/b.pdf')")
    conn.execute("INSERT INTO sections (book_id, idx, depth, title) VALUES ('b',0,0,'Ch1')")
    conn.execute("INSERT INTO runs (book_id, stage, status) VALUES ('b','items','ok')")
    run_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    item_sql = """INSERT INTO items (book_id, run_id, section_idx, position, kind, card_type,
                    stance, title, quote, content, status, item_key)
                  VALUES ('b', ?, ?, 1000, 'idea', 'insight', 'author_states', 'T', 'q', '{}', 'kept', ?)"""

    with pytest.raises(sqlite3.IntegrityError, match="items: no section"):
        conn.execute(item_sql, (run_id, 99, "bad"))
    with pytest.raises(sqlite3.IntegrityError, match="passages: no section"):
        conn.execute(
            "INSERT INTO passages (id, book_id, section_idx, n, text) VALUES ('p','b',99,0,'x')"
        )
    conn.execute(item_sql, (run_id, 0, "good"))
    conn.execute(
        "INSERT INTO passages (id, book_id, section_idx, n, text) VALUES ('p','b',0,0,'x')"
    )
    conn.close()
