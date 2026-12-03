"""Index a directory of Markdown documents (no questions or labels needed).

    python scripts/docs_index.py --docs-dir /data/docs --index-dir /data/docs-index

The index directory holds `index.sqlite` and `manifest.json`. Source files are
never copied; the index stores only character ranges and re-reads the files at
query time, so keep the documents where they were when indexing.
"""

import argparse
import hashlib
import json
import re
import time
from pathlib import Path

from sag2 import CHUNK_POLICY, DEFAULT_CHUNK_CHARS, INDEX_SCHEMA, CorpusIndex, compact_json

MARKDOWN_SUFFIXES = {".md", ".markdown"}
HEADING = re.compile(r"^[ \t]{0,3}#[ \t]+(.+?)[ \t#]*$", re.MULTILINE)


def document_title(text: str, path: Path) -> str:
    """First level-1 heading if the file has one, otherwise the file name."""
    match = HEADING.search(text)
    return (match[1].strip() if match else "") or path.stem


def scan(docs_dir: Path) -> tuple[list[dict], list[dict]]:
    """Return (documents, skipped); documents are ordered by relative POSIX path."""
    documents, skipped = [], []
    files = sorted(
        (
            p
            for p in docs_dir.rglob("*")
            if p.suffix.lower() in MARKDOWN_SUFFIXES
            and p.is_file()
            and not any(part.startswith(".") for part in p.relative_to(docs_dir).parts)
        ),
        key=lambda p: p.relative_to(docs_dir).as_posix(),
    )
    for file in files:
        relative = file.relative_to(docs_dir).as_posix()
        raw = file.read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            skipped.append({"path": relative, "reason": "not valid UTF-8"})
            continue
        if not text.strip():
            skipped.append({"path": relative, "reason": "empty"})
            continue
        documents.append(
            {
                "path": relative,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "title": document_title(text, file),
            }
        )
    return documents, skipped


def corpus_fingerprint(documents: list[dict]) -> str:
    return hashlib.sha256(
        compact_json([[d["path"], d["sha256"]] for d in documents]).encode()
    ).hexdigest()


def corpus_rows(documents: list[dict]) -> list[dict]:
    # `idx` ends in _0 because CorpusIndex strips the last "_" suffix to get source_id (= path).
    return [{**d, "idx": f"{d['path']}_0"} for d in documents]


def open_index(index_dir: Path, manifest: dict) -> CorpusIndex:
    """Open an existing index; refuse to silently rebuild when the code has changed."""
    import sqlite3

    database = index_dir / "index.sqlite"
    if not database.exists():
        raise FileNotFoundError(f"No index at {database}; run docs_index.py first")
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as db:
        row = db.execute("SELECT signature FROM metadata").fetchone()
    if row is None or row[0] != manifest["index_signature"]:
        raise ValueError("Index is incomplete or does not match manifest.json; rebuild it")
    signature = json.loads(row[0])
    if signature[2] != INDEX_SCHEMA or signature[4] != CHUNK_POLICY:
        raise ValueError("SAG2 code changed since this index was built; rebuild it")
    return CorpusIndex(
        database,
        corpus_rows(manifest["documents"]),
        manifest["fingerprint"],
        manifest["chunk_chars"],
        source_dir=Path(manifest["docs_dir"]),
    )


def load_manifest(index_dir: Path) -> dict:
    path = index_dir / "manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"No manifest at {path}; run docs_index.py first")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--docs-dir", type=Path, required=True, help="Root of the Markdown tree")
    parser.add_argument("--index-dir", type=Path, required=True, help="Where to write the index")
    parser.add_argument("--chunk-chars", type=int, default=DEFAULT_CHUNK_CHARS)
    parser.add_argument("--index-workers", type=int, default=4)
    args = parser.parse_args()
    if not args.docs_dir.is_dir():
        parser.error(f"--docs-dir is not a directory: {args.docs_dir}")
    if args.chunk_chars < 2 or args.index_workers < 1:
        parser.error("--chunk-chars must be at least 2 and --index-workers positive")

    started = time.perf_counter()
    docs_dir = args.docs_dir.resolve()
    documents, skipped = scan(docs_dir)
    if not documents:
        raise SystemExit(f"No non-empty Markdown files (.md/.markdown) found under {docs_dir}")
    for item in skipped:
        print(f"跳过 {item['path']}: {item['reason']}", flush=True)
    print(f"发现 {len(documents)} 个文档，开始建索引…", flush=True)

    args.index_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = args.index_dir / "manifest.json"
    # An interrupted build must not leave a manifest that looks complete.
    manifest_path.unlink(missing_ok=True)
    fingerprint = corpus_fingerprint(documents)
    index = CorpusIndex(
        args.index_dir / "index.sqlite",
        corpus_rows(documents),
        fingerprint,
        args.chunk_chars,
        index_workers=args.index_workers,
        source_dir=docs_dir,
    )
    try:
        signature = index.db.execute("SELECT signature FROM metadata").fetchone()[0]
        manifest = {
            "docs_dir": str(docs_dir),
            "fingerprint": fingerprint,
            "chunk_chars": args.chunk_chars,
            "index_signature": signature,
            "documents": documents,
            "skipped": skipped,
            "document_count": index.document_count,
            "chunk_count": index.total,
        }
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            f"完成：{index.document_count} 个文档 / {index.total} 个片段，"
            f"耗时 {time.perf_counter() - started:.1f}s，索引目录 {args.index_dir}",
            flush=True,
        )
    finally:
        index.close()


if __name__ == "__main__":
    main()
