"""L5b Domain Layer — Module M2: Fashion Catalogue & Sizing (Product hierarchy, Variant, Category, SizeChart)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from atelier.domain.value_objects import Money


@dataclass
class Category:
    """Self-referential fashion taxonomy node (e.g., Ready-to-Wear -> Outerwear -> Trench Coats)."""

    category_id: int | None
    parent_category_id: int | None
    slug: str
    name: str
    display_order: int = 0


@dataclass
class Collection:
    """Seasonal fashion lookbook/capsule grouping (M:N with Product via CollectionProduct)."""

    collection_id: int | None
    code: str
    name: str
    season: str
    launch_date: str
    active: bool = True


@dataclass
class SizeMeasurement:
    """Single garment measurement row belonging to a SizeChart."""

    measure_id: int | None
    chart_id: int
    size_label: str
    chest_cm: str | None = None
    waist_cm: str | None = None
    hip_cm: str | None = None


@dataclass
class SizeChart:
    """Standardized sizing matrix (EU/US/VN) supporting body-fit resolution."""

    chart_id: int | None
    name: str
    region_standard: str
    version: int = 1
    active: bool = True
    measurements: list[SizeMeasurement] = field(default_factory=list)

    def match_size(self, chest_cm: float) -> str | None:
        for row in self.measurements:
            if not row.chest_cm or "-" not in row.chest_cm:
                continue
            lo_s, hi_s = row.chest_cm.split("-", 1)
            if float(lo_s) <= chest_cm <= float(hi_s):
                return row.size_label
        return self.measurements[-1].size_label if self.measurements else None


@dataclass
class ProductVariant:
    """Sellable SKU (size + color) with price and lifecycle status."""

    variant_id: int | None
    product_id: int
    sku: str
    size_label: str
    color_name: str
    color_hex: str
    unit_price: Money
    active: bool = True
    version: int = 1


@dataclass
class Product(ABC):
    """Abstract root of Fashion Product generalization hierarchy."""

    product_id: int | None
    category_id: int
    size_chart_id: int | None
    slug: str
    title: str
    material: str
    published: bool = True
    revision: int = 1
    variants: list[ProductVariant] = field(default_factory=list)

    def is_eligible_for_sale(self) -> bool:
        return self.published and any(v.active for v in self.variants)

    @abstractmethod
    def describe_care_guide(self) -> str:
        """Polymorphic fashion care & handling guidance per product subtype."""


@dataclass
class ApparelGarment(Product):
    """Ready-to-wear apparel (dresses, blazers, coats, trousers)."""

    fit_type: str = "Tailored"
    fabric_weight_gsm: int = 240
    care_instructions: str = "Dry clean only"

    def describe_care_guide(self) -> str:
        return f"Apparel ({self.fit_type}, {self.fabric_weight_gsm}gsm): {self.care_instructions}"


@dataclass
class FootwearItem(Product):
    """Atelier footwear (heels, loafers, boots)."""

    heel_height_cm: float = 0.0
    sole_material: str = "Leather"
    sizing_system: str = "EU"

    def describe_care_guide(self) -> str:
        return f"Footwear ({self.sizing_system}, {self.sole_material} sole, {self.heel_height_cm}cm heel): Condition leather & store with shoe trees"


@dataclass
class FashionAccessory(Product):
    """Bags, scarves, belts, and jewelry."""

    dimensions_cm: str = "24x16x8"
    hardware_finish: str = "Brushed Gold"
    gift_box_included: bool = True

    def describe_care_guide(self) -> str:
        return f"Accessory ({self.dimensions_cm}, {self.hardware_finish}): Keep in dust bag away from moisture"
