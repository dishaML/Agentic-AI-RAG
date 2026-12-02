import re

def classify_question(question: str) -> str:
    """
    Classifies the user's question into one of four categories.
    Returns: 'numerical', 'definition', 'factual', or 'out_of_scope'
    """
    q_lower = question.lower().strip()

    # 1. Out-of-Scope Check
    # If the question is too short, uses unrelated terms, or is a greeting.
    greetings = ["hi", "hello", "hey", "who are you", "what is your name", "how are you"]
    if any(g == q_lower for g in greetings) or len(q_lower.split()) < 3:
        return "out_of_scope"

    # 2. Numerical Check
    # Looks for math words, numbers, or quantitative terms.
    numerical_keywords = ["calculate", "how many", "how much", "percentage", "sum", "difference", "ratio", "equation", "solve", "formula"]
    if any(word in q_lower for word in numerical_keywords) or re.search(r'\d+', q_lower):
        return "numerical"

    # 3. Definition Check
    # Looks for "what is", "define", "explain", "meaning of", etc.
    definition_keywords = ["what is", "what are", "define", "definition", "explain", "meaning of", "describe", "who is"]
    if any(q_lower.startswith(word) or q_lower.endswith(word) or f" {word} " in f" {q_lower} " for word in definition_keywords):
        return "definition"

    # 4. Default: Factual
    # "When did X happen?", "List the types of Y", etc.
    return "factual"

def get_routing_strategy(question_type: str) -> dict:
    """
    Returns specific retrieval settings based on the question type.
    This demonstrates HOW classification influences the process.
    """
    if question_type == "numerical":
        # Numerical questions benefit from grabbing more context to find formulas/numbers
        return {"top_k_retrieval": 15, "top_k_rerank": 4, "use_bm25": True}
    elif question_type == "definition":
        # Definitions are usually semantic; keyword matching is less critical but helpful
        return {"top_k_retrieval": 10, "top_k_rerank": 2, "use_bm25": True}
    elif question_type == "out_of_scope":
        # Don't search the database at all
        return {"top_k_retrieval": 0, "top_k_rerank": 0, "use_bm25": False}
    else:
        # Factual (Default)
        return {"top_k_retrieval": 10, "top_k_rerank": 3, "use_bm25": True}