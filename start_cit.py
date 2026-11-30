"""Start the unmodified CIT API on loopback with the exact requested CPU model."""
import os
import sys
from pathlib import Path

os.environ["CIT_SKIP_MODEL_AUTOLOAD"] = "1"
cit = Path(os.environ.get("CIT_DIR", "vendor/cit")).resolve()
sys.path.insert(0, str(cit))
sys.path.insert(0, str(cit / "src"))
from apps import web_stream as server  # noqa: E402
from apps import model_catalog  # noqa: E402
import uvicorn  # noqa: E402

model = os.environ.get("CIT_MODEL", model_catalog.D3_CPU_ID)
server.load_model_instance(model)
server.model_status = {"state": "ok", "message": "Sẵn sàng"}
uvicorn.run(server.app, host="127.0.0.1", port=8001, log_level="info")

