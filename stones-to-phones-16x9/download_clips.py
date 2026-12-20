import os
import subprocess
import time
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
VID_DIR = os.path.join(ROOT, "assets", "video")
IMG_DIR = os.path.join(ROOT, "assets", "images")
CON_DIR = os.path.join(ROOT, "cache", "contacts")
os.makedirs(VID_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)
os.makedirs(CON_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ScienceDoc/1.0"}

CLIPS = [
    # Act 2: Blacksmith forging + molten metal + glassblowing + microscope
    ("clip_forging.webm", "https://upload.wikimedia.org/wikipedia/commons/4/49/Gof_a_Gweithiwr_Metrel_Ray_Burrell_Metal_Fabricator_and_Blacksmith.webm"),
    ("clip_molten_metal.webm", "https://upload.wikimedia.org/wikipedia/commons/b/b2/Woods-metal-melting.webm"),
    ("clip_glassblowing.ogv", "https://upload.wikimedia.org/wikipedia/commons/f/fd/Glass_Blower_Mart_Martorell_at_the_Christmas_Market_in_D%C3%BCsseldorf%2C_Germany.ogv"),
    # Act 3: High-voltage arc + Tesla coil + Vacuum tubes (1943 archival) + Transistor
    ("clip_arc_flash.webm", "https://upload.wikimedia.org/wikipedia/commons/f/f6/Electrical_arc_flash.webm"),
    ("clip_tesla_coil.webm", "https://upload.wikimedia.org/wikipedia/commons/b/b3/Experimental_double-resonance_solid-state_Tesla_coil_II.webm"),
    ("clip_vacuum_1943.webm", "https://upload.wikimedia.org/wikipedia/commons/5/57/Vacuum_Tubes_-_U.S._Army_training_film_%281943%29.webm"),
    ("clip_transistor_lab.ogv", "https://upload.wikimedia.org/wikipedia/commons/3/36/Transistor-engineerguy.ogv"),
    # Act 4: Laser beam + 5nm transistor / semiconductor wafer cleanroom
    ("clip_laser_beam.webm", "https://upload.wikimedia.org/wikipedia/commons/7/73/Lichtstrahl_%28Laser-Vape%29.webm"),
    ("clip_5nm_transistor.webm", "https://upload.wikimedia.org/wikipedia/commons/f/f4/5_nanometer_transistor_--_how_they_did_it.webm"),
    ("clip_semicon_fab.webm", "https://upload.wikimedia.org/wikipedia/commons/8/82/How_ST_designs_and_manufactures_semiconductor_devices.webm"),
]

IMAGES = [
    ("real_stone_beach.jpg", "https://upload.wikimedia.org/wikipedia/commons/1/12/Stone_on_the_beach_of_Le_Tilleul%2C_Normandy-8335.jpg"),
    ("real_flint_rock.jpg", "https://upload.wikimedia.org/wikipedia/commons/c/cd/Flint_%28Vanport_Flint%2C_Middle_Pennsylvanian%3B_Nethers_Flint_Quarries%2C_Flint_Ridge%2C_Ohio%2C_USA%29_267.jpg"),
    ("real_vacuum_tubes.jpg", "https://upload.wikimedia.org/wikipedia/commons/8/8c/Vacuum_Tubes_%282985893298%29.jpg"),
    ("real_cleanroom_litho.jpg", "https://upload.wikimedia.org/wikipedia/commons/d/d2/Cleanroom_-_photolithography_lab_%289150555216%29.jpg"),
    ("real_laser_litho_head.jpg", "https://upload.wikimedia.org/wikipedia/commons/1/10/Laser_lithography_writing_head_and_table.JPG"),
    ("real_wafer_iridescent.jpg", "https://upload.wikimedia.org/wikipedia/commons/d/dc/Multicrystalline_silicon_wafer_with_thin_film_iridescence.jpg"),
    ("real_die_ferranti.jpg", "https://upload.wikimedia.org/wikipedia/commons/c/c0/Ferranti_F100-L_Microprocessor_Die_Photograph.jpg"),
    ("real_die_intel486.jpg", "https://upload.wikimedia.org/wikipedia/commons/0/07/Intel_SB80486DX2-50.jpg"),
]


def download(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 50_000:
        print(f"[SKIP] {os.path.basename(dst)} exists", flush=True)
        return True
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            with open(dst, "wb") as f:
                f.write(data)
            print(f"[OK] {os.path.basename(dst)} ({len(data)/1e6:.2f} MB)", flush=True)
            return True
        except Exception as e:
            print(f"[RETRY {attempt+1}] {os.path.basename(dst)}: {e}", flush=True)
            time.sleep(2.5)
    return False


for name, url in IMAGES:
    download(url, os.path.join(IMG_DIR, name))
    time.sleep(0.8)

for name, url in CLIPS:
    dst = os.path.join(VID_DIR, name)
    if download(url, dst):
        # Probe duration and render 4x4 contact sheet with timestamps
        out_jpg = os.path.join(CON_DIR, os.path.splitext(name)[0] + "_contact.jpg")
        try:
            dur_s = subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst],
                text=True,
            ).strip()
            dur = max(4.0, float(dur_s or 10.0))
            step = dur / 17.0
            fps_val = 16.0 / dur
            vf = (
                f"fps={fps_val:.5f},"
                "scale=320:180:force_original_aspect_ratio=decrease,"
                "pad=320:180:(ow-iw)/2:(oh-ih)/2:black,"
                "drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.7,"
                "tile=4x4"
            )
            subprocess.run(
                ["ffmpeg", "-y", "-i", dst, "-vf", vf, "-frames:v", "1", "-q:v", "3", out_jpg],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print(f"  [CONTACT] {os.path.basename(out_jpg)} (dur={dur:.1f}s)", flush=True)
        except Exception as e:
            print(f"  [CONTACT ERR] {name}: {e}", flush=True)
    time.sleep(1.2)
