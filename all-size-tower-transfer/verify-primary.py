from pathlib import Path
from itertools import product
from fractions import Fraction as F
import hashlib,json,math,sys
P=Path(__file__).resolve().parent;A=P.parent
H=lambda b:hashlib.sha256(b).hexdigest()
pins=json.loads((P/'source-pins.json').read_bytes())
# Prior private packet/source hashes were independently verified at sealing.
# Portable CI checks the retained public receipts and exact mathematics only.
members=sum(p['members'] for p in pins['predecessors'].values())
assert members==26
# Independent prime sieve and exact arithmetic.
sieve=bytearray([1])*2144;sieve[:2]=b'\0\0'
for p in range(2,math.isqrt(2143)+1):
 if sieve[p]:sieve[p*p::p]=bytes(len(sieve[p*p::p]))
primes=[p for p in range(2144) if sieve[p] and p%3==1]
assert len(primes)==158 and primes[-1]==2143
R0=math.prod(primes);t=2001;assert R0.bit_length()==1490
assert 157**2-4*(157+2+3*t)==1
a=2027;assert sieve[a] and a%3==2 and a-1>=t+2
S=t*310*1006*4052*3**315
assert (2*a)**3*R0**2<2**(3*1006)
old=json.loads((P.parent/'effective-chebotarev'/'primary-receipt.json').read_bytes())['genus_158']
assert int(old['log2_Q_upper'])==S and old['rank_upper']==314
gn=729*2**(3*t);gd=262144*R0**4
assert gn**10>2**349*gd**10
assert 2*255**128>256**128
assert F(349,30)-F(1,64)==F(11153,960)
alpha=F(11153,5760*(9+2*S));beta=F(19,10**164);gap=alpha-beta
assert gap>0
L1=6*(9+2*S);L2=math.ceil(2/gap);L=max(L1,L2)
assert L*gap>=2 and (L2-1)*gap<2 and L>=L1
# Independent finite p-group controls testing the normal-index lemma.
def checkgroup(name,elements,mul,p):
 ix={v:i for i,v in enumerate(elements)};n=len(elements);assert n>1
 M=[[ix[mul(x,y)]for y in elements]for x in elements]
 assert all(M[0][i]==i and M[i][0]==i for i in range(n))
 inv=[next(j for j in range(n)if M[i][j]==M[j][i]==0)for i in range(n)]
 assert all(M[M[i][j]][k]==M[i][M[j][k]]for i,j,k in product(range(n),repeat=3))
 def extend(H,g):
  R=set(H);R.add(g)
  while True:
   Z={M[i][j]for i in R for j in R}
   if Z<=R:return frozenset(R)
   R|=Z
 sub={frozenset({0})};todo=list(sub)
 while todo:
  H=todo.pop()
  for g in range(n):
   if g in H:continue
   X=extend(H,g)
   if X not in sub:sub.add(X);todo.append(X)
 normal=[H for H in sub if all(M[M[g][x]][inv[g]]in H for g in range(n)for x in H)]
 steps=0;maximal_cases=0
 for N in normal:
  if len(N)==1:continue
  proper=[K for K in normal if K<N]
  assert any(len(N)==p*len(K)for K in proper);steps+=1
  for K in proper:
   if any(K<J<N for J in proper):continue
   assert len(N)==p*len(K);maximal_cases+=1
 return {'group':name,'order':n,'subgroups':len(sub),'normal_subgroups':len(normal),'index_controls':steps,'maximal_normal_controls':maximal_cases}
groups=[]
for q in (3,9,27):groups.append(checkgroup('C'+str(q),list(range(q)),lambda x,y:(x+y)%q,3))
groups.append(checkgroup('C3xC3',list(product(range(3),repeat=2)),lambda x,y:tuple((u+v)%3 for u,v in zip(x,y)),3))
groups.append(checkgroup('C3^3',list(product(range(3),repeat=3)),lambda x,y:tuple((u+v)%3 for u,v in zip(x,y)),3))
groups.append(checkgroup('Heisenberg27',list(product(range(3),repeat=3)),lambda x,y:((x[0]+y[0])%3,(x[1]+y[1])%3,(x[2]+y[2]+x[0]*y[1])%3),3))
groups.append(checkgroup('C9 semidirect C3',list(product(range(9),range(3))),lambda x,y:((x[0]+pow(4,x[1],9)*y[0])%9,(x[1]+y[1])%3),3))
groups.append(checkgroup('dihedral8',list(product(range(4),range(2))),lambda x,y:((x[0]+(-1)**x[1]*y[0])%4,(x[1]+y[1])%2),2))
# Exact scale selection integer analog B=log base and copy-floor inequalities.
scale_controls=0
for base in (2,3,4,7,11):
 for f in (3,9,27,81):
  lower=base**f;upper=base**(3*f)
  for N in (lower,lower+1,(lower+upper)//2,upper-1,upper):
   deg=3
   while base**(3*deg)<=N:deg*=3
   assert base**deg<=N<base**(3*deg)
   for n in (1,min(N,base**deg),max(1,base**deg//2),min(N,2)):
    assert n<=N and (N//n)*n<=N and 2*(N//n)*n>=N
    scale_controls+=1
floor_controls=0
for N in range(1,301):
 for n in range(1,N+1):
  assert (N//n)*n<=N<((N//n)+1)*n and 2*(N//n)*n>=N
  floor_controls+=1
out={'source_sha256':pins['source']['sha256'],'predecessor_members':members,'S':str(S),'gamma_ratio_power_strict':True,'overlap_power_strict':True,'alpha_num':str(alpha.numerator),'alpha_den':str(alpha.denominator),'beta_num':str(beta.numerator),'beta_den':str(beta.denominator),'margin_num':str(gap.numerator),'margin_den':str(gap.denominator),'log2_threshold_field':str(L1),'log2_threshold_factor4':str(L2),'log2_threshold':str(L),'finite_group_controls':groups,'scale_boundary_controls':scale_controls,'copy_floor_controls':floor_controls,'scope':'all sufficiently large N by imported source tower/geometry; explicit sufficient positive exponent, no actual q or field, no full Lean, no exact exponent or frontier/priority claim'}
if '--compare'in sys.argv:assert out==json.loads((P/'primary-receipt.json').read_bytes())
print(json.dumps(out,indent=2))
