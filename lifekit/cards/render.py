"""Build OpenUI Lang programs for each card type (design D1)."""
from __future__ import annotations

import json


def lit(value) -> str:
    """Double-quoted OpenUI string literal with backslash escapes."""
    return json.dumps(str(value), ensure_ascii=False)


def render_card(card: dict, label: str, locator: str) -> str:
    """Return the OpenUI Lang program for a card row.

    card: {type, title, quote, content (dict)}.
    label/locator: the SourceLabel text, built from book and section.
    """
    card_type = card["type"]
    content = card["content"]
    quote = card.get("quote", "")

    def text(value, size=None):
        args = lit(value)
        if size:
            args += f", {lit(size)}"
        return f"TextContent({args})"

    assignments: list[tuple[str, str]] = [
        ("src", f"SourceLabel({lit(label)}, {lit(locator)})"),
    ]
    children = ["src"]

    if card_type == "insight":
        assignments += [
            ("title", text(card["title"], "large-heavy")),
            ("body", text(content.get("body", ""))),
            ("why", text("Why it matters: " + content.get("why_it_matters", ""), "small")),
        ]
        children += ["title", "body", "why"]
    elif card_type == "practice":
        assignments += [
            ("title", text(card["title"], "large-heavy")),
            ("purpose", text(content.get("purpose", ""))),
            ("steps", f"Steps([{', '.join(lit(s) for s in content.get('steps', []))}])"),
        ]
        children += ["title", "purpose", "steps"]
    elif card_type == "habit":
        cadence = "Daily" if content.get("cadence") == "daily" else "Weekly"
        assignments += [
            ("title", text(card["title"], "large-heavy")),
            ("behavior", text(content.get("behavior", ""))),
            ("cadence", text(cadence, "small")),
            ("start", text("Start: " + content.get("how_to_start", ""))),
        ]
        children += ["title", "behavior", "cadence", "start"]
    elif card_type == "reflect":
        assignments += [
            ("prompt", text(content.get("prompt", ""), "large")),
        ]
        children.append("prompt")
        for i, followup in enumerate(content.get("followups", [])):
            name = f"followup{i}"
            assignments.append((name, text(followup)))
            children.append(name)
    elif card_type == "question":
        assignments += [
            ("question", text(content.get("question", ""), "large")),
            ("answer", f"AuthorAnswer({lit(content.get('author_answer', ''))}, "
                       f"{lit(quote)}, {lit(locator)})"),
        ]
        children += ["question", "answer"]
    else:
        raise ValueError(f"unknown card type: {card_type}")

    if card_type != "question":
        assignments.append(("quote", f"Quote({lit(quote)}, {lit(locator)})"))
        children.append("quote")

    root = f"root = FeedCard({lit(card_type)}, [{', '.join(children)}])"
    return "\n".join([root] + [f"{name} = {expr}" for name, expr in assignments])
