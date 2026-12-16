"""AjavLimiterMB V2: custom pixel-positioned 1280x628 MPC console.
Original physically shaded artwork; SDK imported only for host skin data serialization.
No standard grid/kit layout and no commercial artwork. All moving elements reference plugin parameters.
"""
from pathlib import Path
import sys, json, math, random, shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=Path(__file__).resolve().parents[1];P=R/'plugins/AjavLimiterMB';B=P/'build'
S=B/'Ajav - VST - AjavLimiterMB/Plugin Skins';S.mkdir(parents=True,exist_ok=True)
if len(sys.argv)>1:S=Path(sys.argv[1]);S.mkdir(parents=True,exist_ok=True)
for old in S.glob('*.png'):old.unlink()
sys.path.insert(0,str(R/'sdk/tools'))
import gen_ui as g
O=g.obj
FW=R/'sdk/tools/fonts/TitilliumWeb-SemiBold.ttf';FB=R/'sdk/tools/fonts/TitilliumWeb-Bold.ttf'
def font(s,b=False):return ImageFont.truetype(str(FB if b else FW),s)
def label(d,xy,txt,size=23,c='#dbe7e9',bold=False,anchor=None):
 d.text(xy,txt,font=font(size,bold),fill=c,anchor=anchor)
C='#66dfec';WHITE='#eff7f8';M='#9cabb1';G='#ecba79';ACC=['#67e4bc','#66c9ff','#b19aff','#f6c074','#ff8e72'];BR=['Sub','Low','Mid','Presence','Air']
W,H=1280,628
rng=np.random.default_rng(9937)
# Original material synthesis: multi-scale anisotropic grain, brushed metal,
# broad reflected lighting and localized bevel light rather than flat fills.
xx,yy=np.meshgrid(np.arange(W),np.arange(H))
noise=rng.normal(0,1,(H,W))
grain=.5*np.sin(yy*1.6)+.25*np.sin(yy*3.1)+.4*noise
light=9*np.exp(-((xx-450)/630)**2-((yy-70)/410)**2)+5*np.exp(-((xx-1100)/270)**2-((yy-550)/230)**2)
v=24+light+grain
base=np.stack([v*.94,v*1.04,v*1.08],axis=-1).clip(0,255).astype(np.uint8)
def wood_strip(width,height):
 x,y=np.meshgrid(np.arange(width),np.arange(height)); r=np.random.default_rng(77)
 # curved elongated fibres, pore grain, knot undulations and varnish reflection.
 warp=x+2.5*np.sin(y*.016)+1.3*np.sin(y*.047+x*.08)
 fibers=7*np.sin(warp*1.8)+4*np.sin(warp*4.1)+2*np.sin(warp*9.0)+5*np.sin(warp*.46)
 age=7*np.sin(y*.006+warp*.12)+3*r.normal(0,1,(height,width))
 spec=14*np.exp(-((x-width*.33)/(width*.24))**2)-14*np.exp(-((x-width*.92)/(width*.15))**2)
 z=fibers+age+spec; arr=np.stack([75+z*1.35,43+z*.77,25+z*.45],axis=-1)
 return Image.fromarray(arr.clip(0,255).astype(np.uint8),'RGB')
wood=wood_strip(26,H)
def inset(im,box,r=12,fill=(12,19,24),edge='#4b626b',glow=False):
 x,y,rgt,bt=box
 shadow=Image.new('RGBA',im.size);sd=ImageDraw.Draw(shadow);sd.rounded_rectangle((x-2,y+4,rgt+2,bt+6),radius=r+2,fill=(0,0,0,205));shadow=shadow.filter(ImageFilter.GaussianBlur(5));im.alpha_composite(shadow)
 d=ImageDraw.Draw(im);d.rounded_rectangle(box,radius=r,fill='#090c0e',outline='#050709',width=3)
 d.rounded_rectangle((x+2,y+2,rgt-2,bt-2),radius=r-1,outline=edge,width=1)
 # interior vertical luminous glass gradient
 ww,hh=rgt-x-8,bt-y-8;X,Y=np.meshgrid(np.arange(ww),np.arange(hh))
 lit=8*np.exp(-((X-ww*.5)/(max(ww,1)*.7))**2-((Y-hh*.06)/(max(hh,1)*.9))**2)
 rgb=np.stack([np.full_like(X,fill[0],dtype=float)+lit*.25, np.full_like(X,fill[1],dtype=float)+lit*.65,np.full_like(X,fill[2],dtype=float)+lit],axis=-1).clip(0,255).astype(np.uint8)
 glass=Image.fromarray(rgb,'RGB');mask=Image.new('L',(ww,hh));ImageDraw.Draw(mask).rounded_rectangle((0,0,ww-1,hh-1),radius=max(2,r-4),fill=255)
 im.paste(glass,(x+4,y+4),mask);d=ImageDraw.Draw(im)
 d.line((x+r,y+3,rgt-r,y+3),fill='#657078',width=1);d.line((x+r,bt-3,rgt-r,bt-3),fill='#151b1e',width=1)
 if glow:d.line((x+r,y+5,rgt-r,y+5),fill='#316d77',width=1)
def screw(im,x,y):
 d=ImageDraw.Draw(im);d.ellipse((x-8,y-7,x+8,y+9),fill='#08090a');d.ellipse((x-7,y-7,x+7,y+7),fill='#5e6362',outline='#151b1d')
 d.arc((x-6,y-6,x+6,y+6),190,340,fill='#b8bdb8',width=1);d.line((x-4,y+2,x+4,y-2),fill='#121719',width=3);d.line((x-4,y+3,x+4,y-1),fill='#9eaaa9',width=1)
def chassis(title):
 im=Image.fromarray(base.copy(),'RGB').convert('RGBA');im.paste(wood,(0,0));im.paste(wood.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(1254,0))
 d=ImageDraw.Draw(im)
 for x in (25,1253):d.line((x,0,x,627),fill='#070809',width=3)
 d.line((29,1,1250,1),fill='#687276',width=1);d.line((29,624,1250,624),fill='#06090a',width=3)
 d.rounded_rectangle((30,6,1250,60),radius=10,fill='#171e22',outline='#455159',width=1)
 d.line((44,8,1236,8),fill='#75858c',width=1)
 label(d,(48,9),'AJAV',29,WHITE,True);d.line((125,16,125,47),fill='#596d73')
 label(d,(141,8),'Limiter MB',30,WHITE,True);label(d,(317,21),'MASTERING CONSOLE',18,'#9daab0',True)
 label(d,(1226,18),title,23,'#a9bfc7',True,anchor='ra')
 for x in (12,1267):
  screw(im,x,17);screw(im,x,611)
 return im
def save(im,name):im.save(S/name,optimize=True)
# Fully supersampled physically-shaded knob. Ring, recessed base, beveled chrome
# annulus, ridged lower skirt, brushed dark top and rotated emissive pointer.
def knob_strip(name,size,frames=101):
 ss=size*3
 X,Y=np.meshgrid(np.linspace(-1,1,ss),np.linspace(-1,1,ss))
 rad=np.hypot(X,Y);theta=np.arctan2(Y,X);rim=np.cos(theta+2.27)
 def rgba(rgb,mask):
  a=np.zeros((ss,ss,4),dtype=np.uint8)
  if np.ndim(rgb)==2:rgb=np.stack([rgb*.94,rgb*1.02,rgb*1.08],axis=-1)
  a[:,:,:3]=np.clip(rgb,0,255).astype(np.uint8);a[:,:,3]=(mask*255).astype(np.uint8)
  return Image.fromarray(a,'RGBA')
 def scalar(mask,z):return rgba(z,mask)
 # shadow cast below raised body
 shadow=Image.new('RGBA',(ss,ss));sd=ImageDraw.Draw(shadow);sd.ellipse((ss*.12,ss*.18,ss*.90,ss*.96),fill=(0,0,0,245));shadow=shadow.filter(ImageFilter.GaussianBlur(ss*.037))
 plate=shadow.copy()
 # concentric dial inset and knurled outer skirt (multiple light sources)
 z=22+18*rim+15*np.exp(-((rad-.84)/.035)**2)
 plate.alpha_composite(scalar(rad<.89,z))
 z=55+30*rim+17*np.cos(theta*53)+8*np.sin(theta*106)+8*np.cos(theta*2)
 plate.alpha_composite(scalar(rad<.745,z))
 # specular chamfer, contrasted asymmetry top-left vs bottom right
 chrome=75+70*np.maximum(rim,0)+85*np.exp(-((np.angle(np.exp(1j*(theta+2.2))))/.37)**2)+17*np.cos(2*theta)
 plate.alpha_composite(scalar(rad<.69,chrome))
 z=37+24*rim+10*np.cos(theta*2)+7*np.sin(rad*180)+3*np.sin(rad*465)
 z+=25*np.exp(-((X+.24)**2+(Y+.28)**2)/.22)
 plate.alpha_composite(scalar(rad<.625,z))
 d=ImageDraw.Draw(plate)
 cx=cy=(ss-1)/2;R0=ss/2
 # subtle brushed edges
 d.ellipse((cx-.63*R0,cy-.63*R0,cx+.63*R0,cy+.63*R0),outline=(153,168,174,190),width=max(1,ss//140))
 for j in range(25):
  a=math.radians(135+270*j/24);r1=.815 if j%6==0 else .854;r2=.936
  d.line((cx+R0*r1*math.cos(a),cy+R0*r1*math.sin(a),cx+R0*r2*math.cos(a),cy+R0*r2*math.sin(a)),fill=(168,184,187,255) if j%6==0 else (90,112,118,255),width=max(1,ss//150))
 strip=Image.new('RGBA',(size,size*frames))
 for i in range(frames):
  frame=plate.copy()
  angle=135+270*i/(frames-1);a=math.radians(angle)
  glow=Image.new('RGBA',(ss,ss));gd=ImageDraw.Draw(glow);box=(cx-.80*R0,cy-.80*R0,cx+.80*R0,cy+.80*R0)
  gd.arc(box,135,angle,fill=(57,211,230,170),width=ss//36);glow=glow.filter(ImageFilter.GaussianBlur(ss*.015));frame.alpha_composite(glow)
  d=ImageDraw.Draw(frame);d.arc(box,135,angle,fill=(90,226,234,255),width=max(2,ss//70))
  d.line((cx+R0*.28*math.cos(a),cy+R0*.28*math.sin(a),cx+R0*.57*math.cos(a),cy+R0*.57*math.sin(a)),fill=(4,11,14,255),width=ss//30)
  d.line((cx+R0*.28*math.cos(a),cy+R0*.28*math.sin(a),cx+R0*.57*math.cos(a),cy+R0*.57*math.sin(a)),fill=(225,254,253,255),width=ss//65)
  strip.paste(frame.resize((size,size),Image.Resampling.LANCZOS),(0,i*size))
 save(strip,name)
knob_strip('chrome136.png',136);knob_strip('chrome96.png',96)
# Photorealistic backlit pushbutton, actual VST boolean. Same geometry on and off.
def push_assets(stem,w,h,title,sub=True):
 for state in (0,1):
  scale=3;im=Image.new('RGBA',(w*scale,h*scale));d=ImageDraw.Draw(im);r=12*scale
  d.rounded_rectangle((2*scale,5*scale,(w-2)*scale,(h-1)*scale),radius=r,fill=(0,0,0,218))
  d.rounded_rectangle((4*scale,3*scale,(w-4)*scale,(h-5)*scale),radius=r,fill='#151a1e',outline='#5f737d',width=2*scale)
  x0,y0,x1,y1=8*scale,7*scale,(w-8)*scale,(h-10)*scale
  hh=y1-y0;ww=x1-x0;X,Y=np.meshgrid(np.arange(ww),np.arange(hh));f=.45+.55*np.exp(-Y/(hh*.36));light=.85+.15*np.exp(-((X-ww*.5)/(ww*.46))**2)
  if state:rgb=np.stack([18+45*f,93+120*f,77+115*f],axis=-1)*light[:,:,None]
  else:rgb=np.stack([31+25*f,40+25*f,46+25*f],axis=-1)*light[:,:,None]
  grad=Image.fromarray(rgb.clip(0,255).astype(np.uint8),'RGB');mask=Image.new('L',(ww,hh));ImageDraw.Draw(mask).rounded_rectangle((0,0,ww-1,hh-1),radius=8*scale,fill=255);im.paste(grad,(x0,y0),mask)
  d=ImageDraw.Draw(im);d.rounded_rectangle((x0,y0,x1-1,y1-1),radius=8*scale,outline='#b5ffec' if state else '#63747e',width=scale)
  d.line((x0+9*scale,y0+2*scale,x1-9*scale,y0+2*scale),fill='#d3fff4' if state else '#7e919a',width=scale)
  ts=27 if w>200 else 20
  label(d,(w*scale/2,(h*(.40 if sub else .48))*scale),title,ts*scale,'#eafff8' if state else '#c2cbd0',True,'mm')
  if sub:label(d,(w*scale/2,h*.70*scale),'ACTIVE' if state else 'STANDBY',18*scale,'#d7fff1' if state else '#839097',True,'mm')
  save(im.resize((w,h),Image.Resampling.LANCZOS),f'{stem}_{"on" if state else "off"}.png')
push_assets('masterbtn',276,112,'AUTO MASTER')
push_assets('bybtn',188,64,'BYPASS',False);push_assets('matchbtn',188,64,'GAIN MATCH',False)
# Luminous meter assets. Numeric values are drawn from exact uniform parameter
# index conversion (sample/RMS 1 dB, reduction 0.5 dB, digital readouts 0.5/1dB).
def rgb(hex):return tuple(int(hex[i:i+2],16) for i in (1,3,5))
def barstrip(name,w,h,lo,hi,frames,kind,col=C):
 strip=Image.new('RGBA',(w,h*frames)); n=24 if kind=='peak' else 30
 for i in range(frames):
  v=lo+(hi-lo)*i/(frames-1);ratio=i/(frames-1);im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
  if kind=='peak':
   bottom=h-28;top=6;step=(bottom-top)/n;active=round(ratio*n)
   # fine dark segmented socket with 3D inset LEDs
   for j in range(n):
    y=int(bottom-(j+1)*step);color='#31dca9' if j<17 else '#eacc60' if j<21 else '#f26e5e'
    d.rounded_rectangle((4,y,w-4,int(y+step-2)),radius=2,fill='#1c3337')
    if j<active:
     d.rounded_rectangle((4,y,w-4,int(y+step-2)),radius=2,fill=color);d.line((6,y+1,w-6,y+1),fill='#d6f9e0',width=1)
   label(d,(w/2,h-14),f'{v:.0f}',20,WHITE,True,'mm')
  elif kind=='spectrum':
   # solid shaded spectral tile, with bright top edge and subtle glow.
   top=10;bottom=h-27;hh=bottom-top;b=int(bottom-ratio*hh)
   if ratio>0:
    rr,gg,bb=rgb(col);gl=Image.new('RGBA',(w,h));gd=ImageDraw.Draw(gl);gd.rounded_rectangle((8,b,w-8,bottom),radius=6,fill=(rr,gg,bb,90));im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6)));d=ImageDraw.Draw(im)
    for y in range(b,bottom+1):
     mix=(y-b)/max(1,bottom-b);alpha=int(185-145*mix)
     d.line((9,y,w-9,y),fill=(rr,gg,bb,alpha))
    d.line((9,b,w-9,b),fill=col,width=3);d.line((11,b+3,w-11,b+3),fill=(rr,gg,bb,130),width=1)
   label(d,(w/2,h-14),f'{v:.0f} dB',19,col,True,'mm')
  elif kind=='gr':
   # GR is explicitly positive attenuation, amber toward red.
   tw=w-54;d.rounded_rectangle((2,8,tw, h-8),radius=5,fill='#202e32',outline='#43535b');fill=int((tw-6)*ratio)
   if fill:
    for x in range(5,5+fill):
     t=x/max(1,tw);cc=(int(236+17*t),int(177-96*t),int(72-20*t))
     d.line((x,11,x,h-11),fill=cc)
   label(d,(w-22,h/2),f'{v:.1f}',19,G,True,'mm')
  elif kind=='horizontal':
   tw=w-75;d.rounded_rectangle((3,5,tw,h-5),radius=7,fill='#1c2d32',outline='#4e6064')
   fill=int((tw-7)*ratio)
   if fill:
    d.rounded_rectangle((6,8,6+fill,h-8),radius=4,fill=col)
    d.line((8,9,max(8,4+fill),9),fill='#d7ffff',width=1)
   label(d,(w-34,h/2),f'{v:.0f}',22,WHITE,True,'mm')
  strip.paste(im,(0,h*i))
 save(strip,name)
barstrip('peak_in.png',48,224,-60,6,67,'peak')
barstrip('peak_out.png',48,224,-60,0,61,'peak')
for j in range(5):barstrip(f'spec{j}.png',148,146,-60,0,61,'spectrum',ACC[j])
barstrip('gainred.png',148,37,0,24,49,'gr')
for j in range(5):barstrip(f'rms{j}.png',250,50,-60,0,61,'horizontal',ACC[j])
barstrip('grwide.png',250,43,0,24,49,'gr')
def digits(name,w,h,lo,hi,f,unit,dec=1,color=C,plus=False):
 strip=Image.new('RGBA',(w,h*f))
 for i in range(f):
  im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im);v=lo+(hi-lo)*i/(f-1)
  if abs(v)<1e-8:v=0
  label(d,(w/2,h/2),f'{v:+.{dec}f}{unit}' if plus else f'{v:.{dec}f}{unit}',28 if h>43 else 23,color,True,'mm')
  strip.paste(im,(0,h*i))
 save(strip,name)
digits('loudnum.png',146,44,-60,0,61,' LU',0)
digits('tpnum.png',146,44,-60,3,127,' dB',1)
digits('grnum.png',146,44,0,24,49,' dB',1,G)
digits('fixnum.png',148,52,-2.5,1.5,41,' dB',1,C,True)
digits('drivenum.png',186,56,-6,12,37,' dB',1,C,True)
digits('confnum.png',186,56,0,100,51,' %',0)
digits('crestnum.png',186,56,0,40,41,' dB',0)
digits('corrnum.png',186,56,-1,1,41,'',2)
# Host bindings: original arbitrary coordinates and control sizes. SDK used
# only to serialize stable skin component and handle types.
meta=json.loads((B/'params.json').read_text());params={p['name']:p for p in meta['params']}
defs={};tabs=[];qmaps=[]
def handle(n):return 'Parameter '+str(params[n]['index'])
def rect(b):return ' '.join(map(str,b))
def child(n,t,data,b,remap=(),focus='No'):return g.entry(n,t,data,rect(b),focus,'Show','Always',remap=remap)
def control(param,caption,b,typ='large'):
 w,h=b[2:]; key=f'{typ}_{caption}_{w}_{h}'.replace(' ','_')
 if key not in defs:
  if typ=='large':
   size=136;dx=(w-size)//2;dy=30;capbox=(0,0,w,28);valbox=(0,dy+size+6,w,42);fnt=24;overlay='menu overlay' if params[param]['choices'] else 'knob overlay'
  elif typ=='small':
   size=96;dx=(w-size)//2;dy=27;capbox=(0,0,w,27);valbox=(0,dy+size+2,w,33);fnt=21;overlay='menu overlay' if params[param]['choices'] else 'knob overlay'
  else:
   size=96;dx=4;dy=(h-size)//2;capbox=(110,6,w-112,40);valbox=(110,46,w-112,48);fnt=25;overlay='menu overlay' if params[param]['choices'] else 'knob overlay'
  justify='left verticallyCentred' if typ=='side' else 'horizontallyCentred verticallyCentred'
  ch=[child('focus','Focus',g.focus_data('ff66dfec'),(0,0,w,h)),child('caption','Label',g.label_data('Text','ffd1dde0',fnt,justify,caption,'Bold'),capbox),child('value','Label',g.label_data('Value','fff4fcfc',fnt+1,justify),valbox),child('dial','Knob',g.knob_filmstrip_data(f'chrome{size}.png',101),(dx,dy,size,size))]
  defs[key]=g.component_definition(g.control_actions(overlay),ch,'00000000')
 return g.entry(param,key,O(('version',1),('handleName','Data')),rect(b),'Yes','Hide','Always',remap=[('Data',handle(param))])
def toggle(param,b,stem):
 key=f'{stem}_{b[2]}_{b[3]}';w,h=b[2:]
 if key not in defs:
  aw,ah=(276,112) if stem=='masterbtn' else (188,64)
  ch=[child('focus','Focus',g.focus_data('ff66dfec'),(0,0,w,h)),child('push','Button',g.button_data(stem+'_on.png',stem+'_off.png',1,1),((w-aw)//2,(h-ah)//2,aw,ah))]
  defs[key]=g.component_definition(g.control_actions('knob overlay',double_click=False),ch,'00000000')
 return g.entry(param,key,O(('version',1),('handleName','Data')),rect(b),'Yes','Hide','Always',remap=[('Data',handle(param))])
def art(param,img,b,frames):
 return child('meter '+param,'Image',O(('version',2),('imageType','FilmStrip'),('colour','0'),('image',img),('numFrames',frames),('handleName','Data')),b,[('Data',handle(param))])
def group_bounds(group,pad=4):
 x=min(b[0] for _,_,b in group);y=min(b[1] for _,_,b in group);r=max(b[0]+b[2] for _,_,b in group);bt=max(b[1]+b[3] for _,_,b in group);return rect((x-pad,y-pad,r-x+2*pad,bt-y+2*pad))
def page(name,title,im,arts,groups):
 path='console_'+name.lower()+'.png';save(im,path)
 ch=arts+[entry for group in groups for _,entry,_ in group]
 idx=len(tabs);tab=O(('version',1),('tabName',name),('fnKeyIndex',idx),('fnKeySubIndex',0),('componentDefinition',g.component_definition([],ch,'ff182329',bg_image=path)),('qlinkBoundsData',[group_bounds(group) for group in groups]))
 tabs.append(tab)
 vals={}
 # groups of up to four; hardware RowTopDown assigns 13..16 first.
 for j,group in enumerate(groups):
  for k,(param,_,_) in enumerate(group):vals[13-4*j+k]=int(params[param]['index'])
 qmaps.append(O(('Tab',idx+1),('SubTab',1),('Bank Direction','RowTopDown'),('Q-Links',g.Obj((f'Q-Link {i}',vals.get(i,-1)) for i in range(1,17)))))
def K(p,cap,b,typ='large'):return (p,control(p,cap,b,typ),b)
def T(p,b,stem):return (p,toggle(p,b,stem),b)
# MAIN: full-width glass analysis, live band spectral tiles, side stereo peak
# meters, and five large round machined knobs + illuminated action control.
im=chassis('MAIN');inset(im,(35,67,1245,361),glow=True);d=ImageDraw.Draw(im)
label(d,(89,80),'INPUT',20,WHITE,True,'mt');label(d,(1191,80),'OUTPUT',20,WHITE,True,'mt')
for x in (178,1102):d.line((x,77,x,349),fill='#425b65',width=1)
label(d,(196,77),'FIVE-BAND ENERGY',21,WHITE,True);label(d,(1080,79),'RMS  /  GR',18,M,True,'ra')
for y in (126,151,176,201,226,251):d.line((194,y,1085,y),fill='#273c46')
for x in (199,377,555,733,911,1085):d.line((x,116,x,265),fill='#26383e')
arts=[]
for j,(p,img,x) in enumerate([('Input L','peak_in.png',44),('Input R','peak_in.png',100),('Output L','peak_out.png',1112),('Output R','peak_out.png',1168)]):
 label(d,(x+24,103),'L' if j%2==0 else 'R',18,M,True,'mt');arts.append(art(p,img,(x,122,48,224),67 if j<2 else 61))
for j,band in enumerate(BR):
 x=208+j*177;label(d,(x+74,106),band.upper(),19,ACC[j],True,'mt')
 arts.append(art(band+' RMS',f'spec{j}.png',(x,121,148,146),61))
 arts.append(art(band+' GR','gainred.png',(x,267,148,37),49))
d.line((193,308,1086,308),fill='#3e535b')
for j,(lab,p,img,f) in enumerate([('K SHORT','K Short','loudnum.png',61),('FINAL GR','Final GR','grnum.png',49),('RECON PEAK L','Recon Peak L','tpnum.png',127),('RECON PEAK R','Recon Peak R','tpnum.png',127)]):
 x=202+j*219;label(d,(x,314),lab,15,M,True);arts.append(art(p,img,(x+64,315,146,44),f))
# high relief lower control deck
inset(im,(35,369,1245,614),fill=(31,40,43),edge='#55646a');d=ImageDraw.Draw(im)
d.line((895,381,895,603),fill='#58696d',width=1);d.line((897,381,897,603),fill='#0f1517',width=1)
groups=[]
knobs=[('Input Gain','INPUT'),('Ceiling','CEILING'),('Release','RELEASE'),('Target','TARGET'),('Amount','AMOUNT')]
controls=[K(p,c,(45+j*168,384,160,223)) for j,(p,c) in enumerate(knobs)]
groups=[controls[:4],controls[4:]+[T('Auto Master',(923,398,304,184),'masterbtn')]]
label(d,(1075,382),'ADAPTIVE MASTERING',21,'#c4d7d9',True,'mt');label(d,(1075,587),'INTELLIGENT PROGRAMME CONTROL',16,M,True,'mt')
page('MAIN','MAIN',im,arts,groups)
# LOW & HIGH channel strip pages: dedicated metering and grouped controls.
for name,indices in [('LOW',[0,1,2]),('HIGH',[3,4])]:
 im=chassis(name+' BANDS');arts=[];groups=[]
 if len(indices)==3:cols=[(37,303),(348,303),(659,303)]
 else:cols=[(37,458),(503,458)]
 for j,i in enumerate(indices):
  x,w=cols[j];band=BR[i];inset(im,(x,69,x+w,614),fill=(23,31,34),edge='#53656b');d=ImageDraw.Draw(im)
  label(d,(x+w/2,80),band.upper(),28,ACC[i],True,'mt')
  inset(im,(x+10,122,x+w-10,278),glow=True);d=ImageDraw.Draw(im)
  cx=x+(w-250)//2
  label(d,(cx,131),'BAND ENERGY  /  dBFS',18,M,True);arts.append(art(band+' RMS',f'rms{i}.png',(cx,155,250,50),61))
  label(d,(cx,207),'GAIN REDUCTION  /  dB',18,M,True);arts.append(art(band+' GR','grwide.png',(cx,229,250,43),49))
  # three smaller dials, stacked in 303 strips for touch clearance; wide two-band
  # page uses horizontal hero dials with an additional analysis panel.
  if len(indices)==3:
   grp=[K(band+' Trim','TRIM',(x+15,287,w-30,104),'side'),K(band+' Limit','LIMIT',(x+15,393,w-30,104),'side'),K(band+' Rel','RELEASE',(x+15,499,w-30,104),'side')]
  else:
   grp=[K(band+' Trim','TRIM',(x+12,301,140,223)),K(band+' Limit','LIMIT',(x+158,301,140,223)),K(band+' Rel','RELEASE',(x+304,301,140,223))]
  groups.append(grp)
  if len(indices)==2:
   d.line((x+20,540,x+w-20,540),fill='#51646a');label(d,(x+w/2,558),'INDEPENDENT BAND LIMITER',19,M,True,'mt')
 inset(im,(970,69,1245,614),fill=(30,39,42),edge='#53656b');d=ImageDraw.Draw(im)
 label(d,(1107,81),'STEREO / AUDITION',23,WHITE,True,'mt')
 grp=[K('Band Solo','BAND SOLO',(979,122,256,114),'side'),K('Stereo Link','STEREO LINK',(979,248,256,114),'side'),T('Gain Match',(979,385,256,82),'matchbtn')]
 groups.append(grp);d.line((984,480,1232,480),fill='#4a5f65');label(d,(1107,503),'FINAL REDUCTION',19,M,True,'mt');arts.append(art('Final GR','grnum.png',(1036,536,146,44),49))
 page(name,name+' BANDS',im,arts,groups)
# CROSSOVER: true band energies and four substantial frequency knobs.
im=chassis('XOVER');inset(im,(35,69,1245,350),glow=True);d=ImageDraw.Draw(im);arts=[]
label(d,(53,79),'CROSSOVER ENERGY',23,WHITE,True)
for j,i in enumerate(range(5)):
 x=54+j*239;label(d,(x+119,111),BR[i].upper(),24,ACC[i],True,'mt')
 for y in (153,181,209,237,265):d.line((x+7,y,x+229,y),fill='#29414b')
 arts.append(art(BR[i]+' RMS',f'spec{i}.png',(x+44,147,148,146),61));arts.append(art(BR[i]+' GR','gainred.png',(x+44,302,148,37),49))
 if j<4:d.line((x+235,110,x+235,339),fill='#3c4c51')
inset(im,(35,359,1245,614),fill=(27,35,38));d=ImageDraw.Draw(im)
label(d,(52,367),'CROSSOVER FREQUENCIES',20,M,True)
g1=[K(p,c,(48+j*189,386,173,223)) for j,(p,c) in enumerate([('Sub / Low','SUB / LOW'),('Low / Mid','LOW / MID'),('Mid / Pres','MID / PRES'),('Pres / Air','PRES / AIR')])]
g2=[K('Punch Guard','PUNCH GUARD',(816,386,173,223)),K('Stereo Link','STEREO LINK',(1002,386,227,223))]
page('XOVER','XOVER',im,arts,[g1,g2])
# AUTO: flagship button and large intelligent analysis readouts, no decorative fake motion.
im=chassis('AUTO MASTER');inset(im,(35,69,1245,350),glow=True);d=ImageDraw.Draw(im);arts=[]
label(d,(55,80),'ADAPTIVE TONAL CORRECTION',24,WHITE,True);label(d,(1220,84),'APPLIED GAIN  /  dB',18,M,True,'ra')
for i,band in enumerate(BR):
 x=55+i*238;d.rounded_rectangle((x,128,x+218,225),radius=9,fill='#12242b',outline='#38515b')
 label(d,(x+109,140),band.upper(),20,ACC[i],True,'mt')
 arts.append(art(band+' Auto','fixnum.png',(x+35,165,148,52),41))
for i,(lab,p,img,frames) in enumerate([('AUTO DRIVE','Auto Drive','drivenum.png',37),('CONFIDENCE','Confidence','confnum.png',51),('INPUT CREST','Input Crest','crestnum.png',41),('K SHORT','K Short','loudnum.png',61)]):
 x=55+i*297;label(d,(x,245),lab,18,M,True)
 width=146 if img=='loudnum.png' else 186;hh=44 if img=='loudnum.png' else 56
 arts.append(art(p,img,(x+42,276,width,hh),frames))
inset(im,(35,359,1245,614),fill=(28,37,41));d=ImageDraw.Draw(im)
g1=[K('Target','TARGET',(48,386,166,223)),K('Amount','AMOUNT',(222,386,166,223)),K('Style','STYLE',(396,386,166,223)),K('Punch Guard','PUNCH GUARD',(570,386,166,223))]
g2=[K('Input Gain','INPUT',(744,386,166,223)),T('Auto Master',(920,396,310,184),'masterbtn')]
label(d,(1075,377),'ADAPTIVE MASTERING',21,WHITE,True,'mt')
page('AUTO','AUTO MASTER',im,arts,[g1,g2])
# Metering console: full-screen high-contrast stereo meter and values.
im=chassis('METER');inset(im,(35,69,1245,428),glow=True);d=ImageDraw.Draw(im);arts=[]
label(d,(58,81),'INPUT',23,WHITE,True);label(d,(192,81),'OUTPUT',23,WHITE,True);label(d,(390,81),'MASTER MEASUREMENT',23,WHITE,True)
for j,(p,img,x) in enumerate([('Input L','peak_in.png',56),('Input R','peak_in.png',116),('Output L','peak_out.png',190),('Output R','peak_out.png',250)]):
 label(d,(x+24,117),'L' if j%2==0 else 'R',19,M,True,'mt');arts.append(art(p,img,(x,147,48,224),67 if j<2 else 61))
d.line((325,82,325,413),fill='#415c66')
for j,(lab,p,img,f) in enumerate([('RECON PEAK L','Recon Peak L','tpnum.png',127),('RECON PEAK R','Recon Peak R','tpnum.png',127),('K LOUDNESS','K Loudness','loudnum.png',61),('K SHORT','K Short','loudnum.png',61),('FINAL REDUCTION','Final GR','grnum.png',49),('CORRELATION','Correlation','corrnum.png',41)]):
 x=355+(j%3)*288;y=125+(j//3)*145;d.rounded_rectangle((x,y,x+271,y+126),radius=10,fill='#14262d',outline='#3b535c')
 label(d,(x+135,y+15),lab,20,M,True,'mt');ww=186 if img=='corrnum.png' else 146;hh=56 if img=='corrnum.png' else 44;arts.append(art(p,img,(x+(271-ww)//2,y+55,ww,hh),f))
inset(im,(35,436,1245,614),fill=(28,36,39));d=ImageDraw.Draw(im)
grp=[K('Ceiling','CEILING',(55,449,269,151),'side'),K('Release','RELEASE',(340,449,269,151),'side'),T('Gain Match',(625,449,290,151),'matchbtn'),T('Bypass',(931,449,290,151),'bybtn')]
page('METER','METER',im,arts,[grp])
# Overlay definitions; duplicate version keys intentionally retained as emitted
# by SDK constructors for the host parser. No default grid widget definitions.
defs['knob overlay']=g.overlay_component('KnobOverlay',g.knob_overlay_data(False),'ff182329')
defs['menu overlay']=g.overlay_component('MenuOverlay',g.menu_overlay_data(),'ff182329')
replacements=[O(('key',handle(p['name'])),('value',p['choices'])) for p in meta['params'] if p['choices']]
root=O(('pageData',O(('version',1),('componentDefinitions',O(('version',2),('importFiles',[]),('localComponentDefinitions',[O(('key',k),('value',v)) for k,v in defs.items()]))),('replacementStrings',replacements),('info',O(('version',1),('type','CompleteDescription'))),('tabs',tabs))))
(S/'TUI.json').write_text(g.dump_json(root)+'\n')
q=O(('version',4),('info',O(('version',1),('type','CompleteDescription'))),('Screen Mode Q-Links',O(('version',4),('map',qmaps))),('Program Mode Q-Links',g.Obj((f'Q-Link {i}',i-1) for i in range(1,17))))
(S/'Q-Links.json').write_text(g.dump_json(q)+'\n')
print('Created 6 hand-composed console pages,',len(defs),'custom components,',len(list(S.glob('*.png'))),'PNG assets.')

# --no-ui deliberately bypasses the stock layout generator; mark custom skin
# as present in version.xml so MPC discovers it.
version_xml=S.parent/'version.xml'
if version_xml.exists():
 content=version_xml.read_text()
 if '<uiversion>' not in content:
  version_xml.write_text(content.replace('</plugincontent>','    <uiversion>0.1.0.0</uiversion>\n</plugincontent>'))
