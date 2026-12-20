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

HEADERS_WIKI = {
    "User-Agent": "AntigravityDocumentaryProject/1.0 (https://commons.wikimedia.org; educational-documentary)"
}
HEADERS_NASA = {"User-Agent": "Mozilla/5.0"}


def search_nasa_videos(query, limit=4):
    url = f"https://images-api.nasa.gov/search?q={urllib.parse.quote(query)}&media_type=video&page_size={limit}"
    req = urllib.request.Request(url, headers=HEADERS_NASA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for item in data.get("collection", {}).get("items", []):
        d = item["data"][0]
        nid = d["nasa_id"]
        # Fetch asset manifest to get ~orig or ~medium mp4
        try:
            aurl = f"https://images-api.nasa.gov/asset/{urllib.parse.quote(nid)}"
            with urllib.request.urlopen(urllib.request.Request(aurl, headers=HEADERS_NASA), timeout=15) as ar:
                aitems = json.loads(ar.read().decode("utf-8")).get("collection", {}).get("items", [])
            mp4s = [x["href"] for x in aitems if x["href"].lower().endswith(".mp4")]
            # Prefer ~medium or ~mobile or ~orig (<60MB)
            pick = next((u for u in mp4s if "~medium.mp4" in u), None) or next((u for u in mp4s if "~orig.mp4" in u), None) or (mp4s[0] if mp4s else None)
            if pick:
                out.append({"nasa_id": nid, "title": d.get("title", ""), "url": pick})
        except Exception:
            pass
    return out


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


def dl(url, dst, headers, delay=1.0):
    if os.path.exists(dst) and os.path.getsize(dst) > 40_000:
        print(f"[SKIP] {os.path.basename(dst)}", flush=True)
        return True
    time.sleep(delay)
    for att in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) < 5000:
                continue
            with open(dst, "wb") as f:
                f.write(data)
            print(f"[OK] {os.path.basename(dst)} ({len(data)/1e6:.2f} MB)", flush=True)
            return True
        except Exception as e:
            print(f"[RETRY {att+1}] {os.path.basename(dst)}: {e}", flush=True)
            time.sleep(8.0 + att * 6.0)
    return False


# 1. NASA curated video clips (fast, zero 429, crisp aerospace cleanroom/laser/optics/microchip!)
nasa_queries = [
    ("nasa_chip.mp4", "microchip"),
    ("nasa_cleanroom.mp4", "cleanroom wafer"),
    ("nasa_laser.mp4", "laser optics"),
    ("nasa_foundry.mp4", "molten furnace"),
    ("nasa_telescope.mp4", "telescope mirror"),
    ("nasa_earth_night.mp4", "Earth night lights"),
]
for fname, q in nasa_queries:
    res = search_nasa_videos(q, 3)
    print(f"[NASA '{q}'] -> {len(res)} hits", flush=True)
    for r in res:
        print(f"   {r['nasa_id']} | {r['title']}", flush=True)
    if res:
        dst = os.path.join(VID_DIR, fname)
        if dl(res[0]["url"], dst, HEADERS_NASA, 0.5):
            try:
                dur = make_contact(dst, os.path.join(CON_DIR, os.path.splitext(fname)[0] + "_contact.jpg"))
                print(f"  [CONTACT] {fname} dur={dur:.1f}s", flush=True)
            except Exception as e:
                print(f"  [CONTACT ERR] {fname}: {e}", flush=True)

# 2. High-value Commons clips & photos (slow polite 6.5s spacing + descriptive Wikimedia User-Agent)
commons_images = [
    ("real_wafer_iridescent.jpg", "https://upload.wikimedia.org/wikipedia/commons/d/dc/Multicrystalline_silicon_wafer_with_thin_film_iridescence.jpg"),
    ("real_die_intel486.jpg", "https://upload.wikimedia.org/wikipedia/commons/0/07/Intel_SB80486DX2-50.jpg"),
    ("real_die_ferranti.jpg", "https://upload.wikimedia.org/wikipedia/commons/c/c0/Ferranti_F100-L_Microprocessor_Die_Photograph.jpg"),
]
for fname, url in commons_images:
    dl(url, os.path.join(IMG_DIR, fname), HEADERS_WIKI, delay=6.5)

commons_videos = [
    ("clip_5nm_transistor.webm", "https://upload.wikimedia.org/wikipedia/commons/f/f4/5_nanometer_transistor_--_how_they_did_it.webm"),
    ("clip_tesla_coil.webm", "https://upload.wikimedia.org/wikipedia/commons/b/b3/Experimental_double-resonance_solid-state_Tesla_coil_II.webm"),
    ("clip_molten_metal.webm", "https://upload.wikimedia.org/wikipedia/commons/b/b2/Woods-metal-melting.webm"),
    ("clip_laser_beam.webm", "https://upload.wikimedia.org/wikipedia/commons/7/73/Lichtstrahl_%28Laser-Vape%29.webm"),
    ("clip_arc_flash.webm", "https://upload.wikimedia.org/wikipedia/commons/f/f6/Electrical_arc_flash.webm"),
    ("clip_forging.webm", "https://upload.wikimedia.org/wikipedia/commons/4/49/Gof_a_Gweithiwr_Metrel_Ray_Burrell_Metal_Fabricator_and_Blacksmith.webm"),
    ("clip_vacuum_1943.webm", "https://upload.wikimedia.org/wikipedia/commons/5/57/Vacuum_Tubes_-_U.S._Army_training_film_%281943%29.webm"),
]
for fname, url in commons_videos:
    dst = os.path.join(VID_DIR, fname)
    if dl(url, dst, HEADERS_WIKI, delay=7.0):
        try:
            dur = make_contact(dst, os.path.join(CON_DIR, os.path.splitext(fname)[0] + "_contact.jpg"))
            print(f"  [CONTACT] {fname} dur={dur:.1f}s", flush=True)
        except Exception as e:
            print(f"  [CONTACT ERR] {fname}: {e}", flush=True)
