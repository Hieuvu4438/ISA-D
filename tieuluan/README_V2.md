# Atelier Fashion — Version 2

Course report by Vu Dinh Hieu, B23DCCE036, PTIT. Lecturer: Tran Dinh Que.

The final report is `tieuluan_V2_03_02_HieuVD_036.pdf` in the project root. An identical copy and an editable source archive are in `deliverables/`. The implemented application is separately packaged as `deliverables/Atelier_Fashion_System_V2_HieuVD_036.zip`.

Version 2 retains the fashion retail baseline (20 functional requirements, 9 nonfunctional requirements, 15 rules, 18 use cases and 18 native UML diagrams). It adds AI requirements AI01–AI05, goals UC19–UC21, candidate-model analysis, a logical discovery pipeline, an executed retrieval/recommendation experiment and operational exception decision tables. The retailer and policy targets are explicit case assumptions.

The application in `atelier-system/` provides React/TypeScript customer/staff interfaces, FastAPI, 31 relational tables, migrations, PostgreSQL SQL, durable work and optional integration adapters. Local execution passes 25 backend tests and four browser scenarios. The report includes seven actual interface captures and measured in-process API timings. Real-provider integrations and neural models remain unconfigured/unmeasured; synthetic fixtures establish no production or business improvement claim.

## Rebuild

Use Python 3.13.5 and the measured dependencies in `prototype/requirements.txt`:

```text
python -m pip install -r prototype/requirements.txt
python prototype/experiment.py
cd report
tectonic --keep-logs main.tex
```

Install Tectonic separately. Preserve the sibling `report/` and `diagrams/` folders. The result is `report/main.pdf`. The experiment regenerates `prototype/results.json` and `report/experiment-results.tex`. Model fitting uses catalogue text only; the fixed query labels are used for scoring. Both lexical and low-rank retrieval score Recall@3 = 0.917 and MRR@3 = 0.875 on the twelve-query fixture.

## Editable diagrams and verification

Open `diagrams/AtelierFashion.vpp` in Visual Paradigm 18 CE to edit the eighteen baseline UML diagrams. Their exported PNGs are included. The additional AI pipeline is a TikZ vector figure in `report/ai.tex`.

Run `python automation/audit_v2.py` after building, then `python automation/package_v2.py` to package the PDF and source archive. The audit checks the PDF's text, identity, reference resolution, figure inclusion, page bounds, experiment results, implementation evidence and required sections. It complements visual and semantic review; it is not a production certification. See `atelier-system/README.md` to run the system and `research/v2-completion-audit.md` for the final evidence.
