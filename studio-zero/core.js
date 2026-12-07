const ID=/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/;
const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const keys=(x,k)=>obj(x)&&Object.keys(x).length===k.length&&k.every(y=>Object.hasOwn(x,y));
const arr=(x,f)=>Array.isArray(x)&&x.every(f);
const str=x=>typeof x==="string"&&x.trim().length>0;
const unique=x=>new Set(x).size===x.length;
const assert=(x,m)=>{if(!x)throw Error(m)};
function compile(i){
 assert(keys(i,["product_id","authority_ref","verified_capabilities","requirements"]),"Invalid intent fields");
 assert(typeof i.product_id==="string"&&ID.test(i.product_id)&&str(i.authority_ref),"Invalid identity");
 assert(arr(i.verified_capabilities,x=>typeof x==="string"&&ID.test(x))&&unique(i.verified_capabilities),"Invalid capabilities");
 assert(Array.isArray(i.requirements)&&i.requirements.length>0&&i.requirements.length<=500,"Require 1–500 requirements");
 let ids=[],engines=i.requirements.map(r=>{
 assert(keys(r,["id","description","tests","capabilities"])&&typeof r.id==="string"&&ID.test(r.id)&&r.id.length<=62&&str(r.description),"Invalid requirement");
 assert(arr(r.tests,str)&&r.tests.length&&arr(r.capabilities,c=>i.verified_capabilities.includes(c)),"Missing test or unavailable capability");
 ids.push(r.id);return {id:"E-"+r.id,objective:r.description,dependencies:[],requirements:[r.id],capabilities:r.capabilities,outputs:["work/"+r.id+".md"],tests:r.tests,authority_ref:i.authority_ref,prompt_path:"engines/E-"+r.id+".md"};
 });assert(unique(ids),"Duplicate requirement");return {version:"0.2",requirements:ids,verified_capabilities:i.verified_capabilities,authority_ref:i.authority_ref,engines};
}
function schema(s,v,p="$"){
 if("const"in s)assert(v===s.const,p+" const");
 if(s.enum)assert(s.enum.includes(v),p+" enum");
 if(s.type==="object"){assert(obj(v),p+" object");for(const k of s.required||[])assert(Object.hasOwn(v,k),p+" missing "+k);for(const k of Object.keys(v)){if(Object.hasOwn(s.properties,k))schema(s.properties[k],v[k],p+"."+k);else assert(s.additionalProperties!==false,p+" extra "+k)}}
 if(s.type==="array"){assert(Array.isArray(v)&&v.length>=(s.minItems||0),p+" array");v.forEach((x,i)=>schema(s.items,x,p+"["+i+"]"))}
 if(s.type==="string")assert(typeof v==="string"&&v.length>=(s.minLength||0),p+" string");
 if(s.type==="integer")assert(Number.isInteger(v)&&v>=(s.minimum??-Infinity),p+" integer");
 if(s.type==="boolean")assert(typeof v==="boolean",p+" boolean");
}
function safe(p){return typeof p==="string"&&!/[\\:\x00-\x1f]/.test(p)&&p.split("/").every(x=>x&&x!=="."&&x!==".."&&!/[. ]$/.test(x)&&!/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(x))}
function genome(g,release=false){schema(GS,g);let req=new Map(g.requirements.map(r=>[r.id,r])),tests=new Map(g.tests.map(t=>[t.id,t])),mods=new Map(g.modules.map(m=>[m.id,m]));assert(req.size&&mods.size,"Empty genome");for(const a of [g.requirements,g.tests,g.modules])assert(unique(a.map(x=>x.id))&&a.every(x=>ID.test(x.id)),"Invalid IDs");let done=new Set(),pending=[...mods.keys()];while(pending.length){let ready=pending.filter(k=>mods.get(k).dependencies.every(x=>done.has(x)));assert(ready.length,"Missing dependency or cycle");ready.forEach(x=>done.add(x));pending=pending.filter(x=>!done.has(x))}
 for(const m of mods.values())assert(m.paths.length&&m.paths.every(safe)&&m.requirements.every(r=>req.has(r)),"Invalid module");
 for(const r of req.values()){assert(r.tests.every(t=>tests.has(t)),"Unknown test");if(r.mandatory){assert(r.tests.length&&g.modules.some(m=>m.requirements.includes(r.id)),"Uncovered requirement");if(release)assert(r.tests.every(t=>tests.get(t).status==="passed"),"Mandatory test not passed")}}
 for(const t of tests.values())if(t.status==="passed")assert(t.evidence.some(str),"Missing evidence");return {valid:true,warning:"Structural only; no artifact or evidence authentication"};
}
const hex=x=>typeof x==="string"&&/^[0-9a-f]{64}$/.test(x);
function https(x){if(typeof x!=="string"||!/^https:\/\/[^/?#]/i.test(x))return false;try{const u=new URL(x);return u.protocol==="https:"&&!u.username&&!u.password&&!/[\x00-\x20\\]/.test(x)}catch{return false}}
function merge(indexes){let m=new Map;for(const i of indexes){assert(keys(i,["spec","entries"])&&i.spec==="0.1"&&Array.isArray(i.entries),"Invalid index");for(const e of i.entries){assert(keys(e,["metadata","url","sha256"])&&https(e.url)&&hex(e.sha256),"Invalid entry");const x=e.metadata;assert(keys(x,["spec","id","version","title","description","publisher","license","category","profile","origin","parent"])&&Object.values(x).every(v=>typeof v==="string"&&v.length<=4000)&&x.spec==="0.1"&&x.profile==="blueprint"&&ID.test(x.id)&&x.id.length<=63&&/^\d+\.\d+\.\d+$/.test(x.version)&&["title","description","publisher","license","category"].every(k=>str(x[k]))&&(!x.origin||https(x.origin))&&(!x.parent||hex(x.parent)),"Invalid metadata");let k=JSON.stringify([x.publisher,x.id,x.version]);assert(!m.has(k)||m.get(k).sha256===e.sha256,"Registry conflict");if(!m.has(k))m.set(k,e)}}return {spec:"0.1",entries:[...m.values()]}}
function contract(i,p,reported){assert(["manual","codex","claude","gemini","local","custom","reference"].includes(p),"Unknown provider");let plan=compile(i),required=[...new Set(["text",...plan.engines.flatMap(e=>e.capabilities)])].sort();assert([...required,...reported].every(c=>["text","filesystem","runtime","network","repository","multi-agent"].includes(c)),"Unknown capability");let verified=p==="reference"?["text"]:[],missing_verified=required.filter(c=>!verified.includes(c));return {spec:"0.1",task_id:crypto.randomUUID?.()||Array.from(crypto.getRandomValues(new Uint8Array(16)),x=>x.toString(16).padStart(2,"0")).join(""),negotiation:{provider:p,mode:p==="reference"?"local-reference":"manual",verified,reported:[...new Set(reported)].filter(c=>!verified.includes(c)).sort(),missing_verified,ready:!missing_verified.length,authority:"actual user authorization required"},intent:i,plan,status:missing_verified.length?"awaiting-host-verification":"ready",instruction:"Verify capabilities and actual authority before execution. No permission is granted by this contract."}}
