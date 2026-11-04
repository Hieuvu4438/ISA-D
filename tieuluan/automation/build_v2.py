from pathlib import Path

root = Path(__file__).resolve().parents[1]
report = root / 'report'
p = report / 'introduction.tex'
s = p.read_text(encoding='utf-8')
start = s.index('Three student reports')
end = s.index('No interviews', start)
s = s[:start] + s[end:]
s += r'''
\section{Version 2 development and reading guide}
Version 2 retains the Atelier Fashion business boundary, FR01--FR20, UC01--UC18, and the eighteen core UML views. It strengthens the design with an explicit AI extension baseline, candidate-model comparison, multimodal search design, advisory recommendation workflow, reproducible local retrieval experiment, and operational decision tables. These additions address discovery and decision support without granting a probabilistic model authority over stock, payment, or refunds.

Chapters 2 and 3 establish the business and analysis baseline; Chapter 4 specifies transaction and deployment design. Chapter 5 develops AI applications and reports a small executed experiment, while Chapter 6 separates those measured results from future application acceptance tests. The appendices support model editing, operational exception review, and reproduction. The experiment uses an authored synthetic catalogue rather than customer records. It demonstrates a limited algorithmic prototype; neither a complete ecommerce implementation nor measured business improvement is claimed.
'''
p.write_text(s, encoding='utf-8')
p = report / 'appendix.tex'
s = p.read_text(encoding='utf-8')
start = s.index('\\chapter{Source Use and Assumption Register}')
end = s.index('\\section{Theory and commercial references}', start)
s = s[:start] + '\\chapter{Sources and Assumption Register}\n' + s[end:]
s = s.replace('run the locally provided Tectonic executable:', 'run Tectonic after installing it:').replace(r'..\automation\tectonic\tectonic.exe --keep-logs main.tex', 'tectonic --keep-logs main.tex')
p.write_text(s, encoding='utf-8')
p = report / 'main.tex'
s = p.read_text(encoding='utf-8')
s = s.replace(r'\usepackage{tikz}', r'\usepackage{tikz}' + '\n' + r'\usetikzlibrary{arrows.meta,positioning}')
s = s.replace('Systems Analysis and Design}\\fancyfoot', 'Systems Analysis and Design -- V2}\\fancyfoot')
s = s.replace(r'{\Large\bfseries COURSE REPORT\par}', r'{\Large\bfseries COURSE REPORT -- VERSION 2\par}')
s = s.replace('and System Design\\par}', 'System Design, and AI for Ecommerce\\par}')
s = s.replace(r'\input{validation}', '\\input{ai}\n\\input{validation}')
s = s.replace(r'\input{appendix}', '\\input{appendix}\n\\input{operations}')
s = s.replace(r'\begin{thebibliography}{9}', r'\begin{thebibliography}{99}')
s = s.replace(r'\end{thebibliography}', r'''
\bibitem{lsa} scikit-learn developers. \emph{TruncatedSVD API reference: latent semantic analysis on term matrices}. Accessed 21 October 2026. \url{https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.TruncatedSVD.html}.
\bibitem{sbert} Sentence Transformers. \emph{Pretrained Models; Semantic Search}. Accessed 21 October 2026. \url{https://sbert.net/docs/sentence_transformer/pretrained_models.html}; \url{https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html}.
\bibitem{clip} Radford, A., et al. \emph{Learning Transferable Visual Models From Natural Language Supervision}. 2021. \url{https://arxiv.org/abs/2103.00020}.
\bibitem{phowhisper} VinAI Research. \emph{PhoWhisper-small model repository}. Accessed 21 October 2026. \url{https://huggingface.co/vinai/PhoWhisper-small}.
\end{thebibliography}''')
s = s.replace('It is a design study, not an implemented or performance-tested production system.', 'Version 2 adds AI-assisted discovery and recommendations with a reproducible synthetic-catalogue retrieval experiment. The transactional ecommerce system remains a design specification; the local algorithm experiment does not establish production readiness.')
p.write_text(s, encoding='utf-8')
p = report / 'conclusion.tex'
s = p.read_text(encoding='utf-8').replace('production workloads, implemented software, and provider acceptance tests', 'production workloads, a complete implemented ecommerce application, and provider acceptance tests')
s += r'''

Version 2 adds an independently traceable AI extension and a measured local comparison of lexical retrieval with learned low-rank retrieval. The recorded experiment exposes ranking failures as well as successes and therefore supports retaining the lexical baseline until a larger Vietnamese evaluation justifies a replacement. Recommendation remains advisory and inventory-filtered. Voice transcription, image retrieval, neural multilingual retrieval, and generative assistance are specified candidates rather than executed integrations. This evidence boundary allows the report to describe both a concrete prototype and the work still required for deployment accurately.
'''
p.write_text(s, encoding='utf-8')
print('Version 2 structure and source cleanup applied')
