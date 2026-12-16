# Atelier Fashion V6 — Diagram Redesign Handoff & Blueprint

## Objective
Redesign the 4 core unified (whole-system, non-fragmented) diagrams for **Atelier Fashion E-Commerce** (Môn Phân tích & Thiết kế Hệ thống Thông tin — Giảng viên Trần Đình Quế, PTIT) directly inside Visual Paradigm CE 18.0 (`D:\PROJECTS\ISA-D\tieuluan\diagrams\AtelierFashion_V6.vpp`) and export high-resolution PNG/SVG/PDF deliverables to `D:\PROJECTS\ISA-D\tieuluan\diagrams\v6\`, then commit and push all files (including `.vpp`).

## Active Toolchain
- **Visual Paradigm CE 18.0**: `D:\Visual Paradigm\Visual Paradigm CE 18.0\bin\Visual Paradigm.exe`
- **V6 Native VP Plugin**: `D:\PROJECTS\ISA-D\tieuluan\automation\v6\FashionV6Plugin.java` -> installed to `%APPDATA%\VisualParadigm\plugins\fashion.report.v6\fashion-v6-plugin.jar`
- **Plugin Job Queue**: `D:\PROJECTS\ISA-D\tieuluan\automation\vp-v6-work\job.tsv` (`done.txt` / `error.txt` / `measured_<base>.tsv`)
- **Python Layout & Orthogonal Router Engine**: `D:\PROJECTS\ISA-D\tieuluan\automation\v6\vp_engine.py`
- **Target VP Project**: `D:\PROJECTS\ISA-D\tieuluan\diagrams\AtelierFashion_V6.vpp` (cloned from `AtelierFashion_V5.vpp` with isolated V6 top-level packages)

## 4 Target Unified Diagrams
1. **`01-analysis-class-diagram`** (`V6 | 01 - Analysis Class Diagram`)
   - Complete conceptual domain model (no DB FKs, no technical Outbox/Session plumbing)
   - 4 abstract classes + 4 inheritance hierarchies (`Account`, `Product`, `Payment`, `ReturnRemedy`)
   - Compositions (`◆`), Aggregations (`◇`), Reflexive Association (`Category`), 2 Association Classes (`InventoryBalance`, `VoucherRedemption`), Standard Associations with multiplicities, roles, verb labels, 6 Enumerations (`<<enumeration>>`)
2. **`02-design-class-diagram`** (`V6 | 02 - Design Class Diagram`)
   - Complete OO design model with `<<ORM Persistable>>` on persistent domain entities, visibility (`-`/`+`/`#`), concrete types, typed operations with parameters & return types, abstract/overridden operations, Value Object (`Money`), Technical Design Entities (`SessionToken`, `LoginAttempt`, `AuditEvent`, `OutboxCommand`, `InboxEvent`, `ProductEmbedding`, `EvaluationRun`), and Design Pattern Interfaces (`<<interface>>`) with Realizations (`--▷`) and Dependencies (`-->`)
3. **`03-data-model-erd`** (`V6 | 03 - Data Model (ERD)`)
   - Native Visual Paradigm Orange Entity Relationship Diagram (`DIAGRAM_TYPE_ENTITY_RELATIONSHIP_DIAGRAM`, `IDBTable`, `IDBColumn`, `IDBForeignKey`, `IDBForeignKeyConstraint`)
   - 1-to-1 aligned with Design Class Diagram in 3NF: Table-per-Subclass inheritance (identifying 1:0..1 FKs), M:N junction tables (`CollectionProduct`, `LookbookItem`, `WishlistItem`, `InventoryBalance`, `VoucherRedemption`, `PolicyCitation`), PK/FK/U/N constraints, physical SQL types, Crow's Foot multiplicities & labels
4. **`04-layer-diagram`** (`V6 | 04 - Layered Architecture Diagram`)
   - 5-Layer Clean/Hexagonal Architecture (`L1 presentation.controller`, `L2 application.service`, `L3 application.port`, `L4 infrastructure.adapter`, `L5 domain` + `application.dto`)
   - Strict downward-only dependencies, column-aligned controllers -> services -> ports <- adapters, full operations on Controllers/Services/Ports/Adapters, compact domain classes with internal inheritance, zero crossing through boxes

## Progress Log
- [x] Step 1: Explored domain, report-v5, backend models, reference PDFs, and VP OpenAPI
- [x] Step 2: Designed complete enterprise fashion e-commerce architecture
- [x] Step 3: Compiled & loaded `FashionV6Plugin` and built `vp_engine.py`
- [x] Step 4: Built & verified `01-analysis-class-diagram` (63 classifiers, VP default blue, 0 overlaps, 0 edge-box collisions)
- [x] Step 5: Built & verified `02-design-class-diagram` (77 classifiers, VP default blue, 0 overlaps, 0 edge-box collisions)
- [x] Step 6: Built & verified `03-data-model-erd` (67 native orange VP ERD tables, 0 overlaps, 0 edge-box collisions)
- [x] Step 7: Built & verified `04-layer-diagram` (92 classes across 6 layer packages, VP default blue, 0 overlaps, 0 upward deps)
- [x] Step 8: Decomposed whole system into 5 cohesive modules x 4 views = 20 modular diagrams (M1-M5, VP default colors) via `build_modules.py`
- [x] Step 9: Visual QA on unified & modular diagrams + full 24-diagram automated audit passed 100% + git commit & push completed

## Instructions for Codex Fallback (if needed)
If Antigravity pauses due to quota, Codex in `D:\PROJECTS\ISA-D` (YOLO mode) can continue directly:
1. Read this file and check which scripts exist in `D:\PROJECTS\ISA-D\tieuluan\automation\v6\`.
2. Each diagram builder script (`build_01_analysis.py`, `build_02_design.py`, `build_03_erd.py`, `build_04_layers.py`) runs two-pass measurement + orthogonal routing via `vp_engine.py` against the live Visual Paradigm instance.
3. Verify zero box overlaps, zero edge-box collisions (`audit_routes`), inspect exported PNGs in `D:\PROJECTS\ISA-D\tieuluan\diagrams\v6\`, delete any `_smoke_*` diagrams from `AtelierFashion_V6.vpp`, and `git commit` + `git push`.
