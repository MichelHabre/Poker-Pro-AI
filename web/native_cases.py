"""Generate deterministic native protocol references; no independent poker engine."""
from pathlib import Path
from importlib.metadata import version
from hashlib import sha256
import json
from poker_pro_ai.api.playground import Playground
from tests.test_simulation_pipeline import explicit_deck
p=Playground('equivalence');rows=[]
def request(op,payload=None):
 req={'v':1,'session':p.session,'id':p.last_id+1,'op':op,'payload':payload or {}}
 out=p.request(req)
 assert out['ok'] and 'rejected' not in out['data'],out
 digest=sha256(json.dumps(out,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
 rows.append({'request':req,'expected_sha256':digest})
 return out['data']
cases=[]
configs=[({'mode':'play','button':b},'passive') for b in (0,1)]+[
 ({'mode':'spectate','stacks':[1,200]},'passive'),
 ({'mode':'spectate','stacks':[7,200],'button':1,'demo':'all-in'},'passive'),
 ({'mode':'spectate','stacks':[200,7],'button':0,'demo':'all-in'},'passive'),
 ({'mode':'play'},'fold-preflop'),({'mode':'play','button':1},'fold-flop'),
 ({'mode':'play'},'allin-flop'),
 *[({'mode':'spectate','button':b,'stacks':[7,200],'demo':'all-in','research':True,'deck':''.join(map(str,explicit_deck(True)))},'passive') for b in (0,1)]]
for config,plan in configs:
 start=len(rows);v=request('new',config)
 for _ in range(64):
  if v['final']:break
  if v['actor']=='p0' and v['mode']=='play':
   if plan=='fold-'+v['street']:d=next(d for d in v['legal'] if d['kind']=='fold')
   elif plan=='allin-'+v['street']:d=next(d for d in v['legal'] if d['kind'] in ('bet','raise'))
   else:d=next(d for d in v['legal'] if d['kind'] in ('check','call'))
   v=request('action',{'binding':v['binding'],'kind':d['kind'],'amount':d['maximum'] if plan=='allin-'+v['street'] else d['minimum']})
  else:v=request('step')
 assert v['final'] and v['chip_conservation'] and v['zero_sum_profit']
 final=v['final'];r=request('replay')
 for index in range(r['replay']['length']):request('seek',{'index':index})
 request('live')
 cases.append({'config':config,'schedule':plan,'request_start':start,'request_end':len(rows),'final':final})
out={'engine':version('poker-pro-ai'),'session':'equivalence','cases':cases,'operations':rows,'scope':'Full selected protocol response digests; native and browser execute same authoritative engine; independent core correctness references remain in retained Python tests.'}
Path('web/tests/native-reference.json').write_text(json.dumps(out,indent=2)+'\n')
print(len(cases),'cases /',len(rows),'native protocol/replay boundaries')
