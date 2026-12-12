"""Marcadores (bookmarks / sumário do PDF): leitura, correspondência entre PDFs e diferenças.

- `read_bookmarks`: a árvore de marcadores do PDF (`get_toc`), com o ponto de destino.
- `pair_bookmarks`: marcadores correspondentes de dois PDFs, em ordem, pelo
  título (iguais primeiro; parecidos são "renomeados").
- `bookmark_changes`: incluídos, removidos, renomeados e com página diferente
  (a página esperada vem do alinhamento das páginas, se houver).
- `bookmark_hints`: âncoras e pares de páginas dos marcadores de mesmo título,
  usados pelo alinhamento por conteúdo (com prioridade menor que os ajustes do usuário).
"""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Sequence, Tuple

from app.services.text_index import fold

RENAMED_SIMILARITY = 0.6

ADDED = "added"
REMOVED = "removed"
RENAMED = "renamed"
PAGE = "page"           # mesmo marcador, página diferente da esperada


@dataclass(frozen=True)
class Bookmark:
    level: int          # 1 = primeiro nível
    title: str
    page: int           # 0-based; -1 se o destino não é uma página deste PDF
    y: float = 0.0      # altura do destino na página (pontos, sem rotação)

    @property
    def key(self) -> str:
        return " ".join(fold(self.title).split())


def read_bookmarks(doc) -> List[Bookmark]:
    """Marcadores do PDF, na ordem do sumário. Vazia se não houver ou se a leitura falhar."""
    try:
        toc = doc.get_toc(simple=False)
    except Exception:
        return []
    out = []
    for item in toc:
        try:
            level, title, page = int(item[0]), str(item[1]), int(item[2]) - 1
            dest = item[3] if len(item) > 3 and isinstance(item[3], dict) else {}
            point = dest.get("to")
            y = float(point.y) if point is not None and hasattr(point, "y") else 0.0
        except (TypeError, ValueError, IndexError):
            continue
        if page >= getattr(doc, "page_count", page + 1):
            page = -1
        out.append(Bookmark(level, " ".join(title.split()), page, max(y, 0.0)))
    return out


Pair = Tuple[Optional[int], Optional[int]]


def similar_titles(x: str, y: str) -> bool:
    """Títulos parecidos: quase iguais, ou as palavras de um estão todas no outro ("Objeto" / "Objeto do contrato")."""
    if SequenceMatcher(None, x, y, autojunk=False).ratio() >= RENAMED_SIMILARITY:
        return True
    wx, wy = set(x.split()), set(y.split())
    return bool(wx and wy) and (wx <= wy or wy <= wx)


def pair_bookmarks(a: Sequence[Bookmark], b: Sequence[Bookmark]) -> List[Pair]:
    """Pares (índice em a, índice em b) em ordem; None = só existe de um lado."""
    xs, ys = [m.key for m in a], [m.key for m in b]
    out: List[Pair] = []
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, xs, ys, autojunk=False).get_opcodes():
        if tag == "equal":
            out += [(i1 + k, j1 + k) for k in range(i2 - i1)]
            continue
        # trocados: pareia em ordem os parecidos (renomeados); o resto fica sozinho
        j = j1
        for i in range(i1, i2):
            best = next((k for k in range(j, j2) if similar_titles(xs[i], ys[k])), None)
            if best is None:
                out.append((i, None))
                continue
            out += [(None, k) for k in range(j, best)]
            out.append((i, best))
            j = best + 1
        out += [(None, k) for k in range(j, j2)]
    return out


@dataclass(frozen=True)
class BookmarkChange:
    kind: str                       # ADDED, REMOVED, RENAMED ou PAGE
    a: Optional[int]                # índice do marcador em a
    b: Optional[int]                # índice do marcador em b
    expected_page: Optional[int] = None   # PAGE: página em que o marcador de b deveria estar


def bookmark_changes(a: Sequence[Bookmark], b: Sequence[Bookmark],
                     page_map: Optional[Dict[int, Optional[int]]] = None) -> List[BookmarkChange]:
    """Diferenças entre os marcadores de a e b.

    `page_map`: página de a -> página correspondente de b (do alinhamento). Sem
    ele, a página esperada é a mesma de a.
    """
    out: List[BookmarkChange] = []
    for i, j in pair_bookmarks(a, b):
        if j is None:
            out.append(BookmarkChange(REMOVED, i, None))
        elif i is None:
            out.append(BookmarkChange(ADDED, None, j))
        else:
            if a[i].key != b[j].key:
                out.append(BookmarkChange(RENAMED, i, j))
            expected = a[i].page if page_map is None else page_map.get(a[i].page, a[i].page)
            if expected is not None and a[i].page >= 0 and b[j].page >= 0 and expected != b[j].page:
                out.append(BookmarkChange(PAGE, i, j, expected))
    return out


Anchor = Tuple[int, float, int, float]


def bookmark_hints(a: Sequence[Bookmark], b: Sequence[Bookmark]) -> Tuple[List[Anchor], List[Tuple[int, int]]]:
    """Âncoras (página, y em a, página, y em b) e pares de páginas dos marcadores de mesmo título.

    Só entram pares em ordem crescente nos dois PDFs (marcadores fora de ordem são ignorados).
    """
    anchors: List[Anchor] = []
    pages: List[Tuple[int, int]] = []
    last = (-1, -1.0, -1, -1.0)
    for i, j in pair_bookmarks(a, b):
        if i is None or j is None or a[i].key != b[j].key or a[i].page < 0 or b[j].page < 0:
            continue
        anchor = (a[i].page, a[i].y, b[j].page, b[j].y)
        if (anchor[0], anchor[1]) <= (last[0], last[1]) or (anchor[2], anchor[3]) <= (last[2], last[3]):
            continue
        anchors.append(anchor)
        if not pages or (pages[-1][0] < a[i].page and pages[-1][1] < b[j].page):
            pages.append((a[i].page, b[j].page))
        last = anchor
    return anchors, pages
