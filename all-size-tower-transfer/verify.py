from pathlib import Path
import hashlib,json,subprocess,sys
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
expected={x.name for x in P.iterdir()if x.is_file()and x.name!='SHA256SUMS'};seen=set()
for line in (P/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);assert n in expected and n not in seen and H((P/n).read_bytes())==h;seen.add(n)
assert seen==expected
prov=json.loads((P/'source-provenance.json').read_bytes())
for n,h in prov['public_sha256'].items(): assert H((P/n).read_bytes())==h
a=json.loads((P/'primary-receipt.json').read_bytes());b=json.loads((P/'independent-receipt.json').read_bytes())
assert json.loads(subprocess.check_output([sys.executable,'-B',str(P/'verify-primary.py')]))==a
assert json.loads(subprocess.check_output([sys.executable,'-B',str(P/'verify-independent.py')]))==b
assert b['alternate_scale_controls']==840 and a['copy_floor_controls']==45150 and a['predecessor_members']==26
print('PASS exact all-size tower arithmetic, finite group and scale controls, independent arithmetic and byte manifest; imported theorem stack, no full Lean or actual field/prime construction.')
