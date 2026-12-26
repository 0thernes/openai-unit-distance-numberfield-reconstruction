"""Verify the package bytes and reversible source normalization, not full Lean."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent
digest = lambda b: sha256(b).hexdigest()
manifest = {}
for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    expected, name = line.split("  ", 1)
    p = PurePosixPath(name)
    assert re.fullmatch(r"[0-9a-f]{64}", expected), name
    assert not p.is_absolute() and ".." not in p.parts and name == p.as_posix(), name
    assert name not in manifest and name != "SHA256SUMS", name
    manifest[name] = expected
    assert digest((ROOT / name).read_bytes()) == expected, name

if (ROOT / ".git").exists():
    tracked = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files", "-z"]
    ).decode("utf-8").rstrip("\0").split("\0")
    assert set(tracked) == set(manifest) | {"SHA256SUMS"}, "manifest coverage"
else:
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()}
    assert actual == set(manifest) | {"SHA256SUMS"}, "archive coverage"

r = json.loads((ROOT / "lean-receipt.json").read_text(encoding="utf-8"))
source = (ROOT / r["source"]).read_bytes()
assert digest(source) == r["source_sha256"]
mapping = r["source_line_ending_normalization"]
assert mapping["original_lone_cr_count"] == 0 and not mapping["original_bom"]
crlf = set(mapping["original_crlf_line_numbers"])
lines = source.splitlines(keepends=True)
assert all(1 <= n <= len(lines) and lines[n-1].endswith(b"\n") for n in crlf)
original = b"".join(line[:-1] + b"\r\n" if i in crlf else line
                    for i, line in enumerate(lines, 1))
assert digest(original) == r["replayed_original_source_sha256"]
assert original.replace(b"\r\n", b"\n") == source
assert r["compile_exit"] == r["fresh_exit"] == 0
assert len(r["named_axioms"]) == 6
print(f"{len(manifest)} manifest members verified; reversible receipt mapping verified")
print("Scope: bytes and existing arithmetic receipt, not a new Lean replay.")
