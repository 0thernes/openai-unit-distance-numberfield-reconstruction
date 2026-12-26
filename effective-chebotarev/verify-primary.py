from pathlib import Path
from math import isqrt
from fractions import Fraction as F
import json,hashlib,sys,urllib.request
P=Path(__file__).resolve().parent;A=P.parent
H=lambda b:hashlib.sha256(b).hexdigest()
prior_manifest_receipt='57c5a86b960f9f8036dd858d59dd11c824be82259b136d16554f7967e340e41e'
pins=[('https://arxiv.org/pdf/2105.14181v2','e02ada0e1352c7e3ee49afcffc04cdba8990843e4fb5543cab3d50bce9f890cd'),('https://arxiv.org/pdf/1903.02922','47ed5968f743f5933566fef03f80911fd7ca7a9b9f327625e3251df1cdffc633')]
if '--verify-citations' in sys.argv:
 for u,h in pins:assert H(urllib.request.urlopen(u,timeout=20).read())==h
primes=[p for p in range(7,2144,6) if all(p%d for d in range(2,isqrt(p)+1))]
assert len(primes)==158 and primes[-2:]==[2137,2143]
R0=1
for p in primes[:-1]:R0*=p
R1=R0*primes[-1]
assert R0.bit_length()==1479 and R1.bit_length()==1490
assert 10*729*2**(3*1975)>23*262144*R0**4
assert 729*2**(3*2001)>2**34*262144*R1**4
# exact log2 bounds from atanh and exponential series.
assert 2*F(1,3)<F(7,10)
# log 2 = 2 sum (1/3)^(2j+1)/(2j+1) > 2/3.
# exp(7/10)>2 from positive first five terms.
assert sum((F(7,10)**j)/[1,1,2,6,24][j] for j in range(5))>2
def budget(ell,t,R,p,bit_bound,rank,decimal_exponent):
 assert ell in (157,158)
 assert p%3==2 and p not in primes and all(p%d for d in range(2,isqrt(p)+1))
 assert p-1>=t+2
 # distinct units excluding residue3 and inverse3 robust to Frobenius convention
 residues=[a for a in range(1,p) if a not in (3,pow(3,-1,p))][:t]
 assert len(set(residues))==t and all((3-a)%p and (3*a-1)%p for a in residues)
 # upper root discriminant (2 p R^(2/3))^3 < 2^(3bit_bound).
 assert (2*p)**3 * R**2 < 2**(3*bit_bound)
 d0=ell-1;slack=d0*d0-4*(d0+2+3*t);assert slack>0
 n=2*(p-1)*3**(rank+1);S=310*t*bit_bound*n
 if ell==157:
  # radius16, gamma>1/4, ln2<1
  numerator=1;denominator=32*(6+2*S)
 else:
  # radius1, gamma>68/9; ln2<7/10
  numerator=85;denominator=63*(2+2*S)
 assert numerator*10**decimal_exponent>denominator
 return {'ell':ell,'seed_prime_max':primes[ell-1],'seed_bit_length':R.bit_length(),'t':t,'GS_scaled_slack':slack,'rank_upper':rank,'congruence_prime':p,
 'residue_classes':len(residues),'residue_list_sha256':H(','.join(map(str,residues)).encode()),'degree_upper':str(n),
 'root_discriminant_power_of_2_upper':bit_bound,'log2_Q_upper':str(S),'delta_rational_numerator':numerator,'delta_rational_denominator':str(denominator),
 'strict_decimal_lower_exponent':decimal_exponent}
# independent derivation: class rank fallback then genus rank theorem for cyclic cubic.
assert 81*3**1865<=32*R0**2<81*3**1866
r0=budget(157,1975,R0,1979,998,1865,905)
r1=budget(157,1975,R0,1979,998,2*(157-1),164)
r2=budget(158,2001,R1,2027,1006,2*(158-1),163)
assert r0['GS_scaled_slack']==4 and r1['GS_scaled_slack']==4 and r2['GS_scaled_slack']==1
# Linear algebra finite controls: each square-zero Jordan block size≤2, coinvariant rank counts blocks.
for a in range(157):
 for b in range(157-a):
  dim=a+2*b;coinv=a+b
  assert dim<=2*coinv<=312
assert 2*(157-1)==312 and 2*(158-1)==314
print(json.dumps({'status':'PASS','primary_relation_manifest':prior_manifest_receipt,'sources':[{'url':u,'sha256':h}for u,h in pins],'Chebotarev_absolute_discriminant_exponent':310,'fallback':r0,'genus_157':r1,'genus_158':r2,'scope':'Unconditional explicit sufficient numerical exponent bounds via cited classical theorems and original source transfer, no actual split primes Q or exact exponent; no Lean or record claim.'},indent=2))