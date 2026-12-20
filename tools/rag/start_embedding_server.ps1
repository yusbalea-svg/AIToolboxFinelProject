# Starts a second Ollama server with embeddings enabled, for tools/rag/build_index.py.
#
# The Ollama desktop server on port 11434 runs chat models (such as deepseek-r1:1.5b)
# without embeddings and answers "This server does not support embeddings".
# This server uses the same installed models, on its own port, with the llama.cpp
# options that turn embeddings on. The desktop server is not touched.
#
# Usage (PowerShell, from the project root):
#   .\tools\rag\start_embedding_server.ps1          # starts it, prints the process id
#   python tools/rag/build_index.py --host http://127.0.0.1:11435
#   Stop-Process -Id <process id>                   # when you are done

param(
    [string]$Port = "11435",
    [string]$OllamaExe = "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe"
)

$env:OLLAMA_HOST = "127.0.0.1:$Port"
$env:LLAMA_ARG_EMBEDDINGS = "1"
$env:LLAMA_ARG_POOLING = "mean"

$process = Start-Process -FilePath $OllamaExe -ArgumentList "serve" -PassThru -WindowStyle Hidden
for ($attempt = 0; $attempt -lt 30; $attempt++) {
    try {
        Invoke-RestMethod "http://127.0.0.1:$Port/api/version" -TimeoutSec 1 | Out-Null
        Write-Output "Embedding server running on http://127.0.0.1:$Port (process id $($process.Id))"
        exit 0
    } catch {
        Start-Sleep -Milliseconds 500
    }
}
Write-Error "The embedding server did not answer on port $Port."
exit 1
