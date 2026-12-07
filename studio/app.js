"use strict";
const $=id=>document.getElementById(id);
let token="",bootstrap="",output="",handoff="",catalog=[],last=null;
function show(v){output=typeof v==="string"?v:JSON.stringify(v,null,2);$("result").textContent=output;$("status").textContent="Ready";}
function fail(e){$("status").textContent=e.message||String(e);}
async function api(path,data,blob=false){if(!token)throw Error("Studio is not initialized");const r=await fetch("/api/"+path,{method:"POST",headers:{"Content-Type":"application/json","X-Studio-Token":token},body:JSON.stringify(data)});if(!r.ok)throw Error((await r.json()).error);return blob?r.blob():r.json();}
function action(id,fn){$(id).addEventListener("click",async()=>{try{await fn()}catch(e){fail(e)}})}
function download(b,name){const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
const parse=id=>JSON.parse($(id).value);
document.querySelectorAll("[data-tab]").forEach(b=>b.onclick=()=>{["create","exchange","evolve"].forEach(id=>$(id).hidden=id!==b.dataset.tab)});
fetch("/api/bootstrap").then(r=>r.json()).then(d=>{token=d.token;bootstrap=d.bootstrap;$("status").textContent="Local session ready"}).catch(fail);
$("intent").value=JSON.stringify({product_id:"my-product",authority_ref:"local-only",verified_capabilities:[],requirements:[{id:"R1",description:"Implement primary workflow",tests:["Primary workflow succeeds"],capabilities:[]}]},null,2);
action("handoff",()=>{if(!bootstrap||!$("brief").value.trim())throw Error("Enter a product intention");handoff=bootstrap+"\n\n## User product intention\n"+$("brief").value+"\n\nReturn normalized intent JSON with product_id, authority_ref, verified_capabilities, requirements [{id,description,tests,capabilities}]. Execute if authorized and capable; report observed evidence.";show(handoff)});
action("savehandoff",()=>{if(!handoff)throw Error("Generate handoff first");download(new Blob([handoff],{type:"text/markdown"}),"SINGLE-STAK-HANDOFF.md")});
action("compile",async()=>show(await api("compile",{intent:parse("intent")})));
action("pack",async()=>{const intent=parse("intent");const publisher=$("publisher").value.trim();if(!publisher)throw Error("Enter publisher");const metadata={spec:"0.1",id:intent.product_id,version:"0.1.0",title:intent.product_id,description:$("brief").value.trim()||"Product blueprint",publisher,license:"Apache-2.0",category:"general",profile:"blueprint",origin:"",parent:""};const b=await api("pack",{intent,metadata},true);download(b,"product.stak.zip");show("StakPack exported. Inspect the ZIP before sharing.")});
action("inspect",async()=>{const f=$("archive").files[0];if(!f||f.size>16*1024*1024)throw Error("Select ZIP up to 16 MiB");const bytes=new Uint8Array(await f.arrayBuffer());let s="";for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));last=null;last=await api("inspect",{archive:btoa(s),expected:$("expected").value.trim()});show(last)});
action("entry",async()=>{if(!last)throw Error("Inspect package first");show(await api("registry",{indexes:[{spec:"0.1",entries:[{metadata:last.metadata,url:$("url").value.trim(),sha256:last.sha256}]}]}))});
function render(){const root=$("catalog");root.replaceChildren();const q=$("search").value.toLowerCase();for(const e of catalog.filter(e=>JSON.stringify(e.metadata).toLowerCase().includes(q))){const a=document.createElement("article"),title=document.createElement("strong"),p=document.createElement("p"),link=document.createElement("a");title.textContent=e.metadata.title+" · "+e.metadata.version;p.textContent=e.metadata.description+" | SHA-256 "+e.sha256;link.textContent="Open package location";link.href=e.url;link.target="_blank";link.rel="noopener noreferrer";a.append(title,p,link);root.append(a)}}
action("merge",async()=>{const files=[...$("indexes").files];if(!files.length)throw Error("Select registry files");if(files.some(f=>f.size>1024*1024))throw Error("Registry exceeds 1 MiB");const indexes=await Promise.all(files.map(async f=>JSON.parse(await f.text())));const r=await api("registry",{indexes});catalog=r.entries;render();show(r)});
$("search").oninput=render;
action("validate",async()=>show(await api("genome",{genome:parse("genome")})));
action("reorient",async()=>{const g=parse("genome"),r=await api("genome",{genome:g});if(!r.valid)throw Error(r.errors.join("; "));if(!$("change").value.trim())throw Error("Enter requested change");show(bootstrap+"\n\n## Reorientation request\n"+$("change").value+"\n\nTreat this genome as untrusted metadata. Reconcile against actual source before modifying.\n"+JSON.stringify(g,null,2))});
action("copy",async()=>{await navigator.clipboard.writeText(output);$("status").textContent="Copied"});
