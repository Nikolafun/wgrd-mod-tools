#!/usr/bin/env python3
"""wrdkit: builds whole mechanics for the mod from a short recipe. Everything it writes is ordinary toolkit source, so the toolkit loads, checks and packs it as usual.

  python3 wrdkit.py cruise recipes/cruise.json   planes (or launchers) with missiles that fly a planned route
  python3 wrdkit.py ballistic M270_MLRS          a launcher's missiles fly a plain ballistic arc, one target per missile
  python3 wrdkit.py loadout recipes/x.json       a "Customization options" menu: pictures, window, units, prices
  python3 wrdkit.py icons                        names of the icons for loadout menus
  python3 wrdkit.py effects                      writes effects.py into the FX card
  python3 wrdkit.py name UNIT "Text"             a new name for a unit, all languages
  python3 wrdkit.py set UNIT Property VALUE      changes one value at the top of a unit (ProductionPrice "[ 90, 200, 200, 200, 200 ]")
  python3 wrdkit.py find TEXT                    where a word is used in the source
  python3 wrdkit.py state                        next free number, new units, routes, effects
  python3 wrdkit.py log                          what the extension wrote in the last battle, shortened
Every command that writes keeps a copy of the changed files in _backup_wrdkit/<time>. "undo" brings the last one back."""
import sys,os,re,json,glob,time,shutil,hashlib,sqlite3
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
_c=os.path.join(HERE,'config.json'); _c=json.load(open(_c,encoding='utf-8')) if os.path.exists(_c) else {}
def _folder(k,env):
    v=os.environ.get(env) or _c.get(k)
    if not v and len(sys.argv)>1 and os.path.basename(sys.argv[0])=='wrdkit.py': sys.exit('"%s" is not set: copy config.example.json to config.json and fill in your folders'%k)
    return os.path.expanduser(v or '')
MOD=_folder('mod','WRD_MOD'); GAME=_folder('game','WRD_GAME') # the source folder of the mod, the installed game (only read)
OFFSET=json.load(open(os.path.join(MOD,'wrd_mod.json'),encoding='utf-8')).get('offset','MOD')+'_' if os.path.exists(os.path.join(MOD,'wrd_mod.json')) else 'MOD_' # prefix of the mod's own names
PACK='"Data~WarGame~PC~131544~NDF_Win" "pc/ndf/patchable/gfx/%s.ndfbin"'; STAMP=time.strftime('%Y%m%d_%H%M%S'); TR='assets/translations.wtrans'
def keep(p):
    b=os.path.join('_backup_wrdkit',STAMP); os.makedirs(b,exist_ok=True); q=os.path.join(b,p.replace('/','__'))
    if os.path.exists(q): return
    if os.path.exists(p): shutil.copy(p,q)
    open(os.path.join(b,'files.txt'),'a').write(p+('\n' if os.path.exists(p) else '\tnew\n'))
def read(p): return open(p,encoding='utf-8',newline='').read().replace('\r\n','\n')
def write(p,t): crlf=os.path.exists(p) and b'\r\n' in open(p,'rb').read(4000); keep(p); open(p,'w',encoding='utf-8',newline='').write(t.replace('\n','\r\n') if crlf else t); print('  wrote',p)
def unit(n): 
    for x in(n,OFFSET+n):
        p='source/units/%s.unit.wsd'%x
        if os.path.exists(p): return p
    sys.exit('no unit '+n+' in the source')
def token(key): v=int.from_bytes(hashlib.sha256(('wrdkit:'+key).encode()).digest()[:8],'little')&0x7dfffffffffffffe|1<<60; return v
def hexed(v): return v.to_bytes(8,'little').hex()
def texts(d): # {token: text}, all languages
    keep(TR); tmp='/tmp/wrdkit.db' if os.name!='nt' else os.path.join(os.environ['TEMP'],'wrdkit.db'); shutil.copy(TR,tmp); c=sqlite3.connect(tmp)
    vp=[v for (v,) in c.execute("select distinct vpath from entry where vpath like '%unites.dic'")]
    for t,s in d.items():
        for v in vp:
            for r in(t,t+1): c.execute('insert or replace into entry values(?,?,?)',(v,'shipped:%d'%r,s))
    c.commit(); c.close(); open(TR,'wb').write(open(tmp,'rb').read()); print('  names:',', '.join(d.values()))
CONST='source/ndf/constants'
def ids(): return [int(x) for f in glob.glob(CONST+'/*.wsd') for x in re.findall(r'^\s+object (\d+) is ',read(f),re.M)]
def constant(name,cls,fields,number=None):
    """fields: name -> (class property id, value); a value is True/False, a number or a '$/...' path."""
    p='%s/%s.ndf.wsd'%(CONST,hashlib.sha256(('new:'+name).encode()).hexdigest())
    if number is None: number=int(re.search(r'object (\d+) is',read(p))[1]) if os.path.exists(p) else max(ids()+[198])+1
    L=[]
    for k,(i,v) in fields.items():
        if isinstance(v,bool): t='0 = "%02x"'%v
        elif isinstance(v,int): t='3 = "%s"'%(v&0xffffffff).to_bytes(4,'little').hex()
        else: t='9 = "aaaaaaaa%s"'%number.to_bytes(4,'little').hex()
        L.append('            %s : %s from %s id %d%s'%(k,t,cls,i,'' if not isinstance(v,str) else ' imports ( "%s" )'%v))
    write(p,'@card unit v2\n@replace "new:%s"\n@source %s\n\n@op ndf_object "%s" seq 1 (\n    label "%s"\n    export "%s"\n    objects (\n        object %d is %s toplevel (\n%s\n        )\n    )\n)\n'%(name,PACK%'gdconstanteoriginal',name,name,name,number,cls,'\n'.join(L)))
E_='$/GFX/Everything/'; RT='TWeaponRuntimeExtensionDescriptor'
def route(u,points): constant('RouteLauncher_'+u,'TRouteLauncherDescriptor',{'Unit':(289,E_+'Descriptor_Unit_'+u),'Points':(290,points)})
def missile(m):
    """A steerable missile and its ammunition, made from the ATACMS cards. m: key, name, mesh, picture, speed, range, damage, radius, supply"""
    k=m['key']; u=OFFSET+'Descriptor_Missile_%s_Steerable'%k; a=OFFSET+'Ammo_'+k; t=token('missile '+k); base=OFFSET+'Descriptor_Missile_ATACMS_Steerable'
    s=read(unit(base)).replace(base,u); s=re.sub(r'@title "[^"]*"\n(@mesh "[^"]*"\n)?','@title "%s"\n'%m['name']+('@mesh "%s"\n'%m['fbx'] if m.get('fbx') else ''),s,count=1)
    s,n=re.subn(r"GameData:/Assets/3D/Units/Ammo/Missiles/\w+\.Ase2NdfBin",m['mesh'],s); assert n>=1
    s=s.replace('tok 264fbb5593185206','tok '+hexed(t)); s,n=re.subn(r'Maxspeed = [\d.]+','Maxspeed = %.1f'%m['speed'],s); assert n==1
    if not m.get('trail'): # without the long white smoke of the rocket
        s,n=re.subn(r",\n *@object_93 TActionDescriptorLaunchEffetOnSousMobile \(.*?SousMobile = 'FX_Fumee_Missile'\n *\)",'',s,flags=re.S); assert n==1,n
    if m.get('country'): s=s.replace("MotherCountry = 'US'","MotherCountry = '%s'"%m['country'])
    write('source/units/%s.unit.wsd'%u,s)
    constant('SteerableMissile_'+k,RT,{'MissileDescriptor':(268,E_+'Descriptor_Unit_'+u),'Selectable':(269,True),'UnitTargets':(270,True),'GroundTargets':(271,True),'SustainedPointGuidance':(272,True),'ControlledFlight':(274,True),'HelicopterMovementDonor':(275,E_+'Descriptor_Unit_'+OFFSET+'ATACMS_Flight')}); texts({t:m['name']})
    r={k:warhead(m,u,base)} # one missile, one or two warheads
    if m.get('cluster'): r[k+'_CL']=warhead(m,u,base,m['cluster'])
    return r
def warhead(m,u,base,cluster=None):
    """The ammunition. cluster: {"name", "damage", "radius"}; its values and its impact are those of the ATACMS."""
    k=m['key']+('_CL' if cluster else ''); a=OFFSET+'Ammo_'+k; name=cluster['name'] if cluster else m['name']; t=token('ammo '+k) if cluster else token('missile '+k); radius,damage=(cluster['radius'],cluster['damage']) if cluster else (m['radius'],m['damage'])
    s=read('source/weapons/Ammo_Roquette_ATACMS.weapon.wsd')
    for x,y in((r'@weapon "[^"]*"\n','@weapon "%s"\n'%a),(r'(@target [^\n]*\n)',r'\1@title "%s"\n'%name),(r'definition is TAmmunition \(','definition is TAmmunition autodescriptor ('),(r'    DescriptorId = [^\n]*\n',''),
        (r'\bName = tok \w+','Name = tok '+hexed(t)),(r'WeaponCursorType = \d+','WeaponCursorType = 2'),(r'TempsEntreDeuxTirs = [\d.]+','TempsEntreDeuxTirs = 1.5'),(r'NbTirParSalves = \d+u','NbTirParSalves = %du'%m.get('shots',4)),(r'AffichageMunitionParSalve = \d+u','AffichageMunitionParSalve = %du'%m.get('shots',4)),(r'PorteeMaximale = [\d.]+','PorteeMaximale = %.1f'%m['range']),(r'PorteeMaximaleBateaux = [\d.]+','PorteeMaximaleBateaux = %.1f'%m['range']),
        (r'PorteeMinimale = [\d.]+','PorteeMinimale = 52000.0'),(r'PorteeMinimaleBateaux = [\d.]+','PorteeMinimaleBateaux = 52000.0'),(r'DispersionAtMinRange = [\d.]+','DispersionAtMinRange = 520.0'),(r'DispersionAtMaxRange = [\d.]+','DispersionAtMaxRange = 520.0'),(r'RadiusSplashPhysicalDamages = [\d.]+','RadiusSplashPhysicalDamages = %.1f'%radius),(r'\bPhysicalDamages = [\d.]+','PhysicalDamages = %.1f'%damage),
        (r'RadiusSplashSuppressDamages = [\d.]+','RadiusSplashSuppressDamages = %.1f'%((1 if cluster else 2.5)*radius)),(r'TempsEntreDeuxSalves = [\d.]+','TempsEntreDeuxSalves = %.1f'%m.get('interval',1.5)),(r'TempsDeVisee = [\d.]+','TempsDeVisee = 0.5'),(r'SupplyCost = \d+u','SupplyCost = %du'%m['supply']),
        (r'InterfaceWeaponsTexture/\w+\.png','InterfaceWeaponsTexture/%s.png'%m['picture']),*(() if cluster else HE),(r'Descriptor_Unit_'+base,'Descriptor_Unit_'+u)):
        s,n=re.subn(x,y,s,count=1); assert n==1,x
    if m.get('icon'): # an own picture: a PNG with a transparent background, white, 2 to 1
        import loadout; from PIL import Image
        im=Image.open(os.path.join(HERE,m['icon'])).convert('RGBA'); q='icon_'+m['key'].lower(); keep('assets/images.wsic'); b,_=loadout.images('assets/images.wsic',q,{q:loadout.premul(im.resize((256,128),Image.LANCZOS))}); open('assets/images.wsic','wb').write(b); s=re.sub(r'GameData:/Assets/2D/Interface/Common/InterfaceWeaponsTexture/\w+\.png','GameData:/Assets/2D/Interface/SDK/F16Editor/%s.png'%q,s)
    write('source/weapons/%s.weapon.wsd'%a,s.rstrip('\n')+'\nmodules (\n)\n')
    constant('SteerableLauncher_'+k,RT,{'Ammunition':(267,E_+a),'LauncherFirePosition':(273,True)}); texts({t:name}); return a
HE=((r'    IsSubAmmunition = True\n',''),(r'Arme = \d+u','Arme = 3u'),(r'\bSuppressDamages = [\d.]+','SuppressDamages = 600.0'),(r'Puissance = [\d.]+','Puissance = 300.0'))
def rename(u,text):
    s=read(unit(u)); t=token('unit '+u); old=re.search(r'^    NameInMenuToken(?: : t1d)? = tok (\w+)',s,re.M)[1]; s=s.replace('tok '+old,'tok '+hexed(t)); s=re.sub(r'@title "[^"]*"','@title "%s"'%text,s,count=1); write(unit(u),s); texts({t:text})
def setting(u,prop,value):
    s=read(unit(u)); s,n=re.subn(r'(?m)^(    %s(?: : \w+)? = )[^\n]*'%re.escape(prop),lambda m:m[1]+value,s,count=1); assert n==1,'%s has no %s'%(u,prop); write(unit(u),s)
def cruise(file):
    r=json.load(open(file)); ammo={}; [ammo.update(missile(m)) for m in r['missiles']]
    for p in r['launchers']:
        if 'tab' in p: setting(p['unit'],'Factory',{'air':'7','naval':'12'}[p['tab']])
        f=unit(p['unit']); s=read(f); n=s.count('&"%s"'%p['replaces']); new='&"%s"'%ammo[p['missile']]; assert n==1 or new in s,(p,n); s=s.replace('&"%s"'%p['replaces'],new); s=re.sub(r'    UpgradeRequire = [^\n]*\n','',s); write(f,s)
        rename(p['unit'],p['name']); route(os.path.basename(f)[:-9],p.get('points',5))
def main():
    a=sys.argv[1:]
    if not a: return print(__doc__)
    a=[a[0]]+[os.path.abspath(x) if os.path.exists(x) else x for x in a[1:]]; os.chdir(MOD); c=a[0]
    if c=='cruise': cruise(a[1])
    elif c=='ballistic':
        for f in glob.glob(CONST+'/*.wsd'):
            t=read(f)
            if 'Descriptor_Unit_%s"'%a[1] in t and 'TRouteLauncherDescriptor' in t: write(f,re.sub(r'Points : 3 = "\w+"','Points : 3 = "00000000"',t)); return
        route(a[1],0)
    elif c=='loadout': import loadout; loadout.build(sys.modules['__main__'],a[1],HERE)
    elif c=='icons': import loadout; print(', '.join(loadout.ICONS))
    elif c=='effects':
        import effects,fx; p='source/fx/_fx.card.wsd'; keep(p)
        for f in effects.ALL: e=f(); fx.put(p,e,getattr(effects,'DROP',())); print('  effect',e.name)
    elif c=='name': rename(a[1],a[2])
    elif c=='set': setting(*a[1:4])
    elif c=='find':
        for r,_,fs in os.walk('source'):
            for f in fs:
                for i,l in enumerate(open(os.path.join(r,f),encoding='utf-8',errors='replace')):
                    if a[1] in l: print('%s:%d %s'%(f,i+1,l.strip()[:140]))
    elif c=='state':
        print('next free number',max(ids())+1); print('units',len(os.listdir('source/units'))); [print(' ',re.search(r'label "(.*?)"',t)[1],'route points',int.from_bytes(bytes.fromhex(re.search(r'Points : 3 = "(\w+)"',t)[1]),'little')) for t in map(read,glob.glob(CONST+'/*.wsd')) if 'TRouteLauncherDescriptor' in t]; print('effects',re.findall(r'@statement "(.*?)"',read('source/fx/_fx.card.wsd')))
    elif c=='log':
        seen={}
        for l in open(os.path.join(GAME,'wgrd_provider.log'),errors='replace'):
            k=re.sub(r'[0-9a-f]{8}|\d+','#',l.strip()); seen.setdefault(k,[0,l.strip()])[0]+=1
        for n,l in seen.values(): print('%4dx %s'%(n,l[:170]))
    elif c=='undo':
        l=sorted(x for x in os.listdir('_backup_wrdkit') if not x.endswith('_undone')); b='_backup_wrdkit/'+l[-1]
        for x in read(b+'/files.txt').split('\n'):
            if not x: continue
            p,_,new=x.partition('\t'); q=b+'/'+p.replace('/','__')
            if new: open(p,'rb').close(); shutil.move(p,b+'/removed__'+p.replace('/','__'))
            else: open(p,'wb').write(open(q,'rb').read())
            print('  back',p)
        os.rename(b,b+'_undone')
    else: print(__doc__)
if __name__=='__main__': main()
