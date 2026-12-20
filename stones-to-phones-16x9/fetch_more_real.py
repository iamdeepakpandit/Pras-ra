import json
import os
import subprocess
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
VID_DIR = os.path.join(ROOT, "assets", "video")
IMG_DIR = os.path.join(ROOT, "assets", "images")
CON_DIR = os.path.join(ROOT, "cache", "contacts")
os.makedirs(VID_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(CON_DIR, exist_ok=True)

UA_WIKI = "AntigravitySciDoc/1.0 (https://commons.wikimedia.org; archival-video)"
UA_NASA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def make_contact(src, out_jpg):
    dur_s = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
        text=True,
    ).strip()
    dur = max(4.0, float(dur_s or 10.0))
    fps_val = 16.0 / dur
    vf = (
        f"fps={fps_val:.5f},"
        "scale=320:180:force_original_aspect_ratio=decrease,"
        "pad=320:180:(ow-iw)/2:(oh-ih)/2:black,"
        "drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.7,"
        "tile=4x4"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", src, "-vf", vf, "-frames:v", "1", "-q:v", "3", out_jpg],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return dur


def curl_dl(url, dst, ua, max_time=60):
    if os.path.exists(dst) and os.path.getsize(dst) > 40_000:
        print(f"[SKIP] {os.path.basename(dst)}", flush=True)
        return True
    tmp = dst + ".part"
    if os.path.exists(tmp):
        os.remove(tmp)
    res = subprocess.run([
        "curl.exe", "-sSL", "--fail",
        "--connect-timeout", "12",
        "--max-time", str(max_time),
        "-A", ua,
        "-o", tmp, url
    ], capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 40_000:
        os.replace(tmp, dst)
        print(f"[OK] {os.path.basename(dst)} ({os.path.getsize(dst)/1e6:.2f} MB)", flush=True)
        return True
    if os.path.exists(tmp):
        os.remove(tmp)
    print(f"[FAIL] {os.path.basename(dst)}: rc={res.returncode} {res.stderr.strip()[:90]}", flush=True)
    return False


def fetch_nasa(fname, query):
    dst = os.path.join(VID_DIR, fname)
    if os.path.exists(dst) and os.path.getsize(dst) > 40_000:
        print(f"[SKIP] {fname}", flush=True)
        return True
    url = f"https://images-api.nasa.gov/search?q={urllib.parse.quote(query)}&media_type=video&page_size=5"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA_NASA}), timeout=15) as r:
        items = json.loads(r.read().decode("utf-8")).get("collection", {}).get("items", [])
    for item in items:
        nid = item["data"][0]["nasa_id"]
        aurl = f"https://images-api.nasa.gov/asset/{urllib.parse.quote(nid)}"
        with urllib.request.urlopen(urllib.request.Request(aurl, headers={"User-Agent": UA_NASA}), timeout=15) as ar:
            hrefs = [x["href"] for x in json.loads(ar.read().decode("utf-8")).get("collection", {}).get("items", []) if x["href"].lower().endswith(".mp4")]
        pick = next((h for h in hrefs if "~medium.mp4" in h), None) or next((h for h in hrefs if "~mobile.mp4" in h), None)
        if pick:
            print(f"[NASA] {fname} <- {nid} ({os.path.basename(pick)})", flush=True)
            if curl_dl(pick, dst, UA_NASA, max_time=55):
                dur = make_contact(dst, os.path.join(CON_DIR, os.path.splitext(fname)[0] + "_contact.jpg"))
                print(f"  [CONTACT] {fname} dur={dur:.1f}s", flush=True)
                return True
    return False


if __name__ == "__main__":
    # Ensure nasa_laser contact exists
    nl_c = os.path.join(CON_DIR, "nasa_laser_contact.jpg")
    if not os.path.exists(nl_c):
        make_contact(os.path.join(VID_DIR, "nasa_laser.mp4"), nl_c)
        print("[CONTACT] nasa_laser_contact.jpg created", flush=True)

    # NASA rich real footage (arcjet furnace / optics / Earth night lights / electronics)
    for fname, q in [
        ("nasa_arcjet.mp4", "arc jet molten heat test"),
        ("nasa_earth_night.mp4", "Earth night lights orbit"),
        ("nasa_optics.mp4", "cleanroom optics technician"),
    ]:
        try:
            fetch_nasa(fname, q)
        except Exception as e:
            print(f"NASA err {fname}: {e}", flush=True)

    # Commons with generous 14s cooldown between hits so zero 429
    wiki_targets = [
        ("vid", "clip_forging.webm", "https://upload.wikimedia.org/wikipedia/commons/4/49/Gof_a_Gweithiwr_Metrel_Ray_Burrell_Metal_Fabricator_and_Blacksmith.webm"),
        ("vid", "clip_molten_metal.webm", "https://upload.wikimedia.org/wikipedia/commons/b/b2/Woods-metal-melting.webm"),
        ("vid", "clip_5nm_transistor.webm", "https://upload.wikimedia.org/wikipedia/commons/f/f4/5_nanometer_transistor_--_how_they_did_it.webm"),
        ("vid", "clip_laser_beam.webm", "https://upload.wikimedia.org/wikipedia/commons/7/73/Lichtstrahl_%28Laser-Vape%29.webm"),
    ]
    for kind, fname, url in wiki_targets:
        dst = os.path.join(VID_DIR, fname)
        if os.path.exists(dst) and os.path.getsize(dst) > 40_000:
            continue
        time.sleep(14.0)
        if curl_dl(url, dst, UA_WIKI, max_time=60):
            try:
                dur = make_contact(dst, os.path.join(CON_DIR, os.path.splitext(fname)[0] + "_contact.jpg"))
                print(f"  [CONTACT] {fname} dur={dur:.1f}s", flush=True)
            except Exception as e:
                print(f"  [CONTACT ERR] {fname}: {e}", flush=True)
