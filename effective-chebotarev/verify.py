from pathlib import Path
import hashlib,json,subprocess,sys
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
expected={x.name for x in P.iterdir()if x.is_file()and x.name!='SHA256SUMS'};seen=set()
for l in (P/'SHA256SUMS').read_text().splitlines():
 h,n=l.split('  ',1);assert n in expected and n not in seen and H((P/n).read_bytes())==h;seen.add(n)
assert seen==expected
prov=json.loads((P/'source-provenance.json').read_bytes())
for n,h in prov['public_sha256'].items():assert H((P/n).read_bytes())==h
a=json.loads((P/'primary-receipt.json').read_bytes());b=json.loads((P/'independent-receipt.json').read_bytes())
aa=json.loads(subprocess.check_output([sys.executable,'-B',str(P/'verify-primary.py')]))
bb=json.loads(subprocess.check_output([sys.executable,'-B',str(P/'verify-independent.py')]))
assert aa==a
assert b['citation_bytes_verified'] is True;b['citation_bytes_verified']=False
assert bb==b
assert b['manifest_members']==29 and b['all_possible_d_checks']==2025 and b['F3_matrices']==19767
print('PASS exact effective Chebotarev arithmetic, independent rank controls and byte manifest; imported theorem stack, no full Lean/all-N or actual primes.')
