param([ValidateSet("api","ui","test","cli","demo","retrieval")][string]$Mode="api",[Parameter(ValueFromRemainingArguments=$true)][string[]]$Arguments)
Set-Location $PSScriptRoot
$python=Join-Path $PSScriptRoot '.venv/live/runtime/Scripts/python.exe'
if (!(Test-Path $python)) {$python=Join-Path $PSScriptRoot '.venv/Scripts/python.exe'}
if (!$env:NVIDIA_API_KEY) {$env:NVIDIA_API_KEY=[Environment]::GetEnvironmentVariable('NVIDIA_API_KEY','User')}
$env:PYTHONPATH=$PSScriptRoot
foreach($pair in @("EMBEDDING_MODEL_NAME:all-MiniLM-L6-v2","RERANKER_MODEL_NAME:ms-marco-MiniLM-L-6-v2")){
    $var,$dir=$pair.Split(':');$local=Join-Path $PSScriptRoot ".venv/live/models/$dir"
    if ((Test-Path "$local/model.safetensors") -and !(Test-Path "Env:$var")) {Set-Item "Env:$var" $local}
}
switch ($Mode) {
    api { & $python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 }
    ui { & $python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true }
    test { & $python -m unittest discover -s tests -v }
    cli { & $python -m src.cli @Arguments }
    retrieval { & $python -u -m src.test_retrieval }
    demo { & $python -u -m tests_live }
}
exit $LASTEXITCODE
