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

UA_WIKI = "AntigravityDocumentaryProject/1.0 (https://commons.wikimedia.org; educational-documentary)"
UA_NASA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def curl_dl(url, dst, ua, max_time=45):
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
    print(f"[FAIL] {os.path.basename(dst)}: rc={res.returncode} {res.stderr.strip()[:120]}", flush=True)
    return False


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


# 1. Search & fetch NASA small/medium MP4 clips (<25MB via ~mobile.mp4 or ~medium.mp4)
def fetch_nasa(fname, query):
    dst = os.path.join(VID_DIR, fname)
    if os.path.exists(dst) and os.path.getsize(dst) > 40_000:
        print(f"[SKIP] {fname}", flush=True)
        return
    url = f"https://images-api.nasa.gov/search?q={urllib.parse.quote(query)}&media_type=video&page_size=4"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA_NASA}), timeout=15) as r:
        items = json.loads(r.read().decode("utf-8")).get("collection", {}).get("items", [])
    for item in items:
        nid = item["data"][0]["nasa_id"]
        aurl = f"https://images-api.nasa.gov/asset/{urllib.parse.quote(nid)}"
        with urllib.request.urlopen(urllib.request.Request(aurl, headers={"User-Agent": UA_NASA}), timeout=15) as ar:
            hrefs = [x["href"] for x in json.loads(ar.read().decode("utf-8")).get("collection", {}).get("items", []) if x["href"].lower().endswith(".mp4")]
        pick = next((h for h in hrefs if "~medium.mp4" in h), None) or next((h for h in hrefs if "~mobile.mp4" in h), None)
        if pick:
            print(f"[NASA TRY] {fname} <- {nid} ({os.path.basename(pick)})", flush=True)
            if curl_dl(pick, dst, UA_NASA, max_time=45):
                try:
                    dur = make_contact(dst, os.path.join(CON_DIR, os.path.splitext(fname)[0] + "_contact.jpg"))
                    print(f"  [CONTACT] {fname} dur={dur:.1f}s", flush=True)
                except Exception as e:
                    print(f"  [CONTACT ERR] {fname}: {e}", flush=True)
                return


# 2. Download crisp Wikimedia macro photos & small real-footage clips (spaced cleanly 4s apart)
for fname, query in [
    ("nasa_laser.mp4", "Deep Space Optical Communications laser"),
    ("nasa_foundry.mp4", "molten metal"),
    ("nasa_telescope.mp4", "Webb mirror cleanroom"),
    ("nasa_earth_night.mp4", "Earth night lights ISS"),
]:
    try:
        fetch_nasa(fname, query)
    except Exception as e:
        print(f"NASA err {fname}: {e}", flush=True)

# Look up exact Wikimedia Commons URL for vacuum tube glow photo & transistor photo
wiki_titles = [
    ("real_die_intel486.jpg", "https://upload.wikimedia.org/wikipedia/commons/0/07/Intel_SB80486DX2-50.jpg"),
    ("real_die_ferranti.jpg", "https://upload.wikimedia.org/wikipedia/commons/c/c0/Ferranti_F100-L_Microprocessor_Die_Photograph.jpg"),
]
for fname, url in wiki_titles:
    time.sleep(3.5)
    curl_dl(url, os.path.join(IMG_DIR, fname), UA_WIKI, max_time=35)

# Query exact Commons photo URL for glowing vacuum tube + silicon wafer
try:
    q = "vacuum tube glowing filetype:bitmap"
    u = f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(q)}&srnamespace=6&srlimit=4&format=json"
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA_WIKI}), timeout=15) as r:
        tits = [x["title"] for x in json.loads(r.read().decode("utf-8")).get("query", {}).get("search", [])]
    if tits:
        time.sleep(2.5)
        iu = f"https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&titles={urllib.parse.quote('|'.join(tits))}&iiprop=url|size&format=json"
        with urllib.request.urlopen(urllib.request.Request(iu, headers={"User-Agent": UA_WIKI}), timeout=15) as r2:
            pages = json.loads(r2.read().decode("utf-8")).get("query", {}).get("pages", {}).values()
        best = max((p.get("imageinfo", [{}])[0] for p in pages), key=lambda x: min(x.get("size", 0), 8_000_000))
        if best.get("url"):
            time.sleep(3.0)
            curl_dl(best["url"], os.path.join(IMG_DIR, "real_vacuum_tubes.jpg"), UA_WIKI, max_time=35)
except Exception as e:
    print(f"Vacuum tube lookup err: {e}", flush=True)

commons_videos = [
    ("clip_arc_flash.webm", "https://upload.wikimedia.org/wikipedia/commons/f/f6/Electrical_arc_flash.webm"),
    ("clip_forging.webm", "https://upload.wikimedia.org/wikipedia/commons/4/49/Gof_a_Gweithiwr_Metrel_Ray_Burrell_Metal_Fabricator_and_Blacksmith.webm"),
    ("clip_molten_metal.webm", "https://upload.wikimedia.org/wikipedia/commons/b/b2/Woods-metal-melting.webm"),
    ("clip_tesla_coil.webm", "https://upload.wikimedia.org/wikipedia/commons/b/b3/Experimental_double-resonance_solid-state_Tesla_coil_II.webm"),
    ("clip_5nm_transistor.webm", "https://upload.wikimedia.org/wikipedia/commons/f/f4/5_nanometer_transistor_--_how_they_did_it.webm"),
    ("clip_laser_beam.webm", "https://upload.wikimedia.org/wikipedia/commons/7/73/Lichtstrahl_%28Laser-Vape%29.webm"),
]
for fname, url in commons_videos:
    dst = os.path.join(VID_DIR, fname)
    time.sleep(4.5)
    if curl_dl(url, dst, UA_WIKI, max_time=55):
        try:
            dur = make_contact(dst, os.path.join(CON_DIR, os.path.splitext(fname)[0] + "_contact.jpg"))
            print(f"  [CONTACT] {fname} dur={dur:.1f}s", flush=True)
        except Exception as e:
            print(f"  [CONTACT ERR] {fname}: {e}", flush=True)
