from pathlib import Path
import json,hashlib,zipfile,collections,sys
R=Path(__file__).resolve().parent
INPUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
z=zipfile.ZipFile(INPUT/'upstream.zip');p=z.namelist()[0]
src=[l.split('\t') for l in z.read(p+'third-party/openai-math/sources.tsv').decode().splitlines()]
rel={x[0]:x[1:] for x in [l.split('\t') for l in z.read(p+'third-party/openai-math/release.tsv').decode().splitlines()]}
assert set(x[2] for x in src)==set(rel) and len(src)==len(rel)==1016
tree={};pins={}
for name in ['Analysis','LinearAlgebra','NumberTheory','Probability']:
    j=json.loads((INPUT/f'openai-{name}-tree.json').read_text(encoding='utf-8-sig'))
    assert not j['truncated']
    pins[name]=j['sha']
    tree.update({'OAI/'+name+'/'+x['path']:x['sha'] for x in j['tree'] if x['type']=='blob'})
rows=[]
for orig,mid,path in src:
    assert tree[path]==orig,(path,tree.get(path),orig)
    final,where=rel[path]
    b=z.read(p+where)
    assert blob(b)==final
    rows.append(dict(upstream_path=path,original_blob=orig,intermediate_blob=mid,release_path=where,release_blob=final,release_sha256=sha(b)))
assert len(set(r['release_path'] for r in rows))==1016
changes=[r for r in rows if r['original_blob']!=r['intermediate_blob']]
moduleport=[r for r in rows if r['intermediate_blob']!=r['release_blob']]
main=(INPUT/'openai-Main.lean').read_bytes()
assert blob(main)==tree['OAI/NumberTheory/ExtendedRiemannHypothesis/Main.lean']
summary=dict(upstream_commit='0a7d702ba75db81ba09de7600adeefcd637588c1',upstream_OAI_subtrees=pins,count=len(rows),original_blob_matches=len(rows),release_blob_matches=len(rows),intermediate_version_port_changes=len(changes),module_port_changes=len(moduleport),directly_unchanged=sum(r['original_blob']==r['release_blob'] for r in rows),release_path_buckets=dict(collections.Counter('CriticalPort' if r['release_path'].startswith('UnitDistance/CriticalPort/') else 'OAI' for r in rows)),main_blob=blob(main),main_sha256=sha(main),rows=rows)
(R/'port-map-verified.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
print({k:v for k,v in summary.items() if k!='rows'})
print('map SHA',sha((R/'port-map-verified.json').read_bytes()))
