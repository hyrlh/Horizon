"""Static checks for browser navigation behavior in the Pages site."""

from pathlib import Path


HORIZON_JS = Path(__file__).resolve().parents[1] / "docs/assets/js/horizon.js"


def test_pages_links_open_in_new_tabs_with_safe_rel_attributes() -> None:
    script = HORIZON_JS.read_text(encoding="utf-8")

    assert "document.querySelectorAll('a[href]')" in script
    assert "link.target = '_blank'" in script
    assert "rel.indexOf('noopener')" in script
    assert "rel.indexOf('noreferrer')" in script


def test_language_toggle_opens_the_other_digest_in_a_new_tab() -> None:
    script = HORIZON_JS.read_text(encoding="utf-8")

    assert "window.open(target, '_blank', 'noopener,noreferrer')" in script
    assert "window.location.href = target" not in script
