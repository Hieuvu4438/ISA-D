"""Check model/code parity and concrete failure/success domain scenarios."""
import ast
import importlib
import json
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'generated-v3'))
model=json.loads((root/'design-v3/model.json').read_text())
for cls in model['classes']:
    module=importlib.import_module('atelier_design.'+cls['package'])
    assert hasattr(module,cls['name'])
    tree=ast.parse(Path(module.__file__).read_text())
    node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==cls['name'])
    methods={n.name:n for n in node.body if isinstance(n,ast.FunctionDef)}
    attributes={n.target.id:ast.unparse(n.annotation) for n in node.body if isinstance(n,ast.AnnAssign)}
    assert attributes=={a['name']:a['type'] for a in cls['attributes']}, cls['name']
    if cls['kind']=='interface':assert 'Protocol' in [ast.unparse(b) for b in node.bases]
    for relation in model['relations']:
        if relation['type']=='Realization' and relation['source']==cls['name']:
            assert relation['target'] in [ast.unparse(b) for b in node.bases]
    assert set(methods)=={m['name'] for m in cls['methods']}
    for method in cls['methods']:
        actual=methods[method['name']]
        assert [a.arg for a in actual.args.args]==['self']+[p['name'] for p in method['parameters']]
        assert [ast.unparse(a.annotation) for a in actual.args.args[1:]]==[p['type'] for p in method['parameters']]
        assert ast.unparse(actual.returns)==method['returns']
from atelier_design.domain import InventoryBalance, OrderLine, Order, ReturnLine
from atelier_design.application import ReturnService
stock=InventoryBalance('SKU',5,0);stock.reserve(2)
assert (stock.on_hand,stock.reserved,stock.available())==(5,2,3)
try:stock.reserve(4)
except ValueError:pass
else:raise AssertionError('overselling accepted')
assert stock.reserved==2
stock.release(2);assert stock.available()==5
order=Order('order','customer','PendingPayment',[OrderLine('SKU',3,399000,70000)])
assert order.merchandise_total()==1127000
line=ReturnLine('return','original',2,0,0)
accepted=ReturnService(None).inspect(line,2,1)
assert (accepted.received,accepted.saleable)==(2,1) and line.received==0
try:ReturnService(None).inspect(line,1,2)
except ValueError:pass
else:raise AssertionError('saleable exceeds received')
result={'model_code_parity':{'classes':len(model['classes']),'methods':sum(len(c['methods']) for c in model['classes'])},
        'checked_parity':['classes','attributes and types','method parameter names and types','return types','port Protocol declarations','concrete realization bases'],
        'scenarios':['reserve reduces availability','oversell rejected without mutation','release restores availability','agreed discounted merchandise total','inspection separates accepted from saleable','invalid inspection rejected'],
        'status':'passed','scope':'design scaffold; no SQL/provider integration claim'}
(root/'generated-v3/verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
