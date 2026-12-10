#!/usr/bin/env python3
"""Composite the original Blender plates, released UI and editorial type.

The bounded chromatic treatment samples the very same plate. It never
replaces optical detail with a painted rectangle. Work is display referred
sRGB; encoding declares Rec.709. Generated media stays outside Git.
"""
from __future__ import annotations
import argparse, json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FPS, W, H, DURATION = 24, 1920, 1080, 20
SHOT_RANGES = [("fiber",0,3),("fiber-end",3,4.5),("terrain",4.5,6.5),("slice",6.5,8),("splitter",8,11),("interface",11,15),("sigil",15,16.5),("brand",16.5,20)]
PARTITIONS = [
 (2.875,2.958,(.57,0,.25,1),'amber'),
 (3.042,3.125,(0,.26,.28,.58),'blue'),
 (4.417,4.5,(.62,0,.38,1),'violet'),
 (5.875,5.958,(.16,.1,.21,.8),'blue'),
 (6.458,6.5,(0,.46,.5,.45),'amber'),
 (7.875,7.958,(.0,.0,.34,1),'violet'),
 (10.917,11,(.67,.12,.29,.76),'blue'),
]
PALETTE = {'ink':(6,8,12),'paper':(241,241,234),'muted':(156,166,182),'blue':(171,213,255),'orange':(245,154,92)}
_font_cache={}; _asset_cache={}
def font(size,bold=False,cjk=False):
 key=(size,bold,cjk)
 if key not in _font_cache:
  if cjk:
   candidates=['/usr/share/fonts/opentype/noto/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc','/usr/share/fonts/noto-cjk/NotoSansCJK-'+('Bold' if bold else 'Regular')+'.ttc']
  else:
   candidates=['/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf','/usr/share/fonts/TTF/DejaVuSans'+('-Bold' if bold else '')+'.ttf']
  path=next((p for p in candidates if Path(p).exists()),None)
  if path is None:
   path=subprocess.check_output(['fc-match','-f','%{file}','Noto Sans CJK SC' if cjk else 'DejaVu Sans'],text=True).strip()
  _font_cache[key]=ImageFont.truetype(path,size)
 return _font_cache[key]
def ease(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def asset(name):
 if name not in _asset_cache:_asset_cache[name]=Image.open(ROOT/'assets'/name).convert('RGBA')
 return _asset_cache[name]
def label(layer,xy,text,size,color=(241,241,234),bold=False,cjk=False,anchor=None,opacity=1):
 f=font(size,bold,cjk);ink=Image.new('RGBA',layer.size);d=ImageDraw.Draw(ink)
 d.text(xy,text,font=f,fill=(*color,round(255*max(0,min(1,opacity)))),anchor=anchor)
 layer.alpha_composite(ink)
def word_reveal(layer,xy,text,size,local,duration=.38,cjk=False,bold=False):
 """Short matte leading edge; a fully legible hold follows the reveal."""
 if local<0:return
 f=font(size,bold,cjk);box=f.getbbox(text);tw=int(f.getlength(text));th=box[3]-box[1]
 glyph=Image.new('RGBA',(tw+4,th+12));ImageDraw.Draw(glyph).text((0,-box[1]+4),text,font=f,fill=(*PALETTE['paper'],255))
 a=ease(local/duration);cut=round((tw+4)*a)
 if cut>0:layer.alpha_composite(glyph.crop((0,0,cut,glyph.height)),(round(xy[0]),round(xy[1])))
 if 0<a<1:
  lead=max(6,round((tw+4)*.10*(1-a)))
  ImageDraw.Draw(layer).rectangle((xy[0]+cut-lead,xy[1]+3,xy[0]+cut,xy[1]+th+7),fill=(*PALETTE['paper'],235))
def image_plate(shot,local,frames_dir):
 idx=round(local*FPS)
 path=frames_dir/shot/f'frame-{idx:05d}.png'
 if not path.exists():
  alt=frames_dir/shot/f'{idx+1:04d}.png'
  if alt.exists():path=alt
  else:raise FileNotFoundError(f'Missing plate for {shot} at {local:.3f}s: {path}')
 img=Image.open(path).convert('RGB')
 return img.resize((W,H),Image.Resampling.LANCZOS) if img.size!=(W,H) else img

def bounded_grade(img,t):
 matched=[p for p in PARTITIONS if p[0]-1e-7<=t<p[1]-1e-7]
 if not matched:return img
 a=np.asarray(img).copy()
 for _,_,r,mode in matched:
  x0,y0,x1,y1=round(r[0]*W),round(r[1]*H),round((r[0]+r[2])*W),round((r[1]+r[3])*H)
  c=a[y0:y1,x0:x1].astype(np.float32)/255
  inv=1-c
  luma=np.einsum('ijk,k->ij',c,np.array([.2126,.7152,.0722]))[:,:,None]
  if mode=='amber':g=np.stack((inv[:,:,1],.68*inv[:,:,0],.26+.38*c[:,:,2]),axis=-1)
  elif mode=='violet':g=np.stack((.2+.75*inv[:,:,1],.12+.34*c[:,:,2],.25+.65*inv[:,:,0]),axis=-1)
  else:g=np.stack((.2+.35*c[:,:,2],.25+.67*inv[:,:,0],.35+.62*inv[:,:,1]),axis=-1)
  a[y0:y1,x0:x1]=np.clip(255*(c*.12+g*.88),0,255).astype(np.uint8)
 return Image.fromarray(a)

def interface(local):
 # This is a capture of the release binary, using its own fixture protocol.
 # No interface controls or status panels are re-drawn by the compositor.
 image=asset('ui-routing.png')
 # Establish the intact console, then inspect the real app controls.
 z=ease((local-.55)/1.15)
 bounds=(round(350*z),round(375*z),round(image.width-90*z),image.height)
 image=image.crop(bounds)
 canvas=Image.new('RGBA',(W,H),(*PALETTE['ink'],255))
 scale=ease(local/.55)
 rw=round(1660*(.96+.04*scale)+max(0,local-1)*5)
 rh=round(rw*image.height/image.width)
 if rh>928:rh=928;rw=round(rh*image.width/image.height)
 ui=image.resize((rw,rh),Image.Resampling.LANCZOS)
 mask=Image.new('L',ui.size);ImageDraw.Draw(mask).rounded_rectangle((0,0,rw-1,rh-1),radius=18,fill=255)
 ui.putalpha(mask)
 canvas.alpha_composite(ui,((W-rw)//2,(H-rh)//2+5))
 # This small qualifier belongs to the evidence view, not the CG scenes.
 label(canvas,(W/2,36),'MagicNet  /  Application routing',24,PALETTE['muted'],anchor='mt')
 label(canvas,(W/2,H-25),'Released WebUI · illustrative data',19,PALETTE['muted'],anchor='mb')
 return canvas.convert('RGB')

def brand(local):
 canvas=Image.new('RGBA',(W,H),(*PALETTE['ink'],255))
 icon=asset('magicnet-icon.png').resize((156,156),Image.Resampling.LANCZOS)
 canvas.alpha_composite(icon,((W-156)//2,286))
 text='MagicNet';ft=font(130,False,False);width=ft.getlength(text)
 word_reveal(canvas,((W-width)/2,490),text,130,local-.08,.42)
 label(canvas,(W/2,692),'你的网络，你的规则。',42,PALETTE['paper'],cjk=True,anchor='mm',opacity=ease((local-.45)/.5))
 label(canvas,(W/2,805),'Android root / arm64',25,PALETTE['muted'],anchor='mm',opacity=ease((local-.55)/.5))
 label(canvas,(W/2,856),'github.com/LIghtJUNction/MagicNet',28,PALETTE['blue'],anchor='mm',opacity=ease((local-.65)/.5))
 return canvas.convert('RGB')

def compose(t,frames_dir):
 shot,start,end=next(s for s in SHOT_RANGES if s[1]<=t<s[2])
 local=t-start
 if shot=='interface':base=interface(local)
 elif shot=='brand':base=brand(local)
 else:base=bounded_grade(image_plate(shot,local,frames_dir),t)
 overlay=Image.new('RGBA',(W,H))
 if shot=='fiber':
  # Product statement arrives once; the middle montage stays wordless.
  if t<2.65:
   word_reveal(overlay,(155,80),'让连接，',84,t-.22,cjk=True)
   word_reveal(overlay,(491,80),'有方向。',84,t-.64,cjk=True)
   if t>2.35:
    overlay.putalpha(overlay.getchannel('A').point(lambda a:round(a*(1-ease((t-2.35)/.3)))))
 if shot=='splitter':
  # Labels are placed only once camera composition has been inspected.
  slots=ROOT/'assets'/'route-labels.json'
  if slots.exists() and local>.6:
   for item in json.loads(slots.read_text()):
    label(overlay,(item['x']*W,item['y']*H),item['text'],31,PALETTE['paper'],anchor='mm',opacity=ease((local-.6)/.3))
 return Image.alpha_composite(base.convert('RGBA'),overlay).convert('RGB')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--frames',type=Path,default=ROOT/'out/frames');ap.add_argument('--out',type=Path,default=ROOT/'out/magicnet-signal-film.mp4');ap.add_argument('--proof',type=float);ap.add_argument('--silent',action='store_true');ap.add_argument('--crf',default='18')
 args=ap.parse_args();args.out.parent.mkdir(parents=True,exist_ok=True)
 if args.proof is not None:
  compose(args.proof,args.frames).save(args.out);print(args.out);return
 cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0']
 if not args.silent:cmd+=['-i',str(ROOT/'out/magicnet-score.mix.wav'),'-map','0:v:0','-map','1:a:0']
 cmd+=['-c:v','libx264','-preset','slow','-crf',args.crf,'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
 if not args.silent:cmd+=['-c:a','aac','-b:a','192k','-ar','48000','-af','loudnorm=I=-19:TP=-2:LRA=9:measured_I=-33.95:measured_TP=-16.11:measured_LRA=11.90:measured_thresh=-44.61:offset=1.85:linear=false,afade=t=out:st=19.6:d=0.4']
 cmd+=['-movflags','+faststart','-t',str(DURATION),str(args.out)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for f in range(round(DURATION*FPS)):
   proc.stdin.write(compose(f/FPS,args.frames).tobytes())
   if f%48==0:print(f'composite {f}/{round(DURATION*FPS)}',flush=True)
 finally:proc.stdin.close()
 rc=proc.wait()
 if rc:raise SystemExit(rc)
 print(args.out)
if __name__=='__main__':main()
