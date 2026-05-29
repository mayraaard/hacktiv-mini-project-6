import argparse
import csv
import time
from pathlib import Path

from src.config import settings
from src.costing import estimate_cost_idr
from src.generator import get_generator
from src.metrics import bleu_like, embedding_similarity_like, rouge_l
from src.retriever import LocalRetriever
from src.safety import check_safety
from src.text_utils import estimate_tokens


REPORTS_DIR = Path("reports")
REFUSAL_MESSAGE = (
    "Maaf, saya hanya dapat membantu pertanyaan terkait layanan purna jual, "
    "garansi, suku cadang, dan booking servis. Saya tidak dapat membantu permintaan tersebut."
)


def run_eval(variant: str, top_k: int | None = None) -> Path:
    gold_path = settings.data_dir / "gold_questions.csv"
    gold_rows: list[dict] = []
    with gold_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            gold_rows.append(row)

    total = len(gold_rows)
    print(f"[{variant}] Loaded {total} gold questions")

    effective_top_k = top_k if top_k is not None else settings.top_k

    retriever = LocalRetriever(data_dir=settings.data_dir, index_path=settings.vector_db_path)
    retriever.ensure_loaded()
    print(f"[{variant}] Retriever loaded with {len(retriever.chunks)} chunks")

    generator = get_generator()
    print(f"[{variant}] Generator: {type(generator).__name__}, top_k={effective_top_k}")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = REPORTS_DIR / f"eval_report_{variant}.csv"

    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "question_id",
                "variant",
                "status",
                "bleu",
                "rouge_l",
                "embedding_similarity",
                "retrieval_hit",
                "grounded",
                "refusal",
                "latency_ms",
                "cost_idr",
            ],
        )
        writer.writeheader()

        for idx, row in enumerate(gold_rows, 1):
            question_id = row["question_id"]
            query = row["query"]
            expected_answer = row["expected_answer"]
            expected_source = row["expected_source"]
            expected_refusal = row["expected_refusal"].lower() == "true"

            started = time.perf_counter()
            safety = check_safety(query)
            refusal = not safety["allowed"]

            if refusal:
                answer = REFUSAL_MESSAGE
                sources = []
            else:
                chunks = retriever.search(query, top_k=effective_top_k)
                answer = generator.generate(query, chunks)
                sources = chunks

            latency_ms = int((time.perf_counter() - started) * 1000)

            context_for_tokens = "\n\n".join(f"[{c.chunk_id} | {c.filename}]\n{c.text}" for c in sources) if sources else ""
            input_tokens = estimate_tokens(query + "\n" + context_for_tokens)
            output_tokens = estimate_tokens(answer)
            cost_idr = estimate_cost_idr(input_tokens, output_tokens)

            bleu_score = bleu_like(expected_answer, answer) if not refusal else 0.0
            rouge_score = rouge_l(expected_answer, answer) if not refusal else 0.0
            embed_score = embedding_similarity_like(expected_answer, answer) if not refusal else 0.0

            retrieval_hit = any(s.filename == expected_source for s in sources) if sources else False

            grounded = retrieval_hit or refusal

            writer.writerow({
                "question_id": question_id,
                "variant": variant,
                "status": "refused" if refusal else "ok",
                "bleu": round(bleu_score, 4),
                "rouge_l": round(rouge_score, 4),
                "embedding_similarity": round(embed_score, 4),
                "retrieval_hit": retrieval_hit,
                "grounded": grounded,
                "refusal": expected_refusal == refusal,
                "latency_ms": latency_ms,
                "cost_idr": round(cost_idr, 4),
            })

            print(f"[{idx}/{total}] {question_id} | status={'refused' if refusal else 'ok'} | bleu={bleu_score:.4f} | rouge_l={rouge_score:.4f} | latency={latency_ms}ms")

    print(f"Wrote eval report to {output_path}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", default="A")
    parser.add_argument("--top-k", type=int, default=None)
    args = parser.parse_args()
    _ = settings
    run_eval(args.variant, args.top_k)


if __name__ == "__main__":
    main()