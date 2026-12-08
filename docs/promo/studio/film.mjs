import {makeLattice,drawPointCloud,smooth,smoother,mix,clamp,TAU} from '../vendor/point-cloud.mjs';
import {drawText,drawWords} from '../vendor/type-motion.mjs';
import {roundedRect,drawPlane,planeMatrix,planePoint,drawConnector,drawCardField} from '../vendor/spatial-motion.mjs';

export const DURATION=36;
const lattice=makeLattice(36,60);
const phase=(t,a,b)=>smoother((t-a)/(b-a));
const gate=(t,a,b,fade=.35)=>smooth((t-a)/fade)*(1-smooth((t-(b-fade))/fade));
const caption=(ctx,text,t,a,b,options={})=>drawWords(ctx,text,960,960,t,{start:a,end:b,size:44,stagger:.055,...options});

// Product-specific copy and geometry; generic motion helpers live in vendor/.
function monogram(u,v){
  const path=[[-.84,-.75],[-.84,.75],[0,-.12],[.84,.75],[.84,-.75]];
  const segment=Math.min(3,Math.floor(u*4)),f=u*4-segment,angle=TAU*v;
  const dx=path[segment+1][0]-path[segment][0],dy=path[segment+1][1]-path[segment][1],length=Math.hypot(dx,dy);
  return [mix(path[segment][0],path[segment+1][0],f)-dy/length*.10*Math.cos(angle),
    mix(path[segment][1],path[segment+1][1],f)+dx/length*.10*Math.cos(angle),.10*Math.sin(angle)];
}

function background(ctx,t){
  ctx.fillStyle='#171717';ctx.fillRect(0,0,1920,1080);
  const g=ctx.createRadialGradient(960,450,50,960,500,1080);
  g.addColorStop(0,'rgba(28,28,28,.35)');g.addColorStop(1,'rgba(5,5,5,.30)');
  ctx.fillStyle=g;ctx.fillRect(0,0,1920,1080);
}

function intro(ctx,t){
  const contract=phase(t,1.25,2.85);
  drawPointCloud(ctx,lattice,{time:t,from:'ribbon',to:'sphere',progress:contract,
    radius:mix(1110,267,contract),x:960,y:mix(540,450,contract),
    yaw:t*.14,pitch:mix(.4,.12,contract),mesh:mix(.01,.10,contract),
    opacity:mix(.22,1,contract),pointSize:mix(.65,1.45,contract),turbulence:.25});
  drawText(ctx,'Your network. Your rules.',960,535,t,{start:.05,end:1.9,enter:.3,size:56,blur:10});
  drawText(ctx,'MagicNet',960,797,t,{start:2.65,end:5.0,size:100,weight:400,blur:10});
  drawText(ctx,'Transparent networking for rooted Android.',960,876,t,{start:3.2,end:5.0,enter:.25,size:29,color:'#909497',blur:7});
}

function toolkit(ctx,t){
  const move=phase(t,5.0,5.7), dive=phase(t,7.65,8.72);
  drawPointCloud(ctx,lattice,{time:t,x:mix(mix(960,590,move),960,dive),y:mix(450,470,dive),radius:mix(267,220,move)*(1+dive*6.7),
    yaw:t*.14,pitch:.12,mesh:mix(.10,.18,move)+dive*.2,pointSize:1.45+dive*1.2,opacity:1-phase(t,8.28,8.75)});
  const labels=[['01','Subscriptions','Feeds'],['02','Routing policies','Rules'],['03','Network control','DNS']];
  labels.forEach((row,i)=>{
    const a=gate(t,5.45+i*.18,8.05,.3);
    if(a<.01)return;
    ctx.save();ctx.globalAlpha=a;
    const y=320+i*112,slide=(1-phase(t,5.45+i*.18,5.95+i*.18))*40;
    roundedRect(ctx,1000+slide,y,600,84,13,'#202020','rgba(220,225,230,.12)');
    drawText(ctx,row[0],1032+slide,y+42,t,{start:0,size:20,align:'left',color:'#73797f',blur:0});
    drawText(ctx,row[1],1100+slide,y+42,t,{start:0,size:29,align:'left',blur:0});
    drawText(ctx,row[2],1570+slide,y+42,t,{start:0,size:20,align:'right',color:'#8e969d',blur:0});ctx.restore();
  });
  caption(ctx,'Subscriptions. Routing. Control.',t,5.65,8.0);
}

function gallery(ctx,t){
  const arrive=phase(t,8.12,8.85),leave=phase(t,11.1,11.8);
  ctx.save();ctx.globalAlpha=arrive*(1-leave);
  const zoom=1+Math.pow(1-arrive,2)*1.8;
  ctx.translate(960,470);ctx.scale(zoom,zoom);ctx.translate(-960,-470);
  drawCardField(ctx,t,{travel:mix(.9,2.3,phase(t,8.3,11.6))});
  ctx.restore();
  caption(ctx,'Every app. The route you choose.',t,8.9,11.25);
}

function layerScene(ctx,t){
  const a=gate(t,11.2,17.3,.5);
  if(a<.002)return;
  ctx.save();ctx.globalAlpha=a;
  const setup=phase(t,11.2,12.35),pull=phase(t,16.3,17.35);
  const sc=mix(1.30,1.03,setup)*(1-pull*.23), roll=mix(-.12,-.23,setup);
  const positions=[620,440,260];
  // Rear planes are drawn first; connectors sit between layers.
  const matrices=positions.map(y=>planeMatrix({x:960,y:y+70,scale:sc,tilt:1.03,roll}));
  const groups=[['ANDROID','Apps','Domains','Wi-Fi'],['CONTROL','Rules','DNS','Nodes'],['RUNTIME','TUN','eBPF','sing-box']];
  for(let layer=0;layer<3;layer++){
    const appear=phase(t,11.35+layer*.2,12.05+layer*.2);
    ctx.save();ctx.globalAlpha*=appear;
    drawPlane(ctx,{x:960,y:positions[layer]+70+(1-appear)*80,scale:sc,tilt:1.03,roll},c=>{
      roundedRect(c,-470,-210,940,420,19,layer===1?'#1b1c1d':'#1c1c1c','rgba(227,233,238,.23)');
      c.font='19px "DejaVu Sans", sans-serif';c.textAlign='left';c.fillStyle='#929ba3';c.fillText(groups[layer][0],-420,-151);
      for(let k=0;k<3;k++){
        const enter=phase(t,11.65+layer*.28+k*.11,12.25+layer*.28+k*.11);
        c.save();c.globalAlpha*=enter;
        roundedRect(c,-420+k*284,-70,252,192,12,'#27292b','rgba(231,237,241,.16)');
        c.fillStyle='#e4e6e7';c.font='28px "DejaVu Sans", sans-serif';c.fillText(groups[layer][k+1],-393+k*284,-18);
        c.strokeStyle='rgba(206,217,224,.24)';c.lineWidth=1;
        if(layer===0){
          for(let j=0;j<4;j++){c.fillStyle=['#e8eaed','#a7afb5','#727d87','#7baccf'][j];c.beginPath();c.arc(-387+k*284+j*45,55,9,0,TAU);c.fill();}
        }else if(layer===1){
          c.beginPath();for(let j=0;j<50;j++){const xx=-392+k*284+j*3.6,yy=58-27*Math.sin(j/49*Math.PI);j?c.lineTo(xx,yy):c.moveTo(xx,yy);}c.stroke();
        }else{
          c.fillStyle='#a4aeb6';c.font='16px "DejaVu Sans", sans-serif';
          c.fillText(['DEFAULT','OPTIONAL','ENGINE'][k],-393+k*284,28);
          for(let j=0;j<2;j++){c.fillStyle=`rgba(220,225,230,${.15+j*.08})`;c.fillRect(-392+k*284,60+j*20,130-j*23,3);}
        }c.restore();
      }
    });ctx.restore();
    if(layer<2){
      for(let k=0;k<3;k++){
        const one=planePoint(matrices[layer],-295+k*284,110),two=planePoint(matrices[layer+1],-295+k*284,110);
        drawConnector(ctx,one,two,{progress:phase(t,12.6+k*.13,13.15+k*.13),pulse:t*.4+k*.23,opacity:.8,accent:k===1});
      }
    }
  }
  ctx.restore();
  caption(ctx,'One control plane.',t,12.15,14.45);
  caption(ctx,'Web console. Command line.',t,14.55,17.0);
}

function morphStudy(ctx,t){
  let from='sphere',to='sphere',q=0;
  if(t<19.65){from='sphere';to='torus';q=phase(t,18.65,19.45);}
  else if(t<21.6){from='torus';to='ribbon';q=phase(t,20.15,20.95);}
  else if(t<23.8){from='ribbon';to='wave';q=phase(t,22,22.8);}
  else{from='wave';to='sphere';q=phase(t,24.1,25.0);}
  const sphereMix=to==='sphere'?q:(from==='sphere'?1-q:0);
  drawPointCloud(ctx,lattice,{time:t,from,to,progress:q,x:960,y:450,radius:283,
    yaw:.25+(t-17.1)*.2,pitch:mix(.7,.12,sphereMix),roll:-.12,
    opacity:phase(t,17.0,17.55),mesh:.14,pointSize:1.25,turbulence:.26});
  caption(ctx,'TUN by default.',t,17.65,21.65);
  caption(ctx,'eBPF when your device supports it.',t,21.85,25.0);
}

function details(ctx,t){
  const enter=phase(t,25.0,25.7),end=phase(t,28.9,29.35),spread=Math.sin(phase(t,25.9,27.3)*Math.PI)*.52;
  drawPointCloud(ctx,lattice,{time:t,x:960,y:450,radius:mix(283,214,enter),yaw:.25+(t-17.1)*.2,pitch:.12,roll:-.12,
    opacity:1,mesh:mix(.14,.2,enter),pointSize:1.25,dispersion:spread,accent:phase(t,26.7,27.3)*(1-phase(t,28.0,28.4))*.65});
  const cells=[{x:140,y:210,w:400,h:230,head:'SUBSCRIPTIONS',type:0},{x:140,y:470,w:400,h:240,head:'ROUTING',type:1},
    {x:1380,y:210,w:400,h:230,head:'CONTROL',type:2},{x:1380,y:470,w:400,h:240,head:'ROOT MANAGERS',type:3}];
  cells.forEach((cell,i)=>{
    const p=phase(t,25.3+i*.13,25.95+i*.13)*(1-end);if(p<.002)return;
    ctx.save();ctx.globalAlpha=p;const yy=cell.y+(1-p)*25;
    roundedRect(ctx,cell.x,yy,cell.w,cell.h,14,'#1e1e1e','rgba(214,225,233,.12)');
    drawText(ctx,cell.head,cell.x+28,yy+36,t,{start:0,size:18,align:'left',color:'#85919a',blur:0,letterSpacing:2});
    if(cell.type===0){
      drawPointCloud(ctx,lattice.filter((_,i)=>i%5===0),{time:t,x:cell.x+200,y:yy+143,radius:66,mesh:0,pointSize:.75,from:'torus',yaw:t*.2,pitch:.75});
    }else if(cell.type===1){
      ctx.strokeStyle='#8c99a5';ctx.lineWidth=1.2;ctx.beginPath();
      for(let k=0;k<100;k++){const xx=cell.x+35+k/99*325,cy=yy+180-smoother(k/99)*93;k?ctx.lineTo(xx,cy):ctx.moveTo(xx,cy);}ctx.stroke();
      const z=(t*.25)%1;ctx.fillStyle='#e9edf0';ctx.beginPath();ctx.arc(cell.x+35+z*325,yy+180-smoother(z)*93,3,0,TAU);ctx.fill();
    }else if(cell.type===2){
      for(let j=0;j<3;j++)drawPlane(ctx,{x:cell.x+200,y:yy+164-j*33,scale:.36,roll:-.24,tilt:1.02},c=>roundedRect(c,-250,-90,500,180,14,'#242628','rgba(205,221,234,.30)'));
    }else{
      ['Magisk','KernelSU','APatch'].forEach((label,k)=>drawText(ctx,label,cell.x+36,yy+93+k*44,t,{start:0,size:23,align:'left',color:k===0?'#e7e9eb':'#9ca4aa',blur:0}));
    }
    ctx.restore();
  });
  caption(ctx,'Your Android network, in your hands.',t,25.55,29.35);
}

function ending(ctx,t){
  const reveal=phase(t,29.35,30.6);
  drawPointCloud(ctx,lattice,{time:t,from:'sphere',to:monogram,progress:reveal,x:960,y:mix(450,420,reveal),
    radius:mix(214,222,reveal),yaw:mix(.25+(t-17.1)*.2,.10+Math.sin(t*.2)*.05,reveal),pitch:mix(.12,.02,reveal),roll:mix(-.12,0,reveal),
    mesh:mix(.2,.06,reveal),pointSize:1.3,turbulence:.23});
  drawText(ctx,'MagicNet',960,745,t,{start:30.25,size:96,blur:10});
  drawText(ctx,'Open source. Under your control.',960,826,t,{start:30.85,size:31,color:'#9ba1a6',blur:7});
  const a=phase(t,31.65,32.2);
  ctx.save();ctx.globalAlpha=a;
  roundedRect(ctx,574,895,772,64,32,'#e5e8ea',null);
  drawText(ctx,'github.com/LIghtJUNction/MagicNet',960,927,t,{start:31.65,size:25,color:'#17191b',blur:3});
  ctx.restore();
  drawText(ctx,'Android root / arm64',960,990,t,{start:32.25,size:22,color:'#737c84',blur:6});
}

export function render(ctx,time,width=1920,height=1080){
  const t=clamp(time,0,DURATION);
  ctx.save();ctx.setTransform(width/1920,0,0,height/1080,0,0);ctx.globalAlpha=1;ctx.filter='none';
  background(ctx,t);
  if(t<5.0)intro(ctx,t);
  if(t>=5.0&&t<8.75)toolkit(ctx,t);
  if(t>=8.12&&t<11.8)gallery(ctx,t);
  if(t>=11.2&&t<17.3)layerScene(ctx,t);
  if(t>=17.0&&t<25.0)morphStudy(ctx,t);
  if(t>=25.0&&t<29.35)details(ctx,t);
  if(t>=29.35)ending(ctx,t);
  ctx.restore();
}
