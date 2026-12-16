"""Generate crisp vector A3 Landscape PDF Plates (420mm x 297mm) for V6 Core and V6 Enterprise reports."""
from __future__ import annotations

from pathlib import Path
import pymupdf

ROOT = Path(r"D:\PROJECTS\ISA-D\tieuluan")
A3_W = 420.0 * 72.0 / 25.4  # 1190.55 pt
A3_H = 297.0 * 72.0 / 25.4  # 841.89 pt


def make_plate(src_pdf: Path, src_png: Path, dst_pdf: Path, title: str, subtitle: str) -> None:
    dst_pdf.parent.mkdir(parents=True, exist_ok=True)
    out = pymupdf.open()
    page = out.new_page(width=A3_W, height=A3_H)

    margin_x = 34.0
    header_h = 46.0
    footer_h = 30.0
    frame = pymupdf.Rect(margin_x, header_h, A3_W - margin_x, A3_H - footer_h)

    # Subtle header & rule
    page.insert_text(
        pymupdf.Point(margin_x, 26.0),
        title,
        fontsize=12.5,
        fontname="hebo",
        color=(0.08, 0.14, 0.24),
    )
    page.insert_text(
        pymupdf.Point(margin_x, 39.5),
        subtitle,
        fontsize=8.5,
        fontname="helv",
        color=(0.32, 0.36, 0.42),
    )
    page.draw_line(
        pymupdf.Point(margin_x, header_h - 3),
        pymupdf.Point(A3_W - margin_x, header_h - 3),
        color=(0.75, 0.78, 0.82),
        width=0.6,
    )

    # Fit tightly cropped vector PDF (preferred) or PNG inside frame preserving aspect ratio
    pad = 6.0
    inner = pymupdf.Rect(frame.x0 + pad, frame.y0 + pad, frame.x1 - pad, frame.y1 - pad)
    if src_pdf.exists():
        src_doc = pymupdf.open(src_pdf)
        sp = src_doc[0]
        # Compute exact content bounding box so VP's oversized PDF whitespace is completely cropped!
        bboxes = [pymupdf.Rect(b) for _, b in sp.get_bboxlog() if not pymupdf.Rect(b).is_empty]
        if bboxes:
            clip = bboxes[0]
            for b in bboxes[1:]:
                clip |= b
            clip = pymupdf.Rect(
                max(sp.rect.x0, clip.x0 - 8),
                max(sp.rect.y0, clip.y0 - 8),
                min(sp.rect.x1, clip.x1 + 8),
                min(sp.rect.y1, clip.y1 + 8),
            )
        else:
            clip = sp.rect
        sw, sh = clip.width, clip.height
        scale = min(inner.width / sw, inner.height / sh)
        dw, dh = sw * scale, sh * scale
        target = pymupdf.Rect(
            inner.x0 + (inner.width - dw) / 2.0,
            inner.y0 + (inner.height - dh) / 2.0,
            inner.x0 + (inner.width + dw) / 2.0,
            inner.y0 + (inner.height + dh) / 2.0,
        )
        page.show_pdf_page(target, src_doc, 0, clip=clip)
        src_doc.close()
    elif src_png.exists():
        page.insert_image(inner, filename=str(src_png), keep_proportion=True)
    else:
        raise FileNotFoundError(f"Missing diagram source: {src_pdf} / {src_png}")

    page.draw_rect(frame, color=(0.82, 0.85, 0.89), width=0.5)
    out.save(dst_pdf, deflate=True)
    out.close()


def main() -> None:
    core_diag = ROOT / "v6-core" / "diagrams"
    core_plates = ROOT / "v6-core" / "report" / "plates"
    core_items = [
        ("core-01-analysis-class-diagram", "Atelier Fashion V6 Core — Analysis Class Diagram", "43 classifiers (39 domain classes + 4 enumerations), 4 inheritance hierarchies, 2 association classes, zero-overlap orthogonal routing"),
        ("core-02-design-class-diagram", "Atelier Fashion V6 Core — Design Class Diagram", "51 classifiers (ORM Persistable classes, Money Value Object, 2 Port interfaces, 3 Concrete Adapters, 4 enumerations)"),
        ("core-03-data-model-erd", "Atelier Fashion V6 Core — Physical 3NF Data Model (ERD)", "42 relational tables (Table-per-Type inheritance, composite keys, associative tables, CHECK & FK invariants)"),
        ("core-04-layer-diagram", "Atelier Fashion V6 Core — 5-Layer Clean / Hexagonal Architecture", "6 aligned vertical slices x 5 layers (Controllers -> Services -> Ports <- Adapters -> DTOs & Pure Domain)"),
    ]
    core_mod_titles = [
        ("core-m1", "Core Module M1: Identity, Access & Addresses", "identity"),
        ("core-m2", "Core Module M2: Fashion Catalogue & Sizing", "catalogue"),
        ("core-m3", "Core Module M3: Inventory & Atomic Stock Holds", "inventory"),
        ("core-m4", "Core Module M4: Cart, Checkout, Payment & Shipment", "commerce"),
        ("core-m5", "Core Module M5: Returns, Reviews & AI Discovery", "aftersales-ai"),
    ]
    view_names = [
        ("01-analysis", "Analysis Class View"),
        ("02-design", "Design Class View"),
        ("03-erd", "Physical 3NF Data Model View"),
        ("04-layers", "5-Layer Architecture View"),
    ]
    for mcode, mtitle, msuf in core_mod_titles:
        for vcode, vtitle in view_names:
            base = f"{mcode}-{vcode}-{msuf}"
            core_items.append((base, f"Atelier Fashion V6 Core — {mtitle} ({vtitle})", f"Core modular decomposition slice from AtelierFashion_V6_Core.vpp ({base})"))
    for base, title, sub in core_items:
        make_plate(core_diag / f"{base}.pdf", core_diag / f"{base}.png", core_plates / f"{base}.pdf", title, sub)
    print(f"[OK] Generated {len(core_items)} vector A3 plates for v6-core")

    v6_diag = ROOT / "v6" / "diagrams"
    v6_plates = ROOT / "v6" / "report" / "plates"
    v6_items = [
        ("01-analysis-class-diagram", "Atelier Fashion V6 Enterprise — Unified Analysis Class Diagram", "63 classifiers (57 domain classes + 6 enumerations), 4 inheritance trees, 3 association classes, full end-to-end scope"),
        ("02-design-class-diagram", "Atelier Fashion V6 Enterprise — Unified Design Class Diagram", "77 classifiers (ORM Persistable entities, Money VO, 5 Port interfaces, 7 Concrete Adapters, 6 enumerations)"),
        ("03-data-model-erd", "Atelier Fashion V6 Enterprise — Unified Physical 3NF Data Model (ERD)", "67 relational tables & 79 foreign keys in strict 3NF matching database/schema.sql 1-to-1"),
        ("04-layer-diagram", "Atelier Fashion V6 Enterprise — Unified 5-Layer Clean Architecture", "92 classes across 6 <<layer>> packages, 11 aligned functional columns, strict Dependency Inversion"),
    ]
    mod_titles = [
        ("m1", "Module M1: Identity, Security & Engagement", "identity"),
        ("m2", "Module M2: Fashion Catalogue & Merchandising", "catalogue"),
        ("m3", "Module M3: Inventory, Warehouse & Procurement", "inventory"),
        ("m4", "Module M4: Cart, Checkout, Payment & Fulfilment", "commerce"),
        ("m5", "Module M5: After-Sales, Multimodal AI & Audit", "aftersales-ai"),
    ]
    view_names = [
        ("01-analysis", "Analysis Class View"),
        ("02-design", "Design Class View"),
        ("03-erd", "Physical 3NF Data Model View"),
        ("04-layers", "5-Layer Architecture View"),
    ]
    for mcode, mtitle, msuf in mod_titles:
        for vcode, vtitle in view_names:
            base = f"{mcode}-{vcode}-{msuf}"
            v6_items.append((base, f"Atelier Fashion V6 — {mtitle} ({vtitle})", f"Modular decomposition slice from AtelierFashion_V6.vpp ({base})"))

    for base, title, sub in v6_items:
        make_plate(v6_diag / f"{base}.pdf", v6_diag / f"{base}.png", v6_plates / f"{base}.pdf", title, sub)
    print(f"[OK] Generated {len(v6_items)} vector A3 plates for v6")


if __name__ == "__main__":
    main()
