"""Pinned official llama.cpp CPU binary + official Qwen GGUF; no API key."""
import hashlib
import io
import os
import tarfile
import urllib.request
from pathlib import Path
from huggingface_hub import hf_hub_download

root = Path(__file__).resolve().parent
url = "https://github.com/ggml-org/llama.cpp/releases/download/b12868/llama-b12868-bin-ubuntu-x64.tar.gz"
expected = "9b9c9b99fa5b68ee36da8eaac1e1d7ab1c5969e295fd579e3f7a0d8a1e1f9d59"
directory = root / "vendor/llama"
directory.mkdir(parents=True, exist_ok=True)
with urllib.request.urlopen(url, timeout=120) as response:
    data = response.read(100_000_000)
if hashlib.sha256(data).hexdigest() != expected:
    raise RuntimeError("Sai checksum bản llama.cpp; dừng cài đặt")
with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
    archive.extractall(directory, filter="data")
for executable in (directory / "llama-b12868").glob("llama-*"):
    if executable.is_file() and not executable.suffix:
        executable.chmod(0o755)
hf_hub_download("Qwen/Qwen3-4B-GGUF", "Qwen3-4B-Q4_K_M.gguf",
                revision="bc640142c66e1fdd12af0bd68f40445458f3869b",
                local_dir=root / "vendor/llm")
print("Đã chuẩn bị llama.cpp b12868 và Qwen3-4B Q4_K_M trên CPU.")
