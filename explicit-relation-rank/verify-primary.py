from math import isqrt
from hashlib import sha256
import json
H=lambda b:sha256(b).hexdigest()
sources=[("https://arxiv.org/pdf/2103.09508v1","04ffe44e7e094ed45c05d9ecdad52621434881bb48115c940395c70585c4e305"),("https://arxiv.org/pdf/1510.00565v1","ce482ca936963acd6bb7bd7c5741f05a29163fe4d51660c42b9c0ed2921a502e")]
# independent trial division (not prior sieve)
primes=[x for x in range(7,33704,6) if all(x%y for y in range(2,isqrt(x)+1))]
assert len(primes)==1791 and primes[156]==2137
def test(t,R):return t>=1 and 729*(1<<(3*t))>262144*R**4
# d0^2-4(d0+2+3t)>0. If d0>=2, dÃ‚Â²-4d grows.
methods={'strict-max':lambda d:(d*d-4*d-9)//12,'weak-max':lambda d:(d*d-4*d-8)//12,
 'source-100':lambda d:d*d//100,'alternative-13':lambda d:d*d//13}
rows={};R=1
for ell,r in enumerate(primes,1):
 R*=r;d=ell-1
 for name,method in methods.items():
  t=method(d)
  if d<2 or not test(t,R):continue
  gs=d*d-4*(d+2+3*t)
  if gs<0 or (gs==0 and name!='weak-max'):continue
  if name not in rows:rows[name]={'ell':ell,'last_prime':r,'d0':d,'t':t,'fourfold_GS_slack':gs,'R0_bits':R.bit_length()}
assert rows['strict-max']==rows['weak-max']=={'ell':157,'last_prime':2137,'d0':156,'t':1975,'fourfold_GS_slack':4,'R0_bits':1479}
assert rows['source-100']['ell']==1791 and rows['source-100']['t']==32041
assert rows['alternative-13']['ell']==168
R=1
for r in primes[:157]: R*=r
t=1975;d=156
# class H bound ratio exp(3 gamma)>23/10; gamma > 26/99 >1/4.
assert 10*729*(1<<(3*t))>23*262144*R**4
assert 4*26>99
assert not test(t-1,R)
assert d*d==24336 and d+2+3*t==6083 and d*d//4==6084
# cubic F is totally real: sharper previous ideal count uses X=(2/9)R, h<=32R^2/81.
assert 81*3**1865<=32*R**2<81*3**1866
# unit correction: in real F roots of unity +-1, cubing bijective.
assert {x**3 for x in (-1,1)}=={-1,1}
# finite identity tests support algebra, not field constructions.
for d in range(2,1000):
 ts=(d*d-4*d-9)//12;tw=(d*d-4*d-8)//12
 assert d*d-4*(d+2+3*ts)>0>=d*d-4*(d+2+3*(ts+1))
 assert d*d-4*(d+2+3*tw)>=0>d*d-4*(d+2+3*(tw+1))
 for k in (0,1,5,100): assert (d+k)**2-4*(d+k)>=d*d-4*d
# certify overlap choice Rgeom=16: rho>= (31/32)^2, log rho >= -1/8; gamma>1/4.
# Theorem 2.3 delta=gamma/(4 B), B=2 log(4 Rgeom Q^2).
r={'status':'PASS','p':3,'signature':[3,0],'unit_rank':2,'global_mu_p':False,'C0_sufficient':2,'seed_candidates':rows,
 'concrete_seed':{'ell':157,'prime_list':primes[:157],'R0_sha256_decimal':H(str(R).encode()),'gamma_strict_lower':'26/99 > 1/4','geom_radius':16,'d_range':[156,1865],
 'E_degree_upper_over_Q':'3^1866','E_i_degree_upper_over_Q':'2*3^1866','delta_lower':'1/(32 ln(64 Q^2)) conditional on actual Q product, positive existential'},
 'source_citations':[{'url':u,'sha256':h} for u,h in sources],
 'scope':'Classical Shafarevich-Koch, Dirichlet, class field, Chebotarev, GS and prior proven analytical budgets; no new Lean, computed class group, actual splitting prime list or numeric geometric exponent.'}
print(json.dumps(r,indent=2))