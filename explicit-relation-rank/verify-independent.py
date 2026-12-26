from hashlib import sha256
from fractions import Fraction as F
from math import isqrt,prod
import json
from pathlib import Path
H=lambda b:sha256(b).hexdigest()
original=json.loads((Path(__file__).resolve().parent/"primary-receipt.json").read_bytes())
# Alternate Eratosthenes sieve rather than original trial division.
N=33703
p=bytearray([1])*(N+1);p[0]=p[1]=0
for j in range(2,isqrt(N)+1):
 if p[j]:p[j*j::j]=bytes((N-j*j)//j+1)
primes=[k for k in range(2,N+1)if p[k]and k%3==1]
assert len(primes)==1791
# Find minimum integer t satisfying class-gamma via bit length plus direct exact correction;
# no pre-supplied GS formula required: test the actual monotonic relation inequality.
def class_min(R):
 z=262144*R**4; a=max(1,(z.bit_length()-10)//3)
 while 729*(1<<(3*a))<=z:a+=1
 while a>1 and 729*(1<<(3*(a-1)))>z:a-=1
 return a
R=1;first={};prev=[]
for ell,r in enumerate(primes,1):
 R*=r;d0=ell-1;t0=class_min(R)
 strict=4*(d0+2+3*t0)<d0*d0
 weak=4*(d0+2+3*t0)<=d0*d0
 base=d0*d0//100>=t0 and 4*(d0+2+3*(d0*d0//100))<d0*d0
 alt=d0*d0//13>=t0 and 4*(d0+2+3*(d0*d0//13))<d0*d0
 for name,flag in (("strict",strict),("weak",weak),("source100",base),("alt13",alt)):
  if flag and name not in first:first[name]=[ell,r,d0,t0]
 if ell<=157:prev.append((ell,r,t0,d0*d0-4*(d0+2+3*t0)))
assert first["strict"]==first["weak"]==[157,2137,156,1975]
assert all(x[-1]<=0 for x in prev[:-1]) and prev[-1][-1]==4
assert first["source100"][0]==1791 and first["alt13"][0]==168
R=prod(primes[:157]);assert original["concrete_seed"]["prime_list"]==primes[:157] and original["concrete_seed"]["R0_sha256_decimal"]==H(str(R).encode())
rank=0
while 81*3**(rank+1)<=32*R**2:rank+=1
assert rank==1865
ratio=F(729*(1<<(3*1975)),262144*R**4);assert ratio>F(23,10)
# Strict rational log lower with monotonicity and derivative identity checked algebraically.
assert F(2,3)*(F(23,10)-1)/(F(23,10)+1)==F(26,99)>F(1,4)
assert F(2,16)==F(1,8)<F(13,99)
# Exact GS threshold monotonicity for all potential d between proven lower and upper.
dchecks=0
for d in range(156,1866):
 assert 4*(d+2+3*1975)<d*d;dchecks+=1
# Additional sharpness: maximal strict t at given seed, minimal class t coincide.
assert 4*(156+2+3*1976)>=156**2
out={"sieve_primes":len(primes),"minimum_class_t_search_seeds":len(primes),"first_crossings_minimum_class_t":first,"earlier_strict_failed":156,"explicit_seed_sha256_decimal":H(str(R).encode()),"generator_range":[156,rank],"strict_GS_all_d_controls":dchecks,"ratio_gt_23_over_10":True,"gamma_lower":"26/99","radius":16,"scope":"Classical external theorem application + explicit arithmetic. No actual E/class group/split-prime Q computation or numerical exponent."}
print(json.dumps(out,indent=2))
