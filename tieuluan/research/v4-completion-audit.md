# V4 requirement-by-requirement review

Author: Vu Dinh Hieu / B23DCCE036. Final document: 151 PDF pages.
Coverage derives from the four supplied comparison papers and reference repo;
these are examples, not an official lecturer marking rubric. See v4-requirements.md.

| Requirement | Current inspected evidence | Finding |
|---|---|---|
| Develop the author's V3 into V4 | V3 PDF checksum preserved. Requirements, analysis, models, data relations, design and AI source files byte-equal to the V3 checkpoint. Updated V4 cover/abstract/guide/conclusion and Chapter 5 Implementation. | Verified |
| Design classes and code | Chapter 5.3, all 18 classifier responsibilities mapped to AST-resolved concrete symbols; differences in names, services, transactions and fields explained. V3 scaffold remains clearly separate. | Verified |
| Data model and code | Chapter 5.4, all 31 ORM entities/tables listed. Executed migration 0001 compared with ORM-created DB: column types/nullability, PK, FK, UNIQUE, CHECK; 36 FKs, integrity ok, no FK violations. | Verified on SQLite |
| Main function implementation | Chapter 5.5, 14 source-derived excerpts with hashes/line intervals: React, route, transaction, quote, checkout, ORM entities, callback, payment guard, worker, inspection, refund and AI retrieval. | Verified |
| Running application | 25 backend tests and 6 Chrome scenarios passed; reload persistence, mock payment, warehouse delivery, finance, role/CSRF rejection and HTTP OpenAPI exercised. TypeScript/Vite build passed. Six command records with exit codes and file hashes. | Verified |
| Actual result captures | 12 fresh source captures, all embedded unchanged; saved browser DB queried after server shutdown; Delivered / Succeeded / SKU stock shown in the custom read-only viewer. | Verified |
| Accurate measurements | New local sequential in-process benchmark generated in evidence/v4 without changing historical V2 measurement. PDF table reads its values. Separate retained relevance experiment remains scoped to its own fixture. | Verified within stated limits |
| Editable diagrams | Actual native VPP SQLite storage has 28 diagrams and passes integrity_check; IDs equal native export audit. Retained 14 Chapter 4 images plus database capture are embedded unchanged, with ten A3 plates. | Verified |
| Separate complete source repository | Hieuvu4438/atelier-fashion-v4, commit 34098bfcb9a6586a612caba768b6d4b30278c3dc. All 134 published Git blobs matched the local curated source bytes; remote main SHA verified. PDF links to that immutable revision. | Verified |
| Readable PDF | Cover, contents, reading guide, all Chapter 5 pages 80–110, conclusion, reproduction and references reviewed; selected code/mapping/DB pages inspected at full size. Runtime figure has distinct vertical connectors and no overlap. No unresolved references, text overflow or text/link outside page bounds. | Verified |
| Independent clean-environment CI | GitHub Actions run 41860657280 for source commit 34098bfcb9a6586a612caba768b6d4b30278c3dc completed successfully: dependencies installed, all six verification commands and implementation mapping completed; evidence artifact uploaded. | Verified |

Visual inspection covered contact sheets for every new implementation page and
full-size pages 82 (runtime figure), 83 (class mapping), 88 (checkout code), 107
(saved SQL data), plus updated cover/guide/conclusion/reproduction/references.
The retained diagrams are byte-identical to the V3 exports previously reviewed;
their current PDF embedding and A3 page sizes were checked again. Independent
route crossings in whitespace in retained native views are not junctions.

`automation/audit_v4.py` validates the current PDF and code/evidence digests,
actual VPP storage, retained sources, all expected images, transaction test
names, exact snippets, source repository revision and measurement table values.
It supplements this semantic and visual review; it does not prove production
security, load capacity, availability or business gains.

The code uses concrete SQLAlchemy sessions and functional services. It does not
claim that the proposed V3 repository/port classes have been integrated. Real
PostgreSQL/Docker deployment, real payment/carrier/SMTP, and optional neural/LLM
inference remain unexecuted. Frontend dependency audit reported zero known
vulnerabilities at validation time; this is not a whole-system certification.

Packaging, isolated rebuild and final ISA-D push are recorded separately in
deliverables/V4_package_verification.json, deliverables/V4_rebuild_verification.json
and research/v4-source-delivery.json / the repository history. Their current
records, rather than this document's intent, establish those delivery outcomes.

The initial packaged source passed ZIP CRC and per-entry comparison. Its isolated
rebuild reproduced every page's text, geometry and image pixels. After the final
metadata/revision update these gates are run again on the final delivered ZIP.
`.gitattributes` retains exact source/evidence bytes across Git platforms, so raw
SHA-256 provenance is not silently changed by line-ending normalisation.
