"""How a game is scored, and the link that opens it in a score keeping app.

    scoring:                 # in a game's frontmatter
      winner: lowest         # highest (default) or lowest
      target: 100            # the game ends when a player reaches it
      rounds: 3              # or after this many rounds; "any" when points are counted by round, without a limit

    score_app: https://tally.example.org/#/new     # in vault.yaml

With both, `tabula site` links each game's pages to the app, with the game in the address:
https://tally.example.org/#/new?game=Skyjo&winner=lowest&target=100
(after the "#" when the app's own address has a "#/…" route, else as a normal "?" query)
"""
from __future__ import annotations

import difflib
from urllib.parse import quote, urlencode, urlsplit, urlunsplit

SCORING_KEYS = ("winner", "target", "rounds")
WINNERS = ("highest", "lowest")


def positive(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v > 0


def scoring_problems(scoring) -> list[str]:
    """What is wrong in a `scoring:` mapping (as messages)."""
    if scoring is None:
        return []
    if not isinstance(scoring, dict):
        return ["'scoring' must be a mapping, e.g. scoring: {winner: lowest, target: 100}"]
    out = []
    for k in scoring:
        if k not in SCORING_KEYS:
            close = difflib.get_close_matches(str(k), SCORING_KEYS, n=1, cutoff=0.6)
            out.append(f"scoring: unknown '{k}'" + (f": did you mean '{close[0]}'?" if close
                                                     else f" (use {', '.join(SCORING_KEYS)})"))
    if scoring.get("winner") is not None and scoring["winner"] not in WINNERS:
        out.append(f"scoring: winner is 'highest' or 'lowest' (got '{scoring['winner']}')")
    if scoring.get("target") is not None and not positive(scoring["target"]):
        out.append(f"scoring: target should be a whole number above 0 (got '{scoring['target']}')")
    if scoring.get("rounds") not in (None, "any") and not positive(scoring["rounds"]):
        out.append(f"scoring: rounds should be a whole number above 0, or any (got '{scoring['rounds']}')")
    return out


def score_app_problem(url) -> str | None:
    """Why `score_app:` can't be used, or None."""
    if url is None:
        return None
    try:
        parts = urlsplit(url) if isinstance(url, str) else None
        ok = parts is not None and parts.scheme in ("https", "http") and bool(parts.hostname)
    except ValueError:
        ok = False
    return None if ok else f"score_app should be a web address, e.g. https://tally.example.org/ (got '{url}')"


def score_link(app, title: str, scoring) -> str:
    """The address that opens the game in the score app; '' without an app or a valid `scoring:`."""
    if not app or score_app_problem(app) or not isinstance(scoring, dict) or scoring_problems(scoring):
        return ""
    parts = urlsplit(app)
    query = [("game", title), ("winner", scoring.get("winner") or "highest")]
    query += [(k, str(scoring[k])) for k in ("target", "rounds") if scoring.get(k) is not None]
    added = urlencode(query, quote_via=quote)
    if parts.fragment.startswith("/"):           # an app with "#/…" routes reads its settings there
        fragment = parts.fragment + ("&" if "?" in parts.fragment else "?") + added
        return urlunsplit((parts.scheme, parts.netloc, parts.path or "/", parts.query, fragment))
    query_string = f"{parts.query}&{added}" if parts.query else added
    return urlunsplit((parts.scheme, parts.netloc, parts.path or "/", query_string, parts.fragment))
