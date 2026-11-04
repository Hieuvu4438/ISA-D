"""Create independent V4 report assets from the retained V3 and actual execution."""
from pathlib import Path
import ast
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'report-v4'
SYSTEM = ROOT / 'atelier-system'
EVIDENCE = SYSTEM / 'evidence/v4'


def tex(text):
    text = str(text).replace('\\', r'\textbackslash{}').replace('_', r'\_\allowbreak{}').replace('&', r'\&').replace('%', r'\%').replace('#', r'\#')
    return re.sub(r'(?<=[a-z])(?=[A-Z])', r'\\allowbreak{}', text)


def main():
    if not DEST.exists():
        shutil.copytree(ROOT / 'report-v3', DEST, ignore=shutil.ignore_patterns('main.pdf', '*.log', '*.aux', '*.out', '*.toc', '*.lof', '*.lot'))
    main_text = (ROOT / 'report-v3/main.tex').read_text(encoding='utf-8')
    main_text = main_text.replace('-- V3', '-- V4').replace('Version 3}', 'Version 4}').replace('VERSION 3', 'VERSION 4')
    main_text = main_text.replace('\\input{ai}\n\\input{implementation}', '\\input{implementation}\n\\input{ai}')
    main_text = main_text.replace('Selected local integration/browser tests and API timings are reported;',
        'Version 4 adds source-to-design and ORM-to-schema correspondence, source-derived implementation listings, fresh isolated application tests, persisted browser workflows and a separate GitHub source repository. Selected local integration/browser tests and API timings are reported;')
    main_text = main_text.replace('System Design, and AI for Ecommerce', 'System Design, Implementation, and AI for Ecommerce')
    bib = r'''
\bibitem{sqlalchemytx} SQLAlchemy authors. \emph{Transactions and Connection Management, SQLAlchemy 2.0}. Accessed 4 November 2026. \url{https://docs.sqlalchemy.org/en/20/orm/session_transaction.html}.
\bibitem{fastapiyield} FastAPI authors. \emph{Dependencies with yield}. Accessed 4 November 2026. \url{https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/}.
\bibitem{sqlitetx} SQLite authors. \emph{Transaction}. Accessed 4 November 2026. \url{https://www.sqlite.org/lang_transaction.html}.
\bibitem{ateliersource} Vu Dinh Hieu. \emph{Atelier Fashion V4: implementation source and execution evidence}. 2026. \url{https://github.com/Hieuvu4438/atelier-fashion-v4}.
'''
    main_text = main_text.replace('\\end{thebibliography}', bib + '\\end{thebibliography}')
    (DEST / 'main.tex').write_text(main_text, encoding='utf-8')
    intro = (ROOT / 'report-v3/introduction.tex').read_text(encoding='utf-8').replace('Version 3 development and reading guide', 'Version 4 development and reading guide')
    intro = intro.replace('Chapter 5 develops AI applications and reports a small executed retrieval experiment. Chapter 6 documents the implemented application, browser interface, selected executed tests, local API timings and unexecuted integrations.',
        'Chapter 5 implements and assesses the application: design/code correspondence, executable persistence, source listings, browser results and local verification. Chapter 6 retains the AI analysis and its separate retrieval experiment.')
    intro += r'''

Version 4 retains the previous requirements and design baseline, and replaces the earlier implementation summary with evidence from a fresh run on 4 November 2026. It adds a complete classifier-to-code responsibility map, actual migrated-schema comparison, source-derived listings, isolated browser verification and a GitHub application repository. The supplied V4 examples informed coverage only; no official marking rubric was supplied, and no other student's code or results are presented as Atelier's work. The application uses functional transaction services rather than importing the generated V3 class scaffold. Chapter 5 identifies each structural difference explicitly.
'''
    (DEST / 'introduction.tex').write_text(intro, encoding='utf-8')
    conclusion = (ROOT / 'report-v3/conclusion.tex').read_text(encoding='utf-8')
    conclusion += r'''

Version 4 connects the design to the separately published application source. Every V3 design classifier has an explicit executable responsibility mapping; the migrated SQLite schema agrees with all 31 ORM tables and 36 foreign keys. Fresh backend and browser checks, a production frontend build, saved database queries and source-derived listings provide inspectable implementation evidence. Functional service organisation, concrete SQLAlchemy sessions and the remaining HTTP coupling differ from the proposed class/port refinement. Those differences are visible in Chapter 5. The tests establish selected local behaviours; PostgreSQL deployment, production scale, real provider operations and optional neural model quality remain unverified.
'''
    (DEST / 'conclusion.tex').write_text(conclusion, encoding='utf-8')
    appendix = (ROOT / 'report-v3/appendix.tex').read_text(encoding='utf-8')
    appendix += r'''

\section{Version 4 delivery and reconstruction}
The final document is \path{tieuluan_V4_03_02_HieuVD_036.pdf}. Its independent editable sources are in \path{report-v4/}; preserve sibling \path{diagrams/}, \path{generated-v3/}, \path{design-v3/}, \path{database-v3/}, \path{atelier-system/} and \path{automation/}. The application repository can run independently of the report. Its README explains local accounts, startup and optional integrations.

\begin{verbatim}
# Application root, after installing backend + frontend dependencies:
python scripts/verify_v4.py
python scripts/verify_implementation.py
# ISA-D/tieuluan root, after installing report tool dependencies:
python automation/capture_v4_database.py
python automation/prepare_v4_report.py
cd report-v4
../automation/tectonic/tectonic.exe --keep-logs main.tex
cd ..
python automation/audit_v4.py
python automation/package_v4.py
\end{verbatim}

On other platforms install Tectonic and invoke its executable normally. Browser evidence uses a new synthetic SQLite database each run. The database capture reads that run's saved file; it is a custom read-only viewer, not a claimed screenshot of a third-party DB tool. Captured timestamps, exact command outcomes and source hashes accompany the artifacts. The ten retained A3 diagram plates preserve their original native exports and captions; implementation prose and code remain A4.
'''
    (DEST / 'appendix.tex').write_text(appendix, encoding='utf-8')
    # The complete base implementation discussion and authentic new captures.
    implementation = (ROOT / 'report-v3/implementation.tex').read_text(encoding='utf-8')
    implementation = implementation.replace('System Implementation, Interface, and Measured Results', 'Implementation: Code, Database, and Running Results')
    implementation = implementation.replace('The Version 2 design is accompanied by', 'The retained design is implemented by')
    implementation = implementation.replace('The four browser scenarios cover', 'The six browser scenarios cover')
    implementation = implementation.replace('and finance reporting. They run', 'finance reporting; role/CSRF rejection from the browser session; and the running OpenAPI contract. Reloading the customer order confirms persistence. They run')
    implementation = implementation.replace('The separate system ZIP', 'The separate V4 system ZIP')
    implementation = implementation.replace('The current test evidence', 'The fresh V4 test evidence')
    implementation = implementation.replace('Docker daemon unavailable during validation', 'Docker deployment was not executed in this validation')
    implementation = implementation.replace('A stored request fingerprint', 'A stored request fingerprint')
    insert_at = '\\section{Code organisation and transaction implementation}'
    implementation = implementation.replace(insert_at, '\\input{implementation-code}\n\n' + insert_at)
    # Fresh benchmark values and count macros.
    suite = ET.parse(EVIDENCE / 'backend-tests.xml').getroot()
    suites = [suite] if suite.tag == 'testsuite' else suite.findall('testsuite')
    tests = sum(int(s.attrib['tests']) for s in suites)
    assert not sum(int(s.attrib.get('failures', 0)) + int(s.attrib.get('errors', 0)) + int(s.attrib.get('skipped', 0)) for s in suites)
    browser = json.loads((EVIDENCE / 'browser-tests.json').read_text())
    assert browser['stats']['expected'] == 6 and browser['stats']['unexpected'] == browser['stats']['flaky'] == browser['stats']['skipped'] == 0
    (DEST / 'system-evidence.tex').write_text(f'\\newcommand{{\\SystemApiTests}}{{{tests}}}\n\\newcommand{{\\SystemBrowserTests}}{{{browser["stats"]["expected"]}}}\n', encoding='utf-8')
    bench = json.loads((EVIDENCE / 'benchmark.json').read_text())
    names = {'catalogue_filter':'Catalogue filtering', 'ai_hybrid_search':'Hybrid text search', 'cart_read':'Owned cart read', 'checkout_allocation':'Checkout allocation'}
    rows = [f"{names[k]} & {v['n']} & {v['successes']}/{v['n']} & {v['p50_ms']:.3f} & {v['p95_ms']:.3f}" + r'\\' for k,v in bench['results'].items()]
    (DEST / 'system-metrics.tex').write_text(r'\begin{tabular}{P{.31\linewidth}rrrr}\toprule Operation & Samples & HTTP 200 & p50 ms & p95 ms\\\midrule'+'\n'+'\n'.join(rows)+'\n'+r'\bottomrule\end{tabular}', encoding='utf-8')
    for picture in (EVIDENCE / 'screenshots').glob('*.png'):
        shutil.copy2(picture, DEST / 'assets/system' / picture.name)
    implementation += r'''

\section{Persisted results and API contract}
Figure~\ref{fig:v4-delivery} records the warehouse result after dispatch and a mock carrier event. The saved order is Delivered; payment remains Succeeded. Figure~\ref{fig:v4-database} is a read-only browser viewer populated directly from that browser run's SQLite database, after the test servers stopped. It displays the executed SQL, the saved order/line/payment join, stock balance and actual order-line DDL. The viewer records 31 tables, integrity result ok and zero foreign-key violations. Its query JSON and database digest identify the captured synthetic snapshot; runtime sessions and databases are excluded from publication.
\systemshot{delivery-desktop}{Warehouse running result after verified mock delivery.}{fig:v4-delivery}
\systemshot{database-viewer}{Custom read-only viewer of actual persisted browser-run data and SQLite DDL.}{fig:v4-database}

Figure~\ref{fig:v4-api} captures Swagger UI from the running API. Its OpenAPI JSON is obtained over HTTP during the browser suite and compared with the source contract. It exposes 62 distinct paths with typed request definitions. The additional browser security check obtains HTTP 403 for a customer requesting staff finance and for a mutation without its CSRF header; this is server-side enforcement, rather than a hidden navigation link.
\systemshot{api-docs}{Swagger UI served by the actual FastAPI V4 process.}{fig:v4-api}
\systemshot{account-desktop}{Customer account page in the fresh browser session used for authorization checks.}{fig:v4-account}
\systemshot{finance-desktop}{Finance view of the persisted mock payment and durable processing records.}{fig:v4-finance}
'''
    (DEST / 'implementation.tex').write_text(implementation, encoding='utf-8')
    mapping = json.loads((SYSTEM / 'docs/design-mapping.json').read_text())
    table = [r'\begin{longtable}{P{.21\linewidth}P{.26\linewidth}P{.43\linewidth}}', r'\caption{All eighteen V3 design classifiers mapped to executable responsibilities}\label{tab:v4-mapping}\\', r'\toprule Design classifier & Runtime symbol & Correspondence and difference\\\midrule\endfirsthead', r'\toprule Design classifier & Runtime symbol & Correspondence and difference\\\midrule\endhead']
    for row in mapping:
        location = Path(row['file']).name + ': ' + row['symbol']
        table.append(tex(row['design_class'])+' & '+tex(location)+' & '+tex(row['explanation'])+r'\\')
    table.append(r'\bottomrule\end{longtable}')
    (DEST / 'implementation-mapping.tex').write_text('\n'.join(table), encoding='utf-8')
    schema = json.loads((EVIDENCE / 'schema.json').read_text())
    models = ast.parse((SYSTEM / 'backend/app/models.py').read_text(encoding='utf-8'))
    entities = {}
    for node in models.body:
        if isinstance(node, ast.ClassDef):
            for sub in node.body:
                if isinstance(sub, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '__tablename__' for t in sub.targets):
                    entities[ast.literal_eval(sub.value)] = node.name
    lines = [r'\begin{longtable}{P{.31\linewidth}P{.28\linewidth}rrr}',r'\caption{Executed migrated tables and concrete ORM entities}\label{tab:v4-schema}\\',r'\toprule Table & ORM class & Columns & FKs & Checks\\\midrule\endfirsthead',r'\toprule Table & ORM class & Columns & FKs & Checks\\\midrule\endhead']
    for name, values in schema['schema'].items():
        lines.append(f"{tex(name)} & {tex(entities[name])} & {len(values['columns'])} & {len(values['foreign_keys'])} & {len(values['checks'])}"+r'\\')
    lines.append(r'\bottomrule\end{longtable}')
    (DEST / 'implementation-schema.tex').write_text('\n'.join(lines), encoding='utf-8')
    snippets = DEST / 'snippets'; snippets.mkdir(exist_ok=True)
    manifest = []
    selections = [('http-checkout','backend/app/main.py','place_order'),('transaction','backend/app/db.py','get_db'),('quote','backend/app/services.py','quote'),('checkout','backend/app/services.py','checkout'),('stock-model','backend/app/models.py','Inventory'),('order-line-model','backend/app/models.py','OrderLine'),('return-line-model','backend/app/models.py','ReturnLine'),('payment-event','backend/app/services.py','apply_payment_event'),('inspection','backend/app/services.py','inspect_return'),('refund','backend/app/services.py','refund_return'),('callback','backend/app/main.py','stripe_webhook'),('worker','backend/app/worker.py','perform'),('search','backend/app/ai.py','search')]
    for label, file, symbol in selections:
        source = (SYSTEM / file).read_text(encoding='utf-8'); tree = ast.parse(source)
        node = next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name == symbol)
        first = min([node.lineno] + [n.lineno for n in getattr(node,'decorator_list',[])])
        excerpt = '\n'.join(source.splitlines()[first-1:node.end_lineno])+'\n'
        rendered = excerpt.encode('ascii','backslashreplace').decode('ascii')
        (snippets / (label+'.txt')).write_text(rendered, encoding='ascii', newline='\n')
        manifest.append({'label':label,'source':file,'symbol':symbol,'first_line':first,'last_line':node.end_lineno,'source_sha256':hashlib.sha256((SYSTEM/file).read_bytes()).hexdigest(),'excerpt_sha256':hashlib.sha256(rendered.encode()).hexdigest()})
    file='frontend/src/customer.tsx'; source=(SYSTEM/file).read_text(encoding='utf-8')
    # Exact, contiguous excerpt of the existing checkout's async request logic.
    first=source.splitlines().index('  async function submit() {',750)+1
    last=next(i for i in range(first,len(source.splitlines())) if source.splitlines()[i]=='  return (')
    rendered=('\n'.join(source.splitlines()[first-1:last])+'\n').encode('ascii','backslashreplace').decode()
    (snippets/'frontend-checkout.txt').write_text(rendered,encoding='ascii',newline='\n')
    manifest.append({'label':'frontend-checkout','source':file,'first_line':first,'last_line':last,'source_sha256':hashlib.sha256((SYSTEM/file).read_bytes()).hexdigest(),'excerpt_sha256':hashlib.sha256(rendered.encode()).hexdigest()})
    (DEST / 'snippet-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    # Human-authored chapter body is kept separately from generated tables/assets.
    shutil.copy2(ROOT / 'automation/v4-implementation-code.tex', DEST / 'implementation-code.tex')
    delivery = ROOT / 'research/v4-source-delivery.json'
    if delivery.exists():
        commit=json.loads(delivery.read_text())['commit']
        (DEST/'source-version.tex').write_text('\\href{https://github.com/Hieuvu4438/atelier-fashion-v4/tree/'+commit+'}{commit \\texttt{'+commit[:12]+'}}',encoding='utf-8')
    else:
        (DEST/'source-version.tex').write_text(r'\url{https://github.com/Hieuvu4438/atelier-fashion-v4}',encoding='utf-8')
    print({'backend_tests':tests,'browser_tests':browser['stats']['expected'],'mapping_rows':len(mapping),'schema_tables':len(entities),'snippets':len(manifest)})


if __name__ == '__main__':
    main()
