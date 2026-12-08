#!/usr/bin/env node
/** Original, deterministic ambient score. No samples, models, or downloaded audio. */
import {writeFile,mkdir} from 'node:fs/promises';
import {dirname,resolve} from 'node:path';
const output=resolve(process.argv[2]||'dist/soundtrack.wav');
const rate=48000,duration=36,frames=rate*duration,TAU=Math.PI*2;
const data=Buffer.alloc(frames*4),clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
const chords=[[146.832,174.614,220.000,293.665],[130.813,174.614,220,261.626],
  [130.813,164.814,195.998,261.626],[110,146.832,174.614,220]];
const notes=[293.665,440,349.228,523.251,440,349.228,261.626,391.995];
const cues=[1.25,5.0,7.7,11.2,17.05,18.7,20.2,22.0,24.1,25.3,29.4,31.65];
let seed=971,noiseLow=0,peak=0,sum=0;
for(let i=0;i<frames;i++){
  const t=i/rate;
  seed=(Math.imul(seed,1664525)+1013904223)>>>0;
  const noise=seed/4294967296*2-1;noiseLow+=.018*(noise-noiseLow);
  const section=Math.floor(t/8),q=ease((t%8)/1.8),current=chords[section%4],last=chords[(section+3)%4];
  let padL=0,padR=0;
  for(let k=0;k<4;k++){
    const f=current[k],f0=last[k],weight=.020/(1+k*.3);
    padL+=(Math.sin(TAU*f*t)+.23*Math.sin(TAU*f*2*t))*(q)*weight;
    padL+=(Math.sin(TAU*f0*t)+.23*Math.sin(TAU*f0*2*t))*(1-q)*weight;
    padR+=(Math.sin(TAU*(f+.13)*t)+.23*Math.sin(TAU*(f*2+.09)*t))*(q)*weight;
    padR+=(Math.sin(TAU*(f0+.13)*t)+.23*Math.sin(TAU*(f0*2+.09)*t))*(1-q)*weight;
  }
  const step=Math.floor(t/.75),age=t-step*.75,f=notes[step%notes.length];
  const pluck=.024*Math.exp(-age*8)*ease(age/.015)*(Math.sin(TAU*f*age)+.22*Math.sin(TAU*f*3*age));
  const low=.018*Math.sin(TAU*55*t)*(.8+.2*Math.sin(TAU*.06*t));
  let sweep=0;
  for(const cue of cues){const z=(t-cue)/.45;if(z>-.8&&z<1.6)sweep+=Math.exp(-z*z*4)*.14*(noise-noiseLow);}
  const fade=ease(t/1.4)*(1-ease((t-34.2)/1.8));
  const l=(padL+pluck+low+sweep)*fade, r=(padR+pluck*.88+low+sweep*.92)*fade;
  peak=Math.max(peak,Math.abs(l),Math.abs(r));sum+=l*l+r*r;
  data.writeInt16LE(Math.max(-32768,Math.min(32767,Math.round(l*32767))),i*4);
  data.writeInt16LE(Math.max(-32768,Math.min(32767,Math.round(r*32767))),i*4+2);
}
const header=Buffer.alloc(44);header.write('RIFF');header.writeUInt32LE(36+data.length,4);header.write('WAVE',8);
header.write('fmt ',12);header.writeUInt32LE(16,16);header.writeUInt16LE(1,20);header.writeUInt16LE(2,22);
header.writeUInt32LE(rate,24);header.writeUInt32LE(rate*4,28);header.writeUInt16LE(4,32);header.writeUInt16LE(16,34);
header.write('data',36);header.writeUInt32LE(data.length,40);
await mkdir(dirname(output),{recursive:true});await writeFile(output,Buffer.concat([header,data]));
console.log(JSON.stringify({output,duration,sampleRate:rate,channels:2,peakDb:20*Math.log10(peak),rmsDb:20*Math.log10(Math.sqrt(sum/(2*frames)))},null,2));
