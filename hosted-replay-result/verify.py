"""Verify exact archived hosted-replay receipt, not a new Lean run."""
from pathlib import Path
import hashlib,json,re
P=Path(__file__).resolve().parent;R=P.parent
H=lambda b:hashlib.sha256(b).hexdigest()
def req(test,msg):
    if not test:raise AssertionError(msg)
seen=set()
for line in (P/'SHA256SUMS').read_text(encoding='utf8').splitlines():
    h,n=line.split('  ',1);q=(P/n).resolve();req(q.is_relative_to(P) and n not in seen and H(q.read_bytes())==h,n);seen.add(n)
req(seen=={f.name for f in P.iterdir() if f.is_file() and f.name!='SHA256SUMS'},'packet coverage')
x=json.loads((P/'receipt.json').read_bytes())
base='c20371542d6fd710a73cd1512fb24f1f542b3c03';pin='8c5d817589d5ce0c64b8577347da6f4b0590650c'
def check(x):
    req(x['workflow_commit']==base==x['run']['headSha'] and x['run']['conclusion']=='success' and x['run']['status']=='completed' and x['run']['attempt']==1,'exact workflow run')
    req(x['run']['url'].endswith('/51884265339') and x['job']['id']==160410645816 and x['job']['all_steps_success'] and x['job']['conclusion']=='success','exact run/job')
    for n,h in x['workflow_files'].items():req(H((R/n).read_bytes())==h,n)
    a=x['artifact'];req(a['id']==17898343890 and a['size_bytes']==129887 and a['sha256']=='7fd60c465a0686415e43672bcfd5e7f6f5f5a7845b0d984ac7d52f737fb154be' and len(a['member_hashes'])==15 and all(re.fullmatch('[0-9a-f]{64}',v) for v in a['member_hashes'].values()),'artifact receipts')
    s=x['source_pin'];req(s['source_commit']==pin and s['archive_sha256']=='cb034610e3660121f0a6d0cacff6b48f57dec58e474f06f58842224b7e2b4661' and s['git_tree_blobs']==x['independent_archive_tree_all_blobs_match']==4091,'source pin')
    req(s['challenge_header_sha256']=='9d5814780814fa1631127a2bbd4008f4d540264045ff2b8b5c1ff2541e9a4389' and s['wrapper_sha256']=='3ce98ebcef4a4acf1f8d8eee961e94e37c0c917a9c58d3bd49f930e38d097735' and x['exact_challenge_identity'],'challenge wrapper')
    req(len(x['dependencies'])==9 and len(set(z['name'] for z in x['dependencies']))==9 and all(re.fullmatch('[0-9a-f]{40}',z['expected_and_actual']) for z in x['dependencies']),'dependency pins')
    allow={'propext','Classical.choice','Quot.sound'};req(set(x['named_axioms'])=={'AuditReplay.same_challenge','PlanarUnitDistance84.sequence','UnitDistance.BinaryTower.online','UnitDistance.unit_distance_limsup_1048048'} and all(set(v)==allow for v in x['named_axioms'].values()),'named standard axioms')
    req(x['lean_toolchain']=='leanprover/lean4:v4.35.0-rc2' and x['lean_commit']=='11acb17ec6b07a8f9e9173e6845197929540936b','toolchain')
    req(x['build_jobs']==12937 and set(x['stage_times'])=={'cache','build','fresh','wrapper'} and all(z['exit']==0 for z in x['stage_times'].values()) and x['stage_times']['build']['elapsed']=='2:43:44' and x['stage_times']['fresh']['elapsed']=='1:54:15' and x['stage_times']['wrapper']['elapsed']=='0:08.90' and x['final_status']['exit']==0,'exact timed outcomes')
    req(x['external_sequence_exponent']=='1048048/1000000','sequence exponent')
check(x)
for mutate in (lambda z:z['named_axioms']['PlanarUnitDistance84.sequence'].append('sorryAx'),lambda z:z['stage_times']['fresh'].update(exit=1),lambda z:z['source_pin'].update(source_commit='0'*40),lambda z:z['artifact'].update(sha256='0'*64)):
    z=json.loads(json.dumps(x));mutate(z)
    try:check(z)
    except AssertionError:pass
    else:raise AssertionError('negative control accepted')
print('PASS archived hosted replay receipt, 4091 upstream blob and 9 dependency fingerprints, 4 named standard-axiom reports, four negative controls; no new Lean replay')
