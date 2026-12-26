from fractions import Fraction as F
from math import prod,isqrt
from json import load,dump,dumps
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
from functools import lru_cache

# All proof arithmetic is rational, no float or external package.
SCALE=10**45
K=80
def down(x):return F(x.numerator*SCALE//x.denominator,SCALE)
def up(x):return -down(-x)
def intervals(a,b):return (down(a),up(b))
def plus(X,Y):return (X[0]+Y[0],X[1]+Y[1])
def minus(X,Y):return (X[0]-Y[1],X[1]-Y[0])
def scale(X,r):return (X[0]*r,X[1]*r) if r>=0 else (X[1]*r,X[0]*r)
def log_unit(x):
    assert 1<=x<=2
    z=(x-1)/(x+1); z2=z*z
    s=F(0); term=z
    for k in range(K):
        s+=2*term/(2*k+1);term*=z2
    # all omitted coefficients bounded by 1/(2K+1)
    tail=2*term/((2*K+1)*(1-z2))
    return intervals(s,s+tail)
LN2=log_unit(F(2))
@lru_cache(None)
def ln(x):
    x=F(x); assert x>0
    m=0
    while x<1:x*=2;m-=1
    while x>2:x/=2;m+=1
    return plus(log_unit(x),scale(LN2,m))
def ln_interval(X):
    return ln(X[0])[0],ln(X[1])[1]
def atan_inv(n):
    x=F(1,n);s=sum(((-1)**k*x**(2*k+1)/F(2*k+1) for k in range(K)),F(0))
    return intervals(s,s+x**(2*K+1)/F(2*K+1))
PI=minus(scale(atan_inv(5),16),scale(atan_inv(239),4))
assert PI[0]>3 and PI[1]<4

def prime(p):
    return p>=2 and all(p%d for d in range(2,isqrt(p)+1))
def sym(D,p):
    if p==2:
        return 0 if D%2==0 else (1 if D%8 in (1,7) else -1)
    return 0 if D%p==0 else (1 if any(x*x%p==D%p for x in range(1,(p+1)//2)) else -1)
def text_decimal(x,d=15,direction='down'):
    q=x.numerator*10**d//x.denominator
    if direction=='up' and F(q,10**d)<x:q+=1
    return f"{q//10**d}.{q%10**d:0{d}d}"
def validate(T,S,ks,R,target):
    assert len(set(T))==len(T) and all(p>2 and prime(p) for p in T)
    assert len(set(S))==len(S) and all(prime(p) for p in S)
    assert sum(p%4==3 for p in T)%2==1
    assert set(ks)==set(S) and all(isinstance(k,int) and k>0 for k in ks.values())
    assert R>1
    D=4*prod(T)
    E={}; witness={}; chis={}
    for p in S:
        chi=sym(D,p);chis[p]=chi
        E[p]=2 if chi==0 else 1
        if p%4==1:witness[p]='mod4=1'
        else:
            q=next((q for q in T if sym(q if q%4==1 else 4*q,p)==-1),None)
            assert q is not None, ('inertia witness absent',p)
            witness[p]=q
    split=sum(v==1 for v in chis.values())
    # exact rational inequality (9) in Sawin v1
    lhs=len(T)+len(S)+split+1; rhs=F((len(T)-1)**2,4)
    assert lhs<=rhs
    lD=scale(sum_intervals(ln(F(q)) for q in T),1)
    lD=plus(lD,scale(LN2,2))
    # numerator: log(1-1/R) + (log2+log pi-1)/2 + ... - log(D)/8 - log(log(D)/2)/2
    num=plus(ln(1-1/R),scale(minus(plus(LN2,ln_interval(PI)),(F(1),F(1))),F(1,2)))
    num=plus(num,sum_intervals(scale(ln(F(ks[p]+1)),F(1,4*E[p])) for p in S))
    num=minus(num,scale(lD,F(1,8)))
    num=minus(num,scale(ln_interval(scale(lD,F(1,2))),F(1,2)))
    # denominator log(2R product+1) = log(2R) + sum... + log(1+1/(2R product)).
    # Product >=2^l, l=floor(k(2)/(2e(2))) if 2 in S. Bound correction <=1/(2R*2^l).
    den=plus(ln(2*R),sum_intervals(scale(ln(F(p)),F(ks[p],2*E[p])) for p in S))
    l=ks.get(2,0)//(2*E.get(2,1))
    den=(den[0],den[1]+1/(2*R*2**l))
    # For the large certificate use much stronger correction from product >=2^floor(sum exponents)
    l=sum(F(ks[p],2*E[p]) for p in S)
    den=(den[0],den[1]-1/(2*R*2**(ks.get(2,0)//(2*E.get(2,1))))+1/(2*R*2**(l.numerator//l.denominator)))
    assert num[0]>0 and den[0]>0
    margin=num[0]-target*den[1]
    assert margin>0, 'target not certified'
    return dict(T=T,S=S,k=ks,R=str(R),target=str(target),ramified_count=sum(v==0 for v in chis.values()),split_count=split,inert_count=sum(v==-1 for v in chis.values()),gs_lhs=lhs,gs_rhs=str(rhs),witness=witness,kronecker=chis,num_lower=text_decimal(num[0],20),num_upper=text_decimal(num[1],20,'up'),den_lower=text_decimal(den[0],20),den_upper=text_decimal(den[1],20,'up'),delta_lower=text_decimal(num[0]/den[1],20),delta_upper=text_decimal(num[1]/den[0],20,'up'),margin_lower=text_decimal(margin,20))
def sum_intervals(xs):
    out=(F(0),F(0))
    for x in xs:out=plus(out,x)
    return out
def main():
    baselineT=[3,5,7,11,13,17,19,23,29,31,37,41,43]
    baselineS=[2,3,5,7,11,13,17,19,23,29,47,71,79,97,101,107,109,139,151,163,167,179]
    baselineK=[50,31,21,17,14,13,12,11,10,10,8,7,7,7,7,7,7,6,6,6,6,6]
    base=validate(baselineT,baselineS,dict(zip(baselineS,baselineK)),F(72),F(14114,10**6))
    # Exact fixed R =65/2. Search floats are NOT part of the proof.
    best=load(open(HERE/'parameters.json',encoding='utf8'))
    assert best['R']=='65/2' and best['target']=='31721/1000000'
    result=validate(best['T'],best['S'],{int(p):k for p,k in best['k'].items()},F(best['R']),F(best['target']))
    for label,r in [('baseline',base),('candidate',result)]:
        print(label,{k:v for k,v in r.items() if k not in ['T','S','k','witness','kronecker']},flush=True)
    serialized=dumps(dict(baseline=base,candidate=result),indent=2)+'\n'
    target=HERE/'exact-certificate.json'
    if '--write' in sys.argv:target.write_text(serialized,encoding='utf8')
    else:assert serialized==target.read_text(encoding='utf8'),'frozen certificate does not match regenerated output'
    # adversarial controls reject composite, parity, bad target, missing k.
    cases=[
        (result['T']+[9],result['S'],result['k'],F(65,2),F(31721,10**6)),
        (result['T']+[next(p for p in range(1009,2000) if prime(p) and p%4==3 and p not in result['T'])],result['S'],result['k'],F(65,2),F(31721,10**6)),
        (result['T'],result['S'],result['k'],F(65,2),F(1,20)),
        (result['T'],result['S'],{p:k for p,k in result['k'].items() if p!=result['S'][0]},F(65,2),F(31721,10**6)),
    ]
    for a in cases:
        try:validate(*a)
        except AssertionError:continue
        raise AssertionError('negative control did not reject')
    print('4 negative controls passed')
if __name__=='__main__':main()
