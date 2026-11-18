"""Generate Atelier's source-level interactions in the local Visual Paradigm project."""

import argparse
from pathlib import Path
import shutil
import subprocess
import time

from diagram_job import Diagram

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'automation/vp-v5-work'
MODEL = ROOT / 'diagrams/AtelierFashion_V5.vpp'
VP = Path(r'D:\Visual Paradigm\Visual Paradigm CE 18.0')


def sequence(key, title, participants, messages, fragments=()):
    diagram = Diagram(key, 'INTERACTION_DIAGRAM', 'V5 | ' + title)
    centres = {}
    width, step = 230, 292
    for index, (identifier, name) in enumerate(participants):
        x = 50 + index * step
        centres[identifier] = x + width // 2
        diagram.node(identifier, 'InteractionLifeLine', name, x, 30, width, 110 + 73 * len(messages))
    for number, (source, target, name, kind) in enumerate(messages, 1):
        y = 119 + (number - 1) * 73
        fragment = next((item for item in fragments if item[0] <= number <= item[1]), None)
        if fragment and number == fragment[0]:
            first, last, operator, guard = fragment
            diagram.rows.append(['F', guard, 69, y - 41, step * (len(participants) - 1) + 148, (last - first) * 73 + 63, operator])
        marker = 'member-' + kind if fragment else kind
        diagram.rel(number, 'Message', source, target, name, guard=marker,
                    points=f'{centres[source]},{y};{centres[target]},{y}')
    return diagram


def diagrams():
    ui = ('ui', 'view:CheckoutPage')
    api = ('api', 'http:FastAPI')
    svc = ('svc', 'logic:services.py')
    db = ('db', 'db:SQLAlchemy Session')
    worker = ('job', 'jobs:worker.py')
    pay = ('pay', 'provider:PaymentAdapter')
    yield sequence('29-v5-quote', 'UC04 Obtain and consent to a quote', [
        ('customer', 'actor:Customer'), ui, api, svc, db,
    ], [
        ('customer', 'ui', 'review quote for selected address', ''),
        ('ui', 'api', 'POST /api/checkout/quote', ''),
        ('api', 'svc', 'quote(db, user, address_id)', ''),
        ('svc', 'db', 'get(Address); check owner', ''),
        ('svc', 'db', 'cart_record(): read SKU and price', ''),
        ('svc', 'api', 'revision, snapshot, total, quote_hash', 'reply'),
        ('api', 'ui', '200 quote', 'reply'),
        ('ui', 'customer', 'display agreed price and delivery', 'reply'),
        ('customer', 'ui', 'confirm displayed quote', ''),
    ])
    yield sequence('30-v5-checkout-validate', 'UC04 Place order - key and consent', [
        ui, api, svc, db,
    ], [
        ('ui', 'api', 'POST /api/checkout (quote, key)', ''),
        ('api', 'svc', 'checkout(db, user, input)', ''),
        ('svc', 'db', 'lock User; look up owner/key', ''),
        ('db', 'svc', 'existing order or no match', 'reply'),
        ('svc', 'api', 'order_record(old) or conflict', 'reply'),
        ('api', 'ui', '200 replay or 409 conflict', 'reply'),
        ('svc', 'db', 'quote(): re-read cart and address', ''),
        ('db', 'svc', 'current quote and revision', 'reply'),
        ('svc', 'api', 'reject stale consent', 'reply'),
        ('api', 'ui', '409 and request a fresh quote', 'reply'),
    ], [(5, 6, 'BREAK', 'existing request key'), (9, 10, 'BREAK', 'quote hash or revision changed')])
    yield sequence('31-v5-checkout-commit', 'UC04 Place order - stock and atomic commit', [
        ui, api, svc, db,
    ], [
        ('svc', 'db', 'lock(Inventory, sku)', ''),
        ('db', 'svc', 'current on_hand and reserved', 'reply'),
        ('svc', 'api', 'reject insufficient availability', 'reply'),
        ('api', 'ui', '409; no order or reservation', 'reply'),
        ('svc', 'db', 'add Order; flush for id', ''),
        ('svc', 'db', 'increment reserved; add line and hold', ''),
        ('svc', 'db', 'add Payment; flush; enqueue Outbox', ''),
        ('svc', 'db', 'delete cart lines; revise cart; audit', ''),
        ('svc', 'db', 'flush; order_record(): read result', ''),
        ('svc', 'api', 'PendingPayment with snapshots', 'reply'),
        ('api', 'db', 'get_db(): commit request transaction', ''),
        ('api', 'ui', '200 order; open order page', 'reply'),
    ], [(1, 2, 'LOOP', 'check each cart SKU'), (3, 4, 'BREAK', 'any SKU short'),
        (6, 6, 'LOOP', 'for each accepted line')])
    yield sequence('32-v5-payment-start', 'UC04 Worker creates a hosted payment session', [
        worker, db, pay,
    ], [
        ('job', 'db', 'next_command(): lease and commit', ''),
        ('db', 'job', 'payment command with operation key', 'reply'),
        ('job', 'db', 'perform(): snapshot payment and order', ''),
        ('db', 'job', 'pending and unexpired; close session', 'reply'),
        ('job', 'pay', 'create(payment, order)', ''),
        ('pay', 'job', 'provider_ref and hosted_url', 'reply'),
        ('job', 'db', 'complete(): persist ref and URL; Done', ''),
        ('db', 'job', 'commit provider result', 'reply'),
    ])
    yield sequence('33-v5-payment-event', 'UC05 Durable payment event reconciliation', [
        ('pay', 'provider:Stripe'), api, db, worker, svc,
    ], [
        ('pay', 'api', 'POST signed checkout event', ''),
        ('api', 'db', 'verified event: read provider/event id', ''),
        ('api', 'db', 'add InboxEvent if new; commit', ''),
        ('api', 'pay', '200 durable receipt', 'reply'),
        ('job', 'db', 'process_inbox(): claim event', ''),
        ('job', 'svc', 'apply_payment_event(db, event)', ''),
        ('svc', 'db', 'lock order/payment; validate amount', ''),
        ('svc', 'db', 'expire if due; confirm or queue refund', ''),
        ('job', 'db', 'flush; mark InboxEvent Done; commit', ''),
    ])
    yield sequence('34-v5-discovery', 'UC19 Advisory text discovery', [
        ('ui', 'view:Store'), api, ('ai', 'search:ai.py'), svc, db,
    ], [
        ('ui', 'api', 'GET /api/ai/search (query, filters)', ''),
        ('api', 'ai', 'search(db, q, method, filters)', ''),
        ('ai', 'db', 'corpus(): published items, index version', ''),
        ('ai', 'api', 'empty items for unknown terms', 'reply'),
        ('api', 'ui', '200 empty result', 'reply'),
        ('ai', 'svc', 'eligible_products(db, filters)', ''),
        ('svc', 'db', 'read products, variants, inventory', ''),
        ('svc', 'ai', 'matching SKUs and availability', 'reply'),
        ('ai', 'api', 'ranked eligible items; index id', 'reply'),
        ('api', 'ui', '200 ranked eligible items', 'reply'),
    ], [(4, 5, 'BREAK', 'query outside hybrid vocabulary')])
    yield sequence('35-v5-return-refund', 'UC13 and UC14 Inspection and refund commitment', [
        ('staff', 'actor:Warehouse / Finance'), api, svc, db, worker,
    ], [
        ('staff', 'api', 'POST staff return inspection', ''),
        ('api', 'svc', 'inspect_return(db, actor, id, data)', ''),
        ('svc', 'db', 'lock request/line; validate receipt', ''),
        ('svc', 'db', 'write inspection; restore saleable stock', ''),
        ('api', 'db', 'commit inspection request', ''),
        ('staff', 'api', 'POST /api/staff/refunds', ''),
        ('api', 'svc', 'refund_return(db, actor, id, key)', ''),
        ('svc', 'db', 'lock entitlement; add Refund and Outbox', ''),
        ('api', 'db', 'commit refund commitment', ''),
        ('job', 'db', 'lease refund; later persist provider result', ''),
    ])


def install_plugin(plugin_root, vp):
    java = (ROOT / 'automation/FashionPlugin.java').read_text(encoding='utf-8')
    java = java.replace('static final Path ROOT=Paths.get("D:/PROJECTS/ISA-D/tieuluan");',
                        f'static final Path ROOT=Paths.get("{ROOT.as_posix()}");')
    for filename in ('job.tsv', 'error.txt', 'done.txt', 'plugin-loaded.txt'):
        java = java.replace('"automation/' + filename, '"automation/vp-v5-work/' + filename)
    java = java.replace('"research/native-model-audit.tsv"', '"research/v5-native-model-audit.tsv"')
    java = java.replace('"diagrams/AtelierFashion.vpp"', '"diagrams/AtelierFashion_V5.vpp"')
    anchor = '    if(header[0].equals("CLEAN")){'
    java = java.replace(anchor, '''
    if(header[0].equals("OPENV5")){
      if(!app.getProjectManager().openProject(ROOT.resolve("diagrams/AtelierFashion_V5.vpp").toFile()))
        throw new IOException("Could not open V5 project");
      models.clear();
      Files.write(ROOT.resolve("automation/vp-v5-work/done.txt"),Arrays.asList("OPENV5"));
      return;
    }
''' + anchor)
    java = java.replace('ICombinedFragment.INTERACTION_OPERATOR_OPT);',
                        'v.length<=6 ? ICombinedFragment.INTERACTION_OPERATOR_OPT : v[6].equals("LOOP") ? ICombinedFragment.INTERACTION_OPERATOR_LOOP : ICombinedFragment.INTERACTION_OPERATOR_BREAK);')
    java = java.replace('v[8].equals("reply")', 'v[8].endsWith("reply")')
    java = java.replace('v[8].equals("conditional")', '(v[8].equals("conditional")||v[8].startsWith("member-"))')
    java = java.replace('app.getProjectManager().saveProjectAs(ROOT.resolve("diagrams/AtelierFashion_V5.vpp").toFile());',
                        'if(!app.getProjectManager().saveProject())throw new IOException("Could not save V5 project");')
    source = WORK / 'FashionPlugin.java'
    classes = WORK / 'classes'
    classes.mkdir(exist_ok=True)
    target = plugin_root / 'fashion.report.v5'
    target.mkdir(parents=True, exist_ok=True)
    plugin = (ROOT / 'automation/plugin.xml').read_text(encoding='utf-8')
    (target / 'plugin.xml').write_text(plugin.replace('fashion.report"', 'fashion.report.v5"')
                                      .replace('class="fashion.FashionPlugin"', 'class="fashionv5.FashionPlugin"'), encoding='utf-8')
    # Jar and class must use a different package so an installed V4 plugin can coexist.
    source.write_text(java.replace('package fashion;', 'package fashionv5;'), encoding='utf-8')
    javac = shutil.which('javac') or r'C:\Program Files\Java\jdk-25\bin\javac.exe'
    subprocess.run([javac, '--release', '11', '-encoding', 'UTF-8', '-cp',
                    str(vp / 'lib/openapi.jar'), '-d', str(classes), str(source)], check=True)
    jar = shutil.which('jar') or r'C:\Program Files\Java\jdk-25\bin\jar.exe'
    subprocess.run([jar, 'cf', str(target / 'fashion-plugin.jar'), '-C', str(classes), 'fashionv5'], check=True)
    if not MODEL.exists():
        shutil.copy2(ROOT / 'diagrams/AtelierFashion.vpp', MODEL)


def send(rows):
    done, error, job = (WORK / filename for filename in ('done.txt', 'error.txt', 'job.tsv'))
    for path in (done, error):
        path.unlink(missing_ok=True)
    if job.exists():
        raise RuntimeError(f'Previous command still queued: {job}')
    pending = WORK / 'job.tmp'
    pending.write_text('\n'.join('\t'.join(map(str, row)) for row in rows), encoding='utf-8')
    pending.replace(job)
    for _ in range(48):
        if error.exists():
            raise RuntimeError(error.read_text(encoding='utf-8'))
        if done.exists():
            print(done.read_text().strip(), flush=True)
            return
        time.sleep(.5)
    raise TimeoutError(f'No Visual Paradigm response for {rows[0]}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['install', 'build', 'audit'])
    parser.add_argument('--vp-root', type=Path, default=VP)
    parser.add_argument('--plugin-root', type=Path,
                        default=Path.home() / 'AppData/Roaming/VisualParadigm/plugins')
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    if args.action == 'install':
        install_plugin(args.plugin_root, args.vp_root)
    else:
        send([['OPENV5']])
        if args.action == 'build':
            for diagram in diagrams():
                send(diagram.rows)
        send([['AUDIT']])


if __name__ == '__main__':
    main()
