"""`about:` in vault.yaml: the site's About page."""
import tabula


def make(tmp_path, about):
    vault = tmp_path / "vault"
    vault.mkdir()
    (vault / "vault.yaml").write_text(f"name: V\nlanguage: fr\n{about}\n", encoding="utf-8")
    (vault / "g.game").write_text("---\ntitle: G\nplayers: 2\n---\n# Règles\n\nUn.\n", encoding="utf-8")
    return vault


def site(tmp_path, about):
    out = tmp_path / "site"
    assert tabula.main(["--vault", str(make(tmp_path, about)), "site", "-o", str(out)]) == 0
    return out


def test_page_linked_from_the_index(tmp_path):
    out = site(tmp_path, 'about: {text: "Nos <jeux>.\\n\\nDeux.", links: {D\'autres outils: "https://example.org/?a=1&b=2"}}')
    assert '<a class="about-link" href="about.html">À propos</a>' in (out / "index.html").read_text(encoding="utf-8")
    page = (out / "about.html").read_text(encoding="utf-8")
    assert "<p>Nos &lt;jeux&gt;.</p><p>Deux.</p>" in page
    assert '<a href="https://example.org/?a=1&amp;b=2">D&#x27;autres outils</a>' in page


def test_no_page_without_about(tmp_path):
    out = site(tmp_path, "")
    assert not (out / "about.html").exists()
    assert "about.html" not in (out / "index.html").read_text(encoding="utf-8")


def test_unsafe_address_is_reported_and_left_out(tmp_path, capsys):
    out = site(tmp_path, 'about: {text: T, links: {X: "javascript:alert(1)"}}')
    assert "javascript" not in (out / "about.html").read_text(encoding="utf-8")
    capsys.readouterr()
    assert tabula.main(["--vault", str(tmp_path / "vault"), "check"]) != 0
    assert "'X' should be a web address" in capsys.readouterr().out


def test_check_reports_mistakes(tmp_path, capsys):
    assert tabula.main(["--vault", str(make(tmp_path, "about: {txt: T}")), "check"]) != 0
    assert "about: unknown 'txt'" in capsys.readouterr().out
