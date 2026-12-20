import os
import subprocess
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
CLIPS_DIR = os.path.join(ROOT, "assets", "clips")
RAW_DIR = os.path.join(ROOT, "cache", "raw_clips")
SHEET_PATH = os.path.join(ROOT, "cache", "sheets", "voyager_clips_verify.jpg")
os.makedirs(CLIPS_DIR, exist_ok=True)
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(os.path.dirname(SHEET_PATH), exist_ok=True)


def download(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 200_000:
        return dst
    parts = urllib.parse.urlsplit(url)
    safe_path = urllib.parse.quote(parts.path, safe="/~:-_.")
    safe_url = urllib.parse.urlunsplit((parts.scheme, parts.netloc, safe_path, parts.query, parts.fragment))
    print(f"Downloading {os.path.basename(dst)}...")
    req = urllib.request.Request(safe_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dst, "wb") as f:
        while True:
            chunk = r.read(65536)
            if not chunk:
                break
            f.write(chunk)
    print(f"  -> {(os.path.getsize(dst)/1048576):.2f} MB")
    return dst


def transcode(src, dst, ss, dur):
    cmd = [
        "ffmpeg", "-y", "-ss", str(ss), "-i", src, "-t", str(dur),
        "-an", "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30",
        "-c:v", "libx264", "-g", "5", "-bf", "0", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        dst
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Encoded {os.path.basename(dst)} ({dur}s, {(os.path.getsize(dst)/1048576):.2f} MB)")


def main():
    # 1. Rocket launch (NASA Artemis I Launch tracking from Press Site)
    launch_out = os.path.join(CLIPS_DIR, "real_voyager_launch.mp4")
    if not os.path.exists(launch_out):
        p_launch = download(
            "https://images-assets.nasa.gov/video/Artemis I Launch 2022 CU tracking from Press Site_compressed/Artemis I Launch 2022 CU tracking from Press Site_compressed~large.mp4",
            os.path.join(RAW_DIR, "launch_src.mp4")
        )
        transcode(p_launch, launch_out, ss=18.0, dur=12.0)

    # 2. Deep Space Tracking & Optical/Radio Comms (fast images-assets.nasa.gov!)
    p_dsn = download(
        "https://images-assets.nasa.gov/video/JPL-20230929-PSYCHEf-0001-DSOC/JPL-20230929-PSYCHEf-0001-DSOC~large.mp4",
        os.path.join(RAW_DIR, "dsn_src.mp4")
    )
    transcode(p_dsn, os.path.join(CLIPS_DIR, "real_dsn_dish.mp4"), ss=12.0, dur=12.0)

    # 3. Jupiter Great Red Spot + Saturn Rings (6s each stitched cleanly)
    p_jup = download(
        "https://images-assets.nasa.gov/video/GSFC_20180313_Jupiter_m12878_GreatRedSpot/GSFC_20180313_Jupiter_m12878_GreatRedSpot~large.mp4",
        os.path.join(RAW_DIR, "jup_src.mp4")
    )
    p_sat = download(
        "https://images-assets.nasa.gov/video/GSFC_20181217_Saturn_m12672_Rings/GSFC_20181217_Saturn_m12672_Rings~large.mp4",
        os.path.join(RAW_DIR, "sat_src.mp4")
    )
    j_tmp = os.path.join(RAW_DIR, "jup_6s.mp4")
    s_tmp = os.path.join(RAW_DIR, "sat_6s.mp4")
    transcode(p_jup, j_tmp, ss=4.0, dur=6.0)
    transcode(p_sat, s_tmp, ss=4.0, dur=6.0)
    concat_f = os.path.join(RAW_DIR, "jup_sat.txt")
    with open(concat_f, "w", encoding="utf-8") as f:
        f.write(f"file '{j_tmp.replace(chr(92), '/')}'\nfile '{s_tmp.replace(chr(92), '/')}'\n")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_f,
        "-c", "copy", os.path.join(CLIPS_DIR, "real_jupiter_saturn.mp4")
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Encoded real_jupiter_saturn.mp4 (12.0s)")

    # 4. Sun SDO Solar Flare & Heliosphere
    p_sun = download(
        "https://images-assets.nasa.gov/video/GSFC_20160426_SDO_m12224_SolarFlare_4K/GSFC_20160426_SDO_m12224_SolarFlare_4K~large.mp4",
        os.path.join(RAW_DIR, "sun_src.mp4")
    )
    transcode(p_sun, os.path.join(CLIPS_DIR, "real_sun_heliosphere.mp4"), ss=5.0, dur=12.0)

    # 5. Deep Interstellar Milky Way / Stars of Cepheus (images-assets.nasa.gov!)
    p_mw = download(
        "https://images-assets.nasa.gov/video/20190530-SPITZRf-0001-Stars of Cephus/20190530-SPITZRf-0001-Stars of Cephus~large.mp4",
        os.path.join(RAW_DIR, "mw_src.mp4")
    )
    transcode(p_mw, os.path.join(CLIPS_DIR, "real_milky_way.mp4"), ss=6.0, dur=12.0)

    # Build start/mid/end 3-column contact sheet across all clips
    clips = sorted([os.path.join(CLIPS_DIR, c) for c in os.listdir(CLIPS_DIR) if c.endswith(".mp4")])
    rows = []
    for idx, cp in enumerate(clips):
        dur = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", cp
        ], text=True).strip())
        name = os.path.basename(cp)
        row_img = os.path.join(RAW_DIR, f"row_{idx}.jpg")
        # Extract 3 frames: 0.3s, mid, end-0.3s cleanly
        t_mid = max(0.5, dur * 0.5)
        t_end = max(0.8, dur - 0.35)
        tmp_f = []
        for fi, (ts, lbl) in enumerate([(0.3, f"{name} [0.3s]"), (t_mid, f"[{t_mid:.1f}s]"), (t_end, f"[{t_end:.1f}s]")]):
            out_f = os.path.join(RAW_DIR, f"r{idx}_{fi}.jpg")
            subprocess.run([
                "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", cp, "-frames:v", "1",
                "-vf", f"scale=480:270,drawtext=text='{lbl}':x=10:y=10:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.65",
                out_f
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            tmp_f.append(out_f)
        subprocess.run([
            "ffmpeg", "-y", "-i", tmp_f[0], "-i", tmp_f[1], "-i", tmp_f[2],
            "-filter_complex", "hstack=inputs=3", row_img
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        rows.append(row_img)

    inputs = []
    for r in rows:
        inputs.extend(["-i", r])
    subprocess.run([
        "ffmpeg", "-y", *inputs, "-filter_complex", f"vstack=inputs={len(rows)}", SHEET_PATH
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Built verification sheet:", SHEET_PATH)


if __name__ == "__main__":
    main()
