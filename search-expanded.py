from math import log, log1p, expm1, exp, pi, e, prod
from sympy import primerange
from json import dumps

def kronecker_prime(D,p):
    if p==2:
        return 0 if D%2==0 else (1 if D%8 in (1,7) else -1)
    r=pow(D%p,(p-1)//2,p)
    return -1 if r == p-1 else r

def admissibility(T,p,D):
    s=kronecker_prime(D,p)
    eligible=p%4==1 or any(kronecker_prime(q if q%4==1 else 4*q,p)==-1 for q in T)
    return eligible,2 if s==0 else 1,1+(s==1)

def val(T,S,k,R,table):
    lD=log(4*prod(T))
    num=log1p(-1/R)+log(2*pi/e)/2+sum(log(k[p]+1)/(4*table[p][0]) for p in S)-lD/8-log(lD/2)/2
    x=log(2*R)+sum(k[p]*log(p)/(2*table[p][0]) for p in S)
    den=x+log1p(exp(-x))
    return num,den,num/den

def candidate(T,delta,table):
    budget=((len(T)-1)**2)//4-(len(T)-1)-2
    if budget<0: return None
    cats=[[],[]]
    for p,(e_p,w) in table.items():
        k=max(1,int(1/expm1(2*delta*log(p))))
        a=log(k+1)/(4*e_p)-delta*k*log(p)/(2*e_p)
        if a>0:cats[w-1].append((a,p,k))
    for cat in cats:cat.sort(reverse=True)
    sums=[]
    for cat in cats:
       p=[0]
       for a,*_ in cat:p.append(p[-1]+a)
       sums.append(p)
    opt=max((sums[1][j]+sums[0][min(budget-2*j,len(cats[0]))],j) for j in range(min(budget//2,len(cats[1]))+1))
    j=opt[1]; i=min(budget-2*j,len(cats[0]))
    rows=cats[0][:i]+cats[1][:j]
    S=sorted(p for _,p,k in rows); ks={p:k for _,p,k in rows}
    R=1+1/delta
    if not S:return None
    n,d,v=val(T,S,ks,R,table)
    return dict(T=T,S=S,k=ks,R=R,num=n,den=d,delta=v,budget=budget,cost=sum(table[p][1] for p in S))

def main():
    baselineT=[3,5,7,11,13,17,19,23,29,31,37,41,43]
    baselineS=[2,3,5,7,11,13,17,19,23,29,47,71,79,97,101,107,109,139,151,163,167,179]
    baselineK=[50,31,21,17,14,13,12,11,10,10,8,7,7,7,7,7,7,6,6,6,6,6]
    def table(T,ps):
       D=4*prod(T)
       return {p:(ep,w) for p in ps for ok,ep,w in [admissibility(T,p,D)] if ok}
    print('baseline',val(baselineT,baselineS,dict(zip(baselineS,baselineK)),72,table(baselineT,baselineS)),flush=True)
    odds=list(primerange(3,800))
    ps=list(primerange(2,25000))
    best=[]
    for m in range(12,101):
        prefix=odds[:m]
        ts=[prefix]+[prefix[:-1]+[p] for p in odds[m:m+4]]
        for T in ts:
            if sum(p%4==3 for p in T)%2 != 1:continue
            tab=table(T,ps)
            delta=.026
            for z in range(20):
                r=candidate(T,delta,tab)
                if r is None or r['delta']<=0:break
                nxt=r['delta']
                if abs(nxt-delta)<1e-13:break
                delta=nxt
            if r and r['delta']>0:
                if not best or r['delta']>best[0]['delta']:
                    print('new best',m,r['delta'],len(r['S']),flush=True)
                best.append(r);best.sort(key=lambda x:x['delta'],reverse=True);best=best[:10]
                open('search-candidates-expanded.json','w',encoding='utf8').write(dumps(best,indent=2)+'\n')
        if m%10==0:print('through',m,best[0]['delta'] if best else None,flush=True)
    print('complete')
if __name__=='__main__':main()
