"""Delete only this project's generated phase1 artifacts older than 12 hours."""
import datetime as dt
import json
import os
import urllib.request

repo = os.environ["GITHUB_REPOSITORY"]
base = f"https://api.github.com/repos/{repo}/actions/artifacts"
headers = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
           "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=12)
candidates = []
page = 1
while True:
    request = urllib.request.Request(f"{base}?per_page=100&page={page}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        artifacts = json.load(response)["artifacts"]
    for artifact in artifacts:
        created = dt.datetime.fromisoformat(artifact["created_at"].replace("Z", "+00:00"))
        if artifact["name"].startswith(("phase1-", "phase2-")) and created <= cutoff:
            candidates.append(artifact)
    if len(artifacts) < 100:
        break
    page += 1
# Collect first: deleting while paginating could skip items.
for artifact in candidates:
    request = urllib.request.Request(f"{base}/{int(artifact['id'])}", method="DELETE", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 204:
            raise RuntimeError(f"Xóa artifact thất bại: {response.status}")
    print(f"Đã xóa {artifact['name']} (tạo {artifact['created_at']})")
print(f"Đã dọn {len(candidates)} artifact đủ 12 giờ.")

