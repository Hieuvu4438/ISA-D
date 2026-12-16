"""AST Static Architecture Verification — proves Clean/Hexagonal Layering matches Core | 04 - Layered Architecture Diagram."""
from __future__ import annotations

import ast
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[1] / "src" / "atelier"


def _imported_modules(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"))
    mods: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mods.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module)
    return mods


def test_domain_layer_has_zero_outgoing_layer_dependencies() -> None:
    """L5b (atelier.domain) MUST NOT import from application, infrastructure, or presentation."""
    forbidden = ("atelier.application", "atelier.infrastructure", "atelier.presentation", "sqlite3")
    for py_file in (SRC_ROOT / "domain").rglob("*.py"):
        imports = _imported_modules(py_file)
        violations = [m for m in imports if any(m == f or m.startswith(f + ".") for f in forbidden)]
        assert not violations, f"{py_file.name} violates Domain purity: {violations}"


def test_application_layer_never_imports_infrastructure_or_presentation() -> None:
    """L2/L3/L5a (atelier.application) MUST obey Dependency Inversion (zero imports of L1 or L4)."""
    forbidden = ("atelier.infrastructure", "atelier.presentation", "sqlite3")
    for py_file in (SRC_ROOT / "application").rglob("*.py"):
        imports = _imported_modules(py_file)
        violations = [m for m in imports if any(m == f or m.startswith(f + ".") for f in forbidden)]
        assert not violations, f"{py_file.name} violates Dependency Inversion: {violations}"


def test_presentation_controllers_never_bypass_services() -> None:
    """L1 (atelier.presentation) MUST call L2 Services only — NEVER import L3 Ports or L4 Adapters."""
    forbidden = ("atelier.infrastructure", "atelier.application.port", "sqlite3")
    for py_file in (SRC_ROOT / "presentation").rglob("*.py"):
        imports = _imported_modules(py_file)
        violations = [m for m in imports if any(m == f or m.startswith(f + ".") for f in forbidden)]
        assert not violations, f"{py_file.name} bypasses Application Service layer: {violations}"
