from kbqa.loader import load_document


def test_filename_doc_id_takes_priority_over_front_matter(tmp_path):
    path = tmp_path / "KB-074_退款规定.md"
    path.write_text(
        """---
doc_id: KB-047
title: 退款规定
---
这是退款规定的正文。
""",
        encoding="utf-8",
    )

    document = load_document(path)

    assert document is not None
    assert document.doc_id == "KB-074"