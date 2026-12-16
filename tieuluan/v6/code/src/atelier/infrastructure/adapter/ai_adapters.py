"""L4 Infrastructure Adapter — ClipWhisperAdapter realizing IMultimodalSearchEngine (BR14, BR15)."""
from __future__ import annotations

import hashlib

from atelier.application.dto.contracts import AdviceResponseDTO, SearchQueryDTO
from atelier.application.port.gateways import IMultimodalSearchEngine
from atelier.domain.aftersales_ai import PolicyDocument


class ClipWhisperAdapter(IMultimodalSearchEngine):
    """Deterministic multimodal adapter simulating CLIP embeddings, PhoWhisper ASR, and grounded policy RAG."""

    def encode_text_image(self, query: SearchQueryDTO) -> list[float]:
        seed = (query.text_query.encode("utf-8") + (query.image_bytes or b"")) or b"atelier"
        digest = hashlib.sha256(seed).digest()
        return [round(b / 255.0, 4) for b in digest[:8]]

    def transcribe_voice(self, audio: bytes) -> str:
        try:
            decoded = audio.decode("utf-8").strip()
            if decoded:
                return decoded
        except UnicodeDecodeError:
            pass
        return "linen blazer"

    _STOPWORDS = frozenset({"can", "the", "with", "what", "are", "for", "and", "how", "from", "that", "this", "you", "your", "may", "within"})

    def answer_grounded(self, question: str, docs: list[PolicyDocument]) -> AdviceResponseDTO:
        q_tokens = {
            w.strip("?!.,").lower()
            for w in question.split()
            if len(w.strip("?!.,")) >= 4 and w.strip("?!.,").lower() not in self._STOPWORDS
        }
        matched: list[PolicyDocument] = []
        for doc in docs:
            haystack = f"{doc.title} {doc.content}".lower()
            if any(tok in haystack for tok in q_tokens):
                matched.append(doc)

        if not matched:
            return AdviceResponseDTO(
                answer="This question is outside approved Atelier store policies. Escalating to Customer Service.",
                citations=[],
                handoff_required=True,
            )

        citations = [f"{d.slug}: {d.title} (v{d.version})" for d in matched]
        summary = " | ".join(d.content for d in matched)
        return AdviceResponseDTO(
            answer=f"Based on official Atelier policy: {summary}",
            citations=citations,
            handoff_required=False,
        )
