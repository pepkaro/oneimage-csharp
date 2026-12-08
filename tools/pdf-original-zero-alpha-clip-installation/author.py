# SPDX-License-Identifier: MIT
"""Original opaque rectangular controls for installing a clip under zero paint opacity."""
from author_support import *
C=json.loads((P/'config.json').read_text());regions=[];content=[];allmodel=[];black=[0,0,0];white=[255,255,255]
def shape(r):return dict(rect=r,rgb=black)
for panel,label in enumerate(['subject','opaque-clip-control','omitted-clip-control','flat']):
 dx=208*panel;A=[dx+40,40,96,72];B=[dx+24,24,144,104]
 if label=='flat':content.append('0 g '+' '.join(map(str,A))+' re f')
 else:
  state='Zero' if label=='subject' else 'Opaque'
  op='n' if label=='omitted-clip-control' else 'W n'
  content.append(f'q /{state} gs '+ ' '.join(map(str,A))+f' re {op} /Opaque gs 0 g '+' '.join(map(str,B))+' re f Q')
 allmodel.append(shape(B if label=='omitted-clip-control' else A))
 for n,r in [('inside',[56,56,64,40]),('left-of-clip',[28,48,8,48]),('right-of-clip',[144,48,16,48]),('below-clip',[48,28,80,8]),('above-clip',[48,116,80,8])]:
  color=black if n=='inside' or label=='omitted-clip-control' else white
  regions.append(dict(id=label+'/'+n,rect=[dx+r[0],*r[1:]],rgb=color))
 for n,r in [('left-paper',[8,24,8,104]),('right-paper',[184,24,8,104]),('upper-paper',[24,140,144,8]),('lower-paper',[24,8,144,8])]:regions.append(dict(id=label+'/'+n,rect=[dx+r[0],*r[1:]],rgb=white))
# Painting after all local scopes verifies that clip state has been restored to the page.
content.append('0 g 836 144 8 8 re f');allmodel.append(shape([836,144,8,8]));regions.append(dict(id='page/post-scope-marker',rect=[838,146,4,4],rgb=black))
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 848 160] /CropBox [0 0 848 160] /Resources << /ExtGState << /Zero 5 0 R /Opaque 6 0 R >> >> /Contents 4 0 R >>',stream('\n'.join(content)),'<< /Type /ExtGState /CA 0 /ca 0 /AIS false /BM /Normal >>','<< /Type /ExtGState /CA 1 /ca 1 /AIS false /BM /Normal >>']
models={'literal-correct':[shape([40,40,96,72])],'skip-clip-at-zero-opacity':[shape([24,24,144,104])],'install-empty-clip-at-zero-opacity':[],'fail-to-restore-opaque-paint':[]}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],comment='8.5.4/11.6.4.4: zero paint opacity does not suppress W n clip installation.',section=C['section'],all_probe_model=allmodel),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',iso=C['iso'],clip_rectangle=[40,40,96,72],fill_rectangle=[24,24,144,104],intersection=[40,40,96,72],subject='Both CA and ca are 0 before re W n. Both become 1 after the completed n and before the later fill.',controls=['Same W n under opacity1','Omitted W retains the larger fill rectangle','Independently painted flat intersection rectangle','Following page marker after all local Q restores'],normative='8.5.4 installs the intersection clip after path termination, including n without painting. 11.6.4.4 defines alpha constants for painting/compositing, not clip construction.',legality='q, gs and Q occur at page-description level with no unfinished paths. Each re is terminated by n or f before subsequent state operations. No font, image, external asset, mask, transparency group or optional content.',scope='Only clip installation while paint opacity is zero is new; basic clipping, alpha endpoints and q/Q restoration receive no additional credit.',oracle='All probes are rectangular opaque black/white interiors at least four page units from relevant clipping/paint boundaries. No antialiasing or color-rounding tolerance.'))
