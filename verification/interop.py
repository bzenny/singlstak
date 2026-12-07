import json, subprocess, tempfile
from pathlib import Path
from runtime.singlestak import compile_intent
from studio.exchange import create, inspect, https, merge

def reject(fn):
    try: fn()
    except ValueError: return
    raise AssertionError('unexpected acceptance')

i=json.loads(Path('examples/intent.json').read_text())
for n in (63,64): compile_intent(dict(i,product_id='x'*n))
compile_intent(dict(i,verified_capabilities=['x'*64],requirements=[dict(i['requirements'][0],capabilities=['x'*64])]))
reject(lambda:compile_intent(dict(i,requirements=[dict(i['requirements'][0],id='R'+str(n)) for n in range(501)])))
reject(lambda:compile_intent(dict(i,requirements=[dict(i['requirements'][0],id='x'*63)])))
for u in ('https:example.com','https:/example.com','https:///example.com','https:////example.com','https://example.com:abc','https://example.com:99999'): assert not https(u),u
assert https('https://example.com')
idx=json.loads(Path('registry.json').read_text());seed=Path('exchange/packages/task-tracker-0.1.0.stak.zip').read_bytes();assert inspect(seed,idx['entries'][0]['sha256'])['metadata']['id']=='task-tracker'
idx['entries'][0]['sha256']=[idx['entries'][0]['sha256']];reject(lambda:merge([idx]))
with tempfile.TemporaryDirectory() as d:
    p=Path(d);m=dict(spec='0.1',id=i['product_id'],version='0.1.0',title='Test',description='Synthetic',publisher='test',license='Apache-2.0',category='general',profile='blueprint',origin='',parent='')
    (p/'python.zip').write_bytes(create(i,m));subprocess.run(['node','verification/parity.cjs',d],check=True)
    assert inspect((p/'javascript.zip').read_bytes())['metadata']['id']==i['product_id'];assert json.loads((p/'plan.json').read_text())==compile_intent(i)
print('PASS Python boundary cases, seed digest, bidirectional ZIP exchange and exact plan parity')
