"""Effects for the toolkit's FX card, written as short Python instead of 300 lines of NDF.
from fx import *;  e=Effect('FX_ZZ_Name');  e.ring(size=..., life=...);  print(e.text())"""
OP='$/System/EvaluableIntrinsics/'; BANK='$/VFX_Bank/'
RING='GameData:/Assets/2D/FXFeedback2D/COC_Anneau_Onde_01.tga'; RING_WIDE='GameData:/Assets/2D/FXFeedback2D/COC_Anneau_large_Onde_01.tga'; FLASH='GameData:/Assets/2D/Fx/ImpactFlash.tga'
class Effect:
    def __init__(s,name,donor='FX_Destruction_Bateau',mobile=True,wait=2): s.wait=wait; s.name,s.donor,s.n,s.actions,s.mobile=name,donor,10,[],mobile
    def o(s,cls,*lines,label=''):
        s.n+=1; body='\n'.join('    '+l for x in lines for l in x.split('\n')); return '@object_%d %s%s (\n%s\n)'%(s.n,"'%s': "%label if label else '',cls,body) if body else '@object_%d %s (\n)'%(s.n,cls)
    def v(s,x):
        if isinstance(x,str): return x
        if isinstance(x,tuple): return s.o('TConstantFloat3','Value = ( %s )'%', '.join(repr(float(a)) for a in x))
        if isinstance(x,int): return s.o('TConstantInteger',*(['Value = %d'%x] if x else []))
        return s.o('TConstantFloat',*(['Value = %r'%float(x)] if x else []))
    def two(s,op,a,b): return s.o('TIntrinsicCall_2Param','Param0 = '+s.v(a),'Param1 = '+s.v(b),'Intrinsic = %sIntrinsicOperator%s'%(OP,op),label='BinopCall_\\"%s\\"'%{'Mul':'*','Add':'+','Sub':'-','Div':'/'}[op])
    def lerp(s,t,a,b): return s.o('TIntrinsicCall_3Param','Param0 = '+s.v(t),'Param1 = '+s.v(a),'Param2 = '+s.v(b),'Intrinsic = %slerp'%OP,label='BinopCall_\\"[]\\"')
    def call(s,f,*a): return s.o('TFunctionCall','EffectiveParams = [\n'+',\n'.join('    '+l.replace('\n','\n    ') for l in map(s.v,a))+'\n]','Function = '+f,label='BinopCall_\\"[]\\"')
    def lst(s,name,items): return name+' = [\n'+',\n'.join('    '+l.replace('\n','\n    ') for l in items)+'\n]'
    def ev(s,field,f): return s.o('TVersatileParticleEvolver','EvolveFunction = '+s.v(f),'Field = $/Particle/'+field)
    def ini(s,field,f): return s.o('TParticleInitialiserWithEvaluable','InitFunction = '+s.v(f),'Field = $/Particle/'+field)
    def sprite(s,texture,start,end,life,color=(1.,1.,1.),bright=1.,alpha=1.,tags=('NoZTest','SizeWorldDependent','NoZWrite'),opacity=0,position='&object_9',fade=2):
        """One picture that faces the camera and grows quickly, then slower. start/end: size in game units per point of parPower. fade: how the picture disappears (1 even, 2 early)."""
        left=BANK+'ParticleRemainingLifeRatio'; done=s.two('Sub',1,s.two('Mul',left,left)); f=left
        for _ in range(fade-1): f=s.two('Mul',f,left)
        evolve=[s.ev('Size',s.lerp(done,BANK+'ParticleCustomFloat_1',BANK+'ParticleCustomFloat_2')),s.ev('Alpha',s.two('Mul',f,float(alpha)))]
        mat=s.o('TMeshMaterial','Tags = [ %s ]'%', '.join("'%s'"%t for t in tags),"Textures = map[ ( 'OARTexture0', pair( w'%s', 0u ) ) ]"%texture,"MaterialType = 'Particle'")
        info=s.o('TFxElementRenderInfo','ViewVariantDescriptor = &"FXViewVariantDescriptor"','MeshMaterial = '+mat,'SortTriangles = True','Use3DRotation = True','ReductionFactor = 1.0')
        desc=s.o('TParticleDescriptor','Evolver = '+s.o('TParticleEvolver_List',s.lst('Evolvers',evolve)),'RenderInfo = '+info,'ParticleRenderer = $/VFX_Bank/StandardRenderer')
        init=[s.ini('Position',position),s.ini('Size',float(1)),s.ini('ColorRGB',tuple(color)),s.ini('Alpha',float(alpha)),s.ini('Opacity',opacity),s.ini('ColorMultiplier',float(bright)),s.ini('CustomFloat_1',s.two('Mul','&object_1',float(start))),s.ini('CustomFloat_2',s.two('Mul','&object_1',float(end)))]
        sp=s.o('TParticleSpawner','ParticleDescriptor = '+desc,s.lst('Initialisers',init),'ParticleLifetime = '+s.v(float(life)))
        s.actions.append(s.o('TParticleSpawnerActionBomb','Spawner = '+sp,'Count = '+s.v(1))); return s
    def bank(s,action,name='',**p):
        """Calls one of the game's own building blocks ($/VFX_Bank/...)."""
        m=',\n'.join("    ( '%s', %s )"%(k,s.v(x).replace('\n','\n    ')) for k,x in p.items()); s.actions.append(s.o('TActionCall',*(["_ShortDatabaseName = '%s'"%name] if name else []),'NamedParams = map[\n'+m+'\n]','Action = $/VFX_Bank/'+action,'TryToUseOrderedParamsAsNamedParams = True')); return s
    def raw(s,text): s.actions.append(text); return s
    def text(s):
        head=['InputParameters = [\n    @object_1 parPower: float,\n    @object_2 parPosition: float3,\n    @object_3 parDirection: float3 = @object_8 TIntrinsicCall_NParam (\n            Params = [\n                @object_6 TConstantInteger (\n                ),\n                &object_6,\n                @object_10 TConstantInteger (\n                    Value = 1\n                )\n            ]\n            Intrinsic = %sToVector\n        ),\n    @object_4 parRadius: float3 = @object_9 TIntrinsicCall_NParam (\n            Params = [ &object_6, &object_6, &object_6 ]\n            Intrinsic = %sToVector\n        ),\n    @object_5 parTerrain: float = &object_10\n]'%(OP,OP),"_ShortDatabaseName = '%s'"%s.name]
        if s.mobile: head.append('Mobile = @object_7 TMobileWithLocalRepereMatrixFactory (\n    DoNotInheritCentroid = True\n    Position = &object_2\n)')
        b='\n'.join('    '+l for x in head+[s.lst('Actions',[s.o('TSequentialAction',s.lst('Actions',s.actions+[s.o('TWaitInSec','Duration = '+s.v(float(s.wait)))]))])] for l in x.split('\n'))
        return '@statement "%s"\n    copied-from "%s"\n@definition\ndefinition is TSimultaneousActionForActionCallTemplate toplevel (\n%s\n)\n'%(s.name,s.donor,b)
class Stock:
    """An effect of the game itself under a new name, whole, with a few exact replacements."""
    def __init__(s,file,name,changes=()):
        import os,re
        p=os.path.join(os.path.dirname(os.path.abspath(__file__)),file)
        if not os.path.exists(p): raise SystemExit('%s is missing: effects.py tells how to make it from your own game'%file)
        t=open(p).read().replace('\r\n','\n')
        for a,b in changes: assert t.count(a)==1,a; t=t.replace(a,b)
        s.name=name; s.t=re.sub(r"_ShortDatabaseName = 'FX_\w+'","_ShortDatabaseName = '%s'"%name,re.sub(r'@statement "\w+"','@statement "%s"'%name,t,count=1),count=1).rstrip('\n')+'\n'
    def without(s,action):
        """Takes one part (a TActionCall) out, found by the name of the game's own action. Values that other parts share with it move to their first use there."""
        import re
        L=s.t.split('\n'); ind=lambda l:len(l)-len(l.lstrip()); k=[i for i,l in enumerate(L) if l.strip()=='Action = $/VFX_Bank/'+action]; assert len(k)==1,action
        a=k[0]
        while not ('TActionCall (' in L[a] and ind(L[a])==ind(L[k[0]])-4): a-=1
        b=k[0]
        while ind(L[b])>ind(L[a]): b+=1
        cut,rest=L[a:b+1],'\n'.join(L[:a]+L[b+1:])
        for n in sorted(set(re.findall(r'@object_(\d+)','\n'.join(cut))),key=int):
            m=re.search(r'&object_%s\b'%n,rest)
            if not m: continue
            i=next(i for i,l in enumerate(cut) if re.search(r'@object_%s\b'%n,l)); j=i
            while j==i or ind(cut[j])>ind(cut[i]): j+=1
            d=[cut[i][cut[i].index('@object_'+n):]]+cut[i+1:j]+[cut[j].rstrip().rstrip(',')]; assert '(' in d[0] and d[-1].strip()==')' and not re.search(r'@object_\d+','\n'.join(d[1:])),n
            at=rest.rfind('\n',0,m.start())+1; to=ind(rest[at:].split('\n')[0]); d=[d[0]]+[' '*(ind(l)-ind(cut[i])+to)+l.lstrip() for l in d[1:]]; rest=rest[:m.start()]+'\n'.join(d)+rest[m.end():]
        s.t=rest; return s
    def text(s): return s.t
def put(card,effect,drop=()):
    """Puts an effect into the FX card, in place of an older one with the same name."""
    import re
    raw=open(card,newline='').read(); crlf='\r\n' in raw; t=raw.replace('\r\n','\n'); parts=re.split(r'(?m)^(?=@statement )',t); keep=[p for p in parts[1:] if not any(p.startswith('@statement "%s"'%n) for n in (effect.name,*drop))]
    t=parts[0]+''.join(p.rstrip('\n')+'\n' for p in keep)+effect.text(); open(card,'w',newline='').write(t.replace('\n','\r\n') if crlf else t)
