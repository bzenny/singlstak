"""Mechanical evidence completeness gate; does not authenticate reviewers or enforce GitHub permissions."""
import hashlib,json,re,sys
from pathlib import Path
def check(policy,report,root):
    errors=[]
    sha=report.get("candidate")
    if not isinstance(sha,str) or not re.fullmatch(r"[0-9a-f]{40}",sha):errors.append("invalid candidate")
    ids=[g["id"] for g in policy["mandatory"]]; entries=report.get("gates",[])
    if not isinstance(entries,list) or any(not isinstance(e,dict) for e in entries):return ["invalid gate records"]
    if len(entries)!=len(ids) or set(e.get("id") for e in entries)!=set(ids):errors.append("missing, duplicate or unknown gate")
    for e in entries:
        name=str(e.get("id"))
        if e.get("status")!="PASS" or e.get("candidate")!=sha:errors.append(name+": nonpass or stale")
        if not isinstance(e.get("reviewer"),str) or not e["reviewer"].strip():errors.append(name+": missing reviewer")
        evidence=e.get("evidence")
        if not isinstance(evidence,list) or not evidence:errors.append(name+": missing evidence");continue
        for item in evidence:
            try:
                p=(root/item["path"]).resolve()
                if not p.is_relative_to(root) or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=item["sha256"]:raise ValueError()
            except (KeyError,TypeError,ValueError,OSError):errors.append(name+": invalid evidence path/digest")
    if report.get("unresolved_mandatory_findings")!=[]:errors.append("unresolved or unspecified findings")
    a=report.get("maintainer_approval",{})
    if not isinstance(a,dict) or a.get("approved") is not True or a.get("candidate")!=sha or not isinstance(a.get("name"),str) or not a["name"].strip():errors.append("no exact-candidate maintainer approval")
    return errors
if __name__=="__main__":
    try:
        p=Path(sys.argv[1]).resolve();r=Path(sys.argv[2]).resolve()
        errors=check(json.loads(p.read_text()),json.loads(r.read_text()),r.parent)
    except Exception as e:errors=["invalid report: "+str(e)]
    print("NO-GO" if errors else "EVIDENCE COMPLETE — HUMAN AUTHENTICATION REQUIRED")
    for e in errors:print(e)
    sys.exit(bool(errors))
