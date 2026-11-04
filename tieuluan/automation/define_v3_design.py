"""One explicit design manifest for native UML and subsequent code generation.

V3 refines V2 with a proposed class-based service/repository boundary. It does
not claim that the existing function-based FastAPI implementation has migrated.
"""
from pathlib import Path
import json
from diagram_job import Diagram

classes=[]
def cls(name,package,attributes,methods,kind='class'):
    item={'name':name,'package':package,'kind':kind,'attributes':[], 'methods':[]}
    for attribute in attributes.split(';') if attributes else []:
        n,t=attribute.split(':',1);item['attributes'].append({'name':n,'type':t})
    for n,params,returns in methods:
        item['methods'].append({'name':n,'parameters':[dict(zip(('name','type'),p.split(':',1))) for p in params.split(';') if p], 'returns':returns})
    classes.append(item)

cls('ProductVariant','domain','sku:str;product_id:str;size:str;colour:str;price:int;active:bool',[])
cls('InventoryBalance','domain','sku:str;on_hand:int;reserved:int',[
    ('available','','int'),('reserve','quantity:int','None'),('release','quantity:int','None')])
cls('OrderLine','domain','sku:str;quantity:int;unit_price:int;discount:int', [('net_total','','int')])
cls('Order','domain','id:str;customer_id:str;status:str;lines:list[OrderLine]', [('merchandise_total','','int')])
cls('Reservation','domain','id:str;order_id:str;sku:str;quantity:int;state:str;expires_at:int',[])
cls('Payment','domain','id:str;order_id:str;amount:int;currency:str;status:str;provider_ref:str',[])
cls('ReturnLine','domain','id:str;order_line_id:str;quantity:int;received:int;saleable:int',[])
cls('Refund','domain','id:str;payment_id:str;amount:int;status:str;request_key:str',[])
cls('CheckoutRepository','ports','',[
    ('find_order','customer_id:str;request_key:str','Order | None'),
    ('lock_inventory','skus:list[str]','list[InventoryBalance]'),
    ('save_order','order:Order;request_key:str','None'),
    ('enqueue_payment','order:Order','None')],'interface')
cls('UnitOfWork','ports','', [('begin','','None'),('commit','','None'),('rollback','','None')],'interface')
cls('PaymentGateway','ports','', [('request_payment','order:Order;operation_key:str','str'),('request_refund','refund:Refund','str')],'interface')
cls('CheckoutService','application','repository:CheckoutRepository;uow:UnitOfWork',[
    ('place_order','customer_id:str;request_key:str;lines:list[OrderLine]','Order')])
cls('PaymentService','application','gateway:PaymentGateway;uow:UnitOfWork',[
    ('initiate','order:Order;operation_key:str','str')])
cls('ReturnService','application','uow:UnitOfWork',[
    ('inspect','line:ReturnLine;received:int;saleable:int','ReturnLine')])
cls('CheckoutController','presentation','service:CheckoutService',[
    ('submit','customer_id:str;request_key:str;lines:list[OrderLine]','Order')])
cls('SqlCheckoutRepository','infrastructure','session:object',[
    ('find_order','customer_id:str;request_key:str','Order | None'),
    ('lock_inventory','skus:list[str]','list[InventoryBalance]'),
    ('save_order','order:Order;request_key:str','None'),('enqueue_payment','order:Order','None')])
cls('SqlUnitOfWork','infrastructure','session:object', [('begin','','None'),('commit','','None'),('rollback','','None')])
cls('ProviderPaymentAdapter','infrastructure','client:object',[
    ('request_payment','order:Order;operation_key:str','str'),('request_refund','refund:Refund','str')])

relations=[
 ('Order','OrderLine','Association','contains','1','1..*'),
 ('OrderLine','ProductVariant','Association','identifies','0..*','1'),
 ('InventoryBalance','ProductVariant','Association','balances','1','1'),
 ('Reservation','Order','Association','holds for','0..*','1'),
 ('Reservation','ProductVariant','Association','allocates','0..*','1'),
 ('Payment','Order','Association','attempt for','0..*','1'),
 ('ReturnLine','OrderLine','Association','original line','0..*','1'),
 ('Refund','Payment','Association','remedies','0..*','1'),
 ('CheckoutController','CheckoutService','Dependency','calls','',''),
 ('CheckoutService','CheckoutRepository','Dependency','uses','',''),
 ('CheckoutService','UnitOfWork','Dependency','transaction','',''),
 ('CheckoutService','Order','Dependency','creates','',''),
 ('PaymentService','PaymentGateway','Dependency','calls','',''),
 ('PaymentService','UnitOfWork','Dependency','transaction','',''),
 ('ReturnService','ReturnLine','Dependency','validates','',''),
 ('ReturnService','UnitOfWork','Dependency','transaction','',''),
 ('SqlCheckoutRepository','CheckoutRepository','Realization','implements','',''),
 ('SqlUnitOfWork','UnitOfWork','Realization','implements','',''),
 ('ProviderPaymentAdapter','PaymentGateway','Realization','implements','',''),
]
manifest={'system':'Atelier Fashion V3','status':'design refinement of V2',
          'classes':classes,'relations':[dict(zip(('source','target','type','label','source_multiplicity','target_multiplicity'),r)) for r in relations]}
out=Path('design-v3');out.mkdir(exist_ok=True)
(out/'model.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

views={
 '24-design-domain':['ProductVariant','InventoryBalance','OrderLine','Order','Reservation','Payment','ReturnLine','Refund'],
 '25-design-services':['CheckoutController','CheckoutService','CheckoutRepository','UnitOfWork','SqlCheckoutRepository','SqlUnitOfWork'],
 '26-design-integrations':['PaymentService','PaymentGateway','ProviderPaymentAdapter','ReturnService','ReturnLine','UnitOfWork'],
 '27-layered-classes':[c['name'] for c in classes],
}
byname={c['name']:c for c in classes}
for key,names in views.items():
    d=Diagram(key,'CLASS_DIAGRAM','V3 '+key.split('-',1)[1].replace('-',' '))
    package_y={'presentation':40,'application':260,'ports':520,'infrastructure':780,'domain':1060}
    layer_index={}
    if key=='27-layered-classes':
        for package,y in package_y.items():
            label={'presentation':'L1 Presentation','application':'L2 Application','ports':'L3 Port contracts','infrastructure':'L4 Infrastructure','domain':'Domain model'}[package]
            d.node('pkg-'+package,'Package',label,40,y,1500,350 if package=='domain' else 180)
    domain_positions={'InventoryBalance':(40,40),'ProductVariant':(520,40),'OrderLine':(1000,40),
                      'Order':(40,440),'Reservation':(520,440),'ReturnLine':(1000,440),
                      'Payment':(40,840),'Refund':(520,840)}
    service_positions={'CheckoutController':(80,80),'CheckoutService':(760,80),'UnitOfWork':(1440,80),
                       'SqlCheckoutRepository':(80,480),'CheckoutRepository':(760,480),'SqlUnitOfWork':(1440,480)}
    integration_positions={'PaymentService':(80,80),'PaymentGateway':(760,80),'ProviderPaymentAdapter':(1440,80),
                           'ReturnLine':(80,480),'ReturnService':(760,480),'UnitOfWork':(1440,480)}
    for i,name in enumerate(names):
        c=byname[name]
        attrs=';'.join(a['name']+':'+a['type'] for a in c['attributes'])
        row,col=divmod(i,3)
        x,y=domain_positions[name] if key=='24-design-domain' else (40+col*480,40+row*340)
        width,height=360,230
        if key in ('25-design-services','26-design-integrations'):
            x,y=(service_positions if key=='25-design-services' else integration_positions)[name]
            width,height=560,240
        parent=''
        if key=='27-layered-classes':
            p=c['package'];index=layer_index.get(p,0);layer_index[p]=index+1
            count=4 if p=='domain' else 3
            x=80+(index%count)*(360 if count==4 else 480)
            y=package_y[p]+60+(index//count)*140
            width,height=(320 if count==4 else 400),80
            parent='pkg-'+p
        d.node(name,'Class',c['package']+'.'+name,x,y,width,height,attrs,parent)
        for method in c['methods']:
            params=';'.join(p['name']+':'+p['type'] for p in method['parameters'])
            d.rows.append(['O',name,method['name'],method['returns'],params])
        if key=='27-layered-classes':d.rows.append(['H',name])
    for i,r in enumerate(manifest['relations']):
        if r['source'] in names and r['target'] in names:
            if key=='27-layered-classes' and r['type']=='Association':continue
            points=''
            if key=='24-design-domain':
                # Explicit ports and orthogonal routes keep every line outside class compartments.
                routes={
                    ('InventoryBalance','ProductVariant'):'400,150;520,150',
                    ('OrderLine','ProductVariant'):'1000,150;880,150',
                    ('Reservation','ProductVariant'):'700,440;700,270',
                    ('Reservation','Order'):'520,550;400,550',
                    ('Payment','Order'):'220,840;220,670',
                    ('ReturnLine','OrderLine'):'1180,440;1180,270',
                    ('Refund','Payment'):'520,950;400,950',
                    ('Order','OrderLine'):'40,500;0,500;0,0;1400,0;1400,150;1360,150',
                }
                points=routes[(r['source'],r['target'])]
            source,target=r['source'],r['target']
            # VP realization connector's visible triangle is at its first endpoint.
            if r['type']=='Realization':source,target=target,source
            d.rel(str(i),r['type'],source,target,r['label'],r['source_multiplicity'],r['target_multiplicity'],points=points)
    if key in ('25-design-services','26-design-integrations'):
        from route_v3 import route_diagram
        route_diagram(d)
        for row in d.rows:
            if row[0]=='R':row[5]='' # Standard arrow notation plus prose defines dependency/realization.
    if key=='27-layered-classes':
        from route_v3 import route_diagram
        packages=[r for r in d.rows if r[0]=='N' and r[2]=='Package']
        d.rows=[r for r in d.rows if r not in packages]
        route_diagram(d)
        d.rows=d.rows[:1]+packages+d.rows[1:]
        for row in d.rows:
            if row[0]=='R':row[5]=''
    print(d.save())
print(f'{len(classes)} classes; {sum(len(c["methods"]) for c in classes)} operations')
