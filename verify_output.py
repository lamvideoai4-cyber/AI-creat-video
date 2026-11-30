"""Fail if the downloaded video is missing streams, silent, or the wrong size."""
import json
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent
out = root / "out"
video = out / (os.environ.get("OUTPUT_STEM", "sample") + ".mp4")
probe = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video)]))
streams = probe["streams"]
visual = next(s for s in streams if s["codec_type"] == "video")
audio = next(s for s in streams if s["codec_type"] == "audio")
assert (visual["width"], visual["height"]) == (1080, 1920), "Sai kích thước video"
assert visual["codec_name"] == "h264" and audio["codec_name"] == "aac", "Sai codec"
seconds = float(probe["format"]["duration"])
assert 30 <= seconds <= int(os.environ.get("MAX_VIDEO_SECONDS", "65")) + 0.1, f"Thời lượng không đúng: {seconds}"
result = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "volumedetect",
                         "-vn", "-sn", "-f", "null", "-"], capture_output=True, text=True, check=True)
assert "mean_volume: -inf" not in result.stderr, "Video không có tiếng"
(out / "audio-check.txt").write_text(result.stderr)
(out / "ffprobe.json").write_text(json.dumps(probe, indent=2))
metrics = json.loads((out / "metrics.json").read_text())
metrics.update({"mp4_bytes": video.stat().st_size, "mp4_duration_seconds": seconds,
                "width": visual["width"], "height": visual["height"], "audio_codec": audio["codec_name"]})
(out / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2))
print(json.dumps(metrics, ensure_ascii=False, indent=2))

