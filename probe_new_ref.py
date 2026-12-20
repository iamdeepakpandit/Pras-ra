import subprocess, os

vid = r'C:/Users/c-deepak.sharma/.gemini/antigravity/brain/3759684c-fdf0-4dc2-b3c3-1242e27e3e2f/.user_uploaded/media_1795780512643_b4dcb5ca.mp4'
probe_cmd = f'ffprobe -v error -show_entries stream=width,height,duration,r_frame_rate,codec_name -of default=noprint_wrappers=1 "{vid}"'
res = subprocess.run(probe_cmd, shell=True, capture_output=True, text=True)
print('New reference video info:\n' + res.stdout)

os.makedirs('reference_falling_astronaut', exist_ok=True)
cmd = f'ffmpeg -y -i "{vid}" -vf fps=1 -q:v 2 reference_falling_astronaut/frame_%02d.jpg'
subprocess.run(cmd, shell=True, check=True)
print('Extracted frames to reference_falling_astronaut')
