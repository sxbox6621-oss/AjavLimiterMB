"""Render all pages at a snapshot of the real ABI test's measured parameter values."""
from pathlib import Path
import json,subprocess
R=Path(__file__).resolve().parents[1]; P=R/'plugins/AjavLimiterMB';B=P/'build'
meta=json.loads((B/'params.json').read_text())
range_map={'Target':(-20,-8),'Amount':(0,100),'Input Gain':(-12,18),'Ceiling':(-6,-.1),'Punch Guard':(0,100),'Input L':(-60,6),'Input R':(-60,6),'Output L':(-60,0),'Output R':(-60,0),'Recon Peak L':(-60,3),'Recon Peak R':(-60,3),'Final GR':(0,24),'K Loudness':(-60,0),'K Short':(-60,0),'Auto Drive':(-6,12),'Confidence':(0,100),'Input Crest':(0,40),'Correlation':(-1,1)}
for band in ['Sub','Low','Mid','Presence','Air']:
 range_map[band+' GR']=(0,24);range_map[band+' RMS']=(-60,0);range_map[band+' Auto']=(-2.5,1.5)
values=dict(l.split('=',1) for l in (R/'docs/validation/live-values.txt').read_text().splitlines())
for p in meta['params']:
 name=p['name']
 if name not in values:continue
 v=values[name]
 if p['choices']:
  p['default']=p['choices'].index(v)/(len(p['choices'])-1);p['display']=v
 else:
  lo,hi=range_map[name]; f=float(v);p['default']=max(0,min(1,(f-lo)/(hi-lo)));p['display']=f'{f:.1f}'
snap=B/'snapshot-params.json';snap.write_text(json.dumps(meta,indent=2))
subprocess.run(['python3',str(R/'sdk/tools/preview_ui.py'),str(P),'--params',str(snap),'--out',str(B/'preview-active')],check=True)
