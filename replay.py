"""Independent scalar event generator, bounded queue semantics and durable ledger replay."""
import csv,sys,json,itertools,hashlib,collections
P=((50,350,500,100,0),(0,150,450,350,50),(0,0,100,450,450))
U=(150,300,550); MASK=(1<<64)-1
class Random:
 def __init__(self,x):self.x=x
 def draw(self,n):
  self.x=(self.x+0x9e3779b97f4a7c15)&MASK;z=self.x
  z=((z^(z>>30))*0xbf58476d1ce4e5b9)&MASK
  z=((z^(z>>27))*0x94d049bb133111eb)&MASK
  return (z^(z>>31))%n
def level(r,k):return 1 if r==0 else (2 if r==k+1 else 0)
def events(seed):
 r=Random(seed);g=r.draw(3);links=[7,7];out=[]
 for t in range(48):
  d=r.draw(100)
  if d>=86:g=(g+1+(d>=93))%3
  normals=[];urg=[]
  for k in range(2):
   l=level(g,k);d=r.draw(1000);n=0
   while d>=P[l][n]:d-=P[l][n];n+=1
   normals.append(n);urg.append(r.draw(1000)<U[l])
   for j in range(3):
    bit=1<<j
    if links[k]&bit:
     if r.draw(1000)<(75 if l==2 else 35):links[k]^=bit
    elif r.draw(1000)<450:links[k]^=bit
  out.append((normals,urg,links[:]))
 return out
def posterior(b,old,e):
 n,u,links=e;weights=[]
 for r in range(3):
  w=86*b[r]+7*(1000-b[r])
  for k in range(2):
   l=level(r,k);w=w*P[l][n[k]]//10
   w=w*(U[l] if u[k] else 1000-U[l])//10
   for j in range(3):
    up=bool(old[k]&(1<<j));now=bool(links[k]&(1<<j))
    p=(1000-(75 if l==2 else 35) if now else (75 if l==2 else 35)) if up else (450 if now else 550)
    w=w*p//1000
  weights.append(w)
 total=sum(weights)
 if not total:return b
 x=weights[0]*1000//total;y=weights[1]*1000//total
 return [x,y,1000-x-y]
def stateid(q,b,links,a,t):
 pressure=[min(4,len(x)) for x in q]
 due=[min(2,sum((2 if u else 1) for _,_,d,u in x if d==t+1)) for x in q]
 z=pressure[0]
 for radix,val in [(5,pressure[1]),(3,due[0]),(3,due[1]),(5,min(4,b[1]//200)),(5,min(4,b[2]//200)),(3,a-1),(4,2*(links[0].bit_count()>=2)+(links[1].bit_count()>=2))]:z=z*radix+val
 return z
def loadmodel(path):
 lines=open(path).read().splitlines();table=[tuple(map(int,x.split())) for x in lines[1:]];assert int(lines[0])==len(table)==67500
 return table
def check(seed,policy,rows,tables=None):
 q=[[],[]];b=[334,333,333];links=[7,7];alloc=2
 # replicas are durable prefix logs, independently recovered via intersecting quorums
 logs=[[],[]];replicas=[[[],[],[]],[[],[],[]]];balances=[[1000]*8 for _ in range(2)];seen=set()
 totals=collections.Counter()
 assert len(rows)==48
 for t,(e,row) in enumerate(zip(events(seed),rows)):
  n,u,cur=e;assert row[:3]==[seed,policy,t];a,expected,*data=row[3:];assert 1<=a<=3
  b=posterior(b,links,e);links=cur
  reward=0;commits=[0,0];uc=[0,0];ex=[0,0];ue=[0,0]
  for k in range(2):
   for j in range(n[k]):q[k].append((t*32+k*8+j,t,t+2,False))
   if u[k]:q[k].append((t*32+k*8+4,t,t+1,True))
   active=[j for j in range(3) if links[k]&(1<<j)]
   if len(active)>=2:
    # At least one member of previous durable quorum remains accessible.
    durable=max((replicas[k][j] for j in active),key=len)
    assert durable==logs[k]
    for j in active:replicas[k][j]=durable[:]
    cap=alloc if k==0 else 4-alloc
    chosen=sorted(q[k],key=lambda x:(x[2],not x[3],x[0]))[:cap]
    for tx,created,deadline,urgent in chosen:
     assert tx not in seen and deadline>=t
     seen.add(tx);src=tx%8;dst=(src+1)%8;assert balances[k][src]>=1
     balances[k][src]-=1;balances[k][dst]+=1;logs[k].append(tx)
     q[k].remove((tx,created,deadline,urgent));commits[k]+=1;uc[k]+=urgent
     reward+=10 if urgent else 4;totals['latency_sum']+=t-created+1
    for j in active:replicas[k][j]=logs[k][:]
   assert commits[k]==0 or len(active)>=2
   assert all(logs[k][:len(x)]==x for x in replicas[k])
   assert sum(balances[k])==8000 and min(balances[k])>=0
   expired=[x for x in q[k] if x[2]==t]
   for x in expired:
    q[k].remove(x);ex[k]+=1;ue[k]+=x[3];reward-=12 if x[3] else 5
   reward-=len(q[k])
   totals['available_shard_ticks']+=bool(commits[k])
  assert sum(commits)<=4
  if t==47:assert a==alloc
  elif policy in (9,10) and tables is not None:
   v=tables[policy-9][stateid(q,b,links,alloc,t)];assert a==1+max(range(3),key=v.__getitem__)
  if t<47 and policy<3:assert a==policy+1
  reward-=2*(a!=alloc);alloc=a
  assert expected==reward and data==commits+uc+ex+ue+b,(seed,policy,t,expected,reward,data,commits+uc+ex+ue+b)
  totals['reward']+=reward;totals['commits']+=sum(commits);totals['urgent']+=sum(uc);totals['expired']+=sum(ex);totals['urgent_expired']+=sum(ue)
 totals['backlog']=sum(map(len,q));return dict(totals)
def main():
 tables=[loadmodel('q2027.txt'),loadmodel('q2029.txt')]
 ref={int(x['seed']):list(map(int,list(x.values())[1:])) for x in csv.DictReader(open('calibration.csv'))}
 metrics={p:collections.Counter() for p in range(11)};count=0;first=None
 with open('traces.csv') as f:
  reader=csv.reader(f);next(reader)
  for (seed,policy),group in itertools.groupby((list(map(int,r)) for r in reader),lambda r:tuple(r[:2])):
   rows=list(group);m=check(seed,policy,rows,tables);assert m['reward']==ref[seed][policy]
   metrics[policy].update(m);count+=1
   if first is None:first=(seed,policy,rows)
 assert count==len(ref)*11
 # Verify rejection of corrupted trace fields (separate copies).
 seed,p,rows=first;reject=0
 for field in [4,5,6,7,8,9,10,11,12,13,14,15]:
  copy=[x[:] for x in rows];copy[0][field]+=1
  try:check(seed,p,copy,tables)
  except AssertionError:reject+=1
 assert reject==12
 receipt={'episodes':count,'rounds':count*48,'mutations_rejected':reject,'invalid':0,'metrics':{str(p):dict(v) for p,v in metrics.items()}}
 json.dump(receipt,open('replay-receipt.json','w'),indent=2);print(json.dumps(receipt))
if __name__=='__main__':main()
