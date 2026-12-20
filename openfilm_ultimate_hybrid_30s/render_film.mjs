import { chromium } from 'playwright';
import { spawn } from 'child_process';
import path from 'path';
import fs from 'fs';

const filmUrl = 'file:///' + path.resolve('openfilm_ultimate_hybrid_30s/film.html').replace(/\\/g, '/');
const outMp4 = path.resolve('1.final content/ultimate_hybrid_30s.mp4');
const audioWav = path.resolve('openfilm_ultimate_hybrid_30s/soundtrack.wav');
const previewDir = path.resolve('openfilm_ultimate_hybrid_30s/previews');
fs.mkdirSync(previewDir, { recursive: true });
fs.mkdirSync(path.dirname(outMp4), { recursive: true });

const browser = await chromium.launch({
  channel: 'chrome',
  headless: true,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']
});
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto(filmUrl, { waitUntil: 'networkidle' });

// 1. Capture keyframe previews for all 7 scenes
const keyTimes = [2.0, 6.0, 10.0, 14.5, 19.0, 23.0, 29.2];
for (let i = 0; i < keyTimes.length; i++) {
  await page.evaluate((t) => window.film.frame(t), keyTimes[i]);
  await page.screenshot({ path: path.join(previewDir, `scene_${i + 1}.png`) });
}
console.log('Saved 7 scene previews to', previewDir);

// 2. Render all 900 frames (30s @ 30fps) piped to FFmpeg
const ff = spawn('ffmpeg', [
  '-y',
  '-f', 'image2pipe',
  '-vcodec', 'png',
  '-r', '30',
  '-i', '-',
  '-i', audioWav,
  '-c:v', 'libx264',
  '-pix_fmt', 'yuv420p',
  '-preset', 'medium',
  '-crf', '18',
  '-c:a', 'aac',
  '-b:a', '192k',
  '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
  '-shortest',
  outMp4
], { stdio: ['pipe', 'inherit', 'inherit'] });

const totalFrames = 900;
for (let f = 0; f < totalFrames; f++) {
  const t = f / 30.0;
  await page.evaluate((time) => window.film.frame(time), t);
  const buf = await page.screenshot({ type: 'png' });
  if (!ff.stdin.write(buf)) {
    await new Promise((res) => ff.stdin.once('drain', res));
  }
  if (f % 150 === 0) console.log(`Rendered frame ${f}/${totalFrames}`);
}
ff.stdin.end();
await new Promise((res, rej) => ff.on('close', (code) => code === 0 ? res() : rej(new Error(`FFmpeg exited ${code}`))));
await browser.close();
console.log('DONE:', outMp4);
