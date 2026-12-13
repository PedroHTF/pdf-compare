"""Perfis de comparação: conjuntos prontos (ou salvos pelo usuário) de opções do alinhamento e do texto.

Um perfil guarda a semelhança mínima entre parágrafos, as `AlignOptions` e as
`TextOptions`. Os perfis prontos têm nome fixo (traduzido na tela); os do
usuário são guardados nas preferências como JSON. Uma sessão salva (.pdfcompare)
também guarda o perfil em uso, para reabrir com as mesmas opções.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, fields, replace
from typing import Dict, List, Optional

from app.services.content_align import DEFAULT_OPTIONS, UNIT_PAGE, AlignOptions
from app.services.tables import CELLS, DEFAULT_TABLES, ROWS_BY_KEY, TableOptions
from app.services.text_diff import DEFAULT_TEXT, MARK_LEVELS, TextOptions

DEFAULT_SIMILARITY = 70
MIN_SIMILARITY = 40

# nomes internos dos perfis prontos
DEFAULT_PROFILE = "default"
CONTRACTS = "contracts"
TABLES = "tables"
SCANNED = "scanned"
CUSTOM = ""          # opções mexidas à mão, sem perfil


@dataclass(frozen=True)
class ComparisonProfile:
    name: str = DEFAULT_PROFILE
    similarity: int = DEFAULT_SIMILARITY                  # % mínimo de semelhança entre parágrafos
    align: AlignOptions = DEFAULT_OPTIONS
    text: TextOptions = DEFAULT_TEXT
    tables: TableOptions = DEFAULT_TABLES

    def same_options(self, other: "ComparisonProfile") -> bool:
        """Mesmas opções (o nome não conta; a semelhança fica em `similarity`, não em `align`)."""
        def plain(a: AlignOptions) -> AlignOptions:
            return replace(a, threshold=DEFAULT_OPTIONS.threshold).normalized()

        return (self.similarity, plain(self.align), self.text, self.tables.normalized()) == \
            (other.similarity, plain(other.align), other.text, other.tables.normalized())

    def to_dict(self) -> dict:
        align = asdict(self.align)
        align.pop("threshold", None)               # a semelhança fica em "similarity"
        return {"name": self.name, "similarity": self.similarity, "align": align, "text": asdict(self.text),
                "tables": asdict(self.tables)}

    @classmethod
    def from_dict(cls, data) -> "ComparisonProfile":
        """Lê um perfil salvo; campos ausentes ou inválidos ficam no padrão."""
        if not isinstance(data, dict):
            return cls()
        try:
            similarity = int(data.get("similarity", DEFAULT_SIMILARITY))
        except (TypeError, ValueError):
            similarity = DEFAULT_SIMILARITY
        similarity = min(max(similarity, MIN_SIMILARITY), 100)
        text = _read(TextOptions, DEFAULT_TEXT, data.get("text"))
        if text.mark_level not in MARK_LEVELS:
            text = replace(text, mark_level=DEFAULT_TEXT.mark_level)
        return cls(str(data.get("name", CUSTOM) or CUSTOM), similarity,
                   _read(AlignOptions, DEFAULT_OPTIONS, data.get("align")).normalized(), text,
                   _read(TableOptions, DEFAULT_TABLES, data.get("tables")).normalized())


def _read(kind, default, data):
    if not isinstance(data, dict):
        return default
    values = {}
    for f in fields(kind):
        if f.name not in data:
            continue
        current = getattr(default, f.name)
        try:
            raw = data[f.name]
            if isinstance(current, bool):
                values[f.name] = raw if isinstance(raw, bool) else str(raw).lower() in ("1", "true", "yes")
            else:
                values[f.name] = type(current)(raw)
        except (TypeError, ValueError):
            continue
    return replace(default, **values)


BUILTIN: Dict[str, ComparisonProfile] = {
    DEFAULT_PROFILE: ComparisonProfile(DEFAULT_PROFILE),
    # contratos: parágrafos reescritos e movidos, pontuação e formato de números não importam
    CONTRACTS: ComparisonProfile(CONTRACTS, 65, DEFAULT_OPTIONS,
                                 TextOptions(ignore_punctuation=True, ignore_number_format=True)),
    # tabelas e relatórios financeiros: páginas inteiras, só valores; texto repetido é comum
    TABLES: ComparisonProfile(TABLES, 80, replace(DEFAULT_OPTIONS, unit=UNIT_PAGE, detect_moves=False,
                                                  max_repeats=200),
                              TextOptions(case_sensitive=False, ignore_number_format=True),
                              TableOptions(CELLS, ROWS_BY_KEY)),
    # PDFs escaneados (OCR): erros de leitura, então semelhança menor e sem maiúsculas/acentos
    SCANNED: ComparisonProfile(SCANNED, 55, replace(DEFAULT_OPTIONS, short_words=3),
                               TextOptions(case_sensitive=False, ignore_accents=True,
                                           ignore_number_format=True)),
}


class ProfileStore:
    """Perfis salvos pelo usuário (objeto com value()/setValue(), como QSettings)."""

    KEY = "compare/profiles"

    def __init__(self, settings) -> None:
        self.settings = settings

    def user_profiles(self) -> List[ComparisonProfile]:
        try:
            data = json.loads(str(self.settings.value(self.KEY, "[]") or "[]"))
        except ValueError:
            return []
        out = []
        for item in data if isinstance(data, list) else []:
            profile = ComparisonProfile.from_dict(item)
            if profile.name and profile.name not in BUILTIN:
                out.append(profile)
        return out

    def get(self, name: str) -> Optional[ComparisonProfile]:
        if name in BUILTIN:
            return BUILTIN[name]
        return next((p for p in self.user_profiles() if p.name == name), None)

    def save(self, profile: ComparisonProfile) -> None:
        if not profile.name or profile.name in BUILTIN:
            raise ValueError("nome reservado")
        kept = [p for p in self.user_profiles() if p.name != profile.name]
        self._write(kept + [profile])

    def delete(self, name: str) -> None:
        self._write([p for p in self.user_profiles() if p.name != name])

    def _write(self, profiles: List[ComparisonProfile]) -> None:
        self.settings.setValue(self.KEY, json.dumps([p.to_dict() for p in profiles], ensure_ascii=False))


def matching_profile(profile: ComparisonProfile, store: Optional[ProfileStore] = None) -> str:
    """Nome do perfil (pronto ou do usuário) com exatamente estas opções; CUSTOM se nenhum."""
    candidates = list(BUILTIN.values()) + (store.user_profiles() if store else [])
    named = next((p for p in candidates if p.name == profile.name and p.same_options(profile)), None)
    if named:
        return named.name
    return next((p.name for p in candidates if p.same_options(profile)), CUSTOM)
