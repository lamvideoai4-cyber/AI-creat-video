import json
import os
import time
from pathlib import Path

out = Path(__file__).resolve().parent / "out"
p = out / "metrics.json"
content = out / "content-metrics.json"
d = json.loads(p.read_text()) if p.exists() else json.loads(content.read_text()) if content.exists() else {}
d["job_seconds_including_install"] = round(time.time()-int((out/"job-start.txt").read_text()), 2)
p.write_text(json.dumps(d, ensure_ascii=False, indent=2))
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
    summary.write("## Giai đoạn 2: URL/văn bản → video\n\n")
    summary.write("```json\n" + json.dumps(d, ensure_ascii=False, indent=2) + "\n```\n\n")
    summary.write("Tải MP4, SRT, ảnh bìa, kịch bản và thông tin nguồn trong artifact bên dưới. Tự dọn sau khoảng 12 giờ.\n")
