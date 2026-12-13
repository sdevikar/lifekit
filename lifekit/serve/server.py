"""lifekit.serve.server — the v1 feed API.

Minimal localhost-only HTTP API exposing the card feed and reactions.

The snapshot it serves is code-built: the LLM only wrote the card programs,
never the feed order, the paging, or the reaction state.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from flask import Flask, Response, jsonify, request, stream_with_context

from lifekit.db.schema import init_db
from lifekit.serve import coach, comments
from lifekit.serve.feed import feed_page, set_reaction

HOST = "127.0.0.1"
PORT = 8765


def _conn(db_path: str):
    init_db(db_path)
    c = sqlite3.connect(db_path)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


def _book_info(c, book_id):
    row = c.execute("SELECT id, title FROM books WHERE id = ?", (book_id,)).fetchone()
    return {"id": row["id"], "title": row["title"]} if row else None


class FeedAPI:
    """Localhost-only feed API server."""

    def __init__(self, db_path: str | Path | None = None, book_id: str | None = None):
        self.db_path = str(db_path) if db_path else str(Path.home() / ".lifekit" / "lifekit.db")
        self.book_id = book_id
        self.host = HOST
        self.port = PORT

    def run(self):
        """Run the Flask dev server bound to 127.0.0.1 only."""
        app = create_app(db_path=self.db_path, book_id=self.book_id)
        app.run(host=self.host, port=self.port, debug=False)


def create_app(db_path: str | Path | None = None, book_id: str | None = None) -> Flask:
    """Create the Flask application with all feed API routes."""
    db_path = str(db_path) if db_path else str(Path.home() / ".lifekit" / "lifekit.db")

    app = Flask(__name__)
    app.config["db_path"] = db_path
    app.config["book_id"] = book_id

    @app.route("/api/feed")
    def get_feed():
        try:
            after = int(request.args["after"]) if "after" in request.args else None
            before = int(request.args["before"]) if "before" in request.args else None
        except ValueError:
            return jsonify({"error": "after and before must be integers"}), 400
        c = _conn(app.config["db_path"])
        try:
            data = feed_page(
                c,
                request.args.get("book_id") or app.config["book_id"],
                after=after,
                before=before,
            )
            if data is None:
                return jsonify({"error": "book not found"}), 404
            return jsonify(data)
        finally:
            c.close()

    @app.route("/api/cards/<card_id>/reaction", methods=["PUT"])
    def put_reaction(card_id):
        data = request.get_json(silent=True) or {}
        if "value" not in data:
            return jsonify({"error": "value required"}), 400
        c = _conn(app.config["db_path"])
        try:
            try:
                reaction = set_reaction(c, card_id, data["value"])
            except ValueError:
                return jsonify({"error": "value must be like, dislike or null"}), 400
            except LookupError:
                return jsonify({"error": "card not found"}), 404
            return jsonify({"reaction": reaction})
        finally:
            c.close()

    def _stream(flask_app, thread_id, messages, first=None):
        def generate():
            if first is not None:
                yield "data: " + json.dumps(first) + "\n\n"
            accumulated = ""
            try:
                for chunk in comments.stream_reply(messages):
                    accumulated += chunk
                    yield "data: " + json.dumps({"delta": chunk}) + "\n\n"
                if not accumulated.strip():
                    raise ValueError("empty coach reply")
                c2 = _conn(flask_app.config["db_path"])
                try:
                    reply = comments.store_reply(c2, thread_id, accumulated)
                finally:
                    c2.close()
            except Exception:
                flask_app.logger.exception("coach reply failed")
                yield "data: " + json.dumps({"error": comments.COACH_FAILED}) + "\n\n"
                return
            yield "data: " + json.dumps({"done": True, "reply": reply}) + "\n\n"

        return Response(stream_with_context(generate()), mimetype="text/event-stream")

    @app.route("/api/cards/<card_id>/comments")
    def get_comments(card_id):
        c = _conn(app.config["db_path"])
        try:
            if not comments.card_exists(c, card_id):
                return jsonify({"error": "card not found"}), 404
            thread_id = comments.find_thread(c, card_id)
            return jsonify(
                {"messages": comments.thread_messages(c, thread_id) if thread_id else []}
            )
        finally:
            c.close()

    @app.route("/api/cards/<card_id>/comments", methods=["POST"])
    def post_comment(card_id):
        data = request.get_json(silent=True) or {}
        text = data.get("text")
        if not isinstance(text, str):
            return jsonify({"error": "text required"}), 400
        text = text.strip()
        if not text:
            return jsonify({"error": "text required"}), 400
        if len(text) > comments.MAX_COMMENT:
            return jsonify({"error": "comment too long"}), 413
        c = _conn(app.config["db_path"])
        try:
            try:
                thread_id, comment = comments.add_comment(c, card_id, text)
            except LookupError:
                return jsonify({"error": "card not found"}), 404
            except ValueError:
                return jsonify({"error": "comment too long"}), 413
            messages = coach.build_messages(c, card_id, thread_id)
        finally:
            c.close()
        return _stream(app, thread_id, messages, first={"comment": comment})

    @app.route("/api/cards/<card_id>/comments/retry", methods=["POST"])
    def retry_comment(card_id):
        c = _conn(app.config["db_path"])
        try:
            thread_id = comments.find_thread(c, card_id)
            if thread_id is None or comments.unanswered_comment(c, thread_id) is None:
                return jsonify({"error": "nothing to retry"}), 409
            messages = coach.build_messages(c, card_id, thread_id)
        finally:
            c.close()
        return _stream(app, thread_id, messages)

    @app.route("/api/messages/<int:message_id>/reaction", methods=["PUT"])
    def put_message_reaction(message_id):
        data = request.get_json(silent=True) or {}
        if "value" not in data:
            return jsonify({"error": "value required"}), 400
        c = _conn(app.config["db_path"])
        try:
            try:
                reaction = comments.set_reaction(c, message_id, data["value"])
            except ValueError:
                return jsonify(
                    {"error": "value must be like, dislike or null on a coach reply"}
                ), 400
            except LookupError:
                return jsonify({"error": "message not found"}), 404
            return jsonify({"reaction": reaction})
        finally:
            c.close()

    return app
