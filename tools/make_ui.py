"""Original Ajav touch-skin generator: machined graphite, amber, turquoise, precision meters.
All artwork procedural, not copied from any commercial plugin. Meter strips bind to actual DSP telemetry."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,random,json
R=Path(__file__).resolve().parents[1]; P=R/'plugins/AjavLimiterMB'; A=P/'assets'; A.mkdir(exist_ok=True)
F=R/'sdk/tools/fonts/TitilliumWeb-SemiBold.ttf'; B=R/'sdk/tools/fonts/TitilliumWeb-Bold.ttf'
def font(s,b=False):return ImageFont.truetype(str(B if b else F),s)
G='#e8ba73'; T='#57d8cd'; W='#e8e4da'; M='#aaa79d'; X='#56726c'; bgc='#1c2020'
def text(d,xy,t,size=22,c=W,b=False,anchor=None):d.text(xy,t,font=font(size,b),fill=c,anchor=anchor)
def bevel(d,box,fill='#202729',edge='#60584c',radius=10):
    x,y,r,b=box;d.rounded_rectangle(box,radius=radius,fill=fill,outline='#080b0c',width=3);d.rounded_rectangle((x+2,y+2,r-2,b-2),radius=radius-1,outline=edge,width=1)
def screw(d,x,y):
    d.ellipse((x-8,y-8,x+8,y+8),fill='#141515',outline='#817a65',width=1)
    d.ellipse((x-5,y-5,x+5,y+5),fill='#474740',outline='#0e1112')
    d.line((x-4,y+2,x+4,y-2),fill='#a19b88',width=2)
def plate(name,panels,sections,brand=True):
    im=Image.new('RGB',(1280,628));d=ImageDraw.Draw(im);rng=random.Random(37)
    for y in range(628):
        v=int(29+6*math.cos(y*math.pi/628)+rng.uniform(-1.6,1.6));d.line((0,y,1279,y),fill=(v+4,v+3,v+1))
    # Narrow edge trim, original industrial styling and warm-metal detail.
    for x in (0,1272):d.rectangle((x,0,x+7,627),fill='#4c4334');d.line((x+2,0,x+2,627),fill='#a88a54')
    d.line((9,36,1270,36),fill='#847052',width=1); d.line((9,622,1270,622),fill='#564633',width=2)
    text(d,(24,1),'AJAV',28,G,True);text(d,(105,1),'LIMITER MB',28,W,True)
    text(d,(1248,3),name,22,M,True,anchor='ra')
    for x in (15,1265):screw(d,x,16);screw(d,x,610)
    for box,col in panels:bevel(d,box,col)
    for xy,lab in sections:text(d,xy,lab,22,G,True)
    return im
def save(im,n):im.save(A/n,optimize=True)
# Photometrically shaded, machined knob cap; render 2x before downsampling.
S=210
base=Image.new('RGBA',(S,S));p=base.load()
for y in range(S):
 for x in range(S):
  dx=x-(S-1)/2;dy=y-(S-1)/2;r=math.hypot(dx,dy);a=math.atan2(dy,dx)
  if r<83:
   # metal radial anisotropy, chamfered edge, knurled ring
   if r>73:v=54+22*math.cos(2*a+.6)+18*math.cos(a*38)
   elif r>66:v=118+45*math.cos(a+.9)-2*(r-66)
   else:v=64+24*math.cos(a+.8)+9*math.cos(2*a)+6*math.sin(r*4.9)
   v=int(max(12,min(185,v)));p[x,y]=(v+4,v+3,v,255)
kit=Image.new('RGBA',(105,105*127)); rng=random.Random(4)
for i in range(127):
 im=Image.new('RGBA',(S,S));d=ImageDraw.Draw(im);d.ellipse((15,18,195,202),fill='#080a0b');im.alpha_composite(base)
 d=ImageDraw.Draw(im)
 for j in range(21):
  a=math.radians(135+j*270/20);r=94 if j%5 else 90
  d.line((105+r*math.cos(a),105+r*math.sin(a),105+100*math.cos(a),105+100*math.sin(a)),fill='#b2a289' if j%5==0 else '#77756c',width=2)
 d.arc((14,14,196,196),135,405,fill='#302e28',width=6)
 d.arc((14,14,196,196),135,135+270*i/126,fill=G,width=6)
 a=math.radians(135+270*i/126);d.line((105+33*math.cos(a),105+33*math.sin(a),105+66*math.cos(a),105+66*math.sin(a)),fill='#fff0c4',width=6)
 kit.paste(im.resize((105,105),Image.Resampling.LANCZOS),(0,i*105))
save(kit,'precision.png')
# Segmented meter tracks, one physical meaning per strip. Frame indices are
# uniformly spaced in the corresponding parameter's plain value range.
def meter(n,lo,hi,w,h,frames,kind='peak',color=T):
 strip=Image.new('RGB',(w,h*frames),'#101718')
 for i in range(frames):
  im=Image.new('RGB',(w,h),'#101718');d=ImageDraw.Draw(im);v=lo+(hi-lo)*i/(frames-1)
  x0=8; x1=w-9; bottom=h-32;top=7;segments=21 if h>120 else 12;gap=3 if h>120 else 1;sh=(bottom-top)/segments
  for j in range(segments):
   active=(j+1)<=round(i/(frames-1)*segments)
   jpos=segments-1-j
   # GR accumulates down from zero, peak/RMS rises from floor.
   yy=top+(j if kind=='gr' else jpos)*sh
   if kind=='gr':col=G if j<16 else '#e48865'
   else:col=color if j<15 else G if j<19 else '#e4806d'
   d.rounded_rectangle((x0,round(yy),x1,round(yy+sh-gap)),radius=2,fill=col if active else '#293232')
  label=f'{v:.1f}' if kind=='gr' else f'{v:.0f}'
  text(d,(w/2,h-30),label,21,W,True,anchor='mt')
  strip.paste(im,(0,i*h))
 save(strip,n)
def digit(n,lo,hi,w,h,frames,unit,dec=1):
 strip=Image.new('RGB',(w,h*frames))
 for i in range(frames):
  im=Image.new('RGB',(w,h),'#11191a');d=ImageDraw.Draw(im);v=lo+(hi-lo)*i/(frames-1)
  d.rounded_rectangle((0,0,w-1,h-1),radius=6,outline='#53605a')
  text(d,(w/2,h/2),f'{v:+.{dec}f} {unit}',24,T,True,anchor='mm');strip.paste(im,(0,i*h))
 save(strip,n)
meter('peak.png',-60,6,55,198,67);meter('out.png',-60,0,55,198,61);meter('gr.png',0,24,94,198,49,'gr')
meter('rms.png',-60,0,150,235,31,'peak')
meter('bandgr.png',0,24,94,102,49,'gr')
digit('loud.png',-60,0,143,49,61,'LU',0)
digit('tp.png',-60,3,143,49,127,'dB',1)
digit('finalgr.png',0,24,143,49,49,'dB',1)
digit('fix.png',-2.5,1.5,150,56,41,'dB',1)
digit('drive.png',-6,12,213,56,37,'dB',1)
digit('conf.png',0,100,213,56,51,'%',0)
digit('crest.png',0,40,213,56,41,'dB',0)
digit('corr.png',-1,1,213,56,41,'',2)
# Status lamp is bound to actual Auto Master enable state (same parameter as button).
strip=Image.new('RGB',(278,130*2))
for i in range(2):
 im=Image.new('RGB',(278,130),'#111919');d=ImageDraw.Draw(im);bevel(d,(1,1,276,128),'#142426' if i else '#222322','#879e86' if i else '#5b5549')
 # soft light, crisp emerald lamp, subtle reflection
 glow=Image.new('RGBA',im.size);g=ImageDraw.Draw(glow)
 if i:g.ellipse((105,10,174,79),fill=(79,218,164,180));glow=glow.filter(ImageFilter.GaussianBlur(18));im=Image.alpha_composite(im.convert('RGBA'),glow).convert('RGB');d=ImageDraw.Draw(im)
 d.ellipse((124,16,154,46),fill='#80ffd0' if i else '#474641',outline='#c1ffe6' if i else '#656057',width=2)
 text(d,(139,67),'AUTO MASTER',27,'#a4ffe1' if i else '#b2aca0',True,anchor='mm')
 text(d,(139,102),'ACTIVE' if i else 'STANDBY',20,T if i else M,True,anchor='mm');strip.paste(im,(0,130*i))
save(strip,'magic.png')
# Custom button asset for the SDK bool widgets; the actual ON/OFF control will
# use this artwork (post-build script installs it at the kit paths).
for on in [False,True]:
 im=Image.new('RGBA',(84,68));d=ImageDraw.Draw(im);d.rounded_rectangle((3,6,81,62),radius=11,fill='#0c1112',outline='#746855',width=2)
 d.rounded_rectangle((7,10,77,57),radius=8,fill='#1e695b' if on else '#3a3a37',outline='#9efaCE' if on else '#797269',width=2)
 d.rounded_rectangle((10,13,74,32),radius=7,fill='#54c79f' if on else '#53524a')
 text(d,(42,39),'ON' if on else 'OFF',18,'#e5fff3' if on else '#cdc6b4',True,anchor='mm')
 save(im,'toggle_custom_'+('on' if on else 'off')+'.png')
def ctl(p,w='knob',menu=False):return dict(param=p,widget=w,**({'overlay':'menu'} if menu else {}))
def art(img,param,x,y,w,h,f):return dict(image=img,param=param,x=x,y=y,w=w,h=h,frames=f)
def page(name,rows,im,arts):
 save(im,'page_'+name.lower().replace('/','_')+'.png')
 return dict(name=name,controls=[ctl(v) if isinstance(v,str) and v!='empty' else v for r in rows for v in r],background='page_'+name.lower().replace('/','_')+'.png',art=arts)
def slotpan(rows):
 return [((23+c*320-4,45+r*151-4,23+c*320+282,45+r*151+111),'#252927') for r,rr in enumerate(rows) for c,v in enumerate(rr) if v!='empty']
E='empty'; pages=[]
rows=[['Input Gain','Ceiling','Release',ctl('Auto Master','switch')],[E,E,E,E],[E,E,E,E],['Target','Amount',ctl('Style','switch'),ctl('Bypass','switch')]]
im=plate('MASTERING / MAIN',slotpan(rows)+[((19,183,1261,466),'#111819')],[]);d=ImageDraw.Draw(im)
text(d,(36,190),'INPUT dB',22,G,True);text(d,(170,190),'OUT dB',22,G,True);text(d,(328,190),'BAND GAIN REDUCTION  •  dB',22,G,True)
text(d,(1017,190),'MASTER',22,G,True);d.line((300,223,300,449),fill='#4c5049')
arts=[]
for j,(label,param,img) in enumerate([('L','Input L','peak.png'),('R','Input R','peak.png'),('L','Output L','out.png'),('R','Output R','out.png')]):
 x=36+j*64;text(d,(x+27,223),label,20,M,True,anchor='mm');arts.append(art(img,param,x,244,55,198,67 if j<2 else 61))
for j,band in enumerate(['Sub','Low','Mid','Presence','Air']):
 x=325+j*121;text(d,(x+47,223),band.upper(),19,M,True,anchor='mm');arts.append(art('gr.png',band+' GR',x,244,94,198,49))
for j,(lab,param,img,frames) in enumerate([('K LOUD','K Loudness','loud.png',61),('PEAK L','Recon Peak L','tp.png',127),('FINAL GR','Final GR','finalgr.png',49)]):
 y=220+j*76;text(d,(977,y+12),lab,18,M,True);arts.append(art(img,param,1100,y,143,49,frames))
pages.append(page('MAIN',rows,im,arts))
for title,bands in [('LOW',['Sub','Low','Mid']),('HIGH',['Presence','Air'])]:
 rows=[[b+' Trim' for b in bands]+[E]*(4-len(bands)),[b+' Limit' for b in bands]+[E]*(4-len(bands)),[b+' Rel' for b in bands]+[E]*(4-len(bands)),[E]*4]
 rows[0][3]=ctl('Band Solo',menu=True);rows[1][3]='Stereo Link';rows[2][3]=ctl('Gain Match','switch')
 im=plate(title+' BANDS',slotpan(rows)+[((19,486,1261,616),'#111819')],[]);d=ImageDraw.Draw(im);arts=[]
 for j,b in enumerate(bands):x=23+j*320;text(d,(x+4,490),b.upper()+' REDUCTION',18,G,True);arts.append(art('bandgr.png',b+' GR',x+185,508,94,102,49))
 text(d,(982,490),'FINAL REDUCTION',18,G,True);arts.append(art('finalgr.png','Final GR',1015,540,143,49,49))
 pages.append(page(title,rows,im,arts))
rows=[['Sub / Low','Low / Mid','Mid / Pres','Pres / Air'],[E,E,E,E],[E,E,E,E],['Punch Guard','Stereo Link',ctl('Gain Match','switch'),ctl('Band Solo',menu=True)]]
im=plate('CROSSOVER / DYNAMICS',slotpan(rows)+[((19,183,1261,466),'#111819')],[]);d=ImageDraw.Draw(im);arts=[]
for j,b in enumerate(['Sub','Low','Mid','Presence','Air']):
 x=70+238*j;text(d,(x+75,195),b.upper(),22,G,True,anchor='mt');arts.append(art('rms.png',b+' RMS',x,225,150,235,31))
pages.append(page('XOVER',rows,im,arts))
rows=[[ctl('Auto Master','switch'),'Target','Amount',ctl('Style','switch')],[E,E,E,E],[E,E,E,E],['Punch Guard','Input Gain','Ceiling','Release']]
im=plate('AUTO MASTER / ADAPTIVE ANALYSIS',slotpan(rows)+[((19,183,1261,466),'#101819')],[]);d=ImageDraw.Draw(im);arts=[]
text(d,(39,191),'ADAPTIVE BALANCE  •  APPLIED TRIM',23,G,True)
for j,b in enumerate(['Sub','Low','Mid','Presence','Air']):
 x=37+j*173;text(d,(x+75,240),b.upper(),21,M,True,anchor='mm');arts.append(art('fix.png',b+' Auto',x,264,150,56,41))
text(d,(39,345),'AUTO DRIVE',22,M,True);arts.append(art('drive.png','Auto Drive',39,380,213,56,37))
text(d,(288,345),'CONFIDENCE',22,M,True);arts.append(art('conf.png','Confidence',288,380,213,56,51))
text(d,(537,345),'INPUT CREST',22,M,True);arts.append(art('crest.png','Input Crest',537,380,213,56,41))
arts.append(art('magic.png','Auto Master',955,247,278,130,2))
pages.append(page('AUTO',rows,im,arts))
rows=[[ctl('Gain Match','switch'),ctl('Bypass','switch'),'Ceiling','Release'],[E,E,E,E],[E,E,E,E],[E,E,E,E]]
im=plate('MONITOR / OUTPUT',slotpan(rows)+[((19,183,1261,615),'#101819')],[]);d=ImageDraw.Draw(im);arts=[]
for j,(label,param,img,frames) in enumerate([('IN L','Input L','peak.png',67),('IN R','Input R','peak.png',67),('OUT L','Output L','out.png',61),('OUT R','Output R','out.png',61)]):
 x=45+j*75;text(d,(x+27,194),label,19,G,True,anchor='mt');arts.append(art(img,param,x,234,55,198,frames))
for i,(lab,param,img,fr) in enumerate([('RECON PEAK L','Recon Peak L','tp.png',127),('RECON PEAK R','Recon Peak R','tp.png',127),('K LOUDNESS','K Loudness','loud.png',61),('K SHORT','K Short','loud.png',61),('FINAL GR','Final GR','finalgr.png',49)]):
 x=368+(i%2)*300;y=200+(i//2)*127;text(d,(x,y),lab,21,M,True);arts.append(art(img,param,x,y+36,143,49,fr))
text(d,(981,202),'CORRELATION',22,G,True);arts.append(art('corr.png','Correlation',981,240,213,56,41))
text(d,(981,325),'INPUT CREST',22,G,True);arts.append(art('crest.png','Input Crest',981,363,213,56,41))

pages.append(page('METER',rows,im,arts))
(P/'ui.json').write_text(json.dumps({'kit':{'theme':'cyan','accent':'ffe8ba73'},'style':{'background':'ff20201e','accent':'ffe8ba73','text':'ffe8e4da','muted':'ffbdb9ac'},'qlinkGroups':'rows','knobImage':'precision.png','knobFrames':127,'pages':pages},indent=2)+'\n')
print('Generated',len(pages),'pages and',len(list(A.glob('*.png'))),'custom assets')
