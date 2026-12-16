"""L2 Application Service (Column 6) — AIDiscoveryAdviceService (UC19, UC20, UC21, BR14, BR15)."""
from __future__ import annotations

from atelier.application.dto.contracts import AdviceResponseDTO, SearchQueryDTO
from atelier.application.port.gateways import IMultimodalSearchEngine
from atelier.application.port.repositories import ICatalogueRepository
from atelier.domain.catalogue import Product


class AIDiscoveryAdviceService:
    """Multimodal fashion search filtered strictly to live eligible catalogue (BR14) & grounded policy RAG (BR15)."""

    def __init__(
        self,
        search_engine: IMultimodalSearchEngine,
        catalogue: ICatalogueRepository,
    ) -> None:
        self._engine = search_engine
        self._catalogue = catalogue

    def hybrid_search(self, query: SearchQueryDTO) -> list[Product]:
        """BR14: Transcribe voice or encode image, filter strictly against live published SKUs, then rank."""
        effective_text = query.text_query.strip()
        if query.modality.upper() == "VOICE" and query.voice_bytes:
            effective_text = self._engine.transcribe_voice(query.voice_bytes)
        normalized = SearchQueryDTO(
            modality=query.modality,
            text_query=effective_text,
            category_slug=query.category_slug,
            size_label=query.size_label,
            voice_bytes=query.voice_bytes,
            image_bytes=query.image_bytes,
            limit=query.limit,
        )
        vec = self._engine.encode_text_image(normalized)
        live_products = self._catalogue.find_eligible_products(
            category_slug=query.category_slug,
            size_label=query.size_label,
        )
        eligible = [p for p in live_products if p.is_eligible_for_sale()]
        tokens = set(effective_text.lower().split())

        def score(prod: Product) -> tuple[int, float]:
            haystack = f"{prod.title} {prod.material} {prod.slug}".lower()
            overlap = sum(1 for t in tokens if t and t in haystack)
            vec_signal = sum(vec) if vec else 0.0
            return (overlap, vec_signal)

        ranked = sorted(eligible, key=score, reverse=True)
        return ranked[: query.limit]

    def answer_policy_question(self, question: str) -> AdviceResponseDTO:
        """BR15: Answer policy questions grounded strictly in published PolicyDocuments, flagging handoff if uncovered."""
        docs = self._catalogue.list_published_policies()
        return self._engine.answer_grounded(question, docs)
