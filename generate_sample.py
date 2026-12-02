"""Exercise the real CIT API, create frame-aligned scenes, captions and props."""
import base64
import json
import math
import os
import re
import subprocess
import shutil
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
PUBLIC = ROOT / "vendor/remotion/public/phase1"
FPS = 30
VOICE = "Hải Đăng"
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def get_json(path):
    with HTTP.open("http://127.0.0.1:8001" + path, timeout=10) as response:
        return json.load(response)


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main():
    OUT.mkdir(exist_ok=True)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    deadline = start + 1200
    while time.monotonic() < deadline:
        try:
            health = get_json("/health")
            if health.get("status") == "ok":
                break
        except (OSError, ValueError):
            pass
        time.sleep(3)
    else:
        raise RuntimeError("CIT không sẵn sàng sau 20 phút; xem out/cit.log")
    (OUT / "health.json").write_text(json.dumps(health, ensure_ascii=False, indent=2))
    voices = get_json("/voices")
    # Require the configured voice; never silently substitute Edge TTS or silence.
    if VOICE not in json.dumps(voices, ensure_ascii=False):
        raise RuntimeError("Không tìm thấy giọng Hải Đăng trong CIT")
    expected = os.environ.get("CIT_MODEL", "VieNeu-TTS-v3-Turbo d3 (fp32)")
    if expected not in json.dumps(health, ensure_ascii=False):
        raise RuntimeError(f"CIT đang dùng mô hình khác: {health}")
    story = json.loads(Path(os.environ.get("SCENES_FILE", str(ROOT / "scenes.json"))).read_text())
    scenes = story["scenes"] if isinstance(story, dict) else story
    stem = os.environ.get("OUTPUT_STEM", "sample")
    frames = 0
    subtitles = []
    metrics = json.loads((OUT / "content-metrics.json").read_text()) if (OUT / "content-metrics.json").exists() else {}
    metrics.update({"voice": VOICE, "model": expected, "fps": FPS,
               "startup_wait_seconds": round(time.monotonic() - start, 2), "scenes": []})
    # Only copy files prepared locally; never interpret a storyboard path as an arbitrary file.
    for scene in scenes:
        image = scene.get('image')
        if not isinstance(image, dict):
            scene.pop('image', None)
            continue
        name = Path(str(image.get('path', ''))).name
        source = OUT / 'images' / name
        if not re.fullmatch(r'source-\d+\.jpg', name) or not source.is_file() or source.is_symlink():
            scene.pop('image', None)
            continue
        shutil.copyfile(source, PUBLIC / name)
        scene['image'] = {**image, 'path': 'phase1/' + name}
    for i, scene in enumerate(scenes):
        then = time.monotonic()
        body = json.dumps({"text": scene["text"], "voice_id": VOICE, "speed": 1.05,
                           "format": "wav", "seed": 196 + i}).encode()
        request = urllib.request.Request("http://127.0.0.1:8001/api/tts/generate-with-subtitles",
                                         data=body, headers={"Content-Type": "application/json"})
        with HTTP.open(request, timeout=900) as response:
            result = json.load(response)
        wav = PUBLIC / f"scene-{i}.wav"
        wav.write_bytes(base64.b64decode(result["audio_base64"], validate=True))
        probe = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_format", "-of", "json", str(wav)]))
        duration = float(probe["format"]["duration"])
        if not 0.5 < duration < 60:
            raise RuntimeError(f"Độ dài âm thanh bất thường: {duration}")
        length = math.ceil(duration * FPS) + 6
        cues = result["cues"]
        if not cues:
            raise RuntimeError("CIT không trả phụ đề")
        # Short subtitle chunks for a phone screen; timings are proportional within
        # each measured CIT cue, not word-level forced alignment.
        display_cues = []
        for cue in cues:
            words = cue["text"].split()
            chunks = [words[n:n + 8] for n in range(0, len(words), 8)]
            used = 0
            for chunk in chunks:
                a = cue["start"] + (cue["end"] - cue["start"]) * used / len(words)
                used += len(chunk)
                b = cue["start"] + (cue["end"] - cue["start"]) * used / len(words)
                text = " ".join(chunk)
                display_cues.append({"start": a, "end": b, "text": text})
                offset = frames / FPS
                subtitles.append(f"{len(subtitles)+1}\n{stamp(offset+a)} --> {stamp(offset+b)}\n{text}\n")
        scene.update({"from": frames, "frames": length, "audio": f"phase1/scene-{i}.wav",
                      "cues": display_cues})
        frames += length
        elapsed = round(time.monotonic() - then, 2)
        metrics["scenes"].append({"index": i, "audio_seconds": duration,
                                    "tts_seconds": elapsed, "rtf": round(elapsed / duration, 3)})
        print(f"Cảnh {i+1}/{len(scenes)}: {duration:.2f}s âm thanh, tạo trong {elapsed}s", flush=True)
    props = {"scenes": scenes, "durationInFrames": frames,
             "videoTemplate": story.get("videoTemplate", "article") if isinstance(story, dict) else "article",
             "repo": story.get("repo") if isinstance(story, dict) else None,
             "sourceTitle": story.get("sourceTitle", "") if isinstance(story, dict) else "",
             "sourceLabel": story.get("sourceLabel", "") if isinstance(story, dict) else ""}
    (OUT / "props.json").write_text(json.dumps(props, ensure_ascii=False, indent=2))
    (OUT / f"{stem}.srt").write_text("\n".join(subtitles), encoding="utf-8")
    metrics.update({"duration_seconds": round(frames/FPS, 3),
                    "tts_total_seconds": round(sum(s["tts_seconds"] for s in metrics["scenes"]), 2)})
    (OUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2))
    limit = int(os.environ.get("MAX_VIDEO_SECONDS", "65"))
    if not 30 <= frames/FPS <= limit:
        raise RuntimeError(f"Video dài {frames/FPS:.1f}s, ngoài mục tiêu 30–{limit}s")


if __name__ == "__main__":
    main()
