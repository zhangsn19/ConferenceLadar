import numpy as np
from longitudinal import fit, calendar, POLICIES, RELEASES
from reproduce import load
R=sorted([r for r in calendar(load()) if r['count']!=''],key=lambda r:(r['venue'],r['edition']))
for status,lag,trend in [(False,None,True),(True,None,True),(True,0,True),(True,30,True),(True,90,True),(True,180,True),(True,30,False)]:
 m,b,p,e,h=fit(R,status,lag,trend)
 def features(r):
  v,t=r['venue'],r['edition']
  a={'venue_'+v:1,'year_'+str(t):1,'trend_'+v:t-2024,'post_'+v:int(t>=POLICIES.get(v,9999))}
  if lag is not None:a.update({k:int(r[k]>=lag) for k in RELEASES})
  return [a.get(k,0) for k in b]
 X=np.array([features(r) for r in R])
 y=np.log([r['count'] for r in R])
 assert np.max(abs(X@np.linalg.lstsq(X,y,rcond=None)[0]-p))<1e-8
 err=[]
 for i in range(len(R)):
  keep=np.arange(len(R))!=i
  coef,_,rank,_=np.linalg.lstsq(X[keep],y[keep],rcond=None)
  if rank==len(b):
   err.append(abs(y[i]-X[i]@coef-e[i]/(1-h[i])))
  else:assert h[i]>1-1e-8
 print(status,lag,trend,len(err),max(err));assert max(err)<1e-8
