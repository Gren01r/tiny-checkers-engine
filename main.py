import os,json,urllib.request,urllib.error
U=os.environ["MAKEFUN_ENV_URL"]
def post(p,d):
 r=urllib.request.Request(U+p,data=json.dumps(d).encode(),headers={"Content-Type":"application/json"})
 with urllib.request.urlopen(r) as x:return json.load(x)
def rf(i):
 r,k=divmod(i,4);return r,2*k+(r&1)
def ix(r,f):
 if r<0 or r>7 or f<0 or f>7 or (r+f)&1:return -1
 return r*4+(f//2)
NM=[];NB=[];NL=[]
for i in range(32):
 r,f=rf(i);NM.append("abcdefgh"[f]+str(r+1));s=[];l=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):s.append(ix(r+dr,f+df));l.append(ix(r+2*dr,f+2*df))
 NB.append(s);NL.append(l)
BD={0:(0,1),1:(2,3)}
def caps(b,i,p,path,out):
 king=p.isupper();foes="wW" if p in "bB" else "bB"
 dirs=range(4) if king else BD[0] if p=="b" else BD[1]
 got=False
 for d in dirs:
  m=NB[i][d];l=NL[i][d]
  if l<0 or b[l]!="." or m<0 or b[m] not in foes:continue
  nb=b[:];nb[i]=".";nb[m]=".";np=p
  if p=="b" and l>=28:np="B"
  if p=="w" and l<4:np="W"
  nb[l]=np;got=True
  if np!=p:out.append((path+[l],nb))
  elif not caps(nb,l,np,path+[l],out):out.append((path+[l],nb))
 return got
def moves(b,side):
 own="bB" if side=="b" else "wW";cap=[]
 for i in range(32):
  if b[i] in own:caps(b,i,b[i],[i],cap)
 if cap:return cap
 out=[]
 for i in range(32):
  p=b[i]
  if p not in own:continue
  dirs=range(4) if p.isupper() else BD[0] if p=="b" else BD[1]
  for d in dirs:
   l=NB[i][d]
   if l>=0 and b[l]==".":
    nb=b[:];nb[i]=".";np=p
    if p=="b" and l>=28:np="B"
    if p=="w" and l<4:np="W"
    nb[l]=np;out.append(([i,l],nb))
 return out
PST=[2,6,6,2,4,3,3,5,3,5,7,4,5,7,9,6,6,9,11,8,8,11,13,10,10,13,15,12,14,16,18,14]
def ev(b,side):
 s=0
 for i,p in enumerate(b):
  if p==".":continue
  if p=="b":
   s+=100+PST[i]+2*sum(1 for d in BD[0] if NB[i][d]>=0 and b[NB[i][d]]==".")
  elif p=="w":
   s-=100+PST[31-i]+2*sum(1 for d in BD[1] if NB[i][d]>=0 and b[NB[i][d]]==".")
  elif p=="B":s+=285+3*sum(1 for d in range(4) if NB[i][d]>=0 and b[NB[i][d]]==".")
  else:s-=285+3*sum(1 for d in range(4) if NB[i][d]>=0 and b[NB[i][d]]==".")
 return s if side=="b" else -s
N=[0];TT={}
def search(b,side,depth,alpha,beta,ply):
 N[0]+=1
 if N[0]>120000:return ev(b,side)
 key=("".join(b),side)
 hit=TT.get(key)
 if hit and hit[0]>=depth:
  if hit[2]==0:return hit[1]
  if hit[2]==1:alpha=max(alpha,hit[1])
  else:beta=min(beta,hit[1])
  if alpha>=beta:return hit[1]
 ms=moves(b,side)
 if not ms:return -100000+ply
 if depth==0:
  if abs(rf(ms[0][0][0])[0]-rf(ms[0][0][1])[0])==2:depth=1
  else:return ev(b,side)
 opp="w" if side=="b" else "b";best=-10**9;fl=1;a0=alpha
 ms.sort(key=lambda m:PST[m[0][-1]] if side=="b" else PST[31-m[0][-1]],reverse=True)
 for path,nb in ms:
  v=-search(nb,opp,depth-1,-beta,-alpha,ply+1)
  if v>best:best=v
  if best>alpha:alpha=best
  if alpha>=beta:break
 if depth>1:TT[key]=(depth,best,2 if best<=a0 else 1 if best>=beta else 0)
 return best
def choose(pos,legal):
 parts=pos.split();b=list(parts[0]);side=parts[1]
 ms=moves(b,side)
 if not ms:return None
 if len(ms)==1:return "".join(NM[i] for i in ms[0][0])
 opp="w" if side=="b" else "b";N[0]=0;TT.clear();best=None;bv=-10**9
 for path,nb in ms:
  v=-search(nb,opp,9,-10**9,10**9,1)
  if v>bv:bv=v;best=path
 s="".join(NM[i] for i in best)
 return s if s in legal else legal[0]
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done":return
  while g.get("status")=="your_move":
   mv=choose(g["position"],g.get("legal_moves") or [])
   if mv is None:g=post("/resign",{"game":g["game"]});break
   try:g=post("/move",{"game":g["game"],"move":mv})
   except urllib.error.HTTPError:g=post("/game",{})
main()
