"""Independent public-policy audit; all heuristic actions, 8 fixed calibration
worlds per MPC policy. No hidden suffix used in decision reconstruction."""
from replay import *
from copy import deepcopy
def simple(q,b,links,alloc,t,kind):
 pressure=[min(4,len(x)) for x in q]
 due=[min(2,sum((2 if u else 1) for _,_,d,u in x if d==t+1)) for x in q]
 forecast=[sum((86*b[r]+7*(1000-b[r]))*(sum(i*p for i,p in enumerate(P[level(r,k)]))+U[level(r,k)]) for r in range(3))//100000 for k in range(2)]
 def val(a):
  ans=0
  for k,c in enumerate((a,4-a)):
   x=pressure[k];d=due[k];f=forecast[k];risk=10 if links[k].bit_count()>=2 else 5
   if kind==0:ans+=risk*c*(x*100+120*d)
   elif kind in (1,3):ans+=risk*(min(c*100,x*100+f)*100+min(c,d)*1800)-abs(c*100-x*100-f)*5
   else:ans+=risk*c*(x*90+120*d+f)-abs(c-2)*300
  if kind==3 and a!=alloc:ans-=18000
  return ans
 return max(range(1,4),key=val)
def forecast_events(r,b,old,h):
 x=r.draw(1000);g=0 if x<b[0] else (1 if x<b[0]+b[1] else 2);links=old[:];out=[]
 for _ in range(h):
  d=r.draw(100)
  if d>=86:g=(g+1+(d>=93))%3
  n=[];u=[]
  for k in range(2):
   l=level(g,k);j=0;d=r.draw(1000)
   while d>=P[l][j]:d-=P[l][j];j+=1
   n.append(j);u.append(r.draw(1000)<U[l])
   for j in range(3):
    bit=1<<j
    if links[k]&bit:
     if r.draw(1000)<(75 if l==2 else 35):links[k]^=bit
    elif r.draw(1000)<450:links[k]^=bit
  out.append((n,u,links[:]))
 return out
def sim(q,b,old,alloc,e,t):
 n,u,links=e;b=posterior(b,old,e);q=[x[:] for x in q];v=0
 for k in range(2):
  for j in range(n[k]):q[k].append((t*32+k*8+j,t,t+2,False))
  if u[k]:q[k].append((t*32+k*8+4,t,t+1,True))
  cap=(alloc if k==0 else 4-alloc) if links[k].bit_count()>=2 else 0
  served=sorted(q[k],key=lambda x:(x[2],not x[3],x[0]))[:cap]
  for x in served:q[k].remove(x);v+=10 if x[3] else 4
  for x in q[k][:]:
   if x[2]==t:q[k].remove(x);v-=12 if x[3] else 5
  v-=len(q[k])
 return q,b,links,v
def mpc(q,b,old,alloc,t,h):
 rng=Random(0x14cdde+stateid(q,b,old,alloc,t)*1777);scores=[0]*3
 for _ in range(12):
  w=forecast_events(rng,b,old,h)
  for a in range(1,4):
   qq=q;bb=b;ll=old;v=-2*(a!=alloc);aa=a
   for j,e in enumerate(w,1):
    qq,bb,ll,r=sim(qq,bb,ll,aa,e,t+j);v+=r
    if j<h:
     new=simple(qq,bb,ll,aa,t+j,1);v-=2*(new!=aa);aa=new
   scores[a-1]+=v
 return 1+max(range(3),key=scores.__getitem__)
def main():
 counts=collections.Counter()
 with open('traces.csv') as f:
  reader=csv.reader(f);next(reader)
  for (seed,p),group in itertools.groupby((list(map(int,r)) for r in reader),lambda r:tuple(r[:2])):
   rows=list(group)
   if not (3<=p<=6 or p in (7,8) and seed<int(sys.argv[1])+8):continue
   q=[[],[]];b=[334,333,333];links=[7,7];alloc=2
   for t,(e,row) in enumerate(zip(events(seed),rows)):
    q,b,links,v=sim(q,b,links,alloc,e,t);a=row[3]
    if t<47:
     expected=simple(q,b,links,alloc,t,p-3) if p<=6 else mpc(q,b,links,alloc,t,4 if p==7 else 8)
     assert a==expected,(seed,p,t,a,expected);counts[p]+=1
    alloc=a
 print(dict(counts));json.dump(dict(counts),open('control-receipt.json','w'))
if __name__=='__main__':main()
