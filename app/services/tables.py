"""Tabelas: detecção (PyMuPDF `find_tables`) e comparação célula a célula.

Três modos (Configurações › Alinhamento e comparação › Tabelas):
- `TEXT`: a tabela é texto como outro qualquer (comportamento das versões anteriores);
- `CELLS`: o texto das tabelas sai do fluxo de parágrafos e cada tabela é
  comparada com a tabela correspondente do outro PDF, célula a célula;
- `IGNORE`: o texto das tabelas fica fora da comparação e do alinhamento.

Comparação célula a célula:
1. As tabelas dos dois PDFs são pareadas em ordem, pelo cabeçalho (1ª linha).
2. As colunas são pareadas pelo cabeçalho (colunas incluídas/removidas são marcadas).
3. As linhas são pareadas pela 1ª coluna (chave), pela ordem, ou pelo conteúdo
   sem importar a ordem.
4. Células pareadas diferentes são "alteradas"; com "só números", só valores
   numéricos contam, com uma tolerância opcional (absoluta e/ou %).

As coordenadas são as da página sem rotação, como as palavras do índice de texto.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, fields
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Sequence, Tuple

from app.services.text_index import DocumentIndex, Rect, Token, clean, fold

TEXT = "text"
CELLS = "cells"
IGNORE = "ignore"
MODES = (TEXT, CELLS, IGNORE)

ROWS_BY_ORDER = "order"
ROWS_BY_KEY = "key"            # 1ª coluna
ROWS_ANY_ORDER = "any"         # conteúdo da linha inteira, em qualquer ordem
ROW_MODES = (ROWS_BY_ORDER, ROWS_BY_KEY, ROWS_ANY_ORDER)


@dataclass(frozen=True)
class TableOptions:
    mode: str = TEXT
    rows: str = ROWS_BY_ORDER
    numbers_only: bool = False          # só valores numéricos contam como diferença
    tolerance: float = 0.0              # diferença absoluta aceita entre dois números
    tolerance_percent: float = 0.0      # diferença relativa aceita (% do maior valor)

    def normalized(self) -> "TableOptions":
        return TableOptions(self.mode if self.mode in MODES else TEXT,
                            self.rows if self.rows in ROW_MODES else ROWS_BY_ORDER,
                            bool(self.numbers_only), max(float(self.tolerance), 0.0),
                            min(max(float(self.tolerance_percent), 0.0), 100.0))

    def key(self) -> str:
        """Vazio no modo texto (o padrão): o cache das versões anteriores continua valendo."""
        if self.mode == TEXT:
            return ""
        return "tab=" + ":".join(str(getattr(self, f.name)) for f in fields(self))

    @property
    def separates(self) -> bool:
        """O texto das tabelas sai do fluxo de texto (comparação de palavras e alinhamento)."""
        return self.mode in (CELLS, IGNORE)


DEFAULT_TABLES = TableOptions()
MIN_DRAWINGS = 3      # menos desenhos que isso na página: não há grade de tabela


@dataclass(frozen=True)
class Cell:
    text: str
    rect: Rect


@dataclass(frozen=True)
class Table:
    page: int
    bbox: Rect
    rows: Tuple[Tuple[Optional[Cell], ...], ...]    # None: célula mesclada com a vizinha

    @property
    def header(self) -> Tuple[str, ...]:
        return tuple(c.text if c else "" for c in self.rows[0]) if self.rows else ()

    @property
    def title(self) -> str:
        return " | ".join(t for t in self.header if t)

    def contains(self, rect: Rect) -> bool:
        x, y = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
        x0, y0, x1, y1 = self.bbox
        return x0 <= x <= x1 and y0 <= y <= y1


def detect_tables(page, page_no: int) -> List[Table]:
    """Tabelas da página (vazia se não houver ou se a detecção falhar).

    A detecção procura as linhas da grade da tabela; páginas sem desenhos (só
    texto) são puladas, porque a detecção é lenta (~0,15 s por página).
    """
    try:
        if len(page.get_cdrawings()) < MIN_DRAWINGS:
            return []
        found = page.find_tables()
    except Exception:   # página estranha ou PyMuPDF sem suporte: segue sem tabelas
        return []
    out = []
    for t in found.tables:
        try:
            texts = t.extract()
            rows = []
            for r, row in enumerate(t.rows):
                cells = []
                for c, rect in enumerate(row.cells):
                    text = texts[r][c] if r < len(texts) and c < len(texts[r]) else None
                    cells.append(Cell(" ".join(str(text or "").split()), tuple(rect)) if rect else None)
                rows.append(tuple(cells))
        except Exception:
            continue
        width = max((len(r) for r in rows), default=0)
        # colunas sem texto em nenhuma linha (frestas entre linhas duplas, bordas) não contam
        keep = [c for c in range(width) if any(c < len(r) and r[c] is not None and r[c].text for r in rows)]
        rows = [tuple(r[c] if c < len(r) else None for c in keep) for r in rows]
        if len(rows) >= 2 and len(keep) >= 2:
            out.append(Table(page_no, tuple(t.bbox), tuple(rows)))
    return out


# --- índice de texto sem as tabelas ----------------------------------------------------------------------
class WithoutTables(DocumentIndex):
    """Índice de texto sem as palavras que estão dentro de tabelas."""

    def __init__(self, base: DocumentIndex) -> None:   # noqa: D107 (não chama DocumentIndex.__init__)
        self.base = base
        self.page_count = base.page_count
        self._filtered: List[List[Token]] = []
        self._folded = {}

    @property
    def tables(self):
        return getattr(self.base, "tables", None)

    @property
    def pages(self) -> List[List[Token]]:   # type: ignore[override]
        source = self.base.pages
        tables = self.tables or []
        while len(self._filtered) < len(source):
            p = len(self._filtered)
            found = tables[p] if p < len(tables) else []
            self._filtered.append([t for t in source[p]
                                   if not (t.rects and any(tab.contains(t.rects[0]) for tab in found))])
        return self._filtered

    @pages.setter
    def pages(self, value) -> None:
        self._filtered = list(value)

    def add_page(self, tokens: List[Token]) -> None:
        raise TypeError("WithoutTables é só leitura")


def tables_of(index: Optional[DocumentIndex]) -> Optional[List[List[Table]]]:
    return getattr(index, "tables", None) if index is not None else None


# --- comparação -------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class CellChange:
    kind: str                       # ADDED, REMOVED ou CHANGED (text_diff)
    page_a: Optional[int]
    rects_a: Tuple[Rect, ...]
    text_a: str
    page_b: Optional[int]
    rects_b: Tuple[Rect, ...]
    text_b: str


_NUMERIC = re.compile(r"^-?\d+(?:\.\d+)?%?$")


def _norm(text: str, text_options) -> str:
    from app.services.text_diff import number_key

    words = []
    for word in text.split():
        if text_options.ignore_punctuation:
            word = clean(word)
        word = fold(word, text_options.case_sensitive, text_options.ignore_accents)
        if text_options.ignore_number_format:
            word = number_key(word)
        words.append(word)
    return " ".join(words)


def number_value(text: str) -> Optional[float]:
    """Valor numérico de uma célula ("R$ 1.234,50" = 1234.5); None se não for número."""
    from app.services.text_diff import number_key

    compact = "".join(text.split()).replace("R$", "").replace("US$", "")
    key = number_key(compact)
    if not _NUMERIC.match(key):
        return None
    return float(key.rstrip("%"))


def _same_cell(a: str, b: str, options: TableOptions, text_options) -> bool:
    va, vb = number_value(a), number_value(b)
    if va is not None and vb is not None:
        if va == vb:
            return True
        limit = max(options.tolerance, max(abs(va), abs(vb)) * options.tolerance_percent / 100)
        return abs(va - vb) <= limit + 1e-12
    if options.numbers_only:
        return True                  # texto não conta
    return _norm(a, text_options) == _norm(b, text_options)


def _row_text(row: Sequence[Optional[Cell]], text_options) -> str:
    return " | ".join(_norm(c.text, text_options) if c else "" for c in row)


def _pair_block(xs: Sequence[str], ys: Sequence[str], i1: int, i2: int, j1: int, j2: int,
                low: float = 0.3) -> List[Tuple[Optional[int], Optional[int]]]:
    """Pareia em ordem, pela semelhança, os itens trocados de um trecho; o resto fica sozinho."""
    n, m = i2 - i1, j2 - j1
    score = [[SequenceMatcher(None, xs[i1 + i].split(), ys[j1 + j].split(), autojunk=False).ratio()
              for j in range(m)] for i in range(n)]
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            take = score[i][j] + best[i + 1][j + 1] if score[i][j] >= low else 0.0
            best[i][j] = max(take, best[i + 1][j], best[i][j + 1])
    out: List[Tuple[Optional[int], Optional[int]]] = []
    i = j = 0
    while i < n and j < m:
        if score[i][j] >= low and abs(best[i][j] - (score[i][j] + best[i + 1][j + 1])) < 1e-9:
            out.append((i1 + i, j1 + j))
            i, j = i + 1, j + 1
        elif abs(best[i][j] - best[i + 1][j]) < 1e-9:
            out.append((i1 + i, None))
            i += 1
        else:
            out.append((None, j1 + j))
            j += 1
    out += [(i1 + k, None) for k in range(i, n)] + [(None, j1 + k) for k in range(j, m)]
    return out


def _pair_sequences(xs: Sequence[str], ys: Sequence[str],
                    by_similarity: bool = True) -> List[Tuple[Optional[int], Optional[int]]]:
    """Pares em ordem: os iguais, e os trocados (pela semelhança ou posição a posição); o resto fica sozinho."""
    out: List[Tuple[Optional[int], Optional[int]]] = []
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, list(xs), list(ys), autojunk=False).get_opcodes():
        if tag == "equal":
            out += [(i1 + n, j1 + n) for n in range(i2 - i1)]
        elif tag == "replace":
            if not by_similarity or (i2 - i1) * (j2 - j1) > 10_000:       # posição a posição
                k = min(i2 - i1, j2 - j1)
                out += [(i1 + n, j1 + n) for n in range(k)]
                out += [(i, None) for i in range(i1 + k, i2)] + [(None, j) for j in range(j1 + k, j2)]
            else:
                out += _pair_block(xs, ys, i1, i2, j1, j2)
        elif tag == "delete":
            out += [(i, None) for i in range(i1, i2)]
        else:
            out += [(None, j) for j in range(j1, j2)]
    return out


def _pair_rows(ta: Table, tb: Table, options: TableOptions, text_options):
    if options.rows == ROWS_BY_ORDER:
        return _pair_sequences([_row_text(r, text_options) for r in ta.rows],
                               [_row_text(r, text_options) for r in tb.rows])

    def key(row) -> str:
        if options.rows == ROWS_BY_KEY:
            first = next((c for c in row if c is not None), None)
            return _norm(first.text, text_options) if first else ""
        return _row_text(row, text_options)

    pending: Dict[str, List[int]] = {}
    for j, row in enumerate(tb.rows):
        pending.setdefault(key(row), []).append(j)
    pairs: List[Tuple[Optional[int], Optional[int]]] = [(0, 0)] if ta.rows and tb.rows else []
    used_b = {0} if pairs else set()
    for i, row in enumerate(ta.rows):
        if pairs and i == 0:
            continue
        candidates = [j for j in pending.get(key(row), []) if j not in used_b]
        if candidates:
            used_b.add(candidates[0])
            pairs.append((i, candidates[0]))
        else:
            pairs.append((i, None))
    pairs += [(None, j) for j in range(len(tb.rows)) if j not in used_b]
    return pairs


def _pair_columns(ta: Table, tb: Table, text_options) -> List[Tuple[Optional[int], Optional[int]]]:
    ha = [_norm(h, text_options) for h in ta.header]
    hb = [_norm(h, text_options) for h in tb.header]
    if SequenceMatcher(None, ha, hb, autojunk=False).ratio() >= 0.5:
        return _pair_sequences(ha, hb, by_similarity=False)
    n = min(len(ha), len(hb))
    return [(k, k) for k in range(n)] + [(k, None) for k in range(n, len(ha))] + \
        [(None, k) for k in range(n, len(hb))]


def _cells(table: Table, row: int, column: Optional[int] = None) -> List[Cell]:
    cells = table.rows[row] if column is None else table.rows[row][column:column + 1]
    return [c for c in cells if c is not None]


def compare_tables(ta: Table, tb: Table, options: TableOptions, text_options) -> List[CellChange]:
    from app.services.text_diff import ADDED, CHANGED, REMOVED

    out: List[CellChange] = []
    columns = _pair_columns(ta, tb, text_options)
    for ca, cb in columns:            # colunas incluídas ou removidas: todas as células
        if cb is None and ca is not None and not options.numbers_only:
            cells = [c for r in range(len(ta.rows)) for c in _cells(ta, r, ca)]
            out.append(CellChange(REMOVED, ta.page, tuple(c.rect for c in cells),
                                  " | ".join(c.text for c in cells), None, (), ""))
        elif ca is None and cb is not None and not options.numbers_only:
            cells = [c for r in range(len(tb.rows)) for c in _cells(tb, r, cb)]
            out.append(CellChange(ADDED, None, (), "", tb.page, tuple(c.rect for c in cells),
                                  " | ".join(c.text for c in cells)))
    for ra, rb in _pair_rows(ta, tb, options, text_options):
        if rb is None:
            cells = _cells(ta, ra)
            out.append(CellChange(REMOVED, ta.page, tuple(c.rect for c in cells),
                                  " | ".join(c.text for c in cells), None, (), ""))
            continue
        if ra is None:
            cells = _cells(tb, rb)
            out.append(CellChange(ADDED, None, (), "", tb.page, tuple(c.rect for c in cells),
                                  " | ".join(c.text for c in cells)))
            continue
        row_a, row_b = ta.rows[ra], tb.rows[rb]
        for ca, cb in columns:
            if ca is None or cb is None or ca >= len(row_a) or cb >= len(row_b):
                continue
            x, y = row_a[ca], row_b[cb]
            if x is None or y is None or _same_cell(x.text, y.text, options, text_options):
                continue
            out.append(CellChange(CHANGED, ta.page, (x.rect,), x.text, tb.page, (y.rect,), y.text))
    return out


def _in_range(tables: Optional[List[List[Table]]], pages: Optional[Tuple[int, int]]) -> List[Table]:
    if not tables:
        return []
    first, last = pages if pages is not None else (0, len(tables))
    return [t for p in range(max(first, 0), min(last, len(tables))) for t in tables[p]]


def table_changes(ref: DocumentIndex, other: DocumentIndex, options: TableOptions, text_options,
                  ref_pages=None, other_pages=None) -> List[CellChange]:
    """Mudanças nas tabelas dos dois documentos (nos intervalos de páginas dados)."""
    from app.services.text_diff import ADDED, REMOVED

    if options.mode != CELLS:
        return []
    xs, ys = _in_range(tables_of(ref), ref_pages), _in_range(tables_of(other), other_pages)
    out: List[CellChange] = []
    heads_a = [_norm(" ".join(t.header), text_options) for t in xs]
    heads_b = [_norm(" ".join(t.header), text_options) for t in ys]
    for i, j in _pair_sequences(heads_a, heads_b):
        if j is None:
            t = xs[i]
            out.append(CellChange(REMOVED, t.page, (t.bbox,), t.title, None, (), ""))
        elif i is None:
            t = ys[j]
            out.append(CellChange(ADDED, None, (), "", t.page, (t.bbox,), t.title))
        else:
            out += compare_tables(xs[i], ys[j], options, text_options)
    return out
