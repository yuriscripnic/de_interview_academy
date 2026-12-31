from app.shared.services.html_markdown import html_to_markdown


def test_paragraphs_br_and_inline_formatting():
    md = html_to_markdown(
        "<p>Hello <strong>bold</strong> and <em>em</em> and <code>x &lt; 2</code>.<br/>Next</p>"
    )
    assert "Hello **bold** and *em* and `x < 2`." in md
    assert "Next" in md


def test_code_blocks_and_lists():
    md = html_to_markdown(
        "<pre><code>def f():\n    return 1</code></pre>"
        "<ul><li>One<ul><li>Nested</li></ul></li><li>Two</li></ul>"
        "<ol><li>First</li><li>Second</li></ol>"
    )
    assert "```\ndef f():\n    return 1\n```" in md
    assert "- One" in md
    assert "  - Nested" in md
    assert "- Two" in md
    assert "1. First" in md and "2. Second" in md


def test_link_and_table_conversion():
    md = html_to_markdown(
        '<p><a href="https://example.com/a">Example</a></p>'
        "<table><thead><tr><th>Name</th><th>Note</th></tr></thead>"
        "<tbody><tr><td>A</td><td>x|y</td></tr>"
        "<tr><td>B</td><td>line1<br/>line2</td></tr></tbody></table>"
    )
    assert "[Example](https://example.com/a)" in md
    assert "| Name | Note |" in md
    assert "| --- | --- |" in md
    assert "| A | x\\|y |" in md
    assert "| B | line1 line2 |" in md


def test_script_style_img_unknown_tags_and_entities():
    md = html_to_markdown(
        "<p>Keep &amp; decode</p>"
        "<script>alert('bad')</script><style>body{color:red}</style>"
        '<p><img alt="Architecture diagram" src="https://example.com/x.png"/></p>'
        "<p><custom>unknown tag text</custom> <span>span text</span></p>"
    )
    assert "Keep & decode" in md
    assert "alert" not in md
    assert "color:red" not in md
    assert "Architecture diagram" in md
    assert "unknown tag text" in md
    assert "span text" in md
    assert "\n\n\n" not in md


def test_empty_input():
    assert html_to_markdown("") == ""
    assert html_to_markdown("   ") == ""
