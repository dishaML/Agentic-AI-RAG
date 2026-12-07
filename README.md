# Academic Assistant: local retrieval with NVIDIA NIM

This Windows project reads text from PDFs and PowerPoint slides, indexes it locally with Chroma, and combines keyword and vector retrieval with a cross-encoder reranker. It sends the question and selected passages to NVIDIA Nemotron for answers and an evidence check. Do not upload confidential documents without permission. Scanned pages need OCR, which is not included.

## Start on this PC
Use PowerShell in the repository directory. The launcher detects the installed project Python 3.11 runtime and local retrieval model files. On a new installation use Python 3.11, create a .venv, install requirements.txt, and set NVIDIA_API_KEY outside source control. Without the optional local model cache, first use downloads the retrieval models.

    .\run.ps1 test
    .\run.ps1 demo
    .\run.ps1 api

In another terminal:

    .\run.ps1 cli health
    .\run.ps1 cli upload "D:\path\to\lecture.pdf"
    .\run.ps1 cli ask "What is the main conclusion?"
    .\run.ps1 ui

Open http://127.0.0.1:8501 for the UI or http://127.0.0.1:8000/docs for API docs. Stop each server with Ctrl+C. UI sessions use their own document collection; the API/CLI share a persistent collection. The demo creates an isolated temporary database and synthetic documents; it requires the NVIDIA key and makes live requests. No Ollama installation is used.

## Configuration/Setup
NVIDIA_MODEL defaults to nvidia/nemotron-3-ultra-550b-a55b. RAG_DATA_DIR selects the local index directory. EMBEDDING_MODEL_NAME and RERANKER_MODEL_NAME accept local directories or Hugging Face identifiers. LLM_TIMEOUT_SECONDS controls per-request read timeout. API uploads are limited to 20 MiB. Bind locally; this is not an authenticated multi-user service.

## Evaluation
The example in data/gold_set.example.json uses token-overlap metrics, not human judgments. Check real course questions for correct pages, citation support, unsupported-answer abstention, and latency before relying on generated study notes.

On Windows/Python 3.11, requirements-win-py311.lock records the exact versions from the tested environment. For a matching clean environment, use pip install -r requirements-win-py311.lock.

## Bring your own API key (web UI)
Open **Add API key** in the sidebar. Select a provider, follow its console guide, enter the model ID and key, then choose **Test and connect**. This sends one small real request that may use credit. Only successful validation replaces the session connection. Answers, query rewriting, follow-up retrieval queries and evidence checks all use that connection. Disconnect to remove the active key. Reconnecting or opening another browser session may require entering the key again.

For a hosted web deployment, serve Streamlit behind HTTPS and keep its server trusted: it handles keys and excerpts in memory. Disable debug/body logging at proxies. Do not expose the separate local FastAPI/CLI service publicly: it uses the operator's NVIDIA environment key, not browser sessions. Public deployment also needs rate limits and document retention controls. Provider quotas and model availability vary; check the links on the setup page. No provider key is needed in the server environment for browser users.
# Deployment

## Docker

```bash
docker build -t academic-rag-assistant .
docker run --rm -p 8501:8501 -e NVIDIA_API_KEY=your_key academic-rag-assistant
```

The browser UI is served at `http://localhost:8501`. Browser users can instead connect their own key in **Add API key**. Keep HTTPS and authentication in front of a public deployment. Persist `data/` with a volume if you want the local Chroma index to survive container replacement.

## Windows CLI

```powershell
.\run.ps1 test
.\run.ps1 api
.\run.ps1 ui
```

## Readiness

The API exposes `/health` and `/readiness`. The local FastAPI service is intended for trusted local use unless you add authentication and rate limiting.
