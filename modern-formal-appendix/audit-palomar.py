"""Verify Palomar report matches exact source archive; emits path-free selected receipt."""
from pathlib import Path
import json,zipfile,hashlib,sys
R=Path(__file__).resolve().parent
INPUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R
sha=lambda b:hashlib.sha256(b).hexdigest()
z=zipfile.ZipFile(INPUT/'upstream.zip');p=z.namelist()[0]
rzip=(INPUT/'palomar-report.zip').read_bytes()
j=json.loads((INPUT/'palomar-artifacts.json').read_text(encoding='utf-8-sig'))
a=j['artifacts'][0]
assert a['digest']=='sha256:'+sha(rzip) and a['id']==16977062794
rp=zipfile.ZipFile(INPUT/'palomar-report.zip'); raw=rp.read('mechanical-report.json'); r=json.loads(raw)
assert r['source']['commit']=='8c5d817589d5ce0c64b8577347da6f4b0590650c' and r['status']=='pass'
run=json.loads((INPUT/'palomar-run.json').read_text(encoding='utf-8-sig'))
assert run['status']=='completed' and run['conclusion']=='success' and run['headSha']==r['pipeline_commit']
assert all(v['status']=='completed' and v['conclusion']=='success' for v in run['jobs'])
for key in ['challenge','solution','comparator','lake_manifest','lakefile','formalization']:
    row=r[key]
    assert sha(z.read(p+row['path']))==row['sha256'],key
assert r['lean_toolchain']==z.read(p+'lean-toolchain').decode().strip()
assert r['comparator']['theorem_names']==['PlanarUnitDistance84.sequence']
assert r['comparator']['definition_names']==[]
assert set(r['comparator']['permitted_axioms'])=={'propext','Quot.sound','Classical.choice'}
assert 'Lean default kernel accepts the solution' in r['comparator_log_tail']
ks=[{k:v for k,v in a.items() if k!='argv'} for a in r['kernel_attempts']]
assert ks[0]['name']=='con-ron' and ks[0]['exit_code']==0 and ks[0]['status']=='accepted'
assert ks[1]['name']=='nanoda' and ks[1]['reason']=='capacity' and ks[1]['status']=='failed'
summary=dict(receipt_source='PalomarRegistry/PalomarSubmission/actions/runs/49733752052',run_status=run['status'],run_conclusion=run['conclusion'],pipeline_commit=run['headSha'],artifact_id=a['id'],artifact_name=a['name'],artifact_zip_sha256=sha(rzip),mechanical_report_sha256=sha(raw),source=r['source'],checked_at=r['checked_at'],status=r['status'],source_requirements=r['source_requirements'],challenge={k:v for k,v in r['challenge'].items() if k not in ('dependencies','untrusted_sources')},solution=r['solution'],comparator=r['comparator'],compiler_commit=r['toolchain_commit'],lean_toolchain=r['lean_toolchain'],project_dependencies=r['project_dependencies'],config_receipt={k:r[k] for k in ['lake_manifest','lakefile','formalization']},kernel_attempts=ks,lean_default_kernel_accepts=True,warnings=r['warnings'])
(R/'palomar-selected-receipt.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
print('exact report-source and config hashes: PASS')
print('report SHA',sha((R/'palomar-selected-receipt.json').read_bytes()))
