"use strict";
const $=id=>document.getElementById(id);let token='',task=null;
$('intent').value=JSON.stringify({product_id:'demo',authority_ref:'local-only',verified_capabilities:[],requirements:[{id:'R1',description:'Build demo',tests:['Demo works'],capabilities:[]}]},null,2);
fetch('/api/bootstrap').then(r=>r.json()).then(x=>{token=x.token;$('status').textContent='Ready'});
async function api(name,data){const r=await fetch('/api/'+name,{method:'POST',headers:{'Content-Type':'application/json','X-Studio-Token':token},body:JSON.stringify(data)});const v=await r.json();if(!r.ok)throw Error(v.error);return v}
function run(id,fn){$(id).onclick=async()=>{try{const v=await fn();$('output').textContent=JSON.stringify(v,null,2);$('status').textContent='Ready'}catch(e){$('status').textContent=e.message}}}
run('dispatch',async()=>{task=null;task=await api('dispatch',{provider:$('provider').value,intent:JSON.parse($('intent').value),reported:$('reported').value.split(',').map(x=>x.trim()).filter(Boolean)});return task});
run('receive',async()=>{if(!task)throw Error('Create contract first');return api('receive',{task,result:JSON.parse($('result').value)})});
$('download').onclick=()=>{if(!task)return;const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(task,null,2)],{type:'application/json'}));a.download='execution-contract.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
