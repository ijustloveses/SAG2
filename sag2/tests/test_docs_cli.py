import asyncio
import json
import sys
from pathlib import Path

import pytest

import docs_index
import docs_search

sag2 = __import__("sag2")


def make_tree(root: Path) -> None:
    (root / "产品" / "发布").mkdir(parents=True)
    (root / ".obsidian").mkdir()
    (root / "产品" / "发布" / "指南.md").write_text(
        "# 发布指南\n\n## 生产环境\n\n生产环境发布前必须经过审批。\n", encoding="utf-8"
    )
    (root / "产品" / "概览.markdown").write_text("没有标题的文档，介绍产品。", encoding="utf-8")
    (root / "空.md").write_text("  \n", encoding="utf-8")
    (root / "坏.md").write_bytes(b"\xff\xfe\x00bad")
    (root / "notes.txt").write_text("not markdown", encoding="utf-8")
    (root / ".obsidian" / "hidden.md").write_text("# hidden\n内容", encoding="utf-8")


def test_scan_finds_nested_markdown_and_reports_skips(tmp_path):
    make_tree(tmp_path)
    documents, skipped = docs_index.scan(tmp_path)
    assert [d["path"] for d in documents] == ["产品/发布/指南.md", "产品/概览.markdown"]
    assert [d["title"] for d in documents] == ["发布指南", "概览"]
    assert {s["path"]: s["reason"] for s in skipped} == {
        "空.md": "empty",
        "坏.md": "not valid UTF-8",
    }


def test_fingerprint_changes_when_a_file_changes(tmp_path):
    make_tree(tmp_path)
    before = docs_index.corpus_fingerprint(docs_index.scan(tmp_path)[0])
    assert before == docs_index.corpus_fingerprint(docs_index.scan(tmp_path)[0])
    (tmp_path / "产品" / "概览.markdown").write_text("改过了", encoding="utf-8")
    assert before != docs_index.corpus_fingerprint(docs_index.scan(tmp_path)[0])


def test_corpus_rows_make_source_id_the_relative_path():
    rows = docs_index.corpus_rows([{"path": "a_b/c_d.md", "sha256": "x", "title": "t"}])
    assert str(rows[0]["idx"]).rsplit("_", 1)[0] == "a_b/c_d.md"


def test_queries_come_from_flags_and_files(tmp_path):
    (tmp_path / "q.txt").write_text("第一个\n\n  第二个  \n", encoding="utf-8")
    (tmp_path / "q.json").write_text(json.dumps(["甲", {"question": "乙"}]), encoding="utf-8")
    parse = lambda **kw: docs_search.read_questions(  # noqa: E731
        type("A", (), {"query": None, "queries_file": None, **kw})
    )
    assert parse(query=["直接"], queries_file=tmp_path / "q.txt") == ["直接", "第一个", "第二个"]
    assert parse(queries_file=tmp_path / "q.json") == ["甲", "乙"]
    with pytest.raises(SystemExit):
        parse()


def test_document_unit_keeps_best_chunk_of_each_file():
    candidates = [
        {"document_id": 1, "source_id": "a.md", "title": "A", "heading": "", "content": "x",
         "jev_score": 0.9, "score": -1, "id": 1, "hop": 0},
        {"document_id": 1, "source_id": "a.md", "title": "A", "heading": "", "content": "y",
         "jev_score": 0.8, "score": -1, "id": 2, "hop": 0},
        {"document_id": 2, "source_id": "b.md", "title": "B", "heading": "", "content": "z",
         "jev_score": 0.7, "score": -1, "id": 3, "hop": 0},
    ]
    assert [r["chunk_id"] for r in docs_search.select(candidates, 5, "chunk")] == [1, 2, 3]
    assert [r["chunk_id"] for r in docs_search.select(candidates, 5, "document")] == [1, 3]
    assert len(docs_search.select(candidates, 2, "chunk")) == 2


class FixedJev(sag2.JevClient):
    def __init__(self):
        super().__init__(None, "http://localhost/decisions", "jev", "local-test")

    async def request(self, payload):
        answers = {
            key: {"type": "noul", "noul": 0.9 if "生产环境" in q["instructions"]["candidate_heading"] else 0.1}
            for key, q in payload["questions"].items()
        }
        return {"model": "fixed", "answers": answers, "usage": {}, "request_attempts": 1}


def test_index_then_search_end_to_end(tmp_path, monkeypatch, capsys):
    """Needs the compiled SQLite rank extension (Linux/macOS with a C compiler)."""
    docs = tmp_path / "docs"
    docs.mkdir()
    make_tree(docs)
    index_dir = tmp_path / "index"
    monkeypatch.setattr(
        sys, "argv",
        ["docs_index", "--docs-dir", str(docs), "--index-dir", str(index_dir), "--index-workers", "1"],
    )
    docs_index.main()
    manifest = docs_index.load_manifest(index_dir)
    assert manifest["document_count"] == 2

    index = docs_index.open_index(index_dir, manifest)
    try:
        found = asyncio.run(
            sag2.search_sag2(index, FixedJev(), "生产环境发布需要什么", candidate_k=5, seed_k=2)
        )
    finally:
        index.close()
    rows = docs_search.select(found["candidates"], 3, "chunk")
    assert rows[0]["path"] == "产品/发布/指南.md"
    assert "审批" in rows[0]["content"]

    # A stale manifest is refused rather than silently rebuilt.
    manifest["index_signature"] = "[]"
    with pytest.raises(ValueError, match="rebuild"):
        docs_index.open_index(index_dir, manifest)
