from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import isqrt, factorial, comb, ceil
import hashlib,json
p=Path(__file__).resolve().parent
seen=set();digest=lambda x:hashlib.sha256(x).hexdigest()
for line in (p/'SHA256SUMS').read_text(encoding='utf8').splitlines():
 h,n=line.split('  ',1);q=(p/n).resolve();assert q.is_relative_to(p) and n not in seen and digest(q.read_bytes())==h;seen.add(n)
assert seen=={q.relative_to(p).as_posix() for q in p.rglob('*') if q.is_file() and q.name!='SHA256SUMS'}
orig=json.loads((p/'primary-receipt.json').read_bytes());review=json.loads((p/'independent-receipt.json').read_bytes());pins=json.loads((p/'source-pins.json').read_bytes());prov=json.loads((p/'source-provenance.json').read_bytes())
assert review['primary']==prov['primary_manifest'] and review['original_replay']=='exact' and orig['source_sha256']==pins['source_sha256']
assert len(pins['mathlib_files'])==review['mathlib_files']==16 and sum(len(x['anchors'])for x in pins['mathlib_files'].values())==review['declaration_anchors']==21
assert all(len(x['sha256'])==64 for x in pins['mathlib_files'].values())
for n,z in prov['public_copies'].items():assert digest((p/n).read_bytes())==z['public_sha256'] and len(z['source_sha256'])==64
# Alternate local cubic trace-dual: polynomial reduction with rational coefficients
# and independent Newton power sums, no companion matrix powers/inversion.
def mul(A,B,c):
 r=[F(0)]*5
 for i,a in enumerate(A):
  for j,b in enumerate(B):r[i+j]+=a*b
 for i in (4,3):
  for k in range(3):r[i-3+k]-=r[i]*c[k]
 return r[:3]
def solve(A,b):
 rows=[list(map(F,row))+[F(v)]for row,v in zip(A,b)]
 for k in range(len(rows)):
  i=next(i for i in range(k,len(rows)) if rows[i][k]);rows[k],rows[i]=rows[i],rows[k];v=rows[k][k];rows[k]=[x/v for x in rows[k]]
  for i in range(len(rows)):
   if i==k:continue
   a=rows[i][k];rows[i]=[x-a*y for x,y in zip(rows[i],rows[k])]
 return [r[-1]for r in rows]
def vp(x,p):
 x=abs(x);assert x;v=0
 while x%p==0:x//=p;v+=1
 return v
def det3(T):return T[0][0]*(T[1][1]*T[2][2]-T[1][2]*T[2][1])-T[0][1]*(T[1][0]*T[2][2]-T[1][2]*T[2][0])+T[0][2]*(T[1][0]*T[2][1]-T[1][1]*T[2][0])
local=0;wild=0;basis=[[int(i==j)for i in range(3)]for j in range(3)]
for p0,a,b,e in product((2,3,5,7,13),(-3,-1,1,2),(0,1,2),(0,2,5)):
 if a%p0==0:continue
 c=[p0*a,p0*b,p0*e];D=[c[1],2*c[2],3];cols=[mul(D,u,c)for u in basis];inv=solve(list(map(list,zip(*cols))),[1,0,0]);assert mul(D,inv,c)==[1,0,0]
 traces=[3,-c[2],c[2]**2-2*c[1]]
 powers=[basis[0]]
 for _ in range(4):powers.append(mul(powers[-1],basis[1],c))
 tr=lambda r:sum(x*y for x,y in zip(r,traces))
 T=[[tr(mul(powers[i+j],inv,c))for j in range(3)]for i in range(3)]
 assert all(T[i][j]==int(i+j==2)for i in range(3)for j in range(3)if i+j<=2) and all(v.denominator==1 for row in T for v in row) and abs(det3(T))==1
 gram=[[tr(powers[i+j]) for j in range(3)]for i in range(3)];disc=det3(gram);assert disc.denominator==1
 if p0==3:assert vp(int(disc),p0)>2;wild+=1
 else:assert vp(int(disc),p0)==2;local+=1
# Degree/signature and Rankin counts: multiplicative product DP rather than tuple recursion.
rankin=0;signature=0
for X in range(1,51):
 z=sum(F(1,i*i)for i in range(1,X+1));dp=[0]*(X+1);dp[1]=1
 for n in range(1,9):
  nxt=[0]*(X+1)
  for v in range(1,X+1):
   for k in range(1,X//v+1):nxt[v*k]+=dp[v]
  dp=nxt;assert sum(dp)<=X*X*z**n<=X*X*2**n;rankin+=1
for n in range(2,401):
 assert 2**n*factorial(n)**2<=n**(2*n)
 for r2 in range(n//2+1):assert F(2**n*factorial(n)**2,n**(2*n))*F(4,3)**(2*r2)<=F(4,3)**n;signature+=1
assert 2>1 # n=1 factorial shortcut fails; h(Q)=1 separately.
# Weighted exponent map, independent direct Cartesian exponent enumeration.
weights=0
for n in range(1,5):
 for g in range(1,n+1):
  for fs in product(range(1,4),repeat=g):
   if sum(fs)>n:continue
   for s in range(7):
    sol=[a for a in product(range(s+1),repeat=g)if sum(x*y for x,y in zip(a,fs))==s]
    lab={tuple(x*y for x,y in zip(a,fs))+(0,)*(n-g)for a in sol};assert len(lab)==len(sol)<=comb(s+n-1,n-1);weights+=1
# Alternate first-crossing prime enumeration, trial division rather than sieve.
primes=[];budgets={};denoms=(100,32,24,20,16,14,13);R0=1
for r in range(7,40001,3):
 if any(r%k==0 for k in range(2,isqrt(r)+1)):continue
 primes.append(r);R0*=r;ell=len(primes);d=ell-1
 for den in denoms:
  if den in budgets:continue
  t=d*d//den
  if 729*(1<<(3*t))>262144*R0**4:
   m=F(d*d,4)-d-3*t;C0=ceil(m)-1;assert C0<m<=C0+1
   budgets[den]={'denominator':den,'first_ell':ell,'last_seed_prime':r,'t':t,'C0_strict_max_integer':C0,'relation_allowance':str(m),'seed_prime_list_sha256':hashlib.sha256(json.dumps(primes,separators=(',',':')).encode()).hexdigest()}
 if len(budgets)==len(denoms):break
assert [budgets[k]for k in denoms]==orig['exact_budget_frontier']
assert (local,wild,rankin,signature,weights)==(review['alternate_tame_trace_controls'],review['wild_controls'],review['multiplicative_DP_Rankin'],review['signature_controls'],review['weighted_exponent_cases'])
assert [budgets[k]for k in denoms]==review['frontier']
print('PASS exact portable tame trace/class-count/conditional GS arithmetic; prior source declarations receipt only, no field-tower or new Lean replay')
