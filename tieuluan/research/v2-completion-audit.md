# Version 2 completion evidence — 21 October 2026

The original scope is a completed Version 2 of Vu Dinh Hieu's Atelier Fashion systems analysis/design report, with the required PDF filename and no discussion or citation of other student reports in the delivered report.

| Requirement | Current evidence |
|---|---|
| Develop from the author's V1 | Original PDF and existing LaTeX source inspected. The retailer, student identity, FR01–FR20, NFR01–NFR09, BR01–BR15, UC01–UC18 and eighteen native UML views are retained. |
| Meaningful Version 2 development | Dedicated AI chapter; five extension requirements and three textual use cases; model comparisons; text, voice and image search designs; content recommendation and grounded advice; trust/data boundaries; additional logical vector figure; operational decision tables and implementation sequence. |
| Honest empirical work | Executed catalogue-only TF–IDF/LSA comparison on 18 synthetic records and 12 labelled queries. Both achieve Recall@3 0.917 and MRR@3 0.875; no improvement claimed. Five invariant checks pass. Metrics recalculated independently from recorded rankings. Dataset hashes and environment versions recorded. |
| Transaction correctness improvements | Initial payment deadline now explicitly checked at callback processing. Decision tables distinguish expired holds, duplicate/extra captures, mismatches, non-delivery, inspected restock and uncertain refunds. State transition table and validation narrative aligned. |
| Exclude prohibited material from report | Introductory and appendix paragraphs removed. Full PDF text, metadata and all LaTeX sources scanned; no identifying names, filenames or discussion remains. Bibliography retains only primary technical sources. |
| Correct theory/provenance boundary | UML and payment controls retain technical references; AI definitions cite model/paper/library sources checked during V2 work. Case policies and proposed gates remain assumptions. Model proposals are distinguished from executed integrations. |
| Visual review | All-page contact sheet and all eighteen UML exports inspected; cover, AI pipeline, measured table and operational appendix reviewed at readable scale. Layout repaired for long strings and section placement. Baseline diagrams remain editable in the VPP. |
| Compilation and PDF checks | Final artifact audit checks reference resolution, page bounds, figure inclusion, student identity, V2 label, metrics and required sections. Zero overfull boxes or undefined references required. Fontconfig/ICC and bibliography underfull warnings are nonfatal. |
| Reproducible delivery | Correctly named root PDF, identical deliverables copy, source ZIP, VPP and experiment fixtures/scripts/results. Archive entries compared byte-for-byte with sources; SHA256 manifest emitted. |

The audit script verifies artifact properties rather than claiming business correctness from counts. Semantic review additionally checked the product/variant distinction, cart/reservation separation, stock and refund arithmetic, callback/expiry guards, physical restocking evidence, and AI read-only authority. The implemented application still needs broader release acceptance and real-provider validation before production deployment.

## Full-stack implementation extension

The user's additional request is included in the 98-page report: React/TypeScript FE, FastAPI BE, 31 relational tables, frozen Alembic migration, PostgreSQL SQL, durable worker and external-service adapters. The full system is separately packaged as `Atelier_Fashion_System_V2_HieuVD_036.zip`.

Executed evidence: 25 passing isolated backend tests, four passing headless Chrome workflows, TypeScript/production build, SQLite migration revision 0001, four measured in-process API timing cases and eight browser screenshots. Seven screenshot figures are embedded in the PDF; the audit verifies their decoded pixels against source images. The result table is generated from the benchmark JSON, whose protocol discloses a single client and small synthetic SQLite catalogue. All stock/payment/financial screenshot values are saved mock-data events rather than real commercial records.

External Stripe/carrier/SMTP, neural image/voice/text, hosted generation, Docker/PostgreSQL runtime and production load/availability/recovery were not reported as executed successes. The Docker daemon probe returned a missing Linux-engine named pipe. Adapter/configuration code remains available without requiring the user to register or supply credentials.
