"""Loadout menus ("Customization options") for the armory, from a recipe: the pictures, the panel, the entries of the units.
Up to three lists with up to eight options. Every option (or combination) is a unit of the mod. See recipes/example_loadout.json."""
import os,re,json,math,struct,zlib,hashlib,glob
import numpy as np
from PIL import Image,ImageDraw,ImageFont
TGV,OFF=bytes.fromhex('01000c0041385238473842385f4c494e'),64
S=4; W0,H0,MX,MW,MY,PW,PX=538,320,0,538,0,431,107; FONT=None; LOW=False
def F(z): return ImageFont.truetype(FONT,int(z))
# ---- icons: name -> drawing, 20 x 20 units ----
def rocket(g,x,y,s,c): g.rounded_rectangle((x,y+8*s,x+20*s,y+12.5*s),radius=1.5*s,fill=c); g.rectangle((x+7*s,y+12*s,x+9*s,y+17*s),fill=c); g.rectangle((x+12*s,y+12*s,x+13.6*s,y+15.5*s),fill=c); g.rectangle((x+9*s,y+5*s,x+12.5*s,y+8*s),fill=c)
def rockets(g,x,y,s,c): g.rectangle((x+1*s,y+4*s,x+19*s,y+16*s),outline=c,width=int(2*s)); g.line((x+10*s,y+4*s,x+10*s,y+16*s),fill=c,width=int(1.6*s)); g.line((x+1*s,y+10*s,x+19*s,y+10*s),fill=c,width=int(1.6*s))
def jet(g,x,y,s,c): g.polygon([(x+a*s,y+b*s) for a,b in((10,1),(11.6,7),(19,13),(19,15),(11.6,13.4),(11.6,16),(14.5,18.5),(5.5,18.5),(8.4,16),(8.4,13.4),(1,15),(1,13),(8.4,7))],fill=c)
def mg(g,x,y,s,c):
    g.rectangle((x,y+8*s,x+13*s,y+11.5*s),fill=c); g.rectangle((x+13*s,y+9*s,x+20*s,y+10.4*s),fill=c); g.rectangle((x+6*s,y+11*s,x+10*s,y+16*s),fill=c); g.line((x+14*s,y+10*s,x+12*s,y+17*s),fill=c,width=int(1.3*s)); g.line((x+14*s,y+10*s,x+17*s,y+17*s),fill=c,width=int(1.3*s)); g.polygon([(x,y+8*s),(x,y+14*s),(x+3*s,y+11*s)],fill=c)
def missiles(g,x,y,s,c):
    for k,dx in enumerate((0,7,14)): t=(2,0,2)[k]; X=x+dx*s; g.polygon([(X,y+(t+4)*s),(X+2.2*s,y+t*s),(X+4.4*s,y+(t+4)*s),(X+4.4*s,y+18*s),(X,y+18*s)],fill=c); g.polygon([(X-1*s,y+20*s),(X,y+15*s),(X+4.4*s,y+15*s),(X+5.4*s,y+20*s)],fill=c)
def cruise(g,x,y,s,c): g.rounded_rectangle((x,y+8.5*s,x+20*s,y+12*s),radius=1.7*s,fill=c); g.polygon([(x+8*s,y+9*s),(x+5*s,y+3*s),(x+7.5*s,y+3*s),(x+12*s,y+9*s)],fill=c); g.polygon([(x+8*s,y+11.5*s),(x+5*s,y+17.5*s),(x+7.5*s,y+17.5*s),(x+12*s,y+11.5*s)],fill=c); g.polygon([(x,y+5*s),(x+2*s,y+5*s),(x+4.5*s,y+9*s),(x+4.5*s,y+11.5*s),(x+2*s,y+15.5*s),(x,y+15.5*s)],fill=c)
def bomb(g,x,y,s,c): g.ellipse((x+5.5*s,y+5*s,x+14.5*s,y+20*s),fill=c); g.polygon([(x+10*s,y+8*s),(x+5*s,y),(x+15*s,y)],fill=c)
def pod(g,x,y,s,c):
    g.rounded_rectangle((x,y+8*s,x+19*s,y+14*s),radius=3*s,fill=c); g.rectangle((x+7*s,y+4*s,x+12*s,y+8*s),fill=c)
    for r in(3,6): g.arc((x+15*s-r*s,y+3*s-r*s+4*s,x+15*s+r*s,y+3*s+r*s+4*s),-80,0,fill=c,width=int(1.5*s))
def tank(g,x,y,s,c): g.rounded_rectangle((x,y+11*s,x+20*s,y+17*s),radius=3*s,fill=c); g.polygon([(x+4*s,y+10*s),(x+6*s,y+5*s),(x+12*s,y+5*s),(x+14*s,y+10*s)],fill=c); g.rectangle((x+12*s,y+6*s,x+21*s,y+7.6*s),fill=c)
def eye(g,x,y,s,c): g.polygon([(x+a*s,y+b*s) for a,b in((0,10),(5,5),(10,3.5),(15,5),(20,10),(15,15),(10,16.5),(5,15))],outline=c,width=int(2*s)); g.ellipse((x+7*s,y+7*s,x+13*s,y+13*s),fill=c)
def engine(g,x,y,s,c):
    g.ellipse((x+4*s,y+4*s,x+16*s,y+16*s),outline=c,width=int(2.5*s))
    for k in range(8): t=k*math.pi/4; g.line((x+(10+6*math.cos(t))*s,y+(10+6*math.sin(t))*s,x+(10+9.5*math.cos(t))*s,y+(10+9.5*math.sin(t))*s),fill=c,width=int(3*s))
def none(g,x,y,s,c): g.ellipse((x+2*s,y+3*s,x+17*s,y+18*s),outline=c,width=int(2*s)); g.line((x+4.5*s,y+15.5*s,x+14.5*s,y+5.5*s),fill=c,width=int(2*s))
def shown(n): # an icon of the kit, or 'pic:name' for the game's own picture of a weapon
    if not n.startswith('pic:'): return lambda g,box,c,s: ICONS[n](g,(box[0]+(box[2]-20*s)/2)*S,(box[1]+(box[3]-20*s)/2)*S,S*s,c)
    import describe; m=describe.picture(n[4:]); assert m is not None,n
    def draw(g,box,c,s):
        z=min(box[2]/m.width,box[3]/m.height,.62); w,h=round(m.width*z*S),round(m.height*z*S); q=m.resize((w,h),Image.LANCZOS); g._image.paste(Image.new('RGBA',(w,h),c),(round((box[0]+box[2]/2)*S-w/2),round((box[1]+box[3]/2)*S-h/2)),q)
    return draw
ICONS=dict(rocket=rocket,rockets=rockets,jet=jet,mg=mg,missiles=missiles,cruise=cruise,bomb=bomb,pod=pod,tank=tank,eye=eye,engine=engine,none=none)
# ---- the look: colours of the game's own style guide ----
def over(*L):
    c=(0,0,0); a=0
    for r,g,b,k in L: n=k+a*(1-k); c=tuple((x*k+y*a*(1-k))/n for x,y in zip((r,g,b),c)); a=n
    return tuple(round(x) for x in c)+(round(a*255),)
# the dark look of the mod: measured from its own menus. Order red, green, blue, alpha
BAR=TITLE=(18,34,23,240); ROW=(7,15,9,228); LIST=(3,11,7,234); HOVER=(44,66,49,225); LINE=(74,102,80,179); GREEN=(159,208,153,255); LIME=(127,255,117,255); ORANGE=(255,168,69,255); WHITE=(255,255,255,255); BLACK=(0,0,0,255)
def cv(w,h,c): i=Image.new('RGBA',(w*S,h*S),c); return i,ImageDraw.Draw(i)
def framed(g,w,h): g.rectangle((0,0,w*S-1,h*S-1),outline=WHITE,width=round(1.5*S))
def g_main(): i,g=cv(538,102,(18,34,23,0)); g.rectangle((0,0,538*S-1,24*S-1),fill=BAR,outline=LINE,width=S); g.text((269*S,12*S),'Customization options',font=F(18*S),fill=GREEN,anchor='mm'); return i
def g_row(icon,name,val,price,look):
    i,g=cv(538,26,(ROW,WHITE,HOVER)[look]); c=BLACK if look==1 else WHITE
    if look==0: g.rectangle((0,0,538*S,S-1),fill=over(ROW[:3]+(ROW[3]/255,),(74,102,80,.35)))
    icon(g,(6,3,46,20),c,.9); g.text((60*S,13*S),name.upper(),font=F(15*S),fill=BLACK if look==1 else GREEN,anchor='lm')
    g.text((482*S,13*S),val,font=F(16*S),fill=BLACK if look==1 else LIME,anchor='rm'); g.text((528*S,13*S),price,font=F(16*S),fill=(190,96,0,255) if look==1 else ORANGE,anchor='rm')
    if look==2: framed(g,538,26)
    return i
def g_title(t): i,g=cv(431,28,TITLE); g.text((215*S,14*S),t,font=F(18*S),fill=GREEN,anchor='mm'); g.rectangle((0,0,431*S-1,28*S-1),outline=LINE,width=S); return i
def g_opt(icon,o,look):
    sel=look==1; i,g=cv(431,45,(LIST,WHITE,HOVER)[look]); c=BLACK if sel else WHITE; icon(g,(6,5,68,35),c,1.1); g.text((82*S,15*S),o[0],font=F(18*S),fill=BLACK if sel else LIME,anchor='lm'); g.text((82*S,33*S),o[1],font=F(14*S),fill=(60,70,50,255) if sel else GREEN,anchor='lm')
    g.text((418*S,22*S),o[2],font=F(20*S),fill=(190,96,0,255) if sel else ORANGE,anchor='rm')
    if look==2: framed(g,431,45)
    else: g.rectangle((0,0,431*S-1,45*S-1),outline=(74,102,80,110),width=S//2)
    return i
def pieces(pre,D):
    P=[(pre+'main',MW,102,MX,MY)]
    for l,n in enumerate(D): P+=[(pre+'row_%d_%d%s'%(l,i,k),MW,26,MX,MY+24+26*l) for k in('','_h','_p') for i in range(n)]
    for l,n in enumerate(D):
        t=24+26*len(D)+32; P+=[(pre+'pop_%d'%l,PW,28,PX,t-28)]+[(pre+'opt_%d_%d%s'%(l,i,k),PW,45,PX,t+45*i) for k in('','_on','_h') for i in range(n)]
    return P
def pictures(pre,M): # M: [(title, [(icon, name, text, price)])]
    r={pre+'main':g_main()}; pot=lambda w,h:(1024,256 if h>60 else 128 if h>40 else 64)
    for l,(nm,O) in enumerate(M):
        r[pre+'pop_%d'%l]=g_title(nm)
        for i,o in enumerate(O):
            ic=shown(o[0])
            for e,k in(('',0),('_p',1),('_h',2)): r[pre+'row_%d_%d'%(l,i)+e]=g_row(ic,nm,o[1],o[3],k)
            for e,k in(('',0),('_on',1),('_h',2)): r[pre+'opt_%d_%d'%(l,i)+e]=g_opt(ic,o[1:],k)
    return {n:premul(r[n].resize(pot(w,h),Image.LANCZOS)) for n,w,h,x,y in pieces(pre,[len(O) for _,O in M])}
def premul(im): a=np.asarray(im.convert('RGBA')).astype(np.uint16); a[:,:,:3]=(a[:,:,:3]*a[:,:,3:]+127)//255; return Image.fromarray(a.astype(np.uint8),'RGBA')
def tgv(im):
    r=np.asarray(im.convert('RGBA'))[:,:,[2,1,0,3]].tobytes(); b=b'ZIPO'+struct.pack('<I',len(r))+zlib.compress(r,9); W,H=im.size
    return struct.pack('<IIIIII',2,1,W,H,W,H)+TGV+bytes(16)+struct.pack('<II',OFF,len(b))+bytes(OFF-64)+b
def preview(pre,Q,M,file): # the closed menu and each opened list
    D=[len(O) for _,O in M]; V=[-1]+list(range(len(D))); out=Image.new('RGB',(W0+10,(H0+10)*len(V)),(60,66,52))
    for v,op in enumerate(V):
        c=np.full((H0,W0,3),(88,96,78),float)
        for n,w,h,x,y in pieces(pre,D):
            t=n[len(pre):].split('_'); l=int(t[1]) if len(t)>1 else 0; e=t[3] if len(t)>3 else ''; k=int(t[2]) if len(t)>2 else 0
            if y<0: continue
            if t[0]=='main' or (t[0]=='pop' and op==l) or (t[0]=='row' and k==0 and e==('h' if op==l else '')) or (t[0]=='opt' and op==l and e==('on' if k==0 else 'h' if k==1 else '')): q=np.asarray(Q[n].resize((w,h),Image.BILINEAR)).astype(float); c[y:y+h,x:x+w]=np.minimum(255,q[:,:,:3]+c[y:y+h,x:x+w]*(1-q[:,:,3:]/255))
        out.paste(Image.fromarray(c.astype(np.uint8)),(5,5+(H0+10)*v))
    out.save(file)
# ---- images.wsic ----
DIR=b'pc\\texture\\assets\\2d\\interface\\sdk\\f16editor\\'
def images(file,pre,Q,drop=()):
    d=open(file,'rb').read(); assert d[:8]==b'WSIC\4\0\0\0'; n=struct.unpack_from('<I',d,8)[0]; p=12; E=[]
    for _ in range(n):
        s=[]
        for z in(0,1): L=struct.unpack_from('<I',d,p)[0]; s.append(d[p+4:p+4+L]); p+=4+L
        _,ln,fl=struct.unpack_from('<III',d,p); off,ln2=struct.unpack_from('<QQ',d,p+28); assert ln==ln2; E.append((s[0],s[1],ln,fl,d[p+12:p+28],off)); p+=44
    E=[(a,b,ln,fl,m,d[p+off:p+off+ln]) for a,b,ln,fl,m,off in E if not any(b.startswith(DIR+q.encode()) for q in (pre,*drop))]
    for a,b,ln,fl,m,t in E: assert hashlib.md5(t).digest()==m,b
    for nm,im in Q.items(): t=tgv(im); E.append((b'commoncomponents.ppk',DIR+nm.encode()+b'.tgv',len(t),0x2000,hashlib.md5(t).digest(),t))
    h=b'';data=b'';at={}
    for k,(a,b,ln,fl,m,t) in enumerate(E):
        if m not in at: at[m]=len(data); data+=t # the same picture is stored once
        h+=struct.pack('<I',len(a))+a+struct.pack('<I',len(b))+b+struct.pack('<III',k,ln,fl)+m+struct.pack('<QQ',at[m],ln)
    return b'WSIC'+struct.pack('<II',4,len(E))+h+data,len(E)
# ---- the panel ----
PR={'Components':(17,341),'ComponentFrame@C':(9,342),'TextureDrawer':(9,167),'Texture':(9,168),'ComponentFrame':(9,169),'TextureFrame':(9,170),'ClipTextureToComponent':(0,171),'UsefulnessMask':(3,96),'FileName':(28,97),'MagnifiableWidthHeight':(33,173),'MagnifiableOffset':(33,331),'AlignementToFather':(33,174),'AlignementToAnchor':(33,175)}
CI={'TBUCKFramedTextureDescriptor':22,'TUIResourceTexture':11,'TUIFramePropertyRTTI':23,'TBUCKFramedContainerDescriptor':57}
def panel(name,slot,pre,D,first,text):
    f=lambda *a:struct.pack('<%df'%len(a),*a).hex(); ref=lambda i,c:'bbbbbbbb'+struct.pack('<II',i,CI[c]).hex(); L=[]; P=pieces(pre,D); FR='TUIFramePropertyRTTI'; PI='TBUCKFramedTextureDescriptor'
    def ob(i,c,props): L.append('        object %d is %s (\n%s        )\n'%(i,c,''.join('            %s : %d = "%s" from %s id %d%s\n'%(k.split('@')[0],PR[k][0],v,c,PR[k][1],x) for k,v,x in props)))
    end=first+1+4*len(P)
    ob(first,'TBUCKFramedContainerDescriptor',[('Components',struct.pack('<I',len(P)).hex()+''.join('09000000'+ref(first+1+4*k,PI) for k in range(len(P))),''),('ComponentFrame@C',ref(end,FR),'')])
    for k,(n,w,h,x,y) in enumerate(P):
        i=first+1+4*k; ob(i,PI,[('TextureDrawer','aaaaaaaa1b000000',' imports ( "$/UserInterface/UITextureDrawer_ColorMultiply" )'),('Texture',ref(i+1,'TUIResourceTexture'),''),('ComponentFrame',ref(i+2,FR),''),('TextureFrame',ref(i+3,FR),''),('ClipTextureToComponent','01','')])
        ob(i+1,'TUIResourceTexture',[('UsefulnessMask','00400100',''),('FileName',struct.pack('<I',text+k).hex(),' strings ( "GameData:/Assets/2D/Interface/SDK/F16Editor/%s.png" )'%n)])
        ob(i+2,FR,[('MagnifiableWidthHeight',f(w,h),'')]+([('MagnifiableOffset',f(x,y),'')] if x or y else [])); ob(i+3,FR,[('MagnifiableWidthHeight',f(w,h),'')])
    ob(end,FR,[('MagnifiableWidthHeight',f(W0,H0),''),('MagnifiableOffset',f(356+slot%32/16+(1/32 if slot>63 else 0),513.5 if 31<slot<64 else 455.5),''),('AlignementToFather',f(.5,0),''),('AlignementToAnchor',f(.5,0),'')])
    return '@card unit v2\n@replace "new:%s"\n@source "Data~WarGame~PC~131544~NDF_Win" "pc/ndf/patchable/ui/components.ndfbin"\n\n@op ndf_object "%s" seq 1 (\n    label "%s"\n    export "%s"\n    objects (\n%s    )\n)\n'%(name,name,name,name,''.join(L)),end
# ---- the command ----
def build(k,recipe,here): # k: the wrdkit module
    global FONT,LOW
    r=json.load(open(recipe)); FONT=next(p for p in(os.path.join(k.GAME,'bombard.ttf'),os.path.join(here,'bombard.ttf')) if os.path.exists(p)); LOW=bool(r.get('transport')); U=r['units']; co=r.get('coalition',0); name=r['menu']; assert re.fullmatch(r'\w+',name)
    r['auto']=r.get('auto',True)
    if r['auto'] and os.path.exists(os.path.join(here,'gamedata.pkl')): import describe; describe.fill(k,r)
    lists=r['lists']; D=[len(l['options']) for l in lists]; assert 1<=len(D)<=3 and min(D)>0 and 56+26*len(D)+45*max(D)<=320,'one to three lists; one list: up to five options, more lists: up to four each'
    U={u:(list(v) if isinstance(v,list) else [v])+[0]*3 for u,v in U.items()}; U={u:v[:3] for u,v in U.items()}; assert [0,0,0] in U.values(),'one unit must have only first options'; assert len({tuple(v) for v in U.values()})==len(U),'two units with the same options'
    for u,v in U.items(): assert all(x<(D[i] if i<len(D) else 1) for i,x in enumerate(v)),(u,v)
    for u,e in r.get('edit',{}).items(): tweak(k,u,e)
    def price(u):
        p=next((p for p in('source/units/%s.unit.wsd'%u,'source/units/DKWS_%s.unit.wsd'%u) if os.path.exists(p)),None); return int(re.search(r'ProductionPrice(?: : \w+)? = \[ (\d+)',k.read(p))[1]) if p else None
    base=next(u for u,v in U.items() if v==[0,0,0]); M=[]
    for l,x in enumerate(lists):
        O=[]
        for i,o in enumerate(x['options']):
            t=o.get('price')
            if t is None: # worked out from the units
                v=[0,0,0]; v[l]=i; u=next((u for u in U if U[u]==v),None); a,b=price(base),price(u) if u else None; assert a is not None and b is not None,'"price" is needed for option %s: one of the units is not in the source'%o['name']; t='%+d'%(b-a)
            O.append((o.get('icon','rocket'),o['name'],o.get('text',''),t))
        M.append((x['title'],O))
    for u in U:
        if not os.path.exists('source/units/%s.unit.wsd'%u): print('  note: %s is not in the source, taken as a unit of the game itself (the toolkit check tells if it does not exist)'%u)
    UI=glob.glob('source/ndf/interface_*')[0]; h=lambda s:hashlib.sha256(s.encode()).hexdigest(); T='export:ShowRoomResourceWargame2#MainContainerResource#ForegroundComponents'; att=UI+'/%s.ndf.wsd'%h(T); A=k.read(att); have=re.findall(r'"export:SkinMenuPanel_(\d+)"',A); mem=os.path.join(here,'menus.json'); K=json.load(open(mem)) if os.path.exists(mem) else {}
    looks=json.dumps(M); old=K.get(name); old=old if old and old['panel']<96 and (31<old['panel']<64)==LOW else None; twin=next((q for q,v in K.items() if v['looks']==looks and q!=name and v['panel']<16 and (31<v['panel']<64)==LOW),None); twin=None if old and not any(v['panel']==old['panel'] for q,v in K.items() if q!=name) else twin; used=set(); C=[]
    for f in glob.glob(k.CONST+'/*.wsd'):
        t=k.read(f)
        if 'TArmoryLoadoutDescriptor' in t: g=lambda q:int.from_bytes(bytes.fromhex(re.search(q+r' : 3 = "(\w+)"',t)[1]),'little'); C.append((re.search(r'Descriptor_Unit_(\w+)',t)[1],g('Menu'),f))
    used={m&255 for _,m,_ in C}; busy={m-160 if m>223 else m-144 if 160<=m<200 else m%8 if m<160 else m%8+8 for m in used}; slot=K[twin]['panel'] if twin else old['panel'] if old and not any(v['panel']==old['panel'] for q,v in K.items() if q!=name) else next((s for s in (range(32,56) if LOW else [*range(32),*range(64,96)]) if s not in busy and not any(v['panel']==s for q,v in K.items() if q!=name)),None); assert slot is not None,'all looks are in use: give two menus the same texts, or take one out'
    num=old['menu']&255 if old and old['panel']==slot else next(m for m in ([160+slot] if slot>63 else [144+slot] if slot>15 else range(slot if slot<8 else 192+slot,160 if slot<8 else 256,8)) if m not in used)
    num+=256*co # a menu of a coalition: 1 NORAD, 2 SOVKOR. Its units may be in a usual menu too
    for u,m,f in C:
        if u in U and m>>8==co and m!=num and not (old and m==old['menu']) and not (K.get(name) and m==K[name]['menu']): raise SystemExit('%s is already in menu %d'%(u,m))
    if not twin:
        pre='w%02d_'%slot; Q=pictures(pre,M); files=glob.glob(UI+'/*.wsd'); allt=[k.read(f) for f in files if 'SkinMenuPanel_%d"'%slot not in f]; ids=[int(x) for t in allt for x in re.findall(r'object (\d+) is ',t)]; txt=[int.from_bytes(bytes.fromhex(x),'little') for t in allt for x in re.findall(r'(?:type 28\n\s+bytes "|FileName : 28 = ")(\w{8})',t)]
        first,tx=max(ids)+1,max(txt)+1; nm='SkinMenuPanel_%d'%slot; t,end=panel(nm,slot,pre,D,first,tx); k.write(UI+'/%s.ndf.wsd'%h('new:'+nm),t)
        R={int(a):b for a,b in zip(have,re.findall(r'09000000(bbbbbbbb\w{16})',re.search(r'bytes "(\w+)"',A)[1]))}; assert len(R)==len(have); R[slot]='bbbbbbbb'+struct.pack('<II',first,57).hex(); q=sorted(R)
        k.write(att,re.sub(r'bytes "\w+"','bytes "%s"'%(struct.pack('<I',len(q)).hex()+''.join('09000000'+R[s] for s in q)),re.sub(r'refs \( .* \)','refs ( %s )'%' '.join('"export:SkinMenuPanel_%d"'%s for s in q),A)))
        b,n=images('assets/images.wsic',pre,Q); k.keep('assets/images.wsic'); open('assets/images.wsic','wb').write(b); print('  pictures',len(Q),'of',n); preview(pre,Q,M,os.path.join(here,name+'_preview.png')); print('  preview',name+'_preview.png')
    for u,m,f in C:
        if m==num and u not in U: print('  note: %s stays in this menu from before'%u)
    for u,v in U.items(): k.constant('SkinMenu_'+('C%d_'%co if co else '')+u,'TArmoryLoadoutDescriptor',dict(zip(('Unit','Menu','First','Second','Third'),((262,k.E_+'Descriptor_Unit_'+u),(263,num),(264,v[0]),(265,v[1]),(266,v[2])))))
    K[name]=dict(menu=num,panel=slot,looks=looks); json.dump(K,open(mem,'w'),indent=1); print('  menu %d, look %d, %d units'%(num,slot,len(U)))
def tweak(k,u,e): # weapons, amount, price and name of a unit in the source
    s=k.read(k.unit(u))
    for a,b in e.get('swap',{}).items():
        if '&"%s"'%b in s and '&"%s"'%a not in s: continue
        assert '&"%s"'%a in s,(u,'has no',a); s=s.replace('&"%s"'%a,'&"%s"'%b)
    if e.get('salvos'):
        m=re.search(r'Salves(?: : \w+)? = \[([^\]]*)\]',s); v=[x.strip() for x in m[1].split(',')]
        for i,n in e['salvos'].items(): v[int(i)]=str(n)
        s=s[:m.start(1)]+' '+', '.join(v)+' '+s[m.end(1):]
    k.write(k.unit(u),s)
    if 'price' in e: k.setting(u,'ProductionPrice','[ %d, 200, 200, 200, 200 ]'%e['price'])
    if 'name' in e: k.rename(u,e['name'])
