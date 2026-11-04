# V4 scope derived from the supplied evidence

The author is Vu Dinh Hieu, B23DCCE036, class 03, group 02. Baseline:
`tieuluan_V3_03_02_HieuVD_036.pdf` (129 pages). Preserve its requirements,
analysis, design, AI work, editable models and explicit evidence limitations.

The supplied student examples are coverage evidence, not an official marking
rubric and not sources for Atelier's business facts or implementation results.

| Reference | Evidence inspected | V4 addition |
|---|---|---|
| NhiCT.075, 92 PDF pages | Chapter 5, printed pages 75 onward | Working code, correspondence with design, setup/data, search/cart/checkout, code beside running results |
| huongpt.201, 151 PDF pages | Chapter 5, sections 5.1–5.6 | UML/code correspondence, database/ORM/migration, business modules, executed tests, API/SQL/browser/build evidence, implementation assessment |
| QuynhLN, 163 PDF pages | Chapter 5 CODE, sections 5.1–5.5 | Implementation overview, class-to-code and data-to-code mapping, main function listings, running results, explicit design differences |
| NguyenDD.311, 319 PDF pages | How to Read; Chapter 5 Implementation | Architecture/layer rules, source, schema, end-to-end business flows, concurrency/integrity, security/integrations/tests/screens |
| github.com/DongDucNguyen/PTTKHTTT | Repository root, README fetched through GitHub API; HEAD 4b8a62bc16781c1d6024676b2d274260d0642b5f | Separate runnable source repository and run/verification instructions; no code copied |

## Required final evidence

1. Independent V4 LaTeX source and final PDF, retaining V3 Chapters 1–4 and AI.
   Chapter 5 will be Implementation; AI moves to Chapter 6. Update reading guide,
   version identity, abstract, conclusion, references and reproducibility steps.
2. Map all 18 V3 design classifiers to actual executable responsibilities and
   describe structural differences. Do not relabel the V3 scaffold as the app.
3. Show actual relational classes, PK/FK/checks, frozen migration and database
   execution; compare the migrated schema with all 31 ORM tables.
4. Print source-derived listings for HTTP handling, checkout/stock/money rules,
   worker/callbacks, database and frontend. Tie them to the retained diagrams.
5. Execute backend tests, type/build, browser workflows, migration and local API
   measurements. Save machine-readable evidence and fresh application captures.
6. Explain setup/accounts, source structure, module functionality, concurrency,
   security, optional providers and verification boundaries accurately.
7. Publish complete application source to Hieuvu4438/atelier-fashion-v4; commit
   and push the local ISA-D work with appropriate ignores. Exclude dependencies,
   runtime sessions/databases, secrets, build caches and third-party student PDFs.
8. Package final PDF and editable report sources, verify archive bytes/checksums,
   inspect rendered pages and audit completion against this list.

The source uses the established React/FastAPI/SQLAlchemy implementation. The
V3 class/port scaffold is preserved as a design artifact; the application uses
functional transaction services and concrete SQLAlchemy sessions. The V4 report
must state this distinction rather than assert one-to-one generated class reuse.
