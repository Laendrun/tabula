"""`scoring:` and `score_app:`: the link from a game's pages to a score keeping app."""
import html
import re
from urllib.parse import parse_qs, urlsplit

import pytest

import tabula
from tabula.scoring import score_link

APP = "https://tally.example.org/"


def make(tmp_path, scoring="scoring: {winner: lowest, target: 100}", app=APP):
    vault = tmp_path / "vault"
    (vault / "g").mkdir(parents=True)
    (vault / "vault.yaml").write_text(f"name: V\nlanguage: fr\nscore_app: {app}\n" if app else "name: V\n", encoding="utf-8")
    (vault / "g" / "g.game").write_text(f"---\ntitle: Château & Cie\nplayers: 2-4\n{scoring}\n---\n# Règles\n\n! Un.\n",
                                        encoding="utf-8")
    (vault / "g" / "g.en.game").write_text("---\ntitle: Castle\n---\n# Rules\n\n! One.\n", encoding="utf-8")
    return vault


def links(vault, out):
    assert tabula.main(["--vault", str(vault), "site", "-o", str(out)]) == 0
    return {p.name: [html.unescape(h) for h in re.findall(r'<a class="score" href="([^"]+)"', p.read_text(encoding="utf-8"))]
            for p in (out / "g").glob("*.html")}


def test_link_on_every_page_with_the_title_of_its_language(tmp_path):
    found = links(make(tmp_path), tmp_path / "site")
    assert set(found) == {"index.html", "key.html", "index.en.html", "key.en.html"}
    for name, hrefs in found.items():
        assert len(hrefs) == 1
        assert parse_qs(urlsplit(hrefs[0]).query) == {
            "game": ["Castle" if ".en." in name else "Château & Cie"], "winner": ["lowest"], "target": ["100"]}


@pytest.mark.parametrize("scoring, app", [("", APP), ("scoring: {winner: lowest}", None),
                                          ("scoring: {target: soon}", APP), ("scoring: {}", "javascript:alert(1)")])
def test_no_link(tmp_path, scoring, app):
    assert not any(links(make(tmp_path, scoring, app), tmp_path / "site").values())


def test_address():
    assert score_link(APP, "Skyjo", {}) == APP + "?game=Skyjo&winner=highest"
    assert score_link("https://a.b/x?k=1#top", "A b", {"rounds": 3}) == "https://a.b/x?k=1&game=A%20b&winner=highest&rounds=3#top"
    assert score_link(APP + "#/new", "A&b", {"rounds": "any"}) == APP + "#/new?game=A%26b&winner=highest&rounds=any"


def test_check(check_body):
    def scoring(s):
        return [m for m in check_body("# A\n\nB.\n", f"title: T\nplayers: 2\nscoring: {s}") if "scoring" in m]
    assert not scoring("{winner: lowest, target: 100, rounds: 3}") and not scoring("{rounds: any}") and not scoring("{}")
    assert "must be a mapping" in scoring("lowest")[0]
    assert "did you mean 'target'" in scoring("{targt: 100}")[0]
    assert "'highest' or 'lowest'" in scoring("{winner: low}")[0]
    assert "whole number" in scoring("{rounds: 0}")[0]


def test_check_reports_a_bad_app(tmp_path, capsys):
    assert tabula.main(["--vault", str(make(tmp_path, app="tally")), "check"]) != 0
    assert "score_app should be a web address" in capsys.readouterr().out
