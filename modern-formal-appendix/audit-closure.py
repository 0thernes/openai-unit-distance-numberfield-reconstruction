"""Static source-byte closure audit for Yu 1048048, no Lean execution."""
from pathlib import Path
import sys,zipfile,json,hashlib,re,collections
ROOT=Path(__file__).resolve().parent
INPUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT
PIN='8c5d817589d5ce0c64b8577347da6f4b0590650c'
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def lexical(s):
    """Remove nested comments and string literals, preserving source line numbers."""
    out=[];i=0;depth=0
    while i<len(s):
        if depth:
            if s.startswith('/-',i):depth+=1;out.extend('  ');i+=2
            elif s.startswith('-/',i):depth-=1;out.extend('  ');i+=2
            else:out.append('\n' if s[i]=='\n' else ' ');i+=1
        elif s.startswith('/-',i):depth=1;out.extend('  ');i+=2
        elif s.startswith('--',i):
            j=s.find('\n',i)
            if j==-1:j=len(s)
            out.extend(' '*(j-i));i=j
        elif s[i]=='"':
            out.append(' ');i+=1
            while i<len(s):
                c=s[i];out.append('\n' if c=='\n' else ' ');i+=1
                if c=='\\' and i<len(s):out.append(' ');i+=1
                elif c=='"':break
        else:out.append(s[i]);i+=1
    return ''.join(out)
def main():
    tree=json.loads((INPUT/'tree.json').read_text(encoding='utf-8-sig'))
    assert tree['sha']==PIN and not tree['truncated']
    blobrows={r['path']:r for r in tree['tree'] if r['type']=='blob'}
    z=zipfile.ZipFile(INPUT/'upstream.zip')
    prefix=z.namelist()[0];assert prefix.endswith(PIN+'/')
    zs={n[len(prefix):]:z.read(n) for n in z.namelist() if not n.endswith('/')}
    missing=sorted(set(blobrows)-set(zs));extra=sorted(set(zs)-set(blobrows))
    mismatches=[p for p in sorted(set(blobrows)&set(zs)) if blob(zs[p])!=blobrows[p]['sha']]
    assert not missing and not extra and not mismatches, "Git archive/tree mismatch"
    modules={p[:-5].replace('/','.'):p for p in zs if p.endswith('.lean') and not p.startswith('third-party/')}
    cache={}
    def readmod(m):
        if m in cache:return cache[m]
        p=modules[m];b=zs[p];s=b.decode('utf8')
        lex=lexical(s)
        imports=[]
        for l in lex.splitlines():
            q=re.match(r'^\s*(?:(?:public|private|meta)\s+)*import\s+(.+)$',l)
            if q:
                imports.extend(x for x in q[1].split() if x not in ('all',))
        marks={}
        for tok in ['sorry','admit','native_decide','axiom']:
            hits=[i+1 for i,l in enumerate(lex.splitlines()) if re.search(r'(?<![\w.])'+tok+r'(?![\w.])',l)]
            if hits:marks[tok]=hits
        row=dict(module=m,path=p,git_blob=blob(b),sha256=sha(b),size=len(b),imports=imports,markers=marks)
        assert p in blobrows and row['git_blob']==blobrows[p]['sha']
        cache[m]=row;return row
    def closure(roots):
        seen=set();todo=list(roots);external=set();edges=set()
        while todo:
            m=todo.pop()
            if m in seen:continue
            if m not in modules:external.add(m);continue
            seen.add(m);r=readmod(m)
            for i in r['imports']:
                edges.add((m,i))
                if i not in seen:todo.append(i)
        return seen,external,edges
    seq,ext,e=closure(['Solution'])
    challenge,c_ext,c_e=closure(['Challenge'])
    strong,s_ext,s_e=closure(['UnitDistance.BinaryTower.Strong'])
    crit,crit_ext,crit_e=closure(['UnitDistance.BinaryTower.CriticalLine'])
    assert strong<=seq and crit<=seq and challenge=={'Challenge'}
    def info(s,x,e):
        marks={k:[{'path':cache[m]['path'],'lines':cache[m]['markers'][k]} for m in sorted(s) if k in cache[m]['markers']] for k in ['sorry','admit','native_decide','axiom']}
        buckets=collections.Counter('OAI' if m.startswith('OAI.') else 'CriticalPort' if m.startswith('UnitDistance.CriticalPort.') else 'UnitDistance' if m.startswith('UnitDistance.') else 'root' for m in s)
        return dict(modules=len(s),local_edges=sum(v in s for u,v in e),all_edges=len(e),bytes=sum(cache[m]['size'] for m in s),external_imports=sorted(x),buckets=dict(buckets),markers=marks)
    # Check Challenge and Solution literal theorem statement, excluding proof body and import additions.
    def header(m):
        s=zs[modules[m]].decode();x=s.index('theorem PlanarUnitDistance84.sequence'); y=s.index(' :=',x)
        return ' '.join(s[x:y].split())
    assert header('Challenge')==header('Solution')
    # Third-party release table is data provenance, not independent upstream equivalence.
    tables={}
    for p in ['third-party/openai-math/sources.tsv','third-party/openai-math/release.tsv','README.md','formalization.yaml','comparator.json','lean-toolchain','lakefile.toml','lake-manifest.json','NOTICE']:
        assert blob(zs[p])==blobrows[p]['sha']
        tables[p]=dict(git_blob=blob(zs[p]),sha256=sha(zs[p]),bytes=len(zs[p]))
    report=dict(commit=PIN,archive_sha256=sha((INPUT/'upstream.zip').read_bytes()),tree_blobs=len(blobrows),archive_files=len(zs),missing=missing,extra=extra,blob_mismatches=mismatches,challenge_solution_statement_equal=True,
        roots=['Solution','Challenge','UnitDistance.BinaryTower.Strong','UnitDistance.BinaryTower.CriticalLine'],solution=info(seq,ext,e),challenge=info(challenge,c_ext,c_e),strong=info(strong,s_ext,s_e),critical_line=info(crit,crit_ext,crit_e),provenance_tables=tables,
        rows=[cache[m] for m in sorted(seq|challenge)])
    (ROOT/'source-closure.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('tree',len(blobrows),'archive',len(zs),'missing',len(missing),'extra',len(extra),'mismatch',len(mismatches))
    for k in ('solution','challenge','strong','critical_line'):
        r=report[k];print(k,{x:v for x,v in r.items() if x not in ('external_imports','markers')},'external',len(r['external_imports']),'markers', {x:len(v) for x,v in r['markers'].items()})
    print('source-closure',sha((ROOT/'source-closure.json').read_bytes()))
if __name__=='__main__':main()
