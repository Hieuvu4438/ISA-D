"""Assemble an independent V3 LaTeX tree while preserving V2 report sources."""
from pathlib import Path
import shutil

root=Path(__file__).resolve().parents[1]
source=root/'report';target=root/'report-v3'
for path in source.glob('*.tex'):
    if path.name not in ('design.tex','main.tex'):
        shutil.copy2(path,target/path.name)
# Keep the historic V2 claims while updating the V3 navigation/reproduction guide.
intro=(target/'introduction.tex').read_text(encoding='utf-8')
intro=intro.replace('Version 2 development and reading guide','Version 3 development and reading guide')
intro=intro.replace('Chapter 4 specifies transaction and deployment design.', 'Chapter 4 develops analysis classes, the generated relational database, typed design classes, layered dependencies and generated Python code. Supplemental transaction and deployment rationale is retained in the design appendix.')
intro+='\n'+r'''Version 3 continues the V2 checkpoint without replacing its requirement, analysis or AI baseline. Its design chapter follows Sections 4.1--4.5. Ten new native Visual Paradigm views refine the existing eighteen; a generated SQLite database and an actual read-only database capture support the data model. The generated code is a typed design scaffold with explicit behavior templates and unfinished integration hooks, separate from the existing full-stack implementation. Detailed V3 figures use A3 diagram sheets so the source can be inspected at an appropriate print size; narrative pages remain A4.
'''
(target/'introduction.tex').write_text(intro,encoding='utf-8')
conclusion=(target/'conclusion.tex').read_text(encoding='utf-8')
conclusion+='\n'+r'''Version 3 makes the design chain explicit: business associations map to 31 relational tables and 36 foreign keys; analysis concepts refine into 18 typed design classes with 27 operations; package dependencies determine the generated source structure. Executed schema checks reject seven selected integrity violations, while model/code checks verify signatures and selected behavior templates. Native diagram review and PDF inspection support the report artifact. PostgreSQL DDL generation is not a PostgreSQL execution claim, and generated SQL/provider hooks still require integration with the V2 transaction mechanisms. These boundaries keep the design evidence distinct from production acceptance.
'''
(target/'conclusion.tex').write_text(conclusion,encoding='utf-8')
appendix=(target/'appendix.tex').read_text(encoding='utf-8')
appendix=appendix.replace('The eighteen core UML diagrams are composed', 'The eighteen baseline UML diagrams and ten V3 design/data views are composed')
appendix+='\n'+r'''\section{Version 3 reproduction}
Keep report-v3, diagrams, database-v3, design-v3, generated-v3, automation, prototype and atelier-system as sibling folders. Install the V2 backend requirements before deriving database metadata. From the project root, run the following commands. The report generator preserves the independent V2 report source. It does not redraw native diagrams: the reviewed PNG exports and editable VPP project are included in the archive. The design manifest and native TSV jobs describe regeneration; inspect any regenerated export before replacing a reviewed image.
\begin{verbatim}
python automation/prepare_v3_data.py
python automation/verify_v3_constraints.py
python automation/generate_v3_code.py
python automation/verify_v3_generated.py
python automation/prepare_v3_report.py
python automation/make_v3_plates.py
tectonic --keep-logs report-v3/main.tex
\end{verbatim}
The diagram sheets are built from unchanged native PNG exports with ReportLab and included using pdfpages. SQLite evidence uses Python's sqlite3 module; the optional PostgreSQL DDL is generated from the same ORM metadata but is not executed by this reproduction sequence. The code generator reads design-v3/model.json; behavioral templates are explicitly authored in the generator. Output digests, test results and the completed artifact audit accompany the submission package.
'''
(target/'appendix.tex').write_text(appendix,encoding='utf-8')
shutil.copytree(source/'assets',target/'assets',dirs_exist_ok=True)
retained=(source/'design.tex').read_text(encoding='utf-8').replace(r'\chapter{System Design}',r'\chapter{Supplemental Transaction and Deployment Design}')
(target/'supplemental-design.tex').write_text(retained,encoding='utf-8')
main=(source/'main.tex').read_text(encoding='utf-8')
main=main.replace('Design -- V2','Design -- V3').replace('Version 2}', 'Version 3}').replace('VERSION 2','VERSION 3')
main=main.replace(r'\usepackage{caption}',r'\usepackage{caption,listings,pdfpages}')
plate_macro=r'''\newcommand{\platediagram}[3]{\clearpage\refstepcounter{figure}\label{#3}\addcontentsline{lof}{figure}{\protect\numberline{\thefigure}#2}\includepdf[pages=1,fitpaper=true,pagecommand={\thispagestyle{empty}\noindent\textbf{Figure \thefigure}\begin{tikzpicture}[remember picture,overlay]\node[anchor=south] at ([yshift=8mm]current page.south){\thepage};\end{tikzpicture}}]{plates/#1.pdf}}
'''
main=main.replace(r'\begin{document}',plate_macro+r'\begin{document}')
main=main.replace(r'\input{operations}',r'\input{operations}'+'\n'+r'\input{supplemental-design}')
main=main.replace('Selected local integration/browser tests', 'Version 3 develops analysis classes, a generated and inspected relational database, typed design classes, layered dependencies and reproducible code generation. Selected local integration/browser tests')
(target/'main.tex').write_text(main,encoding='utf-8')
print('V3 report tree prepared; V2 source unchanged.')
