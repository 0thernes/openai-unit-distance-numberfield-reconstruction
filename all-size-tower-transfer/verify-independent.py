from pathlib import Path
import hashlib,json,math
from fractions import Fraction as F
P=Path(__file__).resolve().parent
pins=json.loads((P/'source-pins.json').read_bytes())
prov=json.loads((P/'source-provenance.json').read_bytes())
primary=prov['primary']['manifest_sha256'];num=len(prov['primary']['members'])
pre=sum(p['members'] for p in pins['predecessors'].values())
assert num==7 and pre==26
# Alternate trial division, not sieve, and expanded integer cross multiplication.
def prime(n):return n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))
r=[];n=2
while len(r)<158:
 if n%3==1 and prime(n):r.append(n)
 n+=1
assert len(r)==158 and r[-2:]==[2137,2143] and prime(2027) and 2027%3==2 and 2026>=2003
R=math.prod(r);assert R.bit_length()==1490
t=2001;d0=157;assert d0*d0-4*(d0+2+3*t)==1
for d in range(d0,315):assert d*d>4*(d+2+3*t)
S=310*t*(2*(2027-1))*1006*3**(314+1)
assert (2*2027)**3*R**2<2**3018
# gamma bound is exact after cancelling powers of two: (729)^10*2^(30t-180-349)>R^40
assert 729**10*2**(30*t-180-349)>R**40
# overlap ratio from midpoint disk. Strict Bernoulli follows (1-u)^m>1-mu, m>1, 0<u<1.
assert 255**128*2>256**128
g_coeff=F(349,30)-F(1,64);assert g_coeff==F(11153,960)
alpha=g_coeff/F(6*(9+2*S));beta=F(19,10**164);eps=alpha-beta;assert eps>0
L1=6*(9+2*S); L2=(2*eps.denominator+eps.numerator-1)//eps.numerator;L=max(L1,L2)
assert eps*(L2-1)<2<=eps*L2 and L>=L1
res=json.loads((P/'primary-receipt.json').read_bytes())
assert str(S)==res['S'] and str(L)==res['log2_threshold'] and str(alpha.numerator)==res['alpha_num'] and str(alpha.denominator)==res['alpha_den']
# Alternate integer scale implementation via recursive degree selection and end-point floor remainder.
controls=0
for base in [2,5,13,17]:
 for j in range(5):
  f=3**(j+1)
  lo=base**f; nextlo=lo**3
  for N in [lo,lo+1,lo*2,nextlo-2,nextlo-1,nextlo,nextlo+1]:
   d=3
   power=base**d
   while power**3<=N:power=power**3;d*=3
   assert power<=N<power**3
   for n in [1,2, max(1,N//3),max(1,N//2),N-1,N]:
    if n>N:continue
    m,rem=divmod(N,n)
    assert m>=1 and rem<n and m*n+rem==N and 2*m*n>=N
    controls+=1
# Finite sanity: square-zero action genus bound imported review, not re-prove. Exact normal maximal theorem analytic.
out=dict(status='PASS',primary_manifest=primary,primary_members=num,predecessor_members=pre,source_sha256=pins['source']['sha256'],critical_arithmetic=dict(S=str(S),alpha_num=str(alpha.numerator),alpha_den=str(alpha.denominator),beta_num=str(beta.numerator),beta_den=str(beta.denominator),log2_threshold=str(L),strict_GS_margin=1),alternate_scale_controls=controls,all_size_scope='For every integer N >= 2^L, lower bound >= N^(1+19/10^164) under imported established source theorem stack; no actual fields/prime list or Lean, no exact exponent or novelty claim.')
print(json.dumps(out,indent=2))
