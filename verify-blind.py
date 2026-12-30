"""Frozen admission gate. No training, no tuning, all four endpoints required."""
import numpy as np, csv, json, statistics, hashlib
from pathlib import Path
controls=['constant1','constant2','constant3','maxweight','expected','forecast','hysteresis','mpc4','mpc8']
models={'rl1':'2027','rl2':'2029'}
def paired(x,y):
 d=x-y;m=float(d.mean());se=float(d.std(ddof=1)/len(d)**.5)
 return {'gain':m,'lower95':m-1.96*se,'upper95':m+1.96*se,'p95_normal_approx':True}
def sh(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
receipt={'preregister_sha256':sh('blind-preregister.json'),'engine_sha256':sh('engine.cpp'),'model_sha256':{m:sh('q'+m+'.txt') for m in models.values()},'banks':{},'no_training':True}
assert receipt['preregister_sha256']=='ef1f3f475ec485cbf88368a29efdfd747d73bd7f8e90fee5a1a8c06201642c2e'
assert receipt['engine_sha256']=='e10a6faa1be8ce9f9861d6b460f9ea637cf0a04285963fa31b1812d698c43e91'
assert receipt['model_sha256']=={'2027':'2a88c3f7aec0db7b10ffdf2d25c92d2c6dab6e933b3cd1f8853a74d739bdadfd','2029':'f96fe3a50dadf6b43c1a5210d6ece73a6087d971d9a6ac9fbf32b9dc1df25b92'}
for bank,start in [('A',770000),('B',780000)]:
 p=Path(bank);x=np.genfromtxt(p/'calibration.csv',delimiter=',',names=True)
 assert list(x.dtype.names)==['seed']+controls+list(models)
 assert len(x)==2048 and np.array_equal(x['seed'],np.arange(start,start+2048))
 replay=json.loads((p/'replay-receipt.json').read_text())
 assert replay['episodes']==2048*11 and replay['rounds']==2048*11*48
 assert replay['invalid']==0 and replay['mutations_rejected']==12
 cr=json.loads((p/'control-receipt.json').read_text())
 assert cr=={str(i):2048*47 for i in range(3,7)}|{'7':8*47,'8':8*47}
 times={k:[] for k in [8,9,10]}
 for row in csv.DictReader((p/'timing.csv').open()):
  k=int(row['policy']);col=['mpc8','rl1','rl2'][k-8]
  assert int(row['checksum'])==int(x[col].sum())
  times[k].append(float(row['seconds']))
 assert all(len(t)==5 for t in times.values())
 med={str(k):statistics.median(v) for k,v in times.items()}
 b={'range':[start,start+2048],'means':{k:float(x[k].mean()) for k in controls+list(models)},'replay':replay,'policy_independence':cr,'timing_median_seconds_2048':med,'endpoints':{}}
 for k,m in models.items():
  pp={c:paired(x[k],x[c]) for c in controls};timing=med['9' if k=='rl1' else '10']<=med['8']
  b['endpoints'][m]={'paired_all_controls':pp,'all_lower95_positive':all(v['lower95']>0 for v in pp.values()),'timing_pass':timing,'pass':timing and all(v['lower95']>0 for v in pp.values())}
 b['pass']=all(v['pass'] for v in b['endpoints'].values())
 receipt['banks'][bank]=b
receipt['pass']=all(b['pass'] for b in receipt['banks'].values());receipt['completed_once']=True
Path('blind-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
for k,b in receipt['banks'].items():
 print(k,'means:',b['means'],'timing:',b['timing_median_seconds_2048'])
 for m,e in b['endpoints'].items():print(m,e['pass'],e['paired_all_controls']['mpc8'])
print('Overall:',receipt['pass'])
