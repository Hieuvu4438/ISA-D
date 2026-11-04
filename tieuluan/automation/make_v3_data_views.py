"""Create native VP relational class views; FK arrows point to referenced tables.

These are UML views of the relational schema, not conceptual entity classes.
Each table is fully expanded once; external parent tables show primary keys only.
"""
import json
from pathlib import Path
from diagram_job import Diagram
from route_v3 import route_diagram

tables = {t['table']: t for t in json.loads(Path('database-v3/dictionary.json').read_text())}
groups = {
 '19-data-catalogue': ['categories','size_charts','products','variants','inventory','stock_movements'],
 '20-data-identity': ['users','sessions','login_attempts','addresses','cart_lines'],
 '21-data-purchase': ['orders','order_lines','payments','reservations','shipments','tracking_events'],
 '22-data-aftersales': ['return_requests','return_lines','inspections','exchanges'],
 '28-data-refunds': ['refunds','refund_allocations'],
 '23-data-support': ['inbox_events','outbox_commands','audit_events','notifications','reviews','policy_documents','search_indexes','ai_feedback'],
}
assert sorted(n for g in groups.values() for n in g) == sorted(tables)
for key, members in groups.items():
    parents = sorted({ref.split('.')[0] for n in members for c in tables[n]['columns']
                      for ref in c['references']} - set(members))
    d = Diagram(key, 'CLASS_DIAGRAM', 'V3 relational schema - '+key.split('data-')[1])
    for i,n in enumerate(members+parents):
        all_columns = tables[n]['columns']
        columns = [c for c in all_columns if c['primary_key'] or c['references']]
        columns += [c for c in all_columns if not c['primary_key'] and not c['references']][:2]
        if n in parents:
            columns = [c for c in columns if c['primary_key']]
        attrs = []
        for c in columns:
            flags = ('PK ' if c['primary_key'] else '') + ('FK ' if c['references'] else '')
            optional = '?' if c['nullable'] else ''
            attrs.append(c['name']+':'+flags+c['type']+optional)
        # Unique prefix prevents accidental reuse of analysis class elements.
        d.node('db-'+n, 'Class', 'db.'+n, 80+(i%3)*480, 80+(i//3)*320,
               340, 200, ';'.join(attrs))
    legend=[]
    for n in members:
        for c in tables[n]['columns']:
            for ref in c['references']:
                parent = ref.split('.')[0]
                relation_id='FK'+str(len(legend)+1).zfill(2)
                legend.append(relation_id+': '+n+'.'+c['name']+' -> '+ref)
                d.rel(n+'-'+c['name'], 'Dependency', 'db-'+n, 'db-'+parent,'')
    route_diagram(d)
    if key=='19-data-catalogue':
        for row in d.rows:
            if row[0]=='R' and row[1]=='stock_movements-sku':
                row[9]='1040,500;1000,500;1000,620;460,620;460,540;420,540'
            if row[0]=='R' and row[1]=='stock_movements-actor_id':
                row[9]='1240,600;1240,760;420,760'
    Path('design-v3/'+key+'-legend.txt').write_text('\n'.join(legend))
    path = d.save()
    print(path)
