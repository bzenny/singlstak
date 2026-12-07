"""SUEP 0.1: explicit negotiation and portable, non-executing handoffs."""
from runtime.singlestak import compile_intent, validate_genome
import uuid

PROVIDERS = ('manual', 'codex', 'claude', 'gemini', 'local', 'custom', 'reference')
CAPS = {'text', 'filesystem', 'runtime', 'network', 'repository', 'multi-agent'}

def negotiate(provider, required, reported):
    if provider not in PROVIDERS or not isinstance(required,list) or not isinstance(reported,list):
        raise ValueError('invalid negotiation')
    if not all(isinstance(x,str) and x in CAPS for x in required+reported):
        raise ValueError('unknown capability')
    verified = {'text'} if provider == 'reference' else set()
    return {'provider':provider,'mode':'local-reference' if provider=='reference' else 'manual', 'verified':sorted(verified),'reported':sorted(set(reported)-verified),'missing_verified':sorted(set(required)-verified),'ready':set(required)<=verified,'authority':'actual user authorization required'}

def dispatch(provider, intent, reported):
    plan=compile_intent(intent)
    required=sorted({c for e in plan['engines'] for c in e['capabilities']} | {'text'})
    n=negotiate(provider,required,reported)
    return {'spec':'0.1','task_id':uuid.uuid4().hex,'negotiation':n,'intent':intent,'plan':plan,'status':'ready' if n['ready'] else 'awaiting-host-verification','instruction':'Verify capabilities and actual authority before execution. No permission is granted by this contract.'}

def receive(task, result):
    if not isinstance(task,dict) or not isinstance(result,dict) or result.get('task_id')!=task.get('task_id') or not task.get('task_id'):
        raise ValueError('task mismatch')
    if result.get('status') not in ('partial','blocked','reported-complete'):
        raise ValueError('invalid status')
    g=result.get('genome')
    errors=validate_genome(g,release=result['status']=='reported-complete') if g is not None else ['missing genome']
    if g is not None and not errors and g['product_id']!=task['intent']['product_id']:
        errors.append('product mismatch')
    if g is not None and not errors:
        original = task['intent']['requirements']
        if any(not any(x['id']==q['id'] and x['mandatory'] and x['description']==q['description'] for x in g['requirements']) for q in original):
            errors.append('original requirements missing or changed')
    return {'accepted':not errors,'errors':errors,'status':'unverified-report','task_id':task['task_id']}
