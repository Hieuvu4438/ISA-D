"""L2 Application Service (Column 2) — CatalogueMerchandisingService (UC01, UC09)."""
from __future__ import annotations

from atelier.application.dto.contracts import Principal
from atelier.application.port.repositories import ICatalogueRepository, IUnitOfWork
from atelier.domain.catalogue import Product, SizeChart
from atelier.domain.exceptions import AuthorizationError


class CatalogueMerchandisingService:
    """Manages fashion product catalogue browsing, publishing, and size-chart resolution."""

    def __init__(self, catalogue: ICatalogueRepository, uow: IUnitOfWork) -> None:
        self._catalogue = catalogue
        self._uow = uow

    def browse_eligible(self, category_slug: str | None = None, size_label: str | None = None) -> list[Product]:
        products = self._catalogue.find_eligible_products(category_slug=category_slug, size_label=size_label)
        return [p for p in products if p.is_eligible_for_sale()]

    def publish_product(self, prod: Product, actor: Principal) -> Product:
        if not (actor.role_scope.startswith("STAFF:MERCHANDISER") or actor.role_scope.startswith("ADMIN:") or actor.role_scope.startswith("STAFF:MANAGER")):
            raise AuthorizationError(f"Role {actor.role_scope} cannot publish catalogue products")
        self._uow.begin()
        try:
            prod.published = True
            prod.revision += 1
            saved = self._catalogue.save_product(prod)
            self._uow.commit()
            return saved
        except Exception:
            self._uow.rollback()
            raise

    def save_size_chart(self, chart: SizeChart, actor: Principal) -> SizeChart:
        if not (actor.role_scope.startswith("STAFF:MERCHANDISER") or actor.role_scope.startswith("ADMIN:")):
            raise AuthorizationError(f"Role {actor.role_scope} cannot manage size charts")
        self._uow.begin()
        try:
            saved = self._catalogue.save_size_chart(chart)
            self._uow.commit()
            return saved
        except Exception:
            self._uow.rollback()
            raise

    def resolve_size_match(self, chart: SizeChart, chest_cm: float) -> str | None:
        return chart.match_size(chest_cm)
