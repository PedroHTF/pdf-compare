"""Comparação de texto entre PDFs, palavra por palavra.

O primeiro PDF aberto é a referência. Cada um dos outros é comparado com ele:
- no PDF de referência são marcadas as palavras removidas ou alteradas;
- no outro PDF, as palavras incluídas ou alteradas.

Para ser rápido em documentos longos, a comparação é feita em dois níveis:
primeiro por linhas e, nos trechos de linhas diferentes, palavra por palavra.
Mudanças de quebra de linha ou de página não aparecem como diferença.

Pontos de sincronização (`sync`): pares (página a, y a, página b, y b) que o
usuário alinhou à mão (trechos, linhas, páginas fixadas). Com eles, o texto é
dividido nesses pontos e cada pedaço do a é comparado só com o pedaço
correspondente do b — a comparação segue o alinhamento do usuário.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, fields
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Sequence, Tuple

from app.services.text_index import DocumentIndex, Rect, fold

ADDED = "added"       # existe só no outro PDF
REMOVED = "removed"   # existe só no PDF de referência
CHANGED = "changed"   # palavra trocada

# Acima disso (palavras x palavras) um trecho é marcado inteiro como alterado,
# para não travar a interface com documentos completamente diferentes.
MAX_WORD_PAIRS = 4_000_000

# nível da marcação: o que é destacado quando há diferença
MARK_CHAR = "char"              # só os caracteres trocados dentro da palavra
MARK_WORD = "word"              # a palavra (padrão)
MARK_SENTENCE = "sentence"      # a frase inteira
MARK_PARAGRAPH = "paragraph"    # o parágrafo inteiro
MARK_LEVELS = (MARK_CHAR, MARK_WORD, MARK_SENTENCE, MARK_PARAGRAPH)


@dataclass(frozen=True)
class TextOptions:
    """O que conta como diferença na comparação de texto (Configurações › Alinhamento e comparação).

    Os padrões são o comportamento das versões anteriores.
    """

    case_sensitive: bool = True         # "Contrato" e "contrato" são diferentes
    ignore_accents: bool = False        # "ação" e "acao" são iguais
    ignore_punctuation: bool = True     # pontuação nas pontas das palavras não conta ("prazo," = "prazo")
    ignore_number_format: bool = False  # "1.000,00" = "1000" = "1,000.00"
    mark_level: str = MARK_WORD         # caractere, palavra, frase ou parágrafo (MARK_LEVELS)
    compare_bookmarks: bool = True      # o relatório lista as diferenças dos marcadores (bookmarks)

    def key(self) -> str:
        """Texto curto que identifica as opções (vazio = padrão, para manter o cache antigo)."""
        if self == DEFAULT_TEXT:
            return ""
        return "txt=" + "".join(str(int(v)) if isinstance(v, bool) else f":{v}"
                                for v in (getattr(self, f.name) for f in fields(self)))


DEFAULT_TEXT = TextOptions()
_NUMBER = re.compile(r"^[-+]?\(?[$€£R]*\$?\d[\d.,\s]*\d?%?\)?$")


def number_key(word: str) -> str:
    """Forma única de um número: sem separador de milhar e sem zeros decimais inúteis.

    O último "." ou "," seguido de 1 ou 2 algarismos é a vírgula decimal;
    os outros são separadores de milhar ("1.000,50" = "1,000.50" = "1000.5").
    """
    if not _NUMBER.match(word):
        return word
    digits = re.sub(r"[^\d.,]", "", word)
    sign = "-" if word.lstrip("($€£R").startswith("-") or word.startswith("(") else ""
    match = re.search(r"[.,](\d{1,2})$", digits)
    if match:
        whole, decimals = digits[:match.start()], match.group(1).rstrip("0")
    else:
        whole, decimals = digits, ""
    whole = re.sub(r"[.,]", "", whole).lstrip("0") or "0"
    suffix = "%" if word.rstrip(")").endswith("%") else ""
    return f"{sign}{whole}{'.' + decimals if decimals else ''}{suffix}"


def _norm(token, options: TextOptions) -> str:
    text = token.text if options.ignore_punctuation else (token.raw or token.text)
    text = fold(text, options.case_sensitive, options.ignore_accents)
    if options.ignore_number_format:
        text = number_key(text)
    return text


def _options(text: Optional[TextOptions], case_sensitive: bool, ignore_accents: bool) -> TextOptions:
    if text is not None:
        return text
    return TextOptions(case_sensitive=case_sensitive, ignore_accents=ignore_accents)


@dataclass(frozen=True)
class DiffMark:
    page: int
    rects: Tuple[Rect, ...]
    kind: str


@dataclass(frozen=True)
class _Word:
    page: int
    text: str
    rects: Tuple[Rect, ...]
    raw: str = ""          # texto original (para o relatório)


PageRange = Tuple[int, int]   # páginas [início, fim)


def _words(index: DocumentIndex, options: TextOptions,
           pages: Optional[PageRange] = None) -> Tuple[List[_Word], List[Tuple[int, int]]]:
    """Palavras do documento (ou do intervalo de páginas) e os intervalos [início, fim) de cada linha."""
    words: List[_Word] = []
    lines: List[Tuple[int, int]] = []
    first, last = pages if pages is not None else (0, len(index.pages))
    for page_no in range(max(first, 0), min(last, len(index.pages))):
        tokens = index.pages[page_no]
        start = len(words)
        last_line = None
        for token in tokens:
            if last_line is not None and token.line != last_line:
                lines.append((start, len(words)))
                start = len(words)
            last_line = token.line
            words.append(_Word(page_no, _norm(token, options), tuple(token.rects),
                               token.raw or token.text))
        if len(words) > start:
            lines.append((start, len(words)))
    return words, lines


def _marks(words: Sequence[_Word], start: int, end: int, kind: str) -> List[DiffMark]:
    """Agrupa palavras seguidas da mesma página em uma única marca."""
    marks: List[DiffMark] = []
    group: List[_Word] = []
    for w in words[start:end]:
        if group and w.page != group[0].page:
            marks.append(DiffMark(group[0].page, tuple(r for g in group for r in g.rects), kind))
            group = []
        group.append(w)
    if group:
        marks.append(DiffMark(group[0].page, tuple(r for g in group for r in g.rects), kind))
    return marks


SyncPoint = Tuple[int, float, int, float]   # (página a, y a, página b, y b)


def _line_at(words: Sequence[_Word], lines: Sequence[Tuple[int, int]], page: int, y: float) -> int:
    """Primeira linha que começa no ponto (página, y) ou depois dele."""
    for k, (start, _) in enumerate(lines):
        w = words[start]
        top = w.rects[0][1] if w.rects else 0.0
        if (w.page, top) >= (page, y - 0.5):
            return k
    return len(lines)


def _segments(wa, la, wb, lb, sync: Optional[Sequence[SyncPoint]]) -> List[Tuple[int, int, int, int]]:
    """Pedaços (linhas [i0, i1) do a, [j0, j1) do b) comparados separadamente."""
    cuts: List[Tuple[int, int]] = []
    last = (0, 0)
    for pa, ya, pb, yb in sorted(sync or ()):
        i, j = _line_at(wa, la, pa, ya), _line_at(wb, lb, pb, yb)
        if i < last[0] or j < last[1] or (i, j) == last:
            continue   # fora de ordem (ou repetido): ignora
        cuts.append((i, j))
        last = (i, j)
    bounds = [(0, 0)] + cuts + [(len(la), len(lb))]
    return [(i0, i1, j0, j1) for (i0, j0), (i1, j1) in zip(bounds, bounds[1:])]


def _changed_ranges(wa, la, wb, lb, sync: Optional[Sequence[SyncPoint]] = None):
    """Trechos de palavras diferentes (a0, a1, b0, b1), comparando linha por linha."""
    keys_a = [" ".join(w.text for w in wa[s:e]) for s, e in la]
    keys_b = [" ".join(w.text for w in wb[s:e]) for s, e in lb]
    for i0, i1, j0, j1 in _segments(wa, la, wb, lb, sync):
        matcher = SequenceMatcher(None, keys_a[i0:i1], keys_b[j0:j1], autojunk=False)
        for tag, x1, x2, y1, y2 in matcher.get_opcodes():
            if tag == "equal":
                continue
            x1, x2, y1, y2 = x1 + i0, x2 + i0, y1 + j0, y2 + j0
            a0 = la[x1][0] if x1 < len(la) else len(wa)
            a1 = la[x2 - 1][1] if x1 < x2 else a0
            b0 = lb[y1][0] if y1 < len(lb) else len(wb)
            b1 = lb[y2 - 1][1] if y1 < y2 else b0
            yield a0, a1, b0, b1


def diff_pair(
    ref: DocumentIndex,
    other: DocumentIndex,
    case_sensitive: bool = True,
    ignore_accents: bool = False,
    ref_pages: Optional[PageRange] = None,
    other_pages: Optional[PageRange] = None,
    sync: Optional[Sequence[SyncPoint]] = None,
    text: Optional[TextOptions] = None,
    tables=None,
) -> Tuple[List[DiffMark], List[DiffMark]]:
    """Diferenças entre dois documentos: (marcas na referência, marcas no outro).

    Com `ref_pages` / `other_pages`, compara só esses intervalos (comparação em lotes).
    Com `sync`, compara separadamente os pedaços entre os pontos alinhados pelo usuário.
    `text` (se dado) substitui `case_sensitive` e `ignore_accents`.
    `tables` (`tables.TableOptions`): no modo célula a célula, as tabelas são comparadas à parte.
    """
    options = _options(text, case_sensitive, ignore_accents)
    wa, la = _words(ref, options, ref_pages)
    wb, lb = _words(other, options, other_pages)
    ranges_a: List[WordRange] = []
    ranges_b: List[WordRange] = []
    for a0, a1, b0, b1 in _changed_ranges(wa, la, wb, lb, sync):
        _diff_words(wa, a0, a1, wb, b0, b1, ranges_a, ranges_b)
    level = options.mark_level
    if level == MARK_CHAR:
        marks_a, marks_b = _char_marks(wa, wb, ranges_a, ranges_b)
    else:
        if level in (MARK_SENTENCE, MARK_PARAGRAPH):
            ranges_a = _widen(ranges_a, _groups(wa, la, level))
            ranges_b = _widen(ranges_b, _groups(wb, lb, level))
        marks_a = [m for s, e, kind, _ in ranges_a for m in _marks(wa, s, e, kind)]
        marks_b = [m for s, e, kind, _ in ranges_b for m in _marks(wb, s, e, kind)]
    if tables is not None:
        from app.services.tables import table_changes

        for change in table_changes(ref, other, tables, options, ref_pages, other_pages):
            if change.rects_a:
                marks_a.append(DiffMark(change.page_a, change.rects_a, change.kind))
            if change.rects_b:
                marks_b.append(DiffMark(change.page_b, change.rects_b, change.kind))
    return marks_a, marks_b


# trecho de palavras marcado: (início, fim, tipo, início do trecho correspondente no outro PDF, se as
# palavras se correspondem uma a uma, ou -1)
WordRange = Tuple[int, int, str, int]


def _diff_words(wa, a0, a1, wb, b0, b1, ranges_a: List[WordRange], ranges_b: List[WordRange]) -> None:
    if a0 == a1:
        ranges_b.append((b0, b1, ADDED, -1))
        return
    if b0 == b1:
        ranges_a.append((a0, a1, REMOVED, -1))
        return
    if (a1 - a0) * (b1 - b0) > MAX_WORD_PAIRS:
        ranges_a.append((a0, a1, CHANGED, -1))
        ranges_b.append((b0, b1, CHANGED, -1))
        return
    ta = [w.text for w in wa[a0:a1]]
    tb = [w.text for w in wb[b0:b1]]
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace":
            same = i2 - i1 == j2 - j1       # palavra por palavra: guarda onde começa a correspondente
            ranges_a.append((a0 + i1, a0 + i2, CHANGED, b0 + j1 if same else -1))
            ranges_b.append((b0 + j1, b0 + j2, CHANGED, a0 + i1 if same else -1))
        elif tag == "delete":
            ranges_a.append((a0 + i1, a0 + i2, REMOVED, -1))
        else:
            ranges_b.append((b0 + j1, b0 + j2, ADDED, -1))


_SENTENCE_END = re.compile(r"[.!?;…][\"'”’)\]]*$")


def _groups(words: Sequence[_Word], lines: Sequence[Tuple[int, int]], level: str) -> List[Tuple[int, int]]:
    """Frases ou parágrafos, como intervalos [início, fim) de palavras."""
    if level == MARK_SENTENCE:
        out, start = [], 0
        for k, w in enumerate(words):
            if _SENTENCE_END.search(w.raw or w.text):
                out.append((start, k + 1))
                start = k + 1
        if start < len(words):
            out.append((start, len(words)))
        return out
    from app.services.content_align import Line, paragraphs   # evita import circular

    objs = []
    for s, e in lines:
        rects = [r for w in words[s:e] for r in w.rects] or [(0.0, 0.0, 0.0, 0.0)]
        top, bottom = min(r[1] for r in rects), max(r[3] for r in rects)
        objs.append(Line(words[s].page, top, " ".join(w.text for w in words[s:e]), bottom, top,
                         min(r[0] for r in rects), max(r[2] for r in rects),
                         " ".join(w.raw or w.text for w in words[s:e])))
    return [(lines[p.first][0], lines[p.last - 1][1]) for p in paragraphs(objs)]


def _widen(ranges: Sequence[WordRange], groups: Sequence[Tuple[int, int]]) -> List[WordRange]:
    """Cada frase/parágrafo com alguma diferença é marcado inteiro (alterado, se houver mais de um tipo)."""
    kinds: Dict[int, set] = {}
    starts = [g[0] for g in groups]
    import bisect

    for s, e, kind, _ in ranges:
        first = max(bisect.bisect_right(starts, s) - 1, 0)
        last = max(bisect.bisect_right(starts, max(e - 1, s)) - 1, 0)
        for g in range(first, last + 1):
            kinds.setdefault(g, set()).add(kind)
    return [(groups[g][0], groups[g][1], next(iter(k)) if len(k) == 1 else CHANGED, -1)
            for g, k in sorted(kinds.items())]


def _char_marks(wa, wb, ranges_a: Sequence[WordRange], ranges_b: Sequence[WordRange]):
    """Marcação por caractere: numa palavra trocada por outra, só a parte diferente é destacada.

    A posição dos caracteres é estimada pela largura da palavra (o PDF só dá a
    caixa da palavra inteira).
    """
    def side(words, others, ranges) -> List[DiffMark]:
        out: List[DiffMark] = []
        for s, e, kind, other in ranges:
            if other < 0:
                out.extend(_marks(words, s, e, kind))
                continue
            for k in range(e - s):
                word = words[s + k]
                if len(word.rects) != 1 or not word.text:
                    out.extend(_marks(words, s + k, s + k + 1, kind))
                    continue
                x0, y0, x1, y1 = word.rects[0]
                width = (x1 - x0) / len(word.text)
                ops = SequenceMatcher(None, word.text, others[other + k].text, autojunk=False).get_opcodes()
                rects = [(x0 + i1 * width, y0, x0 + i2 * width, y1)
                         for tag, i1, i2, _, _ in ops if tag in ("replace", "delete") and i2 > i1]
                if not rects:     # só caracteres incluídos no outro: marca a posição com uma barra fina
                    pos = next((i1 for tag, i1, _, _, _ in ops if tag == "insert"), len(word.text))
                    rects = [(x0 + pos * width - 1.0, y0, x0 + pos * width + 1.0, y1)]
                out.append(DiffMark(word.page, tuple(rects), kind))
        return out

    return side(wa, wb, ranges_a), side(wb, wa, ranges_b)


def diff_documents(indexes: Sequence[DocumentIndex], **options) -> List[List[DiffMark]]:
    """Compara cada documento com o primeiro. Devolve as marcas de cada um, em ordem de leitura."""
    if len(indexes) < 2:
        return [[] for _ in indexes]
    pairs = [diff_pair(indexes[0], indexes[i], **options) for i in range(1, len(indexes))]
    return merge_pairs(pairs)


def reading_order(mark: DiffMark) -> tuple:
    return (mark.page, mark.rects[0][1], mark.rects[0][0]) if mark.rects else (mark.page, 0, 0)


def merge_pairs(pairs: Sequence[Tuple[Sequence[DiffMark], Sequence[DiffMark]]]) -> List[List[DiffMark]]:
    """Junta os resultados de cada par (referência, outro) em uma lista de marcas por documento.

    Uma palavra da referência marcada em vários pares aparece uma vez só.
    """
    result: List[List[DiffMark]] = [[] for _ in range(len(pairs) + 1)]
    ref_marks: Dict[Tuple[int, Tuple[Rect, ...]], DiffMark] = {}
    for i, (marks_ref, marks_other) in enumerate(pairs, start=1):
        for mark in marks_ref:
            ref_marks.setdefault((mark.page, mark.rects), mark)
        result[i] = sorted(marks_other, key=reading_order)
    result[0] = sorted(ref_marks.values(), key=reading_order)
    return result


def merge_results(documents: int, pairs: Sequence[Tuple[int, int]],
                  results: Sequence[Tuple[Sequence[DiffMark], Sequence[DiffMark]]]) -> List[List[DiffMark]]:
    """Junta resultados de pares quaisquer (a, b) em marcas por documento.

    Cada documento que aparece como "b" (o comparado) mostra as marcas que recebeu
    nesse papel. Um documento que só aparece como "a" (a base: a referência, ou o
    primeiro da cadeia) mostra o que foi removido ou alterado nele, sem repetições.
    """
    as_other: Dict[int, List[DiffMark]] = {}
    as_base: Dict[int, Dict[Tuple[int, Tuple[Rect, ...]], DiffMark]] = {}
    for (a, b), (marks_a, marks_b) in zip(pairs, results):
        as_other.setdefault(b, []).extend(marks_b)
        base = as_base.setdefault(a, {})
        for mark in marks_a:
            base.setdefault((mark.page, mark.rects), mark)
    out: List[List[DiffMark]] = []
    for doc in range(documents):
        marks = as_other[doc] if doc in as_other else list(as_base.get(doc, {}).values())
        out.append(sorted(marks, key=reading_order))
    return out


@dataclass(frozen=True)
class ReportEntry:
    """Uma mudança, para o relatório: o texto na base (a) e no PDF comparado (b)."""

    kind: str
    page_a: Optional[int]   # página onde está (ou estaria) o trecho no PDF a
    text_a: str
    page_b: Optional[int]
    text_b: str


def _text(words: Sequence[_Word], start: int, end: int, limit: int = 400) -> str:
    text = " ".join(w.raw or w.text for w in words[start:end])
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _page_at(words: Sequence[_Word], start: int, end: int) -> Optional[int]:
    if start < end:
        return words[start].page
    if start < len(words):
        return words[start].page
    return words[-1].page if words else None


def report_entries(ref: DocumentIndex, other: DocumentIndex, case_sensitive: bool = True,
                   ignore_accents: bool = False, sync: Optional[Sequence[SyncPoint]] = None,
                   text: Optional[TextOptions] = None, tables=None) -> List[ReportEntry]:
    """Lista legível das mudanças entre dois documentos inteiros (mesmo método de diff_pair)."""
    options = _options(text, case_sensitive, ignore_accents)
    wa, la = _words(ref, options)
    wb, lb = _words(other, options)
    entries: List[ReportEntry] = []
    for a0, a1, b0, b1 in _changed_ranges(wa, la, wb, lb, sync):
        if a0 == a1 or b0 == b1 or (a1 - a0) * (b1 - b0) > MAX_WORD_PAIRS:
            kind = ADDED if a0 == a1 else REMOVED if b0 == b1 else CHANGED
            entries.append(ReportEntry(kind, _page_at(wa, a0, a1), _text(wa, a0, a1),
                                       _page_at(wb, b0, b1), _text(wb, b0, b1)))
            continue
        ta = [w.text for w in wa[a0:a1]]
        tb = [w.text for w in wb[b0:b1]]
        for op, x1, x2, y1, y2 in SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
            if op == "equal":
                continue
            kind = {"replace": CHANGED, "delete": REMOVED, "insert": ADDED}[op]
            entries.append(ReportEntry(kind, _page_at(wa, a0 + x1, a0 + x2), _text(wa, a0 + x1, a0 + x2),
                                       _page_at(wb, b0 + y1, b0 + y2), _text(wb, b0 + y1, b0 + y2)))
    if tables is not None:
        from app.services.tables import table_changes

        changes = table_changes(ref, other, tables, options)
        entries += [ReportEntry(c.kind, c.page_a, c.text_a, c.page_b, c.text_b) for c in changes]
    return entries


def count_by_kind(marks: Sequence[DiffMark]) -> Dict[str, int]:
    counts = {ADDED: 0, REMOVED: 0, CHANGED: 0}
    for mark in marks:
        counts[mark.kind] += 1
    return counts
