import subprocess, os

video_path = r'C:/Users/c-deepak.sharma/.gemini/antigravity/brain/3759684c-fdf0-4dc2-b3c3-1242e27e3e2f/.user_uploaded/media_1795778386760_05dbb61d.mp4'
probe_cmd = f'ffprobe -v error -show_entries stream=width,height,duration,r_frame_rate,codec_name -of default=noprint_wrappers=1 "{video_path}"'
res = subprocess.run(probe_cmd, shell=True, capture_output=True, text=True)
print('Reference video info:\n' + res.stdout)

os.makedirs('reference_blackhole', exist_ok=True)
dur = 10.0
for line in res.stdout.splitlines():
    if line.startswith('duration='):
        try:
            dur = float(line.split('=')[1])
            break
        except:
            pass

print(f'Duration: {dur}s, extracting frames...')
for i, f_ratio in enumerate([0.1, 0.3, 0.5, 0.7, 0.9]):
    t = dur * f_ratio
    out_f = f'reference_blackhole/frame_{i+1}.jpg'
    cmd = f'ffmpeg -y -ss {t} -i "{video_path}" -vframes 1 -q:v 2 "{out_f}"'
    subprocess.run(cmd, shell=True, check=True)
    print(f'Extracted {out_f} at {t:.2f}s')
