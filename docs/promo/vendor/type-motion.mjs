/** Pure time-based typography: no wall-clock or accumulated animation state. */
const clamp = x => Math.max(0,Math.min(1,x));
const ease = x => {x=clamp(x);return 1-Math.pow(1-x,3);};
export function revealState(time, {start=0,end=Infinity,enter=.42,exit=.28,offset=14,blur=9,blurFraction=.70}={}) {
  const u=(time-start)/Math.max(1e-6,enter), a=ease(u), b=ease((time-(end-exit))/Math.max(1e-6,exit));
  return {opacity:ease(u/.85)*(1-b), y:(1-a)*offset-b*offset*.4,
    blur:(1-ease(u/Math.max(.01,blurFraction))+b)*blur};
}
export function drawText(ctx, text, x, y, time, options={}) {
  const {size=44,weight=400,color='#f1f1f1',align='center',family='"DejaVu Sans", Arial, sans-serif',opacity=1,
    letterSpacing=0,...timing}=options;
  const state=revealState(time,timing);
  if(state.opacity*opacity<.002)return;
  ctx.save();ctx.globalAlpha*=state.opacity*opacity;
  ctx.font=`${weight} ${size}px ${family}`;ctx.fillStyle=color;ctx.textAlign=align;ctx.textBaseline='middle';
  if('letterSpacing' in ctx)ctx.letterSpacing=`${letterSpacing}px`;
  if(state.blur>.15)ctx.filter=`blur(${state.blur.toFixed(2)}px)`;
  ctx.fillText(text,x,y+state.y);ctx.restore();
}
export function drawWords(ctx, text, x, y, time, options={}) {
  const {size=44,weight=400,stagger=.07,start=0,family='"DejaVu Sans", Arial, sans-serif',...rest}=options;
  ctx.save();ctx.font=`${weight} ${size}px ${family}`;
  const words=text.split(' '), space=ctx.measureText(' ').width;
  const widths=words.map(word=>ctx.measureText(word).width);
  let left=x-(widths.reduce((a,b)=>a+b,0)+space*(words.length-1))/2;
  words.forEach((word,i)=>{
    drawText(ctx,word,left,y,time,{...rest,size,weight,family,align:'left',start:start+i*stagger});
    left+=widths[i]+space;
  });ctx.restore();
}
