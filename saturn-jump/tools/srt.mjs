import fs from 'fs';
import path from 'path';

const lines = JSON.parse(fs.readFileSync(path.resolve('vo/lines.json'), 'utf8'));
const timings = [
  [0.25, 7.612],
  [8.45, 16.063],
  [16.85, 22.869],
  [23.65, 31.290],
  [32.10, 39.642],
  [40.45, 46.627],
  [47.45, 53.585],
  [54.40, 61.642]
];

function fmt(sec) {
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = Math.floor(sec % 60);
  const ms = Math.round((sec - Math.floor(sec)) * 1000);
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')},${String(ms).padStart(3, '0')}`;
}

const out = lines.map((l, i) => `${i + 1}\n${fmt(timings[i][0])} --> ${fmt(timings[i][1])}\n${l.text}\n`).join('\n');
fs.writeFileSync(path.resolve('../1.final content/saturn-jump.srt'), out, 'utf8');
console.log('Wrote ../1.final content/saturn-jump.srt');
