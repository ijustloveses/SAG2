"""Search an index built by docs_index.py with one or more questions.

    python scripts/docs_search.py --index-dir /data/docs-index -q "问题一" -q "问题二"
    python scripts/docs_search.py --index-dir /data/docs-index --queries-file questions.txt \\
        --top-k 10 --output results.json

Needs the Jev settings from .env (JEV_BASE_URL, JEV_MODEL, JEV_API_KEY, ...).
Returns evidence only; no answer is generated.
"""

import argparse
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

import aiohttp
from dotenv import load_dotenv

from docs_index import load_manifest, open_index
from sag2 import JevClient, search_sag2

ROOT = Path(__file__).resolve().parents[1]


def read_questions(args: argparse.Namespace) -> list[str]:
    questions = list(args.query or [])
    if args.queries_file:
        text = args.queries_file.read_text(encoding="utf-8-sig")
        if args.queries_file.suffix.lower() == ".json":
            loaded = json.loads(text)
            questions += [q["question"] if isinstance(q, dict) else q for q in loaded]
        else:
            questions += [line.strip() for line in text.splitlines() if line.strip()]
    questions = [q.strip() for q in questions if isinstance(q, str) and q.strip()]
    if not questions:
        raise SystemExit("请用 -q/--query 或 --queries-file 提供至少一个问题")
    return questions


def hit_row(rank: int, candidate: dict) -> dict:
    return {
        "rank": rank,
        "path": candidate["source_id"],
        "title": candidate["title"],
        "heading": candidate["heading"],
        "content": candidate["content"],
        "jev_score": candidate["jev_score"],
        "bm25_score": candidate["score"],
        "chunk_id": candidate["id"],
        "hop": candidate["hop"],
    }


def select(candidates: list[dict], top_k: int, unit: str) -> list[dict]:
    if unit == "document":
        by_document = {}
        for candidate in candidates:
            by_document.setdefault(candidate["document_id"], candidate)
        candidates = list(by_document.values())
    return [hit_row(rank, c) for rank, c in enumerate(candidates[:top_k], 1)]


async def run(args: argparse.Namespace, questions: list[str]) -> list[dict]:
    manifest = load_manifest(args.index_dir)
    index = open_index(args.index_dir, manifest)
    semaphore = asyncio.Semaphore(args.concurrency)
    connector = aiohttp.TCPConnector(limit=args.concurrency)
    results = [None] * len(questions)
    try:
        async with aiohttp.ClientSession(
            connector=connector, timeout=aiohttp.ClientTimeout(total=args.timeout)
        ) as session:
            client = JevClient(
                session,
                args.jev_base_url,
                args.jev_model,
                args.jev_api_key,
                context_tokens=args.jev_context_tokens,
                batch_tokens=args.jev_batch_tokens,
            )

            async def one(position: int, question: str) -> None:
                async with semaphore:
                    try:
                        found = await search_sag2(
                            index,
                            client,
                            question,
                            candidate_k=args.candidate_k,
                            seed_k=args.seed_k,
                            max_hops=args.max_hops,
                            expansion_term_limit=args.expansion_term_limit,
                        )
                        results[position] = {
                            "question": question,
                            "results": select(found["candidates"], args.top_k, args.unit),
                            "elapsed_ms": found["elapsed_ms"],
                        }
                    except Exception as error:  # keep other questions going
                        results[position] = {
                            "question": question,
                            "error": f"{type(error).__name__}: {error}",
                        }

            await asyncio.gather(*(one(i, q) for i, q in enumerate(questions)))
    finally:
        index.close()
    return results


def print_results(results: list[dict]) -> None:
    for item in results:
        print(f"\n=== {item['question']}")
        if "error" in item:
            print(f"  失败: {item['error']}")
            continue
        if not item["results"]:
            print("  （没有匹配结果）")
        for row in item["results"]:
            heading = f" / {row['heading']}" if row["heading"] else ""
            preview = row["content"].replace("\n", " ")[:120]
            print(f"  {row['rank']:>2}. [{row['jev_score']:.3f}] {row['path']}{heading}\n      {preview}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--index-dir", type=Path, required=True)
    parser.add_argument("-q", "--query", action="append", help="A question; repeat for several")
    parser.add_argument("--queries-file", type=Path, help="One question per line, or a .json list")
    parser.add_argument("--top-k", type=int, default=10)
    parser.add_argument(
        "--unit",
        choices=["chunk", "document"],
        default="chunk",
        help="chunk: top-k passages (default); document: best passage of each of top-k files",
    )
    parser.add_argument("--output", type=Path, help="Write full results as JSON")
    parser.add_argument("--concurrency", type=int, default=4, help="Questions searched at once")
    parser.add_argument("--candidate-k", type=int, default=100)
    parser.add_argument("--seed-k", type=int, default=10)
    parser.add_argument("--max-hops", type=int, default=2, help="Expansion rounds 0-2")
    parser.add_argument("--expansion-term-limit", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument(
        "--env-file", type=Path, default=Path(os.getenv("SAG_ENV_FILE", ROOT / ".env"))
    )
    parser.add_argument("--jev-base-url")
    parser.add_argument("--jev-model")
    parser.add_argument("--jev-context-tokens", type=int)
    parser.add_argument("--jev-batch-tokens", type=int)
    args = parser.parse_args()
    for name in ("top_k", "concurrency", "candidate_k", "seed_k", "expansion_term_limit", "timeout"):
        if getattr(args, name) <= 0:
            parser.error(f"--{name.replace('_', '-')} must be positive")
    if not 0 <= args.max_hops <= 2:
        parser.error("--max-hops must be 0-2")
    if args.seed_k > args.candidate_k or args.top_k > args.candidate_k:
        parser.error("seed-k and top-k cannot exceed candidate-k")

    load_dotenv(args.env_file)
    args.jev_base_url = args.jev_base_url or os.getenv(
        "JEV_BASE_URL", "https://openrouter.ai/api/alpha/decisions"
    )
    args.jev_model = args.jev_model or os.getenv("JEV_MODEL", "typesafe/jev-1.13")
    args.jev_api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("JEV_API_KEY", "")
    if not args.jev_api_key:
        raise SystemExit("请设置 JEV_API_KEY（项目 .env、--env-file 或环境变量）")
    args.jev_context_tokens = args.jev_context_tokens or int(
        os.getenv("JEV_CONTEXT_TOKENS", "32000")
    )
    args.jev_batch_tokens = args.jev_batch_tokens or int(
        os.getenv("JEV_BATCH_TOKENS", "0")
        or (args.jev_context_tokens if args.jev_context_tokens != 32000 else 64000)
    )
    questions = read_questions(args)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    results = asyncio.run(run(args, questions))
    print_results(results)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"\n完整结果已写入 {args.output}")
    if any("error" in item for item in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
