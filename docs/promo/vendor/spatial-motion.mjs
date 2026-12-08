/** Affine 2.5D planes and perspective card fields, usable with any Canvas2D. */
const TAU=Math.PI*2;
const clamp=x=>Math.max(0,Math.min(1,x));
export function roundedRect(ctx,x,y,w,h,r=10,fill='#202020',stroke='rgba(255,255,255,.17)') {
  ctx.beginPath();ctx.roundRect(x,y,w,h,r);
  if(fill){ctx.fillStyle=fill;ctx.fill();}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke();}
}
export function planeMatrix({x=960,y=540,scale=1,tilt=1.02,roll=-.24}={}) {
  return [Math.cos(roll)*scale,Math.sin(roll)*scale,-Math.sin(roll)*Math.cos(tilt)*scale,
    Math.cos(roll)*Math.cos(tilt)*scale,x,y];
}
export function planePoint(matrix,x,y) {return [matrix[0]*x+matrix[2]*y+matrix[4],matrix[1]*x+matrix[3]*y+matrix[5]];}
export function drawPlane(ctx,options,drawContent) {
  const matrix=planeMatrix(options);
  ctx.save();ctx.transform(...matrix);drawContent(ctx);ctx.restore();return matrix;
}
export function drawConnector(ctx,a,b,{progress=1,pulse=0,opacity=1,accent=false}={}) {
  const p=clamp(progress), end=[a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p];
  ctx.save();ctx.globalAlpha*=opacity;
  ctx.strokeStyle='rgba(216,224,230,.43)';ctx.lineWidth=1;
  ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...end);ctx.stroke();
  if(p>.99){
    const q=((pulse%1)+1)%1;
    ctx.fillStyle=accent?'#80b8dd':'#e3e6e9';ctx.beginPath();
    ctx.arc(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q,2.6,0,TAU);ctx.fill();
  }ctx.restore();
}
export function drawCardField(ctx,time,{opacity=1,travel=0,rows=13,columns=31}={}) {
  ctx.save();ctx.globalAlpha*=opacity;
  const cards=[];
  for(let row=0;row<rows;row++)for(let col=0;col<columns;col++){
    const angle=(col-(columns-1)/2)*.088+Math.sin(time*.1)*.065;
    const radius=5.8;
    const xx=Math.sin(angle)*radius;
    const zz=Math.cos(angle)*radius+1.0-travel;
    const yy=(row-(rows-1)/2)*.42;
    if(zz<.5)continue;
    const s=1100/zz;
    cards.push({x:960+xx*s,y:470+yy*s,w:s*.48*Math.max(.2,Math.cos(angle)),h:s*.285,z:zz,row,col});
  }
  cards.sort((a,b)=>b.z-a.z);
  for(const c of cards){
    if(c.x+c.w<0||c.x-c.w>1920||c.y+c.h<0||c.y-c.h>1080)continue;
    const edge=clamp(1-Math.abs(c.y-470)/640);
    ctx.save();ctx.translate(c.x,c.y);ctx.rotate((c.col-(columns-1)/2)*-.009);
    ctx.globalAlpha*=.28+.72*edge;
    roundedRect(ctx,-c.w/2,-c.h/2,c.w,c.h,Math.max(2,c.w*.035),'#2b2b2b','rgba(224,231,235,.19)');
    const variant=(c.col+c.row*3)%4;
    if(variant===0){
      for(let k=0;k<26;k++){
        const a=k/26*TAU;
        ctx.fillStyle=`rgba(231,236,240,${.42+.5*(Math.sin(a)+1)/2})`;
        ctx.fillRect(Math.cos(a)*c.h*.26,Math.sin(a)*c.h*.26,1.7,1.7);
      }
    } else if(variant===1){
      for(let k=0;k<5;k++){
        ctx.fillStyle=`rgba(218,222,228,${.55+k*.035})`;
        ctx.fillRect(-c.w*.32,-c.h*.30+k*c.h*.13,c.w*(.26+((k*7+c.col)%5)*.08),c.h*.025);
      }
    } else if(variant===2){
      ctx.strokeStyle='rgba(224,231,235,.68)';ctx.lineWidth=1.4;
      for(let k=0;k<3;k++){
        ctx.beginPath();ctx.moveTo(-c.w*.3,-c.h*.15+k*c.h*.12);ctx.lineTo(0,-c.h*.28+k*c.h*.12);
        ctx.lineTo(c.w*.3,-c.h*.05+k*c.h*.12);ctx.stroke();
      }
    } else {
      ctx.strokeStyle='rgba(224,231,235,.72)';ctx.lineWidth=1.4;ctx.beginPath();
      for(let k=0;k<30;k++){
        const xx=(k/29-.5)*c.w*.72, yy=Math.sin(k/29*TAU+time*.5)*c.h*.18;
        k?ctx.lineTo(xx,yy):ctx.moveTo(xx,yy);
      }ctx.stroke();
    }
    ctx.fillStyle='rgba(224,231,235,.44)';
    ctx.fillRect(-c.w*.34,c.h*.35,c.w*.42,Math.max(.7,c.h*.018));
    ctx.fillRect(-c.w*.34,c.h*.42,c.w*.25,Math.max(.7,c.h*.012));
    ctx.restore();
  }ctx.restore();
}
