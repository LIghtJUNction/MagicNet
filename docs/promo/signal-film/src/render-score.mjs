#!/usr/bin/env node
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const voices = new Set(['sine', 'triangle', 'pluck', 'bell', 'noise', 'kick']);
const clamp = value => Math.max(0, Math.min(1, value));
const smooth = value => { const x = clamp(value); return x * x * (3 - 2 * x); };
const amplitude = db => 10 ** (db / 20);
const level = value => value > 0 ? 20 * Math.log10(value) : null;
const object = value => value && typeof value === 'object' && !Array.isArray(value);
const finite = (value, label, low, high) => {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < low || value > high) {
    throw new Error(`${label} must be finite in [${low}, ${high}].`);
  }
  return value;
};
const text = (value, label) => {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`${label} must be a nonempty string.`);
  return value;
};

export function compileScore(input, plan) {
  if (!object(input)) throw new Error('Score must be an object.');
  const duration = finite(input.duration, 'duration', Number.MIN_VALUE, 600);
  const sampleRate = finite(input.sampleRate ?? 48000, 'sampleRate', 8000, 96000);
  if (!Number.isInteger(sampleRate)) throw new Error('sampleRate must be an integer.');
  const length = Math.round(duration * sampleRate);
  if (length < 2) throw new Error('Score must contain at least two samples.');
  if (plan !== undefined) {
    if (!object(plan) || !object(plan.video) || !Array.isArray(plan.events)) throw new Error('Plan requires video and events.');
    if (!['required', 'optional', 'forbidden'].includes(plan.video.audio)) throw new Error('Plan video.audio is invalid.');
    if (plan.video.audio === 'forbidden') throw new Error('Plan forbids audio.');
    finite(plan.video.duration, 'plan duration', Number.MIN_VALUE, 600);
    if (Math.abs(plan.video.duration - duration) > 1e-8) throw new Error('Score and plan durations disagree.');
    if (input.events !== undefined) throw new Error('Omit score.events when a shared plan supplies events.');
  }
  const peakDb = finite(input.peakDb ?? -3, 'peakDb', -24, -1);
  const seed = input.seed ?? 1;
  if (!Number.isSafeInteger(seed)) throw new Error('seed must be a safe integer.');
  const fadeIn = finite(input.fadeIn ?? Math.min(.02, duration / 4), 'fadeIn', 0, duration);
  const fadeOut = finite(input.fadeOut ?? Math.min(.12, duration / 4), 'fadeOut', 0, duration);
  if (fadeIn + fadeOut > duration) throw new Error('Edge fades overlap the entire score.');
  const tempoBpm = input.tempoBpm === undefined ? null : finite(input.tempoBpm, 'tempoBpm', Number.MIN_VALUE, 1000);
  const beatOffset = finite(input.beatOffset ?? 0, 'beatOffset', 0, duration);
  const rawEvents = plan?.events ?? input.events ?? [];
  if (!Array.isArray(rawEvents)) throw new Error('events must be an array.');
  const events = new Map();
  for (const event of rawEvents) {
    if (!object(event)) throw new Error('Each event must be an object.');
    text(event.id, 'event.id');
    if (events.has(event.id)) throw new Error(`Duplicate event: ${event.id}`);
    events.set(event.id, finite(event.at, `event ${event.id} time`, 0, duration));
  }
  if (!Array.isArray(input.cues) || !input.cues.length) throw new Error('cues must contain authored notes or effects.');
  const ids = new Set();
  const cues = input.cues.map(cue => {
    if (!object(cue)) throw new Error('Each cue must be an object.');
    text(cue.id, 'cue.id');
    if (ids.has(cue.id)) throw new Error(`Duplicate cue: ${cue.id}`);
    ids.add(cue.id);
    if (!['music', 'sfx'].includes(cue.stem)) throw new Error(`${cue.id}: stem must be music or sfx.`);
    if (!voices.has(cue.voice)) throw new Error(`${cue.id}: unknown voice.`);
    if (['at', 'beat', 'event'].filter(key => cue[key] !== undefined).length !== 1) throw new Error(`${cue.id}: choose exactly one onset.`);
    if (cue.offset !== undefined && cue.event === undefined) throw new Error(`${cue.id}: offset needs an event.`);
    let at;
    if (cue.event !== undefined) {
      if (!events.has(cue.event)) throw new Error(`${cue.id}: unknown event ${cue.event}.`);
      at = events.get(cue.event) + finite(cue.offset ?? 0, `${cue.id} offset`, -duration, duration);
    } else if (cue.beat !== undefined) {
      if (!tempoBpm) throw new Error(`${cue.id}: beat onset needs tempoBpm.`);
      at = beatOffset + finite(cue.beat, `${cue.id} beat`, 0, Infinity) * 60 / tempoBpm;
    } else at = cue.at;
    finite(at, `${cue.id} onset`, 0, duration);
    const span = finite(cue.duration, `${cue.id} duration`, 1 / sampleRate, duration);
    if (at + span > duration + 1e-8) throw new Error(`${cue.id}: tail exceeds score duration.`);
    const attack = finite(cue.attack ?? Math.min(.01, span / 4), `${cue.id} attack`, 0, span);
    const release = finite(cue.release ?? Math.min(.12, span / 4), `${cue.id} release`, 0, span);
    if (attack + release > span + 1e-8) throw new Error(`${cue.id}: attack and release exceed duration.`);
    const notes = cue.notes ?? [];
    if (!Array.isArray(notes) || notes.length > 16 || (cue.voice !== 'noise' && !notes.length)) throw new Error(`${cue.id}: pitched voices need 1–16 explicit notes.`);
    const frequencies = notes.map(note => {
      finite(note, `${cue.id} MIDI note`, 0, 127);
      const f = 440 * 2 ** ((note - 69) / 12);
      if (f >= sampleRate / 2) throw new Error(`${cue.id}: pitch exceeds Nyquist.`);
      return f;
    });
    return {
      ...cue, at, duration: span, attack, release, notes: [...notes], frequencies,
      gainDb: finite(cue.gainDb, `${cue.id} gainDb`, -96, 0),
      pan: finite(cue.pan ?? 0, `${cue.id} pan`, -1, 1),
      decay: finite(cue.decay ?? Math.max(.02, span / 3), `${cue.id} decay`, Number.MIN_VALUE, 600),
      cutoffHz: finite(cue.cutoffHz ?? Math.min(2000, sampleRate * .4), `${cue.id} cutoffHz`, 1, sampleRate / 2 - 1),
    };
  });
  const rawWindows = input.voiceWindows ?? [];
  if (!Array.isArray(rawWindows)) throw new Error('voiceWindows must be an array.');
  const voiceWindows = rawWindows.map(window => {
    if (!object(window)) throw new Error('Each voice window must be an object.');
    const start = finite(window.start, 'voice start', 0, duration), end = finite(window.end, 'voice end', 0, duration);
    if (end <= start) throw new Error('Voice window end must follow start.');
    return { start, end, duckDb: finite(window.duckDb ?? -10, 'duckDb', -48, 0),
      attack: finite(window.attack ?? .08, 'duck attack', 0, duration),
      release: finite(window.release ?? .2, 'duck release', 0, duration) };
  });
  return { duration, sampleRate, length, peakDb, seed, fadeIn, fadeOut, tempoBpm, beatOffset, cues, voiceWindows };
}

export function duckGainAt(time, windows) {
  let db = 0;
  for (const w of windows) {
    const enter = w.attack > 0 ? smooth((time - w.start + w.attack) / w.attack) : Number(time >= w.start);
    const leave = w.release > 0 ? smooth((w.end + w.release - time) / w.release) : Number(time < w.end);
    db = Math.min(db, w.duckDb * enter * leave);
  }
  return amplitude(db);
}

function rng(seed) {
  let state = seed >>> 0 || 1;
  return () => { state ^= state << 13; state ^= state >>> 17; state ^= state << 5; return (state >>> 0) / 2147483648 - 1; };
}
function seedFor(seed, id) { for (const ch of id) seed = Math.imul(seed ^ ch.charCodeAt(0), 16777619); return seed; }
function oscillator(voice, frequency, t, decay, nyquist) {
  const phase = 2 * Math.PI * frequency * t;
  if (voice === 'sine') return Math.sin(phase);
  if (voice === 'triangle') {
    let value = 0;
    for (let n = 1; n <= 15 && n * frequency < nyquist; n += 2) value += ((n % 4 === 1) ? 1 : -1) * Math.sin(n * phase) / (n * n);
    return value * 8 / Math.PI ** 2;
  }
  if (voice === 'pluck') return Math.sin(phase) * Math.exp(-t / decay);
  if (voice === 'kick') {
    const tau = .045;
    return Math.sin(2 * Math.PI * frequency * (.35 * t + .65 * tau * (1 - Math.exp(-t / tau)))) * Math.exp(-t / decay);
  }
  let value = 0;
  for (const [ratio, gain, speed] of [[1, .7, 1], [2.71, .22, 2], [4.13, .08, 3]]) {
    if (ratio * frequency < nyquist) value += gain * Math.sin(phase * ratio) * Math.exp(-t * speed / decay);
  }
  return value;
}

function stats(channels) {
  let peak = 0, energy = 0, first = null, last = null;
  for (let i = 0; i < channels[0].length; i++) {
    let nonzero = false;
    for (const channel of channels) {
      const pcm = Math.round(Math.max(-1, Math.min(1, channel[i])) * 32767), v = pcm / 32768;
      peak = Math.max(peak, Math.abs(v)); energy += v * v; nonzero ||= pcm !== 0;
    }
    if (nonzero) { first ??= i; last = i; }
  }
  return { samplePeakDb: level(peak), rmsDb: level(Math.sqrt(energy / (channels.length * channels[0].length))), firstNonSilentSample: first, lastNonSilentSample: last };
}

export function renderScore(input, plan) {
  const score = compileScore(input, plan);
  const stems = Object.fromEntries(['music', 'sfx'].map(key => [key, [new Float32Array(score.length), new Float32Array(score.length)]]));
  for (const cue of score.cues) {
    const channels = stems[cue.stem], first = Math.round(cue.at * score.sampleRate), count = Math.round(cue.duration * score.sampleRate);
    const attack = Math.max(1, cue.attack * score.sampleRate), release = Math.max(1, cue.release * score.sampleRate);
    const gains = [Math.cos((cue.pan + 1) * Math.PI / 4), Math.sin((cue.pan + 1) * Math.PI / 4)].map(g => g * amplitude(cue.gainDb));
    const random = rng(seedFor(score.seed, cue.id));
    const alpha = 1 - Math.exp(-2 * Math.PI * cue.cutoffHz / score.sampleRate);
    let filtered = 0;
    for (let i = 0; i < count && first + i < score.length; i++) {
      const t = i / score.sampleRate, env = smooth(i / attack) * smooth((count - 1 - i) / release);
      let wave = 0;
      if (cue.voice === 'noise') { filtered += alpha * (random() - filtered); wave = filtered; }
      else for (const f of cue.frequencies) wave += oscillator(cue.voice, f, t, cue.decay, score.sampleRate / 2) / cue.frequencies.length;
      for (let c = 0; c < 2; c++) channels[c][first + i] += wave * env * gains[c];
    }
  }
  let peak = 0;
  for (let i = 0; i < score.length; i++) {
    const time = i / score.sampleRate;
    const fade = smooth(i / Math.max(1, score.fadeIn * score.sampleRate)) * smooth((score.length - 1 - i) / Math.max(1, score.fadeOut * score.sampleRate));
    const duck = duckGainAt(time, score.voiceWindows);
    for (let c = 0; c < 2; c++) {
      stems.music[c][i] *= fade;
      stems.sfx[c][i] *= fade;
      // This bound covers every duck gain in [0,1], including destructive
      // interference. Voice windows therefore never change the effects gain.
      peak = Math.max(peak, Math.abs(stems.music[c][i]), Math.abs(stems.sfx[c][i]), Math.abs(stems.music[c][i] + stems.sfx[c][i]));
      stems.music[c][i] *= duck;
    }
  }
  const pcmCeiling = Math.floor(amplitude(score.peakDb) * 32768) / 32767;
  const gain = Math.min(1, pcmCeiling / (peak || 1));
  const mix = [new Float32Array(score.length), new Float32Array(score.length)];
  for (let i = 0; i < score.length; i++) for (let c = 0; c < 2; c++) {
    stems.music[c][i] *= gain; stems.sfx[c][i] *= gain;
    mix[c][i] = stems.music[c][i] + stems.sfx[c][i];
  }
  return { score, stems, mix, report: {
    duration: score.length / score.sampleRate, sampleRate: score.sampleRate, channels: 2, attenuationDb: level(gain),
    peakBasis: 'unducked-mix-and-stems', metricDomain: 'decoded-pcm16', mix: stats(mix), stems: Object.fromEntries(Object.entries(stems).map(([key, channels]) => [key, stats(channels)])),
    cues: score.cues.map(c => ({ id: c.id, stem: c.stem, at: c.at, duration: c.duration, event: c.event ?? null })),
    listeningReview: 'pending', loudnessReview: 'measure the encoded complete mix with an R128/true-peak meter',
  } };
}

export function encodeWave(channels, rate) {
  const count = channels[0].length;
  const bytes = Buffer.alloc(44 + count * 4);
  bytes.write('RIFF', 0); bytes.writeUInt32LE(bytes.length - 8, 4); bytes.write('WAVEfmt ', 8);
  bytes.writeUInt32LE(16, 16); bytes.writeUInt16LE(1, 20); bytes.writeUInt16LE(2, 22);
  bytes.writeUInt32LE(rate, 24); bytes.writeUInt32LE(rate * 4, 28); bytes.writeUInt16LE(4, 32); bytes.writeUInt16LE(16, 34);
  bytes.write('data', 36); bytes.writeUInt32LE(count * 4, 40);
  for (let i = 0; i < count; i++) for (let c = 0; c < 2; c++) bytes.writeInt16LE(Math.round(Math.max(-1, Math.min(1, channels[c][i])) * 32767), 44 + (i * 2 + c) * 2);
  return bytes;
}

export async function writeScore(input, prefix, plan) {
  const result = renderScore(input, plan);
  prefix = resolve(prefix);
  await mkdir(dirname(prefix), { recursive: true });
  for (const [name, channels] of [...Object.entries(result.stems), ['mix', result.mix]]) {
    await writeFile(`${prefix}.${name}.wav`, encodeWave(channels, result.score.sampleRate));
  }
  await writeFile(`${prefix}.report.json`, JSON.stringify(result.report, null, 2) + '\n');
  return result.report;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const args = process.argv.slice(2);
    if (args.length !== 2 && !(args.length === 4 && args[2] === '--plan')) throw new Error('Usage: node render-score.mjs SCORE.json OUTPUT_PREFIX [--plan PLAN.json]');
    const input = JSON.parse(await readFile(resolve(args[0]), 'utf8'));
    const plan = args.length === 4 ? JSON.parse(await readFile(resolve(args[3]), 'utf8')) : undefined;
    console.log(JSON.stringify(await writeScore(input, args[1], plan), null, 2));
  } catch (error) { console.error(`Score failed: ${error.message}`); process.exitCode = 1; }
}
