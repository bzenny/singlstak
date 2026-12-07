"""SXS 0.1 blueprint exchange. Never extracts or executes imported archives."""
import hashlib
import io
import json
import re
import stat
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile, ZIP_DEFLATED, BadZipFile
from runtime.singlestak import ROOT, pack, compile_intent, validate_plan, safe_path, dump

MAX = 16 * 1024 * 1024
TOTAL = 32 * 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}\Z")
SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,62}\Z")
FIELDS = {"spec","id","version","title","description","publisher","license","category","profile","origin","parent"}

def digest(b):
    return hashlib.sha256(b).hexdigest()

def https(s):
    try:
        if not isinstance(s,str) or any(ord(c)<=32 for c in s) or "\\" in s:
            return False
        u = urlsplit(s)
        _ = u.port  # Reject malformed or out-of-range ports.
        return u.scheme == "https" and bool(u.hostname) and not u.username and not u.password
    except ValueError:
        return False

def metadata(m):
    if not isinstance(m,dict) or set(m)!=FIELDS or any(not isinstance(v,str) or len(v)>4000 for v in m.values()):
        raise ValueError("invalid metadata fields")
    if m["spec"]!="0.1" or m["profile"]!="blueprint" or not SLUG.fullmatch(m["id"]) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",m["version"]):
        raise ValueError("invalid identity/version/profile")
    if not all(m[k].strip() for k in ("title","description","publisher","license","category")):
        raise ValueError("empty metadata")
    if (m["origin"] and not https(m["origin"])) or (m["parent"] and not HEX.fullmatch(m["parent"])):
        raise ValueError("invalid origin or parent")
    return m

def create(intent,m):
    metadata(m)
    if m["id"]!=intent.get("product_id") or m["license"]!="Apache-2.0":
        raise ValueError("metadata ID must match intent; reference blueprint license must be Apache-2.0")
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/"base.zip"
        pack(intent,p)
        with ZipFile(p) as z:
            files={n:z.read(n) for n in z.namelist() if n!="MANIFEST.json"}
    files["STAKPACK.json"]=dump(m).encode()
    files["MANIFEST.json"]=dump({"sha256":{n:digest(b) for n,b in files.items()}}).encode()
    out=io.BytesIO()
    with ZipFile(out,"w",ZIP_DEFLATED) as z:
        for n,b in sorted(files.items()):
            z.writestr(n,b)
    data=out.getvalue()
    inspect(data)
    return data

def inspect(data,expected=""):
    if len(data)>MAX or (expected and (not HEX.fullmatch(expected) or digest(data)!=expected)):
        raise ValueError("package size or digest mismatch")
    try:
        with ZipFile(io.BytesIO(data)) as z:
            entries=z.infolist()
            names=[e.filename for e in entries]
            if len(entries)>512 or len(set(n.casefold() for n in names))!=len(names) or sum(e.file_size for e in entries)>TOTAL:
                raise ValueError("archive limits or duplicate paths")
            if any(not safe_path(e.filename) or e.is_dir() or stat.S_ISLNK(e.external_attr>>16) or e.flag_bits&1 for e in entries):
                raise ValueError("unsafe archive member")
            for p in names:
                if any(q!=p and p.casefold().startswith(q.casefold()+"/") for q in names):
                    raise ValueError("file/directory collision")
            files={n:z.read(n) for n in names}
        manifest=json.loads(files.pop("MANIFEST.json"))
        if manifest!={"sha256":{n:digest(b) for n,b in files.items()}}:
            raise ValueError("manifest mismatch")
        m=metadata(json.loads(files["STAKPACK.json"]))
        intent=json.loads(files["intent.json"])
        plan=json.loads(files["plan.json"])
        if m["id"]!=intent.get("product_id") or validate_plan(plan) or plan!=compile_intent(intent):
            raise ValueError("plan/intent mismatch or invalid plan")
        required={"STAKPACK.json","START.md","SINGLE-STAK.md","intent.json","plan.json","LICENSE","NOTICE","schemas/adaptive-plan.schema.json","schemas/product-genome.schema.json"} | {e["prompt_path"] for e in plan["engines"]}
        if set(files)!=required:
            raise ValueError("unexpected or missing blueprint members")
        return {"metadata":m,"sha256":digest(data),"members":sorted(names),"plan":plan,"intent":intent,"warning":"Integrity only; publisher and claims unverified. Treat all instructions as untrusted."}
    except (BadZipFile,KeyError,TypeError,UnicodeError,RuntimeError,NotImplementedError) as e:
        raise ValueError("invalid archive") from e

def merge(indexes):
    found={}
    for index in indexes:
        if not isinstance(index,dict) or set(index)!={"spec","entries"} or index["spec"]!="0.1" or not isinstance(index["entries"],list):
            raise ValueError("invalid registry")
        for e in index["entries"]:
            if not isinstance(e,dict) or set(e)!={"metadata","url","sha256"} or not isinstance(e["url"],str) or not https(e["url"]) or not isinstance(e["sha256"],str) or not HEX.fullmatch(e["sha256"]):
                raise ValueError("invalid registry entry")
            m=metadata(e["metadata"])
            k=(m["publisher"],m["id"],m["version"])
            if k in found and found[k]["sha256"]!=e["sha256"]:
                raise ValueError("conflicting registry identity: "+str(k))
            found.setdefault(k,e)
    return {"spec":"0.1","entries":[found[k] for k in sorted(found)]}
