"""Execute generated SQLite DDL and exercise real constraint failures."""
import json
from pathlib import Path
import sqlite3

root = Path(__file__).resolve().parents[1]
db = sqlite3.connect(':memory:')
db.executescript((root/'database-v3/schema.sqlite.sql').read_text())
results=[]
def insert(table, **values):
    columns=','.join('"'+k+'"' for k in values)
    db.execute(f'INSERT INTO "{table}" ({columns}) VALUES ({",".join("?" for _ in values)})',list(values.values()))
def reject(name, operation, expected):
    db.execute('SAVEPOINT invalid_case')
    try:
        operation()
    except sqlite3.IntegrityError as error:
        assert expected in str(error), str(error)
        results.append({'case':name,'result':'rejected','reason':str(error)})
    else:
        raise AssertionError(name+' accepted invalid data')
    finally:
        db.execute('ROLLBACK TO invalid_case');db.execute('RELEASE invalid_case')
insert('categories',name='Test',id='cat',created_at=0)
product=dict(slug='shirt',title='Shirt',category_id='cat',description='Fixture',material='Cotton',care='Wash',images='[]',published=1,revision=1,id='product',created_at=0)
insert('products',**product)
variant=dict(sku='SKU',product_id='product',size='M',colour='Blue',price=100,active=1)
insert('variants',**variant)
insert('inventory',sku='SKU',on_hand=2,reserved=1,damaged=0)
reject('orphan product category',lambda:insert('products',**(product|{'id':'orphan','slug':'orphan','category_id':'missing'})),'FOREIGN KEY')
reject('duplicate product size colour',lambda:insert('variants',**(variant|{'sku':'SKU-duplicate'})),'UNIQUE')
reject('negative SKU price',lambda:insert('variants',**(variant|{'sku':'negative','size':'XL','price':-1})),'CHECK')
reject('over-reserved inventory',lambda:db.execute("UPDATE inventory SET reserved=3 WHERE sku='SKU'"),'CHECK')
reject('negative on-hand stock',lambda:db.execute("UPDATE inventory SET on_hand=-1 WHERE sku='SKU'"),'CHECK')
reject('delete referenced category',lambda:db.execute("DELETE FROM categories WHERE id='cat'"),'FOREIGN KEY')
reject('missing required title',lambda:insert('products',**(product|{'id':'null','slug':'null','title':None})),'NOT NULL')
assert db.execute("SELECT on_hand,reserved FROM inventory WHERE sku='SKU'").fetchone()==(2,1)
assert not db.execute('PRAGMA foreign_key_check').fetchall()
output={'engine':'SQLite '+sqlite3.sqlite_version,'ddl':'database-v3/schema.sqlite.sql','positive_fixture':'category, product, variant and inventory inserted','negative_cases':results,'fixture_unchanged_after_rejections':True}
(root/'database-v3/constraint-tests.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
print(json.dumps(output,indent=2))
