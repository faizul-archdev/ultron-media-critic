#!/usr/bin/env python3
import base64, glob, json, os, re, subprocess, sys, tempfile

if len(sys.argv) < 2:
    print("No video file provided.")
    sys.exit(0)

video_path = sys.argv.pop(1)
if not os.path.exists(video_path):
    print("Video file not found.")
    sys.exit(0)

with tempfile.TemporaryDirectory() as tmpdir:
    # 1. Probe duration & audio stream
    dur_p = subprocess.run(
        ("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", video_path),
        capture_output=True, text=True
    )
    try:
        dur = max(float(dur_p.stdout.strip()), 1.0)
    except Exception:
        dur = 4.0

    aud_p = subprocess.run(
        ("ffmpeg", "-i", video_path, "-af", "volumedetect", "-f", "null", "/dev/null"),
        capture_output=True, text=True
    )
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", aud_p.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", aud_p.stderr)
    if mean_m and max_m:
        mean_db = float(mean_m.group(1))
        max_db = float(max_m.group(1))
        if mean_db < -65.0:
            audio_info = f"Audio track exists but is nearly silent (mean {mean_db} dB, peak {max_db} dB)."
        else:
            dynamic_range = round(max_db - mean_db, 1)
            audio_info = f"Active audio/music detected — Mean loudness: {mean_db} dB, Peak: {max_db} dB, Dynamic punch/drop range: {dynamic_range} dB (higher = strong beat drops/SFX)."
    else:
        audio_info = "No audio track detected (silent video)."

    # 2. Extract 5 evenly spaced keyframes
    fps = min(2.0, max(0.2, 5.0 / dur))
    subprocess.run(
        ("ffmpeg", "-y", "-i", video_path, "-vf", f"fps={fps},scale=480:-1", "-frames:v", "5", "-q:v", "6", os.path.join(tmpdir, "f_%02d.jpg")),
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    frames = sorted(glob.glob(os.path.join(tmpdir, "f_*.jpg")))
    if not frames:
        print("Could not extract frames.")
        sys.exit(0)

    out = list()
    for idx, f in enumerate(frames, 1):
        b64 = base64.b64encode(open(f, "rb").read()).decode("utf-8")
        payload = json.dumps({
            "model": "qwen2.5vl:3b",
            "prompt": "Briefly describe what is visible and happening in this moment of the video in 1-2 sentences.",
            "images": (b64,),
            "stream": False,
            "keep_alive": "30m"
        })
        p = subprocess.run(
            ("curl", "-s", "--noproxy", "*", "-X", "POST", "http://localhost:11434/api/generate", "-d", payload),
            capture_output=True, text=True, timeout=60
        )
        try:
            resp = json.loads(p.stdout).get("response", "").strip()
            if resp:
                out.append(f"Moment {idx}/{len(frames)}: {resp}")
        except Exception:
            continue

    print(f"Duration: {round(dur, 1)}s\nAudio Analysis: {audio_info}\nVideo visual timeline:\n" + "\n".join(out))
