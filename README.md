# Agentic RAG Academic Assistant

A grounded retrieval-augmented assistant for PDFs and PPTX course materials. It combines
BM25 keyword search, Chroma dense retrieval, cross-encoder re-ranking, an Ollama LLM,
question routing, query rewriting, multi-hop retrieval, and an evidence self-check.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Install Ollama and download a model:

```powershell
ollama pull llama3.2:3b
```

## Run

Streamlit UI:

```powershell
streamlit run app.py
```

FastAPI:

```powershell
uvicorn src.api:app --reload
```

API docs are available at `http://localhost:8000/docs`.

## Retrieval smoke test

```powershell
python -m src.test_retrieval
```

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Configuration

| Variable | Default |
|---|---|
| `OLLAMA_API_URL` | `http://localhost:11434` |
| `OLLAMA_MODEL` | `llama3.2:3b` |
| `EMBEDDING_MODEL_NAME` | `all-MiniLM-L6-v2` |
| `RERANKER_MODEL_NAME` | `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| `CHUNK_SIZE` | `500` |
| `CHUNK_OVERLAP` | `50` |
| `TOP_K_RETRIEVAL` | `10` |
| `TOP_K_RERANK` | `3` |

## Gold-set evaluation

Create a JSON array containing `question`, `answer`, `contexts`, and
`reference_answer`. Evaluate it with:

```python
from src.evaluate import evaluate_gold_set
print(evaluate_gold_set("data/gold_set.example.json"))
```

The included metrics are lightweight RAGAS-style proxies and can be replaced
or supplemented by the RAGAS library for production evaluation.
