import pytest

from learning_app_api.domain.imports.rich_text import to_markdown


@pytest.mark.parametrize(
    ("html", "markdown"),
    [
        ("a &lt; b &amp; c&nbsp;d", "a < b & c d"),
        ("<b>gras</b>, <em>italique</em>", "**gras**, *italique*"),
        ("un<br>deux<br/>trois", "un\ndeux\ntrois"),
        ("<ul><li>a</li><li>b</li></ul>", "- a\n- b"),
        ('<a href="javascript:alert(1)" onclick="x()">lien</a>', "lien"),
        ("<script>alert(1)</script><style>p{}</style>reste", "reste"),
        ("<b></b><img src=x onerror=alert(1)>texte", "texte"),
        ("<b>pas fermé", "**pas fermé"),
        ("", ""),
    ],
)
def test_only_known_markup_goes_through(html, markdown) -> None:
    assert to_markdown(html) == markdown
