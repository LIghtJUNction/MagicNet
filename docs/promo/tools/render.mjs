#!/usr/bin/env node
import { createRequire } from 'node:module';
import { access, mkdir, rename, rm, writeFile } from 'node:fs/promises';
import { dirname, extname, resolve, basename, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawn } from 'node:child_process';
import { once } from 'node:events';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const help = `MagicNet — deterministic promotional film export

Usage:
  npm run render -- --output dist/promo.mp4
  npm run render -- --audio dist/soundtrack.wav --output dist/promo.mp4
  npm run render -- --poster 12 --output dist/poster.png

Options:
  --output PATH       Destination MP4, or PNG for --poster
  --width PIXELS      Canvas width (default 1920)
  --height PIXELS     Canvas height (default 1080)
  --fps NUMBER        Output frame rate (default 60)
  --duration SECONDS  Video length (default 36)
  --poster SECONDS    Export one frame instead of video
  --audio PATH        Optional soundtrack; padded or trimmed to the video
  --font PATH         Register a font file as DejaVu Sans (or set FONT_PATH)
  --force             Replace an existing output file
  --help              Print this help

Requires Node.js >=20 and npm install. Video export also requires FFmpeg.
Install the DejaVu Sans font, or provide --font /absolute/path/font.ttf.
FFMPEG_PATH can select a particular FFmpeg executable.
`;

function parse(argv) {
  const opts = { width: 1920, height: 1080, fps: 60, duration: 36, force: false };
  const values = new Set(['output', 'width', 'height', 'fps', 'duration', 'poster', 'audio', 'font']);
  for (let i = 0; i < argv.length; i++) {
    const flag = argv[i];
    if (flag === '--help' || flag === '-h') return { help: true };
    if (flag === '--force') { opts.force = true; continue; }
    if (!flag.startsWith('--') || !values.has(flag.slice(2))) throw new Error(`Unknown option: ${flag}`);
    const key = flag.slice(2), value = argv[++i];
    if (value === undefined || value.startsWith('--')) throw new Error(`Missing value for ${flag}`);
    opts[key] = ['output', 'audio', 'font'].includes(key) ? value : Number(value);
  }
  for (const key of ['width', 'height']) {
    if (!Number.isInteger(opts[key]) || opts[key] < 64 || opts[key] > 7680) throw new Error(`${key} must be an integer from 64 to 7680.`);
  }
  if (!Number.isInteger(opts.fps) || opts.fps < 1 || opts.fps > 120) throw new Error('fps must be an integer from 1 to 120.');
  if (!Number.isFinite(opts.duration) || opts.duration <= 0 || opts.duration > 600) throw new Error('duration must be greater than zero and at most 600 seconds.');
  if (opts.poster !== undefined && (!Number.isFinite(opts.poster) || opts.poster < 0)) throw new Error('poster time must be a finite, nonnegative number.');
  if (opts.poster === undefined && (opts.width % 2 || opts.height % 2)) throw new Error('H.264 export requires even width and height.');
  if (opts.poster !== undefined && opts.audio) throw new Error('--audio applies only to video export.');
  opts.output = resolve(opts.output || (opts.poster === undefined ? 'dist/magicnet-promo.mp4' : 'dist/poster.png'));
  const expected = opts.poster === undefined ? '.mp4' : '.png';
  if (extname(opts.output).toLowerCase() !== expected) throw new Error(`Output must use the ${expected} extension.`);
  if (opts.audio) opts.audio = resolve(opts.audio);
  if (opts.font || process.env.FONT_PATH) opts.font = resolve(opts.font || process.env.FONT_PATH);
  return opts;
}

async function loadCanvas() {
  const require = createRequire(import.meta.url);
  try { return require('@napi-rs/canvas'); }
  catch (error) {
    // Hosted runtimes may provide the same pinned dependency centrally.
    if (error.code === 'MODULE_NOT_FOUND' && process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES) {
      try { return require(join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES, '@napi-rs/canvas')); }
      catch { /* Preserve the actionable installation message below. */ }
    }
    throw new Error('Canvas dependency is unavailable. Run npm install.', { cause: error });
  }
}

async function exists(path) { try { await access(path); return true; } catch { return false; } }

async function main() {
  const opts = parse(process.argv.slice(2));
  if (opts.help) { process.stdout.write(help); return; }
  if (await exists(opts.output) && !opts.force) throw new Error(`Output already exists: ${opts.output}. Choose another path or use --force.`);
  if (opts.audio && !await exists(opts.audio)) throw new Error(`Audio file does not exist: ${opts.audio}`);
  await mkdir(dirname(opts.output), { recursive: true });
  const temporary = join(dirname(opts.output), `.${basename(opts.output, extname(opts.output))}.part-${process.pid}${extname(opts.output)}`);
  const { createCanvas, GlobalFonts } = await loadCanvas();
  if (opts.font && !GlobalFonts.registerFromPath(opts.font, 'DejaVu Sans')) throw new Error(`Could not load font: ${opts.font}`);
  if (!GlobalFonts.has('DejaVu Sans')) throw new Error('DejaVu Sans is unavailable. Install fonts-dejavu-core (Debian/Ubuntu) or pass --font /absolute/path/font.ttf.');
  const { render } = await import(pathToFileURL(join(root, 'studio', 'film.mjs')).href);
  if (typeof render !== 'function') throw new Error('studio/film.mjs must export render(ctx, seconds, width, height).');
  const canvas = createCanvas(opts.width, opts.height), ctx = canvas.getContext('2d');
  async function frame(t) {
    ctx.reset();
    await render(ctx, t, opts.width, opts.height);
  }
  if (opts.poster !== undefined) {
    try {
      await frame(opts.poster);
      await writeFile(temporary, canvas.toBuffer('image/png'));
      await rename(temporary, opts.output);
      process.stdout.write(`Poster saved: ${opts.output}\n`);
    } finally { await rm(temporary, { force: true }); }
    return;
  }

  const frameCount = Math.max(1, Math.round(opts.duration * opts.fps));
  const actualDuration = frameCount / opts.fps;
  const args = ['-hide_banner', '-loglevel', 'warning', '-y', '-f', 'rawvideo', '-pixel_format', 'rgba',
    '-video_size', `${opts.width}x${opts.height}`, '-framerate', String(opts.fps), '-i', 'pipe:0'];
  if (opts.audio) args.push('-i', opts.audio);
  args.push('-map', '0:v:0', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '4');
  if (opts.audio) args.push('-map', '1:a:0', '-af', 'apad', '-c:a', 'aac', '-b:a', '192k');
  else args.push('-an');
  args.push('-t', String(actualDuration), '-movflags', '+faststart', temporary);
  const encoder = spawn(process.env.FFMPEG_PATH || 'ffmpeg', args, { stdio: ['pipe', 'ignore', 'pipe'] });
  let encoderLog = '', encoderError = null, exitResult = null;
  encoder.stderr.on('data', chunk => { encoderLog = (encoderLog + chunk.toString()).slice(-8192); });
  encoder.stdin.on('error', error => { encoderError = error; });
  const ended = new Promise(resolveExit => {
    encoder.once('error', error => { encoderError = error; exitResult = { code: null, signal: null }; resolveExit(exitResult); });
    encoder.once('close', (code, signal) => { exitResult = { code, signal }; resolveExit(exitResult); });
  });
  const started = Date.now();
  try {
    for (let i = 0; i < frameCount; i++) {
      if (encoderError || exitResult) throw new Error('FFmpeg stopped before all frames were rendered.');
      await frame(i / opts.fps);
      if (!encoder.stdin.write(canvas.data())) {
        await Promise.race([once(encoder.stdin, 'drain'), ended]);
        if (encoderError || exitResult) throw new Error('FFmpeg stopped while receiving frames.');
      }
      if (i === 0 || (i + 1) % (opts.fps * 2) === 0 || i + 1 === frameCount) {
        process.stdout.write(`Rendered ${i + 1}/${frameCount} frames (${((i + 1) / opts.fps).toFixed(1)}s)\n`);
      }
    }
    encoder.stdin.end();
    const result = await ended;
    if (result.code !== 0 || encoderError) throw new Error(`FFmpeg exited with ${result.code ?? result.signal ?? 'an error'}.`);
    await rename(temporary, opts.output);
    process.stdout.write(`Saved ${opts.output}\n${opts.width}×${opts.height}, ${opts.fps} fps, ${actualDuration.toFixed(3)}s; export took ${((Date.now() - started) / 1000).toFixed(1)}s.\n`);
  } catch (error) {
    encoder.stdin.destroy();
    if (!exitResult) encoder.kill('SIGTERM');
    await ended;
    throw new Error(`${error.message}${encoderError ? ` ${encoderError.message}` : ''}${encoderLog ? `\n${encoderLog.trim()}` : ''}`, { cause: error });
  } finally { await rm(temporary, { force: true }); }
}

main().catch(error => { process.stderr.write(`Render failed: ${error.message}\n`); process.exitCode = 1; });
