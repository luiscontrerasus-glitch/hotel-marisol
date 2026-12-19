"""Approximate linear hemispherical reflectances of the scene finishes for transport."""
import json,numpy as np,os
from pathlib import Path
D=Path(os.getenv('STUDIO','/tmp/mat'))
# The integrator transports light in linear space. Keep diffuse reflectance low on metal.
samples={'stone':(.52,.46,.363),'wall':(.42,.425,.36),'spall':(.346,.269,.179),'basalt':(.084,.103,.097),'teak':(.15,.073,.033),'turq':(.13,.278,.26),'gold':(.26,.149,.062),'brass':(.31,.187,.073),'bronze':(.08,.072,.058),'couch':(.18,.104,.062),'paper':(.59,.48,.31),'opal':(.48,.31,.14),'bark':(.14,.085,.042),'case':(.069,.08,.053),'soil':(.068,.047,.026),'chips':(.33,.27,.22),'fallen':(.168,.091,.029),'celadon':(.047,.145,.109),'folio':(.5,.44,.32),'linen':(.32,.26,.175),'basin':(.16,.13,.1)}
a=[]
for name in json.loads((D/'batches.json').read_text()):
 leaf=name in 'blade fern ivy aroid hosta tendril dry linen'.split()
 noShadow=name in ['shard','glass','opal','ink','crack','decal','droplet','thread','glint','silk','linen']
 a.append([*samples.get(name,(.07,.141,.043) if leaf else (.18,.14,.112)),leaf,not noShadow])
np.asarray(a,np.float32).tofile(str(D/'surfaces.raw'))
