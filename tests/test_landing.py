"""Guard tests for the landing page required by the factory definition of done."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_landing_page_exists_and_is_linked_from_readme():
    landing = REPO_ROOT / "landing" / "index.html"
    assert landing.is_file(), "landing/index.html is missing"
    html = landing.read_text(encoding="utf-8")
    assert "<html" in html.lower()
    assert "base64" in html.lower()

    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert "landing/index.html" in readme
