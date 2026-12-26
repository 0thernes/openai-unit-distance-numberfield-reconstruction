from pathlib import Path
from fractions import Fraction as F
from itertools import product
import hashlib,json,urllib.request,sys,math
P=Path(__file__).resolve().parent;B=P.parent
prov=json.loads((P/'source-provenance.json').read_bytes())
H=lambda b:hashlib.sha256(b).hexdigest()
members=29 # exact original private-manifest receipt; public CI does not re-read external paths
primary_manifest=prov['primary']['manifest_sha256']
old=json.loads((P/'primary-receipt.json').read_bytes())
citation_pins=[('https://arxiv.org/pdf/2105.14181v2','e02ada0e1352c7e3ee49afcffc04cdba8990843e4fb5543cab3d50bce9f890cd'),('https://arxiv.org/pdf/1903.02922','47ed5968f743f5933566fef03f80911fd7ca7a9b9f327625e3251df1cdffc633'),('https://cdn.openai.com/pdf/74c24085-19b0-4534-9c90-465b8e29ad73/unit-distance-proof.pdf','62b5de8cacdfbc0f13ae1940aa81659cd233e6945b936612fbeab0ab8ab3d383')]
if '--verify-citations' in sys.argv:
 for u,h in citation_pins:
    data=urllib.request.urlopen(u,timeout=30).read();assert H(data)==h and data[:4]==b'%PDF'
# Eratosthenes sieve independent of producer's residue-filtered trial division.
sieve=bytearray(b'\x01')*2144;sieve[0]=sieve[1]=0
for p in range(2,math.isqrt(2143)+1):
 if sieve[p]:sieve[p*p::p]=bytes(len(sieve[p*p::p]))
P0=[i for i in range(2144) if sieve[i] and i%3==1]
assert len(P0)==158 and P0[156:]==[2137,2143]
# Use exact integer minimal margins for each of 157/158 and both rank bounds.
ranks=[(157,1975,1979,1865,905),(157,1975,1979,312,164),(158,2001,2027,314,163)]
res=[];checked_d=0;residue_checks=0
for nm,(ell,t,a,dmax,expo) in zip(('fallback','genus_157','genus_158'),ranks):
 R=math.prod(P0[:ell]);d0=ell-1
 assert sieve[a] and a%3==2 and a not in P0[:ell] and a>3
 # Compute exclusion using multiplicative inverses via enumeration, not pow(-1).
 inv=next(x for x in range(1,a) if 3*x%a==1)
 units=[x for x in range(1,a) if math.gcd(x,a)==1 and x not in (3,inv)]
 chosen=units[:t];assert len(chosen)==t
 assert all(3 not in (x,next(y for y in range(1,a)if x*y%a==1)) for x in chosen);residue_checks+=len(chosen)
 # Check all actual possible d, not just d0.
 slack=min(d*d-4*(d+2+3*t) for d in range(d0,dmax+1));checked_d+=dmax-d0+1;assert slack>0
 n=2*(a-1)*3**(dmax+1)
 # Smallest integer B with exact RD upper by cubing positive terms.
 z=(2*a)**3*R**2;B0=(z.bit_length()+2)//3
 assert z<2**(3*B0) and z>=2**(3*(B0-1))
 S=310*t*B0*n
 g=F(729*2**(3*t),262144*R**4)
 if ell==157:
    assert g>F(23,10)
    gam=F(2,3)*(g-1)/(g+1);assert gam>F(26,99)>F(1,4)
    assert F(-2,16)>-F(1,8)-F(1,100) # arithmetic sanity
    assert F(-2,16)>-F(26,198)
    delta=F(1,32*(6+2*S))
 else:
    assert g>2**34;assert F(34,3)*F(2,3)==F(68,9)
    assert F(-2)>-F(68,18)
    delta=F(85,63*(2+2*S))
 # Exact original deliberately more conservative bound may use a larger
 # B than minimal; recompute exact published denominator separately.
 o=old[nm];Bpub=o['root_discriminant_power_of_2_upper'];assert Bpub>=B0
 Spub=310*t*Bpub*n
 pub=F(1,32*(6+2*Spub)) if ell==157 else F(85,63*(2+2*Spub))
 assert pub>F(1,10**expo) and delta>=pub
 assert o['degree_upper']==str(n) and o['log2_Q_upper']==str(Spub)
 assert o['seed_bit_length']==R.bit_length() and o['GS_scaled_slack']==slack
 assert o['residue_list_sha256']==H(','.join(map(str,chosen)).encode())
 assert F(o['delta_rational_numerator'],int(o['delta_rational_denominator']))==pub
 res.append({'ell':ell,'t':t,'rank_upper':dmax,'minimal_rd_power2':B0,'published_rd_power2':Bpub,'minimum_GS_slack':slack,'delta_exact_lower_numerator':str(pub.numerator),'delta_exact_lower_denominator':str(pub.denominator),'strict_lower_exponent':expo})
assert sum(F(7,10)**j/math.factorial(j)for j in range(5))>2
assert 81*3**1865<=32*math.prod(P0[:157])**2<81*3**1866
# Actual finite F3 nilpotent operator rank and coinvariant checks,
# verify norm polynomial directly, independent of generator Jordan argument.
nil=0;allmat=0
for n in (1,2,3):
 for flat in product(range(3),repeat=n*n):
    A=[list(flat[i*n:(i+1)*n])for i in range(n)];allmat+=1
    A2=[[sum(A[i][k]*A[k][j]for k in range(n))%3 for j in range(n)]for i in range(n)]
    if any(v for row in A2 for v in row):continue
    images={tuple(sum(A[i][j]*x[j]for j in range(n))%3 for i in range(n))for x in product(range(3),repeat=n)}
    rank=next(k for k in range(n+1)if 3**k==len(images))
    assert 2*rank<=n and n<=2*(n-rank)
    # sigma=I+A; characteristic 3 implies sigma^3=I and 1+sigma+sigma²=0.
    for i,j in product(range(n),repeat=2):
       I=int(i==j);sigma=(I+A[i][j])%3;sig2=(I+2*A[i][j]+A2[i][j])%3
       assert (I+sigma+sig2)%3==0
    nil+=1
out={'primary_manifest':primary_manifest,'manifest_members':members,'citation_pins':citation_pins,'citation_bytes_verified':'--verify-citations' in sys.argv,'budget_rows':res,'residue_inverse_checks':residue_checks,'all_possible_d_checks':checked_d,'F3_matrices':allmat,'square_zero_matrices':nil,'scope':'unconditional imported theorem stack; sufficient numerical exponents on unbounded sizes; no actual primes, Q, all-N, Lean or priority'}
print(json.dumps(out,indent=2))
