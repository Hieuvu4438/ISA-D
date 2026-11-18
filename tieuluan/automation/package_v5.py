"""Audit the V5 deliverables and verify an isolated rebuild of the submitted sources."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
import zipfile

import pymupdf
from PIL import Image

from build_v5_models import diagrams
from verify_v4_package import fingerprints

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'deliverables'
NAME = 'tieuluan_V5_03_02_HieuVD_036'
REPORT = ROOT / 'report-v5/main.pdf'
V4 = ROOT / 'tieuluan_V4_03_02_HieuVD_036.pdf'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_native(path):
    entries = [line.split('\t') for line in path.read_text(encoding='utf-8-sig').splitlines()]
    views = {row[2]: row[1] for row in entries if row[0] == 'DIAGRAM'}
    return entries, views


def audit_native():
    base = parse_native(ROOT / 'research/native-model-audit.tsv')[1]
    entries, views = parse_native(ROOT / 'research/v5-native-model-audit.tsv')
    assert len(base) == 28 and len(views) == 35
    assert all(views[title] == identifier for title, identifier in base.items())
    model = {row[1]: row for row in entries if row[0] == 'MODEL'}
    for sequence in diagrams():
        identifier = views[sequence.rows[0][2]]
        native = [row for row in entries if row[0] == 'VIEW' and row[1] == identifier]
        lifelines = {row[4]: row[2] for row in native if row[3] == 'InteractionLifeLine'}
        messages = {row[4]: row[2] for row in native if row[3] == 'Message'}
        authored_lifelines = {row[1]: row[3] for row in sequence.rows if row[0] == 'N'}
        authored_messages = [row for row in sequence.rows if row[0] == 'R']
        assert set(lifelines) == set(authored_lifelines.values())
        assert set(messages) == {row[5] for row in authored_messages}
        for row in authored_messages:
            expected = [lifelines[authored_lifelines[index]] for index in row[3:5]]
            assert model[messages[row[5]]][4:6] == expected, row
        assert sum(row[3] == 'CombinedFragment' for row in native) == sum(
            row[0] == 'F' for row in sequence.rows
        )
    return len(views)


def audit_report():
    marker = 'Native Visual Paradigm interaction'
    log = REPORT.with_suffix('.log').read_text(encoding='utf-8', errors='replace')
    assert not re.search(r'undefined|Overfull \\[hv]box|LaTeX Error|Duplicate destination', log, re.I)
    with pymupdf.open(V4) as v4, pymupdf.open(REPORT) as report:
        assert report.metadata['title'].endswith('Version 5') and 'B23DCCE036' in report.metadata['author']
        cover = report[0].get_text()
        assert all(text in cover for text in ('VERSION 5', 'B23DCCE036', '03 / 02', 'Tran Dinh Que'))
        prior_titles = {title for _level, title, _page in v4.get_toc()}
        titles = {title for _level, title, _page in report.get_toc()}
        assert prior_titles - titles == {'Version 4 development and reading guide'}
        assert {'Normalization and transaction-owned snapshots', 'Sequence Diagrams for the Implemented Workflows',
                'Evaluation and Design Defense', 'Quality attributes and verification scope',
                'Change impact: a configurable payment hold'} <= titles
        links = [link for page in report for link in page.get_links() if link['kind'] in (1, 4)]
        assert links and all(0 <= link['page'] < len(report) for link in links)
        plates = [page.number for page in report if marker in page.get_text()]
        assert len(plates) == 7 and len(set(plates)) == 7
        for page_number, definition in zip(plates, diagrams(), strict=True):
            page = report[page_number]
            assert 1190 < page.rect.width < 1192 and 841 < page.rect.height < 843
            assert any(link['page'] == page_number and link.get('nameddest', '').startswith('figure.') for link in links)
            assert len(page.get_images()) == 1
            pix = pymupdf.Pixmap(report, page.get_images()[0][0])
            with Image.open(ROOT / 'diagrams' / f'{definition.key}.png') as png:
                assert (pix.width, pix.height) == png.size
                assert pix.samples == png.convert('RGB').tobytes()
        return {
            'pages': len(report), 'version_4_outline_retained': True,
            'checked_internal_links': len(links), 'native_v5_plates': [n + 1 for n in plates],
            'native_plate_pixels_equal_to_export': True,
        }


def source_paths():
    with zipfile.ZipFile(OUT / 'tieuluan_V4_03_02_HieuVD_036_source.zip') as baseline:
        retained = set(baseline.namelist())
    updated = {
        'README_V5.md', 'research/v5-scope.md', 'research/v5-native-model-audit.tsv',
        'diagrams/AtelierFashion_V5.vpp', 'automation/build_v5_models.py',
        'automation/prepare_v5_report.py', 'automation/package_v5.py',
        'atelier-system/scripts/verify_v5.py',
        'atelier-system/backend/tests/test_checkout_sequence.py',
    }
    updated.update(f'diagrams/{diagram.key}.png' for diagram in diagrams())
    updated.update(path.relative_to(ROOT).as_posix() for path in (ROOT / 'report-v5').rglob('*')
                   if path.is_file() and path.name not in {'main.pdf', 'main.log'})
    updated.update(path.relative_to(ROOT).as_posix() for path in (ROOT / 'atelier-system/evidence/v5').rglob('*')
                   if path.is_file())
    return sorted(retained | updated)


def bundle_and_rebuild(paths):
    archive_path = OUT / f'{NAME}_source.zip'
    with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in paths:
            relative = PurePosixPath(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            assert not set(relative.parts) & {'third_party', 'node_modules', '.delivery', '.git', '__pycache__'}
            assert relative.name != '.env'
            archive.write(ROOT / name, name)
    with tempfile.TemporaryDirectory(prefix='atelier-v5-rebuild-') as directory:
        extracted = Path(directory)
        with zipfile.ZipFile(archive_path) as archive:
            assert archive.testzip() is None
            for name in paths:
                assert archive.read(name) == (ROOT / name).read_bytes(), name
            archive.extractall(extracted)
        compiler = ROOT / 'automation/tectonic/tectonic.exe'
        command = [str(compiler) if compiler.exists() else 'tectonic', 'main.tex']
        result = subprocess.run(command, cwd=extracted / 'report-v5', capture_output=True, text=True,
                                encoding='utf-8', errors='replace')
        assert result.returncode == 0, result.stdout + result.stderr
        with pymupdf.open(REPORT) as expected, pymupdf.open(extracted / 'report-v5/main.pdf') as actual:
            assert fingerprints(actual) == fingerprints(expected)
            assert actual.get_toc() == expected.get_toc()
    return archive_path


def main():
    assert sha(V4) == json.loads((ROOT / 'research/v4-artifact-audit.json').read_text())['pdf_sha256']
    native_count = audit_native()
    report_checks = audit_report()
    paths = source_paths()
    archive = bundle_and_rebuild(paths)
    target = OUT / f'{NAME}.pdf'
    shutil.copy2(REPORT, target)
    shutil.copy2(REPORT, ROOT / target.name)
    assert sha(REPORT) == sha(target) == sha(ROOT / target.name)
    artifacts = [target, archive, ROOT / 'diagrams/AtelierFashion_V5.vpp']
    manifest = {path.relative_to(ROOT).as_posix(): {'bytes': path.stat().st_size, 'sha256': sha(path)}
                for path in artifacts}
    audit = {
        'status': 'passed', 'original_v4_pdf_sha256': sha(V4), 'native_diagrams': native_count,
        **report_checks, 'source_entries': len(paths), 'archive_crc_and_entry_bytes_verified': True,
        'isolated_rebuild': 'Every page matches in text, geometry and embedded image pixels. Outline also matches.',
        'artifacts': manifest,
    }
    (OUT / 'V5_SHA256.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    (OUT / 'V5_verification.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
