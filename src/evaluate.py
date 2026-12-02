import json
import re
from pathlib import Path


def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def evaluate_answer(question, answer, contexts, reference_answer=None):
    answer_tokens = tokens(answer)
    context_tokens = set().union(*(tokens(c) for c in contexts)) if contexts else set()
    question_tokens = tokens(question)
    reference_tokens = tokens(reference_answer or "")

    faithfulness = len(answer_tokens & context_tokens) / len(answer_tokens) if answer_tokens else 0.0
    answer_relevance = len(answer_tokens & question_tokens) / len(question_tokens) if question_tokens else 0.0
    answer_relevance = answer_relevance if not reference_answer else len(answer_tokens & reference_tokens) / len(reference_tokens)
    context_precision = len(context_tokens & (answer_tokens | reference_tokens)) / len(context_tokens) if context_tokens else 0.0
    return {
        "faithfulness": round(faithfulness, 4),
        "context_precision": round(context_precision, 4),
        "context_recall": 1.0 if reference_answer and reference_tokens.issubset(context_tokens) else 0.0,
        "answer_relevance": round(answer_relevance, 4),
    }


def evaluate_gold_set(gold_set_path):
    rows = json.loads(Path(gold_set_path).read_text(encoding="utf-8"))
    aggregate = {
        "faithfulness": 0.0,
        "context_precision": 0.0,
        "context_recall": 0.0,
        "answer_relevance": 0.0,
    }
    details = []
    for row in rows:
        metrics = evaluate_answer(
            row["question"],
            row["answer"],
            row.get("contexts", []),
            row.get("reference_answer"),
        )
        details.append({"id": row.get("id"), **metrics})
        for key in aggregate:
            aggregate[key] += metrics[key]
    count = len(rows)
    if count:
        aggregate = {key: round(value / count, 4) for key, value in aggregate.items()}
    return {"count": count, "average": aggregate, "details": details}
