"""Reproducible retrieval experiment; synthetic catalogue, no network or private data."""
from pathlib import Path
import json
import platform
import hashlib
import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize

ROOT = Path(__file__).resolve().parent


def run():
    products = json.loads((ROOT / 'catalogue.json').read_text(encoding='utf-8'))
    queries = json.loads((ROOT / 'queries.json').read_text(encoding='utf-8'))
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), strip_accents='unicode')
    documents = [p['title'] + ' ' + p['description'] for p in products]
    matrix = vectorizer.fit_transform(documents)  # Fit on catalogue only.
    svd = TruncatedSVD(n_components=8, random_state=36)
    latent = normalize(svd.fit_transform(matrix))

    def rank(text, method, exclude=None, max_price=None):
        query = vectorizer.transform([text])
        if query.nnz == 0:
            return []
        if method == 'tfidf':
            scores = (query @ matrix.T).toarray()[0]
        else:
            embedding = normalize(svd.transform(query))
            scores = (embedding @ latent.T)[0]
        candidates = [i for i, p in enumerate(products)
                      if p['active'] and p['stock'] > 0 and p['id'] != exclude
                      and (max_price is None or p['price'] <= max_price)]
        candidates.sort(key=lambda i: (-float(scores[i]), products[i]['id']))
        return [products[i]['id'] for i in candidates if scores[i] > 1e-10][:3]

    results = {}
    for method in ['tfidf', 'lsa8']:
        rows = []
        for q in queries:
            ranking = rank(q['text'], method, max_price=q.get('max_price'))
            relevant = set(q['relevant'])
            hits = sum(p in relevant for p in ranking)
            rr = next((1 / (i + 1) for i, p in enumerate(ranking) if p in relevant), 0)
            rows.append({'query': q['text'], 'ranking': ranking,
                         'recall_at_3': hits / len(relevant), 'rr_at_3': rr})
        results[method] = {'recall_at_3': float(np.mean([r['recall_at_3'] for r in rows])),
                           'mrr_at_3': float(np.mean([r['rr_at_3'] for r in rows])), 'queries': rows}

    recommendations = rank(documents[0], 'lsa8', exclude=products[0]['id'])
    checks = {
        'empty_query_abstains': rank('', 'lsa8') == [],
        'unknown_terms_abstain': rank('zxqv 998877', 'lsa8') == [],
        'unavailable_and_inactive_excluded': all(
            p['active'] and p['stock'] > 0 for p in products
            if p['id'] in {x for m in results.values() for q in m['queries'] for x in q['ranking']}),
        'seed_excluded_from_recommendation': products[0]['id'] not in recommendations,
        'budget_filter_enforced': all(p['price'] <= 300000 for p in products
                                     if p['id'] in rank('cotton shirt', 'lsa8', max_price=300000)),
    }
    assert all(checks.values()), checks
    output = {'environment': {'python': platform.python_version(), 'sklearn': sklearn.__version__,
                              'numpy': np.__version__},
              'dataset_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                 for name in ['catalogue.json', 'queries.json']},
              'catalogue_size': len(products), 'query_count': len(queries), 'latent_dimensions': 8,
              'seed': 36, 'results': results, 'recommendations_for_P01': recommendations,
              'checks': checks}
    (ROOT / 'results.json').write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding='utf-8')
    report_rows = []
    for method, value in results.items():
        report_rows.append(f"{method.upper()} & {value['recall_at_3']:.3f} & {value['mrr_at_3']:.3f}" + r'\\')
    table = r'\begin{tabular}{lrr}\toprule Method & Mean Recall@3 & MRR@3\\\midrule' + '\n'
    table += '\n'.join(report_rows) + '\n' + r'\bottomrule\end{tabular}' + '\n'
    (ROOT.parent / 'report' / 'experiment-results.tex').write_text(table, encoding='utf-8')
    print(json.dumps({k: {x: v[x] for x in ['recall_at_3', 'mrr_at_3']} for k, v in results.items()}, indent=2))
    print('Checks:', checks)


if __name__ == '__main__':
    run()
