/** Deterministic point geometry. Coordinates and time are content-independent. */
export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const mix = (a, b, t) => a + (b - a) * t;
export const smooth = x => { x = clamp(x); return x*x*(3-2*x); };
export const smoother = x => { x = clamp(x); return x*x*x*(x*(x*6-15)+10); };

export function makeLattice(rows = 46, columns = 80) {
  return Array.from({length: rows*columns}, (_, i) => ({
    id: i, u: ((i % columns) + Math.floor(i/columns)*0.47) / columns % 1, v: (Math.floor(i/columns)+0.5)/rows,
    row: Math.floor(i/columns), column: i % columns,
    seed: ((i*2654435761) >>> 0) / 4294967296,
  }));
}

export function shapePoint(name, u, v, time = 0) {
  if (typeof name === 'function') return name(u,v,time);
  const a = TAU*u, b = TAU*v;
  if (name === 'sphere') {
    const y = 1-2*v, r = Math.sqrt(1-y*y);
    const ripple = 1 + 0.018*Math.sin(a*4 + time*0.8)*Math.sin(b*3);
    return [r*Math.cos(a)*ripple, y*ripple, r*Math.sin(a)*ripple];
  }
  if (name === 'torus') {
    const r = 0.77 + 0.28*Math.cos(b);
    return [r*Math.cos(a), 0.28*Math.sin(b), r*Math.sin(a)];
  }
  if (name === 'ribbon') {
    const w = (v-0.5)*0.72, r = 0.88+w*Math.cos(a*1.5);
    return [r*Math.cos(a), w*Math.sin(a*1.5)+0.18*Math.sin(a*2), r*Math.sin(a)];
  }
  if (name === 'wave') {
    const x = (u-0.5)*2.4, z = (v-0.5)*1.8;
    return [x, 0.30*Math.sin(x*3+time*0.5)+0.16*Math.cos(z*4), z];
  }
  if (name === 'cube') {
    const face = Math.min(5, Math.floor(u*6)), s = (u*6-face)*1.7-0.85, q = v*1.7-0.85;
    return [[-.85,s,q],[.85,s,q],[s,-.85,q],[s,.85,q],[s,q,-.85],[s,q,.85]][face];
  }
  throw new Error(`Unknown point shape: ${name}`);
}

export function rotatePoint(p, yaw = 0, pitch = 0, roll = 0) {
  const [x,y,z] = p;
  const xx=x*Math.cos(yaw)+z*Math.sin(yaw), zz=-x*Math.sin(yaw)+z*Math.cos(yaw);
  const yy=y*Math.cos(pitch)-zz*Math.sin(pitch), zzz=y*Math.sin(pitch)+zz*Math.cos(pitch);
  return [xx*Math.cos(roll)-yy*Math.sin(roll), xx*Math.sin(roll)+yy*Math.cos(roll), zzz];
}

export function interpolatePoint(point, from, to, progress, time, turbulence = 0.18) {
  // Stable IDs and a coherent travelling deformation keep the surface legible.
  const a=shapePoint(from,point.u,point.v,time), b=shapePoint(to,point.u,point.v,time);
  if (progress <= 0 || from === to) return a;
  if (progress >= 1) return b;
  const delay = clamp((1-a[1])/2)*0.60;
  const q = smoother((progress-delay)/0.40);
  const envelope=Math.sin(Math.PI*q)*turbulence;
  return a.map((value,k)=>mix(value,b[k],q)+envelope*Math.sin(point.u*TAU*3+point.v*8+time*5+k*1.7));
}

export function drawPointCloud(ctx, lattice, options = {}) {
  const {time=0, from='sphere', to=from, progress=0, x=960, y=445,
    radius=264, yaw=time*0.13, pitch=0.12, roll=-0.08, opacity=1,
    mesh=0.10, pointSize=1.45, turbulence=0.18, dispersion=0, accent=0, streaks=.4} = options;
  if (opacity <= 0) return [];
  const points=lattice.map(p=>{
    let v=interpolatePoint(p,from,to,progress,time,turbulence);
    if (dispersion) {
      const w=smooth((p.u-0.18)/0.55)*dispersion;
      v=[v[0]+w*(1.7+Math.sin(p.v*8)),v[1]+w*Math.sin(p.u*12+p.v*5),v[2]+w*Math.cos(p.v*13)];
    }
    v=rotatePoint(v,yaw,pitch,roll);
    const perspective=4.6/Math.max(0.5,4.6-v[2]);
    const depth=clamp((v[2]+1.05)/2.10);
    let tail=null;
    if(streaks>0 && from!==to && progress>0 && progress<1){
      const h=rotatePoint(interpolatePoint(p,from,to,Math.max(0,progress-.045),time-1/60,turbulence),yaw,pitch,roll);
      const f=4.6/Math.max(.5,4.6-h[2]);tail=[x+h[0]*radius*f,y-h[1]*radius*f];
    }
    return {x:x+v[0]*radius*perspective,y:y-v[1]*radius*perspective,z:v[2],
      r:pointSize*perspective,brightness:clamp(0.04+1.20*Math.pow(depth,1.5)), id:p.id, seed:p.seed,tail};
  });
  ctx.save();
  if(streaks>0){
    ctx.lineWidth=.75;
    for(const p of points){
      if(!p.tail)continue;
      const distance=Math.hypot(p.x-p.tail[0],p.y-p.tail[1]);
      if(distance<1.5||distance>radius*.7)continue;
      ctx.strokeStyle=`rgba(236,240,244,${opacity*p.brightness*streaks})`;
      ctx.beginPath();ctx.moveTo(...p.tail);ctx.lineTo(p.x,p.y);ctx.stroke();
    }
  }
  const cols=lattice.length>1?lattice.findIndex(p=>p.row===1):0;
  if (mesh>0 && cols>0) {
    ctx.lineWidth=0.6;
    for(let i=0;i<points.length-cols;i+=3) {
      const a=points[i];
      if (a.x< -100 || a.x>2020 || a.y< -100 || a.y>1180) continue;
      for (const step of [1,cols,cols+1]) {
        const b=points[i+step]; if (!b) continue;
        if (step===1 && lattice[i].column===cols-1) continue;
        const d=Math.hypot(a.x-b.x,a.y-b.y);
        if(d>radius*.20 || d<1) continue;
        ctx.strokeStyle=`rgba(225,232,238,${opacity*mesh*Math.min(a.brightness,b.brightness)})`;
        ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.stroke();
      }
    }
  }
  // Back-to-front order is deterministic, including equal-depth samples.
  const order=points.slice().sort((a,b)=>a.z-b.z || a.id-b.id);
  for (const p of order) {
    if(p.x< -20||p.x>1940||p.y< -20||p.y>1100) continue;
    const blue=accent>0 && p.x>x+radius*.38 && p.seed<.35;
    ctx.fillStyle=blue?`rgba(116,176,224,${opacity*p.brightness*accent})`:
      `rgba(239,241,244,${opacity*p.brightness})`;
    ctx.beginPath();ctx.arc(p.x,p.y,Math.max(.35,p.r),0,TAU);ctx.fill();
  }
  ctx.restore();
  return points;
}
