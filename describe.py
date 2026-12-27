"""Texts and pictures of the loadout menus, made from the units themselves: which weapons each option carries, with the game's own names and weapon pictures.
Needs gamedata.pkl (made on this PC from the installed game, never published): objects, names of exports, texts, weapon pictures."""
import os,re,json,glob,pickle,struct,zlib
HERE=os.path.dirname(os.path.abspath(__file__)); G=None
def data():
    global G
    if G is None: G=pickle.load(open(os.path.join(HERE,'gamedata.pkl'),'rb'))
    return G
ref=lambda v:int(v[1:]) if isinstance(v,str) and re.fullmatch(r'#\d+',v) else None
def word(h): return data()['texts'].get(int.from_bytes(bytes.fromhex(h),'little')) if h else None
class Unit:
    """guns: [(ammunition, count of salvos)] in the order of the card"""
    def __init__(s,k,u):
        s.name=u; s.k=k; p='source/units/%s.unit.wsd'%u; s.guns=[]
        if os.path.exists(p):
            t=k.read(p); f=lambda q,d=None:(lambda m:m[1] if m else d)(re.search(r'\b%s(?: : \w+)? = "?([^\s"]+)'%q,t)); s.men=float(f('MaxDamages',0)); s.kind=int(f('Factory',0)); s.speed=[float(x) for x in re.findall(r'\bMaxspeed(?: : \w+)? = ([\d.]+)',t)]
            i=t.find('TWeaponManagerModuleDescriptor')
            if i>=0:
                w=t[i:]; e=re.search(r'Salves(?: : \w+)? = \[([^\]]*)\]',w); S=[int(x) for x in re.findall(r'-?\d+',e[1])]; w=w[:e.start()]
                for q in re.split(r'TMountedWeaponDescriptor',w)[1:]:
                    a=re.search(r'Ammunition(?: : \w+)? = &"(\w+)"',q); n=re.search(r'SalvoStockIndex(?: : \w+)? = (\d+)',q); n=int(n[1]) if n else 0
                    if a: s.guns.append((a[1],S[n]))
            s.armour=[int(x) for x in re.findall(r'BaseBlindage(?: : \w+)? = (\d+)',t)]
        else:
            O=data()['objects']; i=data()['units'][u]; d=dict(O[i][1]); s.kind=d.get('Factory',0); seen=set(); s.men=0; s.speed=[]; s.armour=[]; back={v:n for n,v in data()['exports'].items() if n.startswith(('Ammo_','DKWS_'))}
            def go(i):
                if i in seen: return
                seen.add(i); c,o=O[i]; d=dict(o)
                if c in('TUniteDescriptor','TAmmunition','TUIResourceTexture') or (c=='TUniteAuSolDescriptor' and len(seen)>1): return
                if 'MaxDamages' in d: s.men=d['MaxDamages']
                if 'Maxspeed' in d: s.speed.append(d['Maxspeed'])
                if c=='TArmorDescriptor': s.armour.append(d.get('BaseBlindage',0))
                if c=='TWeaponManagerModuleDescriptor':
                    S=d['Salves']
                    for t in d['TurretDescriptorList']:
                        for m in dict(O[ref(t)][1]).get('MountedWeaponDescriptorList',[]): e=dict(O[ref(m)][1]); s.guns.append((back.get(ref(e['Ammunition']),'#'+str(ref(e['Ammunition']))),S[e.get('SalvoStockIndex',0)]))
                    return
                def w(v):
                    if ref(v) is not None: go(ref(v))
                    elif isinstance(v,(list,tuple)): [w(x) for x in v]
                for q,v in o: w(v)
            go(i)
def ammo(k,a):
    p='source/weapons/%s.weapon.wsd'%a; K=('Arme','ProjectileType','PhysicalDamages','NbTirParSalves','AffichageMunitionParSalve','PorteeMaximale','PorteeMaximaleTBA','PorteeMaximaleHA','HitProbability','RadiusSplashPhysicalDamages')
    if os.path.exists(p):
        t=k.read(p); r={q:(lambda m:float(m[1]) if m else 0)(re.search(r'\b%s(?: : \w+)? = ([-\d.]+)'%q,t)) for q in K}; r['name']=word(re.search(r'^    Name(?: : \w+)? = tok (\w+)',t,re.M)[1]) if re.search(r'^    Name(?: : \w+)? = tok ([0-9a-f]{16})\b',t,re.M) else None; m=re.search(r'@title "([^"]*)"',t); r['name']=m[1] if m else r['name']; m=re.search(r'InterfaceWeaponsTexture/([^\'/]+)\.png',t); r['picture']=m[1].lower() if m else None; m=re.search(r'^    Caliber(?: : \w+)? = tok (\w+)',t,re.M); r['calibre']=word(m[1]) if m and re.fullmatch('[0-9a-f]{16}',m[1]) else None; r['sub']='IsSubAmmunition' in t; r['fire']='Fire_Napalm' in t; return r
    O=data()['objects']; i=int(a[1:]) if a[0]=='#' else data()['exports'].get(a); d=dict(O[i][1]); h=ref(d.get('HitRollRule')); d.update(dict(O[h][1]) if h else {}); r={q:d.get(q,0) for q in K}; r['name']=word(d.get('Name')); r['calibre']=word(d.get('Caliber')); t=ref(d.get('InterfaceWeaponTexture')); m=re.search(r'/([^/]+)\.png',str(O[t][1])) if t else None; r['picture']=m[1].lower() if m else None; r['sub']=bool(d.get('IsSubAmmunition')); return r
def picture(n): # the game's own picture of a weapon, or None
    from PIL import Image; import numpy as np
    b=data()['pictures'].get(n+'.tgv')
    if not b: return None
    w,h=struct.unpack_from('<II',b,8); z=b.index(b'ZIPO'); r=zlib.decompressobj().decompress(b[z+8:])
    if len(r)<w*h*4: return None
    a=np.frombuffer(r[:w*h*4],np.uint8).reshape(h,w,4); im=Image.fromarray((a[:,:,:3].max(2).astype(int)*a[:,:,3]//255).astype(np.uint8)); q=im.point(lambda v:255 if v>60 else 0).getbbox(); return im.crop(q) if q else None # white on black: how bright a point is, is how much of it is drawn

M=1.75/130 # the game's metres
def items(k,x): # what a unit carries: {name: [count, calibre, text of the ammunition, metres, accuracy, picture]}
    R={}
    for a,c in x.guns:
        q=ammo(k,a); n=re.sub(r'\s+',' ',(q['name'] or a).replace('\xa0',' ')).strip(); shot=q['ProjectileType'] in(1,4,5) or 'oquette' in a or 'HEAT' in (q['calibre'] or '') and x.kind==6; count=int(c*max(q['AffichageMunitionParSalve'],1)) if shot and c>0 else 0
        far=round(max(q['PorteeMaximale'],q['PorteeMaximaleTBA'],q['PorteeMaximaleHA'])*M/5)*5; cal=(q['calibre'] or '').replace(',','.'); cal=re.sub(r'(\d)mm','\\1 mm',cal)
        if n in R: R[n][0]=max(R[n][0],count); R[n][2]=max(R[n][2],far); continue
        he=q['PhysicalDamages'] if int(q['Arme'])==3 and shot else 0; wide=q['ProjectileType'] in(1,5) and far>10000
        if wide: cal=('cluster' if q['sub'] else 'HE %g'%he)+', %d m blast'%(round(q['RadiusSplashPhysicalDamages']*M/10)*10); he=0; cal+=', fire' if q.get('fire') else ''
        R[n]=[count,cal,far,q['HitProbability'],q['picture'],he]
    return R
def line(n,v,alone,option):
    c='%dx '%v[0] if v[0]>1 else ''; same=re.sub(r'\W','',option.lower()); same=re.sub(r'\W','',n.lower()) in same or same in re.sub(r'\W','',n.lower()); gun=re.match(r'[\d.]+ mm$',v[1] or '') and not v[0]
    if not alone: return c+(v[1]+' ' if gun else '')+n
    stat=[v[1]] if v[1] and (same or not gun) else []; far=v[2]; stat+=['%d m'%far if far<10000 else '%d km'%round(far/1000)]; stat+=['%d%%'%round(v[3]*100)] if v[3] and far<10000 else []; stat+=['HE %g'%v[5]] if v[5] else []
    return (c.strip()+(' ' if c and not v[1][:1].isdigit() and 0 else ', ' if c else '') if same else c+(v[1]+' ' if gun else '')+n+', ')+', '.join(stat)
def fill(k,r): # texts and pictures of a recipe; an option with "keep" stays as it is written, "none" keeps its sign
    U={u:(list(v) if isinstance(v,list) else [v])+[0]*3 for u,v in r['units'].items()}; U={u:tuple(v[:3]) for u,v in U.items()}; X={u:Unit(k,u) for u in U}
    for l,x in enumerate(r['lists']):
        rest={}; [rest.setdefault(v[:l]+v[l+1:],{}).__setitem__(v[l],u) for u,v in U.items()]
        best=max(rest.values(),key=lambda d:len(d)); pick={i:best.get(i) or next(u for u,v in U.items() if v[l]==i) for i in range(len(x['options']))}
        S={i:items(k,X[u]) for i,u in pick.items()}; least={n:min(s[n][0] if n in s else -1 for s in S.values()) for s in S.values() for n in s} # carried by all: how many of it
        inf=X[pick[0]].kind==6; men={X[u].men for u in pick.values()}; ar={tuple(X[u].armour[:2]) for u in pick.values()}; side=len({X[u].armour[0] for u in pick.values() if X[u].armour})<2; sp={round(X[u].speed[0]/52) for u in pick.values() if X[u].speed}
        for i,o in enumerate(x['options']):
            if o.get('keep'): continue
            D=[(n,[v[0]-least[n] if least[n]>0 else v[0]]+v[1:]) for n,v in S[i].items() if least[n]<0 or v[0]>least[n]]; plain=not D; D.sort(key=lambda t:(re.sub(r'\W','',o['name'].lower()) not in re.sub(r'\W','',t[0].lower()),-(t[1][0]>0)))
            if o.get('icon')=='none': o['text']='no weapon'; continue
            if plain: D=list(S[i].items())[:2] if len(S)>1 else list(S[i].items())
            T=[line(n,v,len(D)==1,o['name']) for n,v in D]; u=X[pick[i]]
            if inf and len(men)>1: T.insert(0,'%d men'%u.men)
            if not inf and u.kind in(8,9,10,12,13) and len(S)>1:
                if len(ar)>1 and u.armour: T.append('armour '+'/'.join('%d'%max(q-4,0) for q in u.armour[:2 if side else 1]))
                if len(sp)>1 and u.speed: T.append('%d km/h'%round(u.speed[0]/52))
            t=''
            for q in T:
                if len(t)+len(q)>58: break
                t+=(', ' if t else '')+q
            o['text']=t; pic=next((v[4] for n,v in D if v[4] and data()['pictures'].get(v[4]+'.tgv')),None)
            if pic: o['icon']='pic:'+pic
    return r
