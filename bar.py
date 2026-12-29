"""The bar in the name plate of a unit, and what stands behind it.
  python3 bar.py UNIT                      shows it
  python3 bar.py UNIT supply 8000 [go]     yellow supply bar (like the HEMTT), 8000 supplies in it. The unit loses its transport room
  python3 bar.py UNIT amount 5000 [go]     only the amount
Without "go" nothing is written. After it: reload the toolkit, repack. A cargo plane shows the slots of the add-on only while it has transport room."""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import wrdkit as k
os.chdir(k.MOD); P=lambda u:'source/units/%s.unit.wsd'%u; T=r'(?: : \w+)?'
def part(s,name): m=re.search(r'(?ms)^    %s%s = @object_\d+ TModuleSelector \(.*?^    \)\n'%(name,T),s); return m
def show(u):
    s=k.read(P(u)); g=lambda q:(lambda m:m[1] if m else '-')(re.search(q,s)); kind='supply' if re.search(r'IsSupply%s = True'%T,s) else 'transport' if re.search(r'IsTransporter%s = True'%T,s) else 'none'
    return '%s: bar %s, supplies %s, transport room %s, sign %s'%(u,kind,g(r'SupplyCapacity%s = ([\d.]+)'%T),'yes' if part(s,'Transporter') else 'no',g(r"NATOTextureName%s = '(\w+)'"%T))
def drop(s,name): # takes a module out; what others use of it is defined at its first user
    m=part(s,name)
    if not m: return s
    i=s.rfind('\n@statement',0,m.start()); j=s.find('\n@statement',m.end()); j=len(s) if j<0 else j; a,b=s[m.end():j],m[0]; head=s[i:m.start()] if i>=0 else s[:m.start()]; done=set()
    for q in re.findall(r'@(object_\d+)',b):
        if q in done or not re.search(r'&%s\b'%q,head+a): continue
        x=b.index('@'+q); y=b.index('(',x); n=0
        for e in range(y,len(b)):
            n+=(b[e]=='(')-(b[e]==')')
            if not n: break
        d=b[x:e+1]
        for r in re.findall(r'@(object_\d+)',d): # already defined by an earlier one
            if r!=q and r in done:
                x2=d.index('@'+r); n=0
                for e2 in range(d.index('(',x2),len(d)):
                    n+=(d[e2]=='(')-(d[e2]==')')
                    if not n: break
                d=d[:x2]+'&'+r+d[e2+1:]
        assert not re.search(r'&%s\b'%q,head),q; a=re.sub(r'&%s\b'%q,lambda _:d,a,count=1); done|=set(re.findall(r'@(object_\d+)',d))
    return s[:m.start()]+a+s[j:]
def supply(s,amount,donor='CH53'):
    if not part(s,'Supply'):
        q=part(k.read(P(donor)),'Supply')[0]; top=max(int(x) for x in re.findall(r'@object_(\d+)',s)); ren={o:'object_%d'%(top+1+i) for i,o in enumerate(re.findall(r'@(object_\d+)',q))}; q=re.sub(r'object_\d+\b',lambda m:ren.get(m[0],m[0]),q)
        same=re.search(r'CriticModule%s = .*?@(object_\d+) TModuleSelectorFilter'%T,s,re.S)[1]; q=re.sub(r'Selection = \[ &object_\d+ \]','Selection = [ &%s ]'%same,q); assert s.count('\n    ScannerConfiguration')==1; s=s.replace('\n    ScannerConfiguration','\n'+q.rstrip('\n')+'\n    ScannerConfiguration',1)
    s=re.sub(r'(SupplyCapacity%s = )[\d.]+'%T,lambda m:m[1]+'%.1f'%amount,s); s=drop(drop(s,'Transporter'),'TransporterCompany')
    s=re.sub(r'\n *(?:CanUnloadFromTransport|CanLoadUnit)%s = True'%T,'',s); s=re.sub(r"\n *Transporter%s = 'Transporter'"%T,'',s)
    if 'IsSupply' not in s: s,c=re.subn(r'IsTransporter(%s) = True'%T,r'IsSupply\1 = True',s); s=s if c else re.sub(r'(\n *)(CompanyName%s = )'%T,r'\1IsSupply = True\1\2',s,count=1)
    s=re.sub(r'NATO_Transport_(Helico|Vehic\w*)',r'NATO_Supply_\1',s)
    if 'CanSupplyUnit' not in s: s=re.sub(r'(\n *)(CanAskForSupply%s = True)'%T,r'\1CanSupplyUnit = True\1\2',s,count=1)
    return s
def check(s):
    assert s.count('(')==s.count(')')
    for p in re.split(r'(?m)^(?=@statement )',s): I=re.findall(r'@(object_\d+)',p); assert len(I)==len(set(I)) and not set(re.findall(r'&(object_\d+)',p))-set(I),'object numbers'
if __name__=='__main__':
    a=sys.argv[1:]; go='go' in a; a=[x for x in a if x!='go']
    if not a: print(__doc__); sys.exit()
    print(show(a[0]))
    if len(a)>2:
        s=k.read(P(a[0])); s=supply(s,float(a[2])) if a[1]=='supply' else re.sub(r'(SupplyCapacity%s = )[\d.]+'%T,lambda m:m[1]+'%.1f'%float(a[2]),s); check(s)
        if go: k.write(P(a[0]),s); print(show(a[0]))
        else: print('fits; write it with "go"')
