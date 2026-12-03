import os,json,http.client
_hp=os.environ["MAKEFUN_ENV_URL"].split("://")[1].split(":")
HN,PT=_hp[0],int(_hp[1])
NM=[];ST=[];ROT=[]
def SQ(f,r):
 return r*4+f//2 if 0<=f<8 and 0<=r<8 and(f+r)%2==0 else -1
for i in range(32):
 r,f0=i//4,i%4;f=2*f0 if r%2==0 else 2*f0+1
 NM.append((f,r));ROT.append(SQ(7-f,7-r));e=[]
 for df,dr in((1,1),(1,-1),(-1,1),(-1,-1)):
  t=SQ(f+df,r+dr)
  if t>=0:e.append((t,SQ(f+2*df,r+2*dr),dr))
 ST.append(e)
VB={}
for i,(f,r) in enumerate(NM):
 a=r*7+(5 if 2<=f<=5 else 0)+(5 if r==0 else 0)+(9 if r==6 else 0)-(4 if f in(0,7) else 0)
 VB[i]=(100+a,300+int((7-abs(f-3.5)-abs(r-3.5))*3))
_x=[88172645463325252]
def _rnd():
 _x[0]=(_x[0]*2862933555777941757+3037000493)%(1<<64);return _x[0]
ZK={p:[_rnd() for _ in range(32)]for p in"bBwW"}
ZK["."]=[0]*32;SK=_rnd()
def jf(B,s,i,p,P,C,A):
 for t,l,dr in ST[i]:
  if l<0 or(p.islower() and(s=='b')!=(dr>0)):continue
  m=B[t]
  if m=='.'or m.lower()==s or B[l]!='.':continue
  B[i]='.';B[t]='.';B[l]=p
  if p.islower() and l//4==(7 if s=='b' else 0):A.append((tuple(P+[l]),tuple(C+[t])))
  else:
   n=len(A);jf(B,s,l,p,P+[l],C+[t],A)
   if len(A)==n:A.append((tuple(P+[l]),tuple(C+[t])))
  B[i]=p;B[t]=m;B[l]='.'
def gen(B,s):
 A=[];ms=[]
 for i in range(32):
  p=B[i]
  if p=='.'or p.lower()!=s:continue
  jf(B,s,i,p,[i],[],A)
  for t,l,dr in ST[i]:
   if p.islower() and(s=='b')!=(dr>0):continue
   if B[t]=='.':ms.append(((i,t),()))
 return(A,True)if A else(ms,False)
def do(B,mv,H):
 P,C=mv;p=B[P[0]];u=[]
 for q in(P[0],)+C:
  u.append((q,B[q]));H^=ZK[B[q]][q];B[q]='.'
 e=P[-1];u.append((e,'.'));z=p
 if p=='b'and e//4==7:z='B'
 if p=='w'and e//4==0:z='W'
 B[e]=z;H^=ZK[z][e]
 return u,H
def un(B,u,H):
 for q,old in reversed(u):
  H^=ZK[B[q]][q];B[q]=old;H^=ZK[old][q]
 return H
def ev(B,s):
 sc=0;mat=0;T=0
 for i,p in enumerate(B):
  if p=='.':continue
  T+=1;k=p.isupper()
  if p in'bB':sc+=VB[i][k];mat+=(100,300)[k]
  else:sc-=VB[ROT[i]][k];mat-=(100,300)[k]
 sc+=mat*(24-T)//48
 return sc if s=='b' else -sc
MATE=1000000
class Abort(Exception):pass
TT={};ND=[0];BUD=[0]
def srch(B,s,d,al,be,ply,ncp,pl,H):
 ND[0]+=1
 if ND[0]>BUD[0]:raise Abort()
 if ncp>=40:return 0
 mv,isc=gen(B,s)
 if not mv:return -MATE+ply
 if pl>=400:return 0
 if d<=0 and not isc:return ev(B,s)
 o='w' if s=='b' else 'b'
 ttm=None
 if d>0:
  key=H^(SK if s=='w' else 0);ent=TT.get(key)
  if ent:
   if ent[0]>=d:
    if ent[2]==0:return ent[1]
    if ent[2]==1:al=max(al,ent[1])
    else:be=min(be,ent[1])
    if al>=be:return ent[1]
   ttm=ent[3]
  mv.sort(key=lambda m:(m==ttm,sum(300 if B[c].isupper() else 100 for c in m[1])),reverse=True)
 a0=al;best=None
 for m in mv:
  u,H2=do(B,m,H)
  v=-srch(B,o,d-1,-be,-al,ply+1,0 if m[1] else ncp+1,pl+1,H2)
  H=un(B,u,H)
  if v>al:al=v;best=m
  if al>=be:break
 if d>0:TT[key]=(d,al,0 if a0<al<be else(1 if al>=be else 2),best if best is not None else ttm)
 return al
def choose(B,s,ncp,pl):
 mv,_=gen(B,s)
 if len(mv)<=1:return mv[0] if mv else None
 H=0
 for i in range(32):
  if B[i]!='.':H^=ZK[B[i]][i]
 BUD[0]=14000 if pl<150 else(9000 if pl<260 else 6000)
 ND[0]=0;best=mv[0];o='w' if s=='b' else 'b'
 for d in range(1,49):
  try:
   a=-10**9;bm=None;mv.sort(key=lambda m:m!=best)
   for m in mv:
    u,H2=do(B,m,H)
    v=-srch(B,o,d-1,-10**9,-a,1,0 if m[1] else ncp+1,pl+1,H2)
    H=un(B,u,H)
    if v>a:a=v;bm=m
   best=bm
  except Abort:break
 return best
def post(c,p,b):
 for att in range(2):
  try:
   c.request("POST",p,json.dumps(b),{"Content-Type":"application/json"})
   r=c.getresponse();return json.loads(r.read()),c
  except Exception:
   if att:raise
   c=http.client.HTTPConnection(HN,PT,timeout=60)
if __name__=='__main__':
 c=http.client.HTTPConnection(HN,PT,timeout=60)
 g,c=post(c,'/game',{})
 while g.get('status')!='done':
  if g['status']=='your_move':
   pos=g['position'].split();B=list(pos[0]);s=pos[1]
   mv=choose(B,s,int(pos[2]),g['plies'])
   name=''.join('abcdefgh'[NM[i][0]]+str(NM[i][1]+1)for i in mv[0])
   if name not in g['legal_moves']:name=g['legal_moves'][0]
   g,c=post(c,'/move',{'game':g['game'],'move':name})
  else:g,c=post(c,'/game',{})
