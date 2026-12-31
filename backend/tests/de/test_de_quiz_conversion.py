import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import convert_databricks_quizzes as conv


def record(**overrides):
    base = {
        "id": 101,
        "question_plain": "Which command compacts files?",
        "prompt": {
            "question": "<p>Which command compacts files?</p>",
            "answers": ["<p>VACUUM</p>", "<p>OPTIMIZE</p>"],
            "explanation": "<p>Use <code>OPTIMIZE</code>.</p>",
            "links": ["[Docs](https://docs.databricks.com/x?referralCode=ABC)"],
        },
        "correct_response": ["b"],
    }
    base.update(overrides)
    return base


def test_html_to_markdown_blocks_inline_lists_tables_and_safety():
    html = (
        "<p>Hello <strong>bold</strong> and <em>em</em> <code>x &lt; 2</code>.<br/>Next</p>"
        "<script>alert('bad')</script><style>body{color:red}</style>"
        "<ul><li>One<ul><li>Nested</li></ul></li><li>Two</li></ul>"
        "<pre>def f():\n    return 1</pre>"
        "<table><tr><th>A</th><th>B</th></tr><tr><td>1</td><td>x|y</td></tr></table>"
        "<p><a href=\"https://example.com/p?referralCode=ZZZ&amp;x=1\">Link</a></p>"
        "<p><custom>kept text</custom></p>"
    )
    md = conv.html_to_markdown(html)
    assert "Hello **bold** and *em* `x < 2`." in md
    assert "Next" in md
    assert "alert" not in md and "color:red" not in md
    assert "- One" in md and "  - Nested" in md and "- Two" in md
    assert "```\ndef f():\n    return 1\n```" in md
    assert "| A | B |" in md and "| --- | --- |" in md
    assert "x\\|y" in md
    assert "[Link](https://example.com/p?x=1)" in md
    assert "kept text" in md


def test_promo_paragraph_and_udemy_list_removed():
    html = (
        "<p>Real explanation.</p>"
        "<p>Study materials from our exam preparation course on Udemy:</p>"
        "<ul><li><p><a href=\"https://www.udemy.com/course/x?referralCode=ABC\">Lecture</a></p></li>"
        "<li><p><a href=\"https://www.udemy.com/course/y?referralCode=DEF\">Hands-on</a></p></li></ul>"
        "<ul><li><a href=\"https://docs.databricks.com/\">Keep this docs list</a></li></ul>"
        "<p><a href=\"https://docs.databricks.com/a?referralCode=Q\">Ref</a></p>"
        "<p>Study materials from our exam preparation course on Udemy:</p>"
        "<p><a href=\"https://www.udemy.com/course/x?referralCode=ZZZ\">Lecture</a></p>"
    )
    md = conv.html_to_markdown(html)
    assert "Real explanation." in md
    assert "Study materials" not in md
    assert "udemy.com" not in md
    assert "Keep this docs list" in md
    assert "referralCode" not in md
    assert "https://docs.databricks.com/a" in md


def test_convert_records_dedupes_and_handles_single_and_multi():
    records = [
        record(id=1, question_plain="Same  Question", correct_response=["a"]),
        record(id=2, question_plain="  same question ", correct_response=["b"]),
        record(
            id=3,
            question_plain="Pick two",
            prompt={
                "question": "<p>Pick two</p>",
                "answers": ["<p>A</p>", "<p>B</p>", "<p>C</p>"],
                "explanation": "<p>Both.</p>",
                "links": [],
            },
            correct_response=["a", "c"],
        ),
    ]
    result = conv.convert_records(records, id_prefix="assoc")
    assert len(result.items) == 2
    assert result.duplicates == 1
    assert result.skipped == []
    first = result.items[0]
    assert first["id"] == "assoc-1"
    assert first["multi"] is False
    assert [option["correct"] for option in first["options"]] == [True, False]
    assert first["community_recall"] is True
    assert first["source"] == {
        "name": "databricks-certification-practice",
        "ref": "source:1",
        "url": None,
        "attribution": conv.ATTRIBUTION,
    }
    assert "References:" in first["prompt"]
    assert "referralCode" not in first["prompt"]
    second = result.items[1]
    assert second["multi"] is True
    assert [option["correct"] for option in second["options"]] == [True, False, True]


def test_invalid_items_are_skipped_and_reported():
    records = [
        record(id=1, question_plain="   "),
        record(id=2, question_plain="Q2", prompt={"question": "Q", "answers": ["<p>Only one</p>"], "explanation": "e"}),
        record(id=3, question_plain="Q3", correct_response=[]),
        record(id=4, question_plain="Q4", correct_response=["z"]),
        record(id=5, question_plain="Q5", correct_response=["1"]),
        record(id=6, correct_response=["b"], question_plain="Valid"),
    ]
    result = conv.convert_records(records, id_prefix="prof", source_stem="file1")
    assert [item["id"] for item in result.items] == ["prof-6"]
    reasons = {entry["ref"]: entry["reason"] for entry in result.skipped}
    assert set(reasons) == {"file1:1", "file1:2", "file1:3", "file1:4", "file1:5"}
    assert "question_plain" in reasons["file1:1"]
    assert "fewer than 2 options" in reasons["file1:2"]
    assert "empty correct_response" in reasons["file1:3"]
    assert "out of range" in reasons["file1:4"]
    assert "invalid correct_response" in reasons["file1:5"]
