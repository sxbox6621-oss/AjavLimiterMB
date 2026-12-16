"""Install the custom illuminated hardware pushbutton in the generated host UI."""
from pathlib import Path
import shutil
p=Path(__file__).resolve().parents[1]/'plugins/AjavLimiterMB/build/Ajav - VST - AjavLimiterMB/Plugin Skins'
for state in ('on','off'):
 shutil.copyfile(p/f'toggle_custom_{state}.png',p/f'toggle_{state}.png')
print('Illuminated original pushbuttons installed.')
