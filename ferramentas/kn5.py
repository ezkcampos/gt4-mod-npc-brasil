"""Leitor de KN5 do Assetto Corsa: texturas, materiais e malhas. Sozinho, lista o conteudo do arquivo."""
import struct,json,sys
import numpy as np
class R:
    def __init__(s,b): s.b=b; s.p=0
    def u(s,f):
        v=struct.unpack_from('<'+f,s.b,s.p); s.p+=struct.calcsize('<'+f); return v if len(v)>1 else v[0]
    def s(s):
        n=s.u('i'); v=s.b[s.p:s.p+n]; s.p+=n; return v.decode('utf8','replace')
def load(path):
    r=R(open(path,'rb').read()); assert r.b[:6]==b'sc6969'; r.p=6
    ver=r.u('I')
    if ver>5: r.u('I')
    tex={}
    for _ in range(r.u('i')):
        t=r.u('i')
        if t==0: continue
        n=r.s(); l=r.u('i'); tex[n]=r.b[r.p:r.p+l]; r.p+=l
    mats=[]
    for _ in range(r.u('i')):
        m=dict(name=r.s(),shader=r.s()); m['blend']=r.u('B'); m['atest']=r.u('B')
        if ver>4: m['depth']=r.u('i')
        m['props']={}
        for _ in range(r.u('i')):
            k=r.s(); m['props'][k]=r.u('f'); v=r.u('9f'); m['props'][k+'#']=v
        m['tex']={}
        for _ in range(r.u('i')):
            k=r.s(); r.u('i'); m['tex'][k]=r.s()
        mats.append(m)
    def node():
        c=r.u('i'); n=dict(cls=c,name=r.s()); k=r.u('i'); n['active']=r.u('B')
        if c==1: n['m']=np.array(r.u('16f')).reshape(4,4)
        elif c==2:
            n['cast'],n['vis'],n['transp']=r.u('3B'); nv=r.u('i')
            a=np.frombuffer(r.b,'<f4',nv*11,r.p).reshape(nv,11); r.p+=nv*44
            ni=r.u('i'); n['idx']=np.frombuffer(r.b,'<u2',ni,r.p).reshape(-1,3); r.p+=ni*2
            n['v']=a[:,:8]; n['mat']=r.u('i'); r.u('i'); r.u('ff'); r.u('4f'); n['rend']=r.u('B')
        elif c==3:
            n['cast'],n['vis'],n['transp']=r.u('3B')
            for _ in range(r.u('i')): r.s(); r.u('16f')
            nv=r.u('i'); a=np.frombuffer(r.b,'<f4',nv*19,r.p).reshape(nv,19); r.p+=nv*76
            ni=r.u('i'); n['idx']=np.frombuffer(r.b,'<u2',ni,r.p).reshape(-1,3); r.p+=ni*2
            n['v']=a[:,:8]; n['mat']=r.u('i'); r.u('i'); r.u('ff')
        n['ch']=[node() for _ in range(k)]
        return n
    return tex,mats,node()
def walk(n,M=np.eye(4),path=''):
    if n['cls']==1: M=n['m']@M
    p=path+'/'+n['name']
    yield n,M,p
    for c in n['ch']: yield from walk(c,M,p)
if __name__=='__main__':
    tex,mats,root=load(sys.argv[1])
    for k,v in tex.items(): print('T',k,len(v),v[:4])
    for i,m in enumerate(mats): print('M',i,m['name'],m['shader'],m['blend'],m['atest'],m['tex'],{k:round(v,2) for k,v in m['props'].items() if not k.endswith('#')} if len(sys.argv)>2 else '')
    tot=0
    for n,M,p in walk(root):
        if n['cls']!=1:
            q=(np.c_[n['v'][:,:3],np.ones(len(n['v']))]@M)[:,:3]; tot+=len(n['idx'])
            print('S',p[-75:],mats[n['mat']]['name'],len(n['idx']),'act',n['active'],n.get('rend'),q.min(0).round(2),q.max(0).round(2))
        elif not n['ch'] or any(w in n['name'] for w in('WHEEL','SUSP')): print('N',p[-70:],M[3,:3].round(3))
    print(tot)
