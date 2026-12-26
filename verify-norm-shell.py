from math import isqrt
from itertools import product
from json import dumps
from pathlib import Path
import sys

def circle(D):
    s=set()
    for x in range(-D,D+1):
        y=isqrt(D*D-x*x)
        if x*x+y*y==D*D:
            s|={(x,y),(x,-y)}
    return sorted(s)
def roots(q,a):
    rs=[x for x in range(q) if (x*x+1)%q==0]
    mod=q
    for _ in range(1,a):
        rs=[r+mod*t for r in rs for t in range(q) if ((r+mod*t)**2+1)%(mod*q)==0]
        mod*=q
    assert len(rs)==2
    return rs
def check(D,q):
    U=circle(D)
    assert U
    P=set(U)
    for a,b in product(U,repeat=2):
        # exact norm shell has no nontrivial additive 3AP
        if a!=b:
            assert (2*b[0]-a[0],2*b[1]-a[1]) not in P
    a=1
    while q**a<=(4*D)**2:a+=1
    results=[]
    for n in range(1,a+1):
        M=q**n
        for r in roots(q,n):
            vals=[(x+r*y)%M for x,y in U]
            V=set(vals)
            collisions=len(vals)-len(V)
            modular_ap=[(x,y,(2*y-x)%M) for x,y in product(sorted(V),repeat=2) if x!=y and (2*y-x)%M in V]
            proper_ap=[(x,y,2*y-x) for x,y in product(sorted(V),repeat=2) if x!=y and 2*y-x in V]
            if n==a:
                assert collisions==0 and not modular_ap and not proper_ap
            results.append(dict(a=n,modulus=M,root=r,collisions=collisions,modular_AP_count=len(modular_ap),integer_AP_count=len(proper_ap),example=(modular_ap[:1] or None)))
    return dict(D=D,q=q,cardinality=len(U),cutoff_a=a,results=results)
def main():
    out=[check(D,q) for D in (5,13,25,65,85,125,169,325,425,625) for q in (5,13,17)]
    traps=[r for x in out for r in x['results'] if r['collisions'] or r['modular_AP_count']]
    assert traps and any(r['modular_AP_count']>0 for r in traps)
    serialized=dumps(out,indent=2)+'\n'
    target=Path(__file__).resolve().parent/'norm-shell-tests.json'
    if '--write' in sys.argv:target.write_text(serialized,encoding='utf8')
    else:assert serialized==target.read_text(encoding='utf8'),'frozen norm-shell tests do not match'
    print('30 norm shell/prime cases,',sum(len(x['results']) for x in out),'Hensel-lift controls,',len(traps),'undersized traps')
if __name__=='__main__':main()
