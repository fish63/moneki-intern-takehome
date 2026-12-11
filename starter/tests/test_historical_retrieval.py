
from datetime import date
from types import SimpleNamespace

from kbqa.retriever import Retriever


def make_retriever(docs_meta):
    """用最小索引对象构造 Retriever，只测试元数据过滤。"""
    index = SimpleNamespace(docs_meta=docs_meta)
    return Retriever(index, today=date(2026, 9, 1))


def test_future_document_outside_version_chain_is_excluded():
    """不属于版本链的文档，也不能在生效日期之前作为依据。"""
    retriever = make_retriever({
        "KB-MEETING": {
            "effective_from": "2026-08-05",
            "title": "运营例会纪要",
        }
    })

    reason = retriever._eligible(
        "KB-MEETING",
        as_of=date(2026, 5, 31),
        store_id=None,
    )

    assert reason is not None


def test_old_version_remains_eligible_before_successor_takes_effect():
    """旧版本在新版本生效之前仍然有效。"""
    retriever = make_retriever({
        "KB-OLD": {
            "effective_from": "2025-10-01",
            "superseded_by": "KB-NEW",
        },
        "KB-NEW": {
            "effective_from": "2026-06-15",
        },
    })

    reason = retriever._eligible(
        "KB-OLD",
        as_of=date(2026, 5, 31),
        store_id=None,
    )

    assert reason is None


def test_old_version_is_excluded_after_successor_takes_effect():
    """新版本生效后，旧版本不再适用于该日期。"""
    retriever = make_retriever({
        "KB-OLD": {
            "effective_from": "2025-10-01",
            "superseded_by": "KB-NEW",
        },
        "KB-NEW": {
            "effective_from": "2026-06-15",
        },
    })

    reason = retriever._eligible(
        "KB-OLD",
        as_of=date(2026, 6, 30),
        store_id=None,
    )

    assert reason is not None
