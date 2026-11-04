# V3 requirement-by-requirement audit

Final report: 129 PDF pages; student identity Vu Dinh Hieu / B23DCCE036.
Baseline V1/V2 PDFs preserved. The friend's report was consulted for requested
section coverage; final report content and design derive from Atelier's V2
requirements, native models and implementation. No friend's report is packaged.

| Requirement | Current authoritative evidence | Result |
|---|---|---|
| Continue V2 | Retained Chapters 1–3, AI, implementation evidence, validation, operational appendix; original design rationale retained in Appendix D. FR01–20, NFR01–09, BR01–15, UC01–21, AI01–05 present. | Verified |
| 4.1 Analysis classes; words and relationships | PDF pages 51–56, four native analysis figures; responsibilities, multiplicities, cart/reservation and stock/money distinctions explained. | Verified |
| 4.2 Relations of tables | PDF pages 57–64, full 31-table PK/FK inventory and six relational UML views. Every focal table covered, optional columns identified. | Verified |
| Generate database | Executed generated SQLite DDL creates 31 tables/36 FKs; actual database integrity ok, no FK violations; seven invalid-insert/update/delete cases rejected. PostgreSQL generation separately scoped. | Verified |
| Copy screen of DB | PDF page 65 / Figure 4.11, actual read-only SQLite viewer of generated DB with table inventory, CREATE TABLE and PRAGMA results; pixel-exact image embedded. | Verified |
| 4.3 Attributes, relations, methods, explanation | PDF pages 66–71; domain, checkout and integration native views, typed attributes/operations, multiplicities, dependency/realization semantics and explicit analysis refinement. | Verified |
| 4.4 Layers + classes + relations; figure and explanation | PDF pages 72–74 / Figure 4.15; five package responsibility groups, all 18 classifiers, dependencies toward contracts and realizations, domain associations delegated to detailed view; prose and layer table explain. | Verified |
| 4.5 Generate code from 4.4; packages/classes/listings | PDF pages 74–78; model.json drives five generated modules, 18 classes/27 signatures; code listings, structure, generation process and scoped execution evidence. Model/type/protocol/realization parity and six behavior scenarios passed. Explicit unfinished integration hooks are correctly described as scaffold. | Verified |
| Editable VP + visual review | Native project has 28 diagrams (18 baseline +10 V3); each new export inspected and corrected for clipping/overlap and arrow direction. CE watermark retained. | Verified |
| Complete readable PDF | Cover, updated intro/guide/conclusion/reproduction pages reviewed. Chapter 4 pages 51–78 visually inspected individually; code continued across pages without clipping. A3 footer overlap found and corrected; number now below diagram. Ten A3 plates retain diagram detail; narrative stays A4. | Verified |

`automation/audit_v3.py` independently checks headings, identity, retained IDs,
reference resolution, page bounds, no overfull text, exact embedding of 14 chapter
4 diagram images and the DB screen, native diagram count, actual DB schema,
constraint results, generated-code checks and output digests. Its evidence is
`research/v3-artifact-audit.json`. It does not substitute for visual review.

Visual review covered final PDF pages 1, 3, 6, 12–13, 51–78, 104–105 and
111–112. Native image inspections additionally reviewed the original exports
before insertion. Independent orthogonal connector crossings in white space are
not junctions; no connector penetrates an unrelated class body. Full signatures
remain in 4.3 and source code; the layer overview intentionally hides members.

Artifact limitations are explicit: this is an academic case, generated V3 code
is a design scaffold alongside the implemented V2 application, external provider
deployment is not newly claimed, and PostgreSQL DDL is not executed PostgreSQL
evidence. These do not remove any requested report section.

Packaging verification is recorded by automation/package_v3.py: ZIP CRC,
per-file byte equality, required paths, source completeness, excluded runtime
data/caches, and matching root/deliverables/report PDF digests.
