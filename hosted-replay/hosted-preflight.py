"""Candidate manual hosted replay preflight; no Lean execution in this script."""
import hashlib,json,pathlib,re,shutil,subprocess,sys,zipfile
PIN="8c5d817589d5ce0c64b8577347da6f4b0590650c"
ARCHIVE="cb034610e3660121f0a6d0cacff6b48f57dec58e474f06f58842224b7e2b4661"
LOCK="66e692fad41bf0fb95f43659f47145ca4b1aed36100d15e6d5c1f425049e7b47"
ENDPOINTS={"AuditReplay.same_challenge","PlanarUnitDistance84.sequence","UnitDistance.unit_distance_limsup_1048048","UnitDistance.BinaryTower.online"}
ALLOW={"propext","Quot.sound","Classical.choice"}
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def report(path,obj): path.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
def resources(p):
    total=int(re.search(r"^MemTotal:\s+(\d+)",pathlib.Path("/proc/meminfo").read_text(),re.M)[1])*1024
    free=shutil.disk_usage(p).free
    print(f"RAM total {total}; disk free {free}")
    assert total>=15*2**30 and free>=32*2**30,"Admission resource gate; use a suitably configured larger hosted runner"
def source(p,o):
    a=p/"upstream.zip"; assert sha(a.read_bytes())==ARCHIVE,"Source archive digest changed; stop and independently re-audit rather than silently relax"
    t=json.loads((p/"tree.json").read_text()); assert t["sha"]==PIN and not t["truncated"]
    rows={x["path"]:x for x in t["tree"] if x["type"]=="blob"}; assert len(rows)==4091
    prefix=f"planar-unit-distances-1048048-{PIN}/"
    with zipfile.ZipFile(a) as z:
        names=[n for n in z.namelist() if not n.endswith("/")]; assert all(n.startswith(prefix) for n in names)
        relative=[n[len(prefix):] for n in names]; assert len(set(relative))==len(relative)==4091 and set(relative)==set(rows)
        assert all(pathlib.PurePosixPath(n).parts and not pathlib.PurePosixPath(n).is_absolute() and ".." not in pathlib.PurePosixPath(n).parts and "\\" not in n for n in relative)
        files={n:z.read(prefix+n) for n in relative}; assert all(blob(b)==rows[n]["sha"] and rows[n]["mode"] in ("100644","100755") for n,b in files.items())
    expected={"Challenge.lean":"e07929e244b3d4dbe2fdf65844314e4ef5b4e035fc9287d4e4fbefa1385674b5","Solution.lean":"31c3fd434054bd1048adfe3885a7387f66a08123bfbd74f2bc189d65ba151684","comparator.json":"e829d42655d9947952288fbb43b3f0dfda2c2479bc23d239d4b81d85286cb0e7","lake-manifest.json":LOCK}
    assert all(sha(files[n])==h for n,h in expected.items())
    comp=json.loads(files["comparator.json"]); assert comp["challenge_module"]=="Challenge" and comp["solution_module"]=="Solution" and comp["theorem_names"]==["PlanarUnitDistance84.sequence"] and comp["definition_names"]==[] and set(comp["permitted_axioms"])==ALLOW
    def header(s):
        s=s.decode(); start=s.index("theorem PlanarUnitDistance84.sequence :"); end=s.index(" :=",start); return s[start:end]
    c=header(files["Challenge.lean"]); assert c==header(files["Solution.lean"])
    dest=p/"upstream"; assert not dest.exists(); dest.mkdir()
    for n,b in files.items():
        q=dest/n; q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(b)
        if rows[n]["mode"]=="100755":q.chmod(0o755)
    wrapper="import Solution\nimport UnitDistance.BinaryTower.CriticalLine\nopen Filter\nopen scoped Classical\n"+c.replace("PlanarUnitDistance84.sequence","AuditReplay.same_challenge",1)+" := PlanarUnitDistance84.sequence\n"+"".join(f"#print axioms {name}\n" for name in sorted(ENDPOINTS))
    (dest/"AuditReplay.lean").write_text(wrapper,encoding="utf-8")
    report(o/"source-pin.json",{"source_commit":PIN,"archive_sha256":ARCHIVE,"git_tree_blobs":4091,"exact_files":expected,"challenge_header_sha256":sha(c.encode()),"wrapper_sha256":sha(wrapper.encode())})
def dependencies(p,o):
    lock=p/"lake-manifest.json"; assert sha(lock.read_bytes())==LOCK,"dependency lock mutation"
    rows=[]
    for x in json.loads(lock.read_bytes())["packages"]:
        q=p/".lake/packages"/x["name"]; rev=subprocess.check_output(["git","-C",str(q),"rev-parse","HEAD"],text=True).strip(); assert rev==x["rev"],x["name"]
        rows.append({"name":x["name"],"expected_and_actual":rev})
    assert len(rows)==9; report(o/"dependency-pins.json",rows)
def axioms(o):
    s=(o/"axioms.log").read_text(encoding="utf-8"); found={}
    for n in ENDPOINTS:
        matches=re.findall(r"'"+re.escape(n)+r"' depends on axioms:\s*\[([^]]*)\]",s)
        empty=re.findall(r"'"+re.escape(n)+r"' does not depend on any axioms",s)
        assert len(matches)+len(empty)==1,n
        vals=set(v.strip() for v in matches[0].split(",") if v.strip()) if matches else set()
        assert vals<=ALLOW,(n,vals); found[n]=sorted(vals)
    report(o/"named-axioms.json",found)
if __name__=="__main__":
    fn={"resources":resources,"source":source,"dependencies":dependencies,"axioms":axioms}[sys.argv[1]]; fn(*(pathlib.Path(s) for s in sys.argv[2:]))
