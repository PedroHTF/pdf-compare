"""Alinhamento por conteúdo de vários PDFs: o que a janela principal pede ao alinhamento.

Junta, num lugar só e sem interface gráfica:
- as opções do alinhamento (`AlignOptions`);
- a comparação de cada par de PDFs, guardada em memória (`pair_match`): a chave
  inclui as opções, então mudar uma opção faz um alinhamento novo em vez de
  reaproveitar o antigo;
- os ajustes manuais guardados em disco (`store`, um `AlignmentStore`);
- o cálculo das linhas da visualização e dos parágrafos movidos (`align`);
- um número de versão (`version`) que muda a cada ajuste ou opção nova, usado
  para saber quando refazer a rolagem contínua.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Hashable, List, Optional, Sequence, Tuple

from app.services.content_align import (
    DEFAULT_OPTIONS,
    AlignmentStore,
    AlignOptions,
    Move,
    PairMatch,
    Row,
    align_pages,
    build_rows,
    match_lines,
)
from app.services.text_index import DocumentIndex

MAX_CACHED_MATCHES = 30


@dataclass
class Alignment:
    """Resultado do alinhamento de todos os PDFs com a referência."""

    rows: List[Row]
    moved: List[Tuple[int, Move]] = field(default_factory=list)   # (PDF comparado, parágrafo movido)


class AlignmentEngine:
    def __init__(self, folder: Path | str, options: AlignOptions = DEFAULT_OPTIONS,
                 matcher: Callable[..., PairMatch] = match_lines) -> None:
        self.store = AlignmentStore(folder)
        self._options = options.normalized()
        self._matches: Dict[tuple, PairMatch] = {}
        self._matcher = matcher
        self.version = 0

    # --- opções -------------------------------------------------------------------------
    @property
    def options(self) -> AlignOptions:
        return self._options

    def set_options(self, options: AlignOptions) -> bool:
        """Troca as opções. Devolve True se mudaram (aí o alinhamento precisa ser refeito)."""
        options = options.normalized()
        if options == self._options:
            return False
        self._options = options
        self.touch()
        return True

    def touch(self) -> None:
        """Algo mudou no alinhamento (opção ou ajuste manual): a rolagem contínua é refeita."""
        self.version += 1

    # --- comparação de um par de PDFs ---------------------------------------------------
    def pair_match(self, a: DocumentIndex, b: DocumentIndex, context: Hashable) -> PairMatch:
        """Comparação por parágrafos de a com b, guardada em memória.

        `context`: o que mais define o resultado além das opções (identidade dos
        PDFs, OCR, faixas ignoradas…).
        """
        key = (context, self._options.key())
        if key not in self._matches:
            if len(self._matches) > MAX_CACHED_MATCHES:
                self._matches.clear()
            self._matches[key] = self._matcher(a, b, options=self._options)
        return self._matches[key]

    def cached(self) -> int:
        return len(self._matches)

    def clear(self) -> None:
        self._matches.clear()

    # --- todos os PDFs ------------------------------------------------------------------
    def align(self, page_counts: Sequence[int], primary: int,
              pairs: Dict[int, Tuple[PairMatch, str]],
              hints: Optional[Dict[int, Sequence[Tuple[int, int]]]] = None) -> Alignment:
        """Linhas da visualização e parágrafos movidos.

        `pairs[j]`: (comparação da referência com o PDF j, chave dos ajustes
        manuais desse par no `store`). `hints[j]`: pares de páginas sugeridos
        (marcadores), com prioridade menor que os do usuário.
        """
        page_pairs = {}
        moved: List[Tuple[int, Move]] = []
        for j, (match, key) in sorted(pairs.items()):
            page_pairs[j] = align_pages(match, self.store.manual_pages(key), (hints or {}).get(j, ()))
            moved += [(j, move) for move in match.moves]
        return Alignment(build_rows(page_counts, primary, page_pairs), moved)

    def has_manual(self, keys: Sequence[Optional[str]]) -> bool:
        return any(self.store.has_manual(k) for k in keys if k)

    def has_locked(self, keys: Sequence[Optional[str]]) -> bool:
        return any(self.store.has_locked(k) for k in keys if k)
