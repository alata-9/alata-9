import sys, lib
sys.argv=['build.py','out']
orig_ramp=lib.Track.ramp
def ramp(self,t0,t1,ease=None,**p):
    self.__dict__.setdefault('iv',[]).append((t0,t1)); return orig_ramp(self,t0,t1,ease,**p)
lib.Track.ramp=ramp
orig_render=lib.Doc.render
def render(self,T,aria,defs=''):
    ho=self.__dict__.get('_m')
    iv=[]
    for i,tr in enumerate(self.tracks):
        for a,b in getattr(tr,'iv',[]): iv.append((a,b,'trk%d'%tr.name))
    for a,b,L in self.events:
        if b-a>1e-6: iv.append((a,b,'line%d'%L.id))
    marks=self.marks; hs=marks.get('hold_start'); es=marks.get('erase_start')
    # drop idle-hold ambient ramps (pulses) that lie wholly in [hold_start, erase_start]
    iv=[x for x in iv if not (hs is not None and x[0]>=hs-1e-6 and x[1]<=es+1e-6)]
    iv.sort()
    bad=[]
    for i in range(len(iv)):
        for j in range(i+1,len(iv)):
            if iv[j][0] >= iv[i][1]-1e-3: break
            if abs(iv[j][0]-iv[i][0])<1e-6: continue     # same-slot parts of one step
            bad.append((iv[i],iv[j]))
    print(self.name,'intervals',len(iv),'overlaps',len(bad))
    for b in bad[:8]: print('   ',[(round(x[0],3),round(x[1],3),x[2]) for x in b])
    return orig_render(self,T,aria,defs)
lib.Doc.render=render
exec(open('build.py').read())
