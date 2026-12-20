#!/usr/bin/env python3
"""
Preflight check for motion-video-director on Windows / macOS / Linux.
Checks all runtime tools, CLI binaries, npm packages, Python AI models, and environment keys.
"""

import os
import sys
import shutil
import subprocess

def ok(name, detail):
    print(f"✅ {name:<26} {detail}")

def no(name, detail):
    print(f"❌ {name:<26} {detail}")

def info(name, detail):
    print(f"ℹ️  {name:<26} {detail}")

def check_cmd(name, cmd_args):
    try:
        res = subprocess.run(cmd_args, capture_output=True, text=True, check=False)
        if res.returncode == 0:
            first_line = (res.stdout or res.stderr).strip().splitlines()[0]
            ok(name, first_line[:50])
            return True
        else:
            no(name, "command failed")
            return False
    except Exception:
        no(name, "not found")
        return False

def main():
    print("=" * 60)
    print(" MOTION VIDEO DIRECTOR - PREFLIGHT STATUS")
    print("=" * 60)

    # 1. Runtimes & CLIs
    check_cmd("node", ["node", "-v"])
    check_cmd("npm", ["npm.cmd" if sys.platform == "win32" else "npm", "-v"])
    ok("python", sys.version.split()[0])
    check_cmd("ffmpeg", ["ffmpeg", "-version"])
    check_cmd("ffprobe", ["ffprobe", "-version"])

    # 2. Browser & Render
    try:
        import playwright
        ok("playwright (py)", playwright.__version__)
    except ImportError:
        no("playwright (py)", "not installed (pip install playwright)")

    # 3. Node Packages (check local node_modules or global)
    npm_pkgs = ["three", "gsap", "p5", "p5.brush", "@motion-canvas/core", "@revideo/core"]
    for pkg in npm_pkgs:
        path = os.path.join("node_modules", pkg)
        if os.path.exists(path):
            ok(f"npm:{pkg}", "installed")
        else:
            no(f"npm:{pkg}", "not in local node_modules")

    # 4. Python Models & Libraries
    py_modules = [
        ("faster_whisper", "speech-to-text word timing"),
        ("rembg", "background cutout / matting"),
        ("torch", "PyTorch AI backend"),
        ("onnxruntime", "ONNX execution"),
        ("demucs", "audio stem splitting"),
        ("edge_tts", "local neural TTS voiceover")
    ]
    for mod, desc in py_modules:
        try:
            m = __import__(mod)
            v = getattr(m, "__version__", "installed")
            ok(f"py:{mod}", f"{v} ({desc})")
        except ImportError:
            no(f"py:{mod}", f"not installed ({desc})")

    # 5. Environment & Keys
    if os.path.exists(".env"):
        ok(".env file", "present")
        with open(".env", "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        for k in ["ELEVENLABS_API_KEY", "FIRECRAWL_API_KEY", "FREESOUND_API_KEY", "PEXELS_API_KEY"]:
            if f"{k}=" in content and not f"{k}=\n" in content and not f"{k}=''" in content:
                ok(f"key:{k}", "set")
            else:
                info(f"key:{k}", "not set (optional)")
    else:
        info(".env file", "not present (optional for API integrations)")

    print("=" * 60)

if __name__ == "__main__":
    main()
