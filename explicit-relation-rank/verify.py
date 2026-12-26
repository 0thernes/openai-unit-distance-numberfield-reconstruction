from pathlib import Path
import hashlib,json,subprocess,sys
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
expected={x.name for x in P.iterdir()if x.is_file()and x.name!="SHA256SUMS"};seen=set()
for l in (P/"SHA256SUMS").read_text().splitlines():
 h,n=l.split("  ",1);assert n in expected and n not in seen and H((P/n).read_bytes())==h;seen.add(n)
assert seen==expected
a=json.loads((P/"primary-receipt.json").read_text());b=json.loads((P/"independent-receipt.json").read_text())
assert json.loads(subprocess.check_output([sys.executable,"-B",str(P/"verify-primary.py")]))==a
assert b.pop("source_manifest_members")==[7,9] and b.pop("primary_replay")=="exact including both citation PDF hashes"
assert json.loads(subprocess.check_output([sys.executable,"-B",str(P/"verify-independent.py")]))==b
qa=json.loads((P/"pdf-qa.json").read_text());assert qa["tectonic_exit"]==qa["overfull"]==qa["undefined"]==0
assert qa["paper_sha256"]==H((P/"paper.tex").read_bytes()) and qa["pdf_sha256"]==H((P/"paper.pdf").read_bytes())
print("PASS exact relation-rank arithmetic, independent sieve/rank controls and byte manifest; classical source inputs, no Lean or numeric split-prime claim.")
