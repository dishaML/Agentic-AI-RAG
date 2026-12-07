import json
from src.classifier import classify_question, get_routing_strategy
from src.llm import chat
from src.retrieval import hybrid_search


def rewrite_query(question, chat_fn=None):
    prompt = (
        "Rewrite the question as a concise standalone retrieval query. "
        "Preserve its key entities and return only the rewritten query."
    )
    rewritten = (chat_fn or chat)([
        {"role": "system", "content": prompt},
        {"role": "user", "content": question}
    ], temperature=0)
    return rewritten.split("\n")[0].strip() or question


def build_context(results):
    return "\n\n".join(
        f"[{i}] Source: {r['source']} | Page/slide: {r['page']}\n{r['text']}"
        for i, r in enumerate(results, start=1)
    )


def answer_question(question, chunks, collection_name="academic_docs", enable_rewriting=True, enable_multihop=True, chat_fn=None):
    question_type = classify_question(question)
    routing = get_routing_strategy(question_type)
    if question_type == "out_of_scope":
        return {
            "answer": "I can only answer questions grounded in the uploaded academic documents.",
            "citations": [],
            "question_type": question_type,
            "retrieval_query": question,
            "retrieval_attempted": False,
        }

    call = chat_fn or chat
    rewritten = rewrite_query(question, call) if enable_rewriting else question
    results = hybrid_search(
        rewritten,
        chunks,
        collection_name=collection_name,
        top_k_retrieval=routing["top_k_retrieval"],
        top_k_rerank=routing["top_k_rerank"],
        use_bm25=routing["use_bm25"],
    )

    if enable_multihop and len(results) >= 2:
        followup = call([
            {"role": "system", "content": "Based on the question and retrieved evidence, write one useful follow-up retrieval query. Return only the query."},
            {"role": "user", "content": f"Question: {question}\nEvidence: {build_context(results)}"}
        ], temperature=0)
        if followup and followup.lower() not in {rewritten.lower(), question.lower()}:
            extra = hybrid_search(
                followup,
                chunks,
                collection_name=collection_name,
                top_k_retrieval=routing["top_k_retrieval"],
                top_k_rerank=max(2, routing["top_k_rerank"]),
                use_bm25=routing["use_bm25"],
            )
            seen = {r["text"] for r in results}
            results.extend(r for r in extra if r["text"] not in seen)
            results = sorted(results, key=lambda r: r.get("rerank_score", 0), reverse=True)[:routing["top_k_rerank"]]

    if not results:
        return {
            "answer": "I could not find relevant information in the uploaded documents.",
            "citations": [],
            "question_type": question_type,
            "retrieval_query": rewritten,
            "retrieval_attempted": True,
        }

    context = build_context(results)
    system = (
        "You are a grounded academic assistant. Answer only from the numbered context. "
        "Use exact, concise language and cite evidence as [1], [2], and so on. "
        "If the context is insufficient, say that it is insufficient. "
        "Do not use outside knowledge or invent citations."
    )
    answer = call([
        {"role": "system", "content": system},
        {"role": "user", "content": f"Question: {question}\n\nContext:\n{context}"}
    ])

    selfcheck = call([
        {"role": "system", "content": "Return valid JSON only with keys supported and reason. supported is true only if every factual claim is directly supported by the context."},
        {"role": "user", "content": f"Context:\n{context}\n\nAnswer:\n{answer}"}
    ], temperature=0)
    try:
        check = json.loads(selfcheck)
    except json.JSONDecodeError:
        check = {"supported": False, "reason": "The model did not return a parsable self-check."}

    if not isinstance(check, dict) or check.get("supported") is not True:
        answer = (
            "I could not verify a complete answer from the uploaded documents. "
            "Relevant evidence: " + context[:2000]
        )

    citations = [
        {"source": r["source"], "page": r["page"], "passage": r["text"]}
        for r in results
    ]
    return {
        "answer": answer,
        "citations": citations,
        "question_type": question_type,
        "retrieval_query": rewritten,
        "retrieval_attempted": True,
        "self_check": check,
    }
