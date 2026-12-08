# SPDX-License-Identifier: MIT
"""Original endpoint geometry for omitted child BM under caller Screen."""
from author_support import *
C=json.loads((P/'config.json').read_text());black=[0]*3;white=[255]*3
ops=[];regions=[];all_model=[]
def shape(r,rgb):return dict(rect=r,rgb=rgb)
base=[shape([16,16,128,80],black),shape([24,24,80,64],white),shape([48,40,32,32],black),shape([120,40,16,24],white)]
neg=[shape([16,16,128,80],black),shape([24,24,80,64],white),shape([120,40,16,24],white)]
for i,(name,form,negative) in enumerate([('subject','Implicit',False),('explicit-normal','Normal',False),('flat',None,False),('plain-form-negative','Plain',True),('explicit-screen-negative','ScreenGroup',True)]):
 dx=i*160;ops.append(f'q 1 0 0 1 {dx} 0 cm /Normal gs 0 g 16 16 128 80 re f 1 g 120 40 16 24 re f')
 if form is None:ops.append('1 g 24 24 80 64 re f 0 g 48 40 32 32 re f')
 else:ops.append(f'/Screen gs /{form} Do 0 g 120 40 16 24 re f')
 ops.append('Q')
 model=neg if negative else base
 all_model.extend(shape([x+dx,y,w,h],rgb) for s in model for x,y,w,h in [s['rect']] for rgb in [s['rgb']])
 probes=[('center',[52,44,24,24],white if negative else black),('left-white',[28,32,16,48],white),('right-white',[84,32,16,48],white),('top-white',[52,76,24,8],white),('bottom-white',[52,28,24,8],white),('caller-screen-restored',[124,44,8,16],white),('left-backdrop',[18,28,4,56],black),('bottom-backdrop',[32,18,64,4],black),('top-backdrop',[32,90,64,4],black),('right-backdrop',[138,28,4,56],black),('paper-below',[20,4,120,8],white),('paper-above',[20,100,120,8],white)]
 for n,(x,y,w,h),rgb in probes:regions.append(dict(id=name+'/'+n,rect=[x+dx,y,w,h],rgb=rgb))
ops.append('0 g 784 100 8 8 re f');all_model.append(shape([784,100,8,8],black));regions.append(dict(id='page/orientation',rect=[786,102,4,4],rgb=black));regions.append(dict(id='page/left-paper',rect=[4,24,8,64],rgb=white))
res='/ExtGState << /Normal << /BM /Normal >> /Screen << /BM /Screen >> >>'
paint='1 g 0 0 80 64 re f 0 g 24 16 32 32 re f'
def form(prefix='',group=True):
 return stream(prefix+paint,f'/Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 80 64] /Matrix [1 0 0 1 24 24] /Resources << {res} >> '+('/Group << /Type /Group /S /Transparency /CS /DeviceRGB /I true /K false >>' if group else ''))
page_res=res+' /XObject << /Implicit 5 0 R /Normal 6 0 R /Plain 7 0 R /ScreenGroup 8 0 R >>'
objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Count 1 /Kids [3 0 R] >>',f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {C["width"]} {C["height"]}] /Resources << {page_res} >> /Contents 4 0 R >>',stream('\n'.join(ops)+'\n'),form(),form('/Normal gs '),form(group=False),form('/Screen gs ')]
models={'literal-correct':base,'inherit-caller-Screen':neg,'leak-inner-Normal-to-caller':base+[shape([120,40,16,24],black)],'omit-group-paint':[shape([16,16,128,80],black),shape([120,40,16,24],white)]}
finish(dict(title=C['title'],id=C['slug'],**{'class':C['cls']},method=C['method'],section=C['section'],comment='11.6.6: group child BM starts Normal; caller Screen is restored after Do.',all_probe_model=all_model),objects,dict(width=C['width'],height=C['height'],regions=regions),models)
dump(C['proof'],dict(license='MIT',clause='11.6.6 pre-execution initialization bullet, printed page351',caller_blend='Screen',group=dict(isolated=True,knockout=False,color_space='DeviceRGB',bbox=[0,0,80,64],matrix=[1,0,0,1,24,24],implicit_inner_blend='Normal'),children=[dict(rgb=white,rect=[0,0,80,64]),dict(rgb=black,rect=[24,16,32,32])],literal_math='Normal: opaque black over white gives black. Screen: 1-(1-1)*(1-0)=1, hence white. Outer Screen over opaque black is the identity for both endpoint colors. No fractional alpha or channel rounding.',following_marker='After Do and before caller Q, black over a prepainted white marker remains white under restored caller Screen. A leaked inner Normal would blacken it.',controls=['explicit inner Normal group','independent page flat rectangles','ordinary Form with identical children inherits Screen','explicit inner Screen group gives the valid negative'],minimum_probe_margin_points=2,scope='One omitted-inner-BM reset assertion; no new generic group compositing, alpha reset, Form restore, basic blend formula or upstream equivalence credit.'))
