"""Writes the texts and shapes of all menus into the names of the mod: one text a menu, one a picture. The add-on draws the menus from them (menus.h).
Run it after every new or changed menu: python3 menutexts.py go"""
import os,sys,json,re,sqlite3,shutil,unicodedata,time
W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,W); import wrdkit as k; os.chdir(k.MOD)
import loadout,describe,numpy as np
from PIL import Image,ImageDraw
def enc(s):
    v=0
    for q in s: v=v<<6|(ord(q)-47 if q.isdigit() else ord(q)-54 if q.isupper() else 37 if q=='_' else ord(q)-59)
    return v
A='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_'
def num(v): return A[v] if v<48 else A[48+(v>>6)]+A[v&63]
def runs(m): # rows one after the other, runs of off and on in turn
    f=m.reshape(-1); e=np.flatnonzero(np.diff(f.astype(np.int8)))+1; e=np.concatenate(([0],e,[len(f)])); L=list(np.diff(e))
    if f[0]: L=[0]+L
    o=''
    for v in L:
        v=int(v)
        while v>1023: o+=num(1023)+num(0); v-=1023
        o+=num(v)
    return num(m.shape[1])+num(m.shape[0])+o
BW,BH=170,90 # box of an option is 68 x 35
def shape(n):
    if n.startswith('pic:'):
        m=describe.picture(n[4:]); assert m is not None,n; z=min(BW/m.width,BH/m.height,.62*2.5); im=m.resize((max(1,round(m.width*z)),max(1,round(m.height*z))),Image.LANCZOS); s=1
    else: # 20 x 20 units, 1.1 of them high in an option
        q=8; im=Image.new('L',(26*q,24*q),0); g=ImageDraw.Draw(im); loadout.ICONS[n](g,3*q,2*q,q,255); im=im.crop(im.getbbox()); z=1.1*2.5/q; im=im.resize((round(im.width*z),round(im.height*z)),Image.LANCZOS)
    return np.asarray(im)>110
def plain(t):
    t=t.replace('\u00a0',' ').replace('×','x').replace('–','-').replace('ß','ss').replace('Ø','O').replace('ø','o').replace('Ł','L').replace('ł','l'); t=''.join(c for c in unicodedata.normalize('NFKD',t) if ord(c)<127); assert not set(t)&set('|^~'),t; return t
K=json.load(open(W+'menus.json')); P={}; T={}; seen={}
for n,v in K.items():
    M=json.loads(v['looks']); L=[]
    for title,O in M: L.append(plain(title)+''.join('^%s~%s~%d'%(plain(a),plain(b),P.setdefault(ic,len(P))) for ic,a,b,p in O))
    t='|'.join(L); q='M%05d_X'%v['menu']; assert seen.get(q,t)==t,(n,q); seen[q]=t; T[q]=t
for ic,i in P.items(): T['P%05d_X'%i]=runs(shape(ic))
T['P00999_X']=runs(shape('tank')) # the line of tanks on a shared card
print(len(K),'menus',len(P),'pictures','longest',max(map(len,T.values())),'all',sum(map(len,T.values())))
if 'go' in sys.argv:
    k.keep(k.TR); import tempfile; tmp=os.path.join(tempfile.gettempdir(),'mt.db'); shutil.copy(k.TR,tmp); c=sqlite3.connect(tmp); vp=[v for (v,) in c.execute("select distinct vpath from entry where vpath like '%unites.dic'")]
    old=W+'menutexts_keys.json'
    if os.path.exists(old): [c.executemany('delete from entry where vpath=? and reference=?',[(v,'shipped:%d'%r) for v in vp]) for x in json.load(open(old)) if x not in T for r in(enc(x),enc(x)+1)]
    for q,t in T.items():
        for r in(enc(q),enc(q)+1): c.executemany('insert or replace into entry values(?,?,?)',[(v,'shipped:%d'%r,t) for v in vp])
    c.commit(); print(len(vp),c.execute('pragma integrity_check').fetchone()); c.close(); open(k.TR,'wb').write(open(tmp,'rb').read()); json.dump(list(T),open(old,'w')); print(os.path.getsize(k.TR))
