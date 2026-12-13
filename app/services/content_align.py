"""Alinhamento por conteúdo: quais parágrafos, linhas e páginas de um PDF correspondem às de outro.

1. O texto de cada PDF é dividido em parágrafos (pelo espaço entre as linhas,
   recuo, fim de frase e marcadores de lista). Um parágrafo cortado por uma
   quebra de página é juntado de novo.
2. Cada parágrafo do a recebe uma nota de semelhança (palavra a palavra, na
   ordem) com os parágrafos do b. Pares com nota a partir do limite
   (`threshold`, 70% por padrão) são candidatos. Parágrafos curtos (títulos)
   só valem se forem iguais.
3. Dos candidatos, fica a maior cadeia que segue a ordem nos dois PDFs (pesada
   pela nota e pelo tamanho): são os parágrafos "em ordem". Entre dois deles,
   o que sobrou é pareado em ordem com um limite menor, aceitando também um
   parágrafo dividido em dois (1:2) ou dois juntados em um (2:1).
4. Candidatos que ficaram fora da cadeia porque estão fora de ordem são
   parágrafos movidos (`Move`), se forem inconfundíveis: cada um só se parece
   com o outro.
5. Dentro de cada par em ordem, as linhas são comparadas; o início do par e as
   linhas iguais viram "âncoras" (página e altura no a, página e altura no b)
   para a rolagem contínua, e votos de páginas para a visão lado a lado.
6. Cada página do a fica com a página do b com mais votos, mantendo a ordem;
   as páginas que sobraram são pareadas pela semelhança das palavras; o que
   ainda sobrar é página incluída (só no b) ou removida (só no a).

O usuário pode fixar pares de páginas à mão (`manual`); eles têm prioridade.
Todos os limites acima ficam em `AlignOptions` (padrões = comportamento da v0.5.0).
Sem dependência de interface gráfica.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field, replace
from difflib import SequenceMatcher
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from app.services.text_index import DocumentIndex, fold

PagePair = Tuple[Optional[int], Optional[int]]     # (página no a, página no b); None = sem correspondente
Anchor = Tuple[int, float, int, float]             # (página a, y a, página b, y b) de uma linha igual
Row = Tuple[Optional[int], ...]                    # página de cada PDF em uma linha da visualização


@dataclass(frozen=True)
class Line:
    page: int
    y: float       # topo da linha (pontos, página sem rotação)
    key: str
    bottom: float = 0.0
    cut: float = 0.0   # onde um espaço pode entrar acima desta linha sem cortar a anterior
    left: float = 0.0
    right: float = 0.0
    text: str = ""     # texto como está no PDF, com pontuação


def document_lines(index: DocumentIndex) -> List[Line]:
    lines: List[Line] = []
    for page_no, tokens in enumerate(index.pages):
        groups: List[list] = []        # [palavras, textos, topo, base, esquerda, direita]
        current: Optional[int] = None
        for token in tokens:
            top = min((r[1] for r in token.rects), default=0.0)
            bottom = max((r[3] for r in token.rects), default=top)
            left = min((r[0] for r in token.rects), default=0.0)
            right = max((r[2] for r in token.rects), default=left)
            if token.line != current or not groups:
                groups.append([[], [], top, bottom, left, right])
                current = token.line
            group = groups[-1]
            group[0].append(fold(token.text, False, True))
            group[1].append(token.raw or token.text)
            group[2], group[3] = min(group[2], top), max(group[3], bottom)
            group[4], group[5] = min(group[4], left), max(group[5], right)
        previous_bottom: Optional[float] = None
        for words, raw, top, bottom, left, right in groups:
            if previous_bottom is not None and previous_bottom <= top:
                cut = (previous_bottom + top) / 2        # no meio do espaço entre as linhas
            else:
                cut = max(top - 2.0, 0.0)
            lines.append(Line(page_no, top, " ".join(words), bottom, cut, left, right, " ".join(raw)))
            previous_bottom = bottom if previous_bottom is None else max(previous_bottom, bottom)
    return lines


# --- parágrafos -----------------------------------------------------------------------------------
@dataclass(frozen=True)
class Paragraph:
    first: int                  # índice da primeira linha (em document_lines)
    last: int                   # índice depois da última linha
    words: Tuple[str, ...]


MAX_PARAGRAPH_LINES = 40        # parágrafos maiores são divididos (texto corrido sem espaçamento)
_SENTENCE_END = re.compile(r"[.!?:;…][\"'”’)\]]*$")
_LIST_ITEM = re.compile(r"^(?:[-–—•·▪◦*]|\(?(?:\d{1,3}|[a-zA-Z]|[ivxlcIVXLC]{1,6})[).º°]"
                        r"|\d{1,3}(?:\.\d{1,3})+\.?)\s")


def _quantile(values: Sequence[float], q: float, default: float) -> float:
    ordered = sorted(values)
    return ordered[min(int(len(ordered) * q), len(ordered) - 1)] if ordered else default


def paragraphs(lines: Sequence[Line], max_lines: Optional[int] = None,
               options: Optional["AlignOptions"] = None) -> List[Paragraph]:
    """Divide as linhas em parágrafos.

    Começa um parágrafo novo quando o espaço até a linha anterior é bem maior
    que o espaço normal entre linhas, quando o texto "sobe" (outra coluna), ou
    quando a linha anterior termina uma frase e esta tem recuo, é item de lista
    ou a anterior ficou curta (última linha de um parágrafo justificado). Na
    troca de página, o parágrafo continua se a linha anterior não terminou uma frase.

    Cada sinal pode ser desligado em `options` (Configurações › Alinhamento).
    """
    if not lines:
        return []
    o = options or DEFAULT_OPTIONS
    if max_lines is None:
        max_lines = o.max_paragraph_lines
    height = _quantile([l.bottom - l.y for l in lines if l.bottom > l.y], 0.5, 10.0)
    gaps = [max(b.y - a.bottom, 0.0) for a, b in zip(lines, lines[1:]) if a.page == b.page and b.y >= a.y]
    limit = max(0.5 * height, _quantile(gaps, 0.25, 0.0) + 0.35 * height)
    left_edge: Dict[int, float] = {}
    right_edge: Dict[int, float] = {}
    per_page: Counter = Counter(line.page for line in lines)
    for line in lines:
        left_edge[line.page] = min(left_edge.get(line.page, line.left), line.left)
        right_edge[line.page] = max(right_edge.get(line.page, line.right), line.right)

    def full(line: Line) -> bool:
        width = right_edge[line.page] - left_edge[line.page]
        return line.right >= right_edge[line.page] - 0.15 * width

    starts = [0]
    for k in range(1, len(lines)):
        prev, cur = lines[k - 1], lines[k]
        ended = bool(_SENTENCE_END.search(prev.text.rstrip()))
        if cur.page != prev.page:
            # continua na página seguinte: frase sem fim e (minúscula, ou página cheia até a última linha)
            continues = cur.text[:1].islower() or (per_page[prev.page] >= 5 and full(prev)
                                                    and not _LIST_ITEM.match(cur.text))
            new = ended or not continues or not o.join_pages
        elif cur.y < prev.y - 0.5 * height:              # o texto "sobe": outra coluna
            new = True
        elif o.split_spacing and cur.y - prev.bottom > limit:
            new = True
        else:
            short = o.split_short_line and not full(prev)
            indent = o.split_indent and cur.left > prev.left + 0.8 * height
            item = o.split_list_items and bool(_LIST_ITEM.match(cur.text))
            new = (ended or not o.require_sentence_end) and (short or indent or item)
        if new or k - starts[-1] >= max_lines:
            starts.append(k)
    out = []
    for s, e in zip(starts, starts[1:] + [len(lines)]):
        out.append(Paragraph(s, e, tuple(w for line in lines[s:e] for w in line.key.split())))
    return out


# --- semelhança entre parágrafos ------------------------------------------------------------------
DEFAULT_THRESHOLD = 0.70        # nota mínima (0..1) para dois parágrafos serem o mesmo
GAP_FACTOR = 0.5                # entre parágrafos já pareados, em ordem, basta metade da nota
SHORT_WORDS = 4                 # parágrafos com menos palavras (títulos) só casam se forem iguais
MIN_MOVED_WORDS = 6             # parágrafos menores não são marcados como movidos
CANDIDATES = 8                  # melhores candidatos guardados por parágrafo
MAX_REPEATS = 50                # parágrafo igual repetido mais vezes que isso não vira candidato
GAP_CELLS = 1_600               # trechos maiores entre parágrafos pareados: comparação por linhas
MAX_LEFTOVER_CELLS = 40_000     # páginas que sobraram (a x b) acima disso: pareadas só pela ordem
MIN_THRESHOLD = 0.3

# unidade do alinhamento: o que é comparado com o quê
UNIT_PAGE = "page"              # páginas inteiras, pela semelhança das palavras
UNIT_PARAGRAPH = "paragraph"    # parágrafos (padrão)
UNIT_SENTENCE = "sentence"      # frases
UNIT_LINE = "line"              # linhas
UNITS = (UNIT_PAGE, UNIT_PARAGRAPH, UNIT_SENTENCE, UNIT_LINE)


@dataclass(frozen=True)
class AlignOptions:
    """Opções do alinhamento por conteúdo. Os padrões são o comportamento da v0.5.0.

    Os três últimos campos são limites de desempenho (trechos grandes demais são
    tratados de forma mais simples, para não travar com documentos longos).
    """

    threshold: float = DEFAULT_THRESHOLD        # nota mínima (0..1) para dois parágrafos serem o mesmo
    unit: str = UNIT_PARAGRAPH                  # página, parágrafo, frase ou linha (UNITS)
    gap_factor: float = GAP_FACTOR              # fração da nota usada entre parágrafos já pareados
    short_words: int = SHORT_WORDS              # abaixo disso (títulos) só casa se for igual
    min_moved_words: int = MIN_MOVED_WORDS      # tamanho mínimo de um parágrafo movido
    max_repeats: int = MAX_REPEATS              # texto igual repetido mais que isso não vira candidato
    max_paragraph_lines: int = MAX_PARAGRAPH_LINES
    candidates: int = CANDIDATES
    gap_cells: int = GAP_CELLS
    max_leftover_cells: int = MAX_LEFTOVER_CELLS
    # funções que podem ser desligadas
    allow_split_merge: bool = True              # parágrafo dividido em dois / dois juntados em um (1:2, 2:1)
    detect_moves: bool = True                   # marcar parágrafos que mudaram de lugar
    # sinais usados para separar parágrafos
    split_spacing: bool = True                  # espaço entre linhas maior que o normal
    split_indent: bool = True                   # recuo na primeira linha
    split_short_line: bool = True               # linha anterior curta (fim de parágrafo justificado)
    split_list_items: bool = True               # item de lista (a), 1., •…)
    require_sentence_end: bool = True           # recuo/linha curta/item só separam depois de um fim de frase
    join_pages: bool = True                     # juntar o parágrafo cortado pela quebra de página
    use_bookmarks: bool = False                 # marcadores de mesmo título viram pontos de alinhamento

    def normalized(self) -> "AlignOptions":
        """Valores dentro dos limites aceitos (configurações antigas ou editadas à mão)."""
        return replace(
            self,
            threshold=min(max(float(self.threshold), MIN_THRESHOLD), 1.0),
            unit=self.unit if self.unit in UNITS else UNIT_PARAGRAPH,
            gap_factor=min(max(float(self.gap_factor), 0.0), 1.0),
            short_words=max(int(self.short_words), 1),
            min_moved_words=max(int(self.min_moved_words), 1),
            max_repeats=max(int(self.max_repeats), 1),
            max_paragraph_lines=max(int(self.max_paragraph_lines), 1),
            candidates=max(int(self.candidates), 1),
            gap_cells=max(int(self.gap_cells), 1),
            max_leftover_cells=max(int(self.max_leftover_cells), 1),
            **{name: bool(getattr(self, name)) for name in BOOL_OPTIONS},
        )

    def key(self) -> str:
        """Identifica as opções (entra na chave do cache: opção nova = alinhamento novo)."""
        data = json.dumps(asdict(self.normalized()), sort_keys=True)
        return hashlib.sha1(data.encode()).hexdigest()[:16]


DEFAULT_OPTIONS = AlignOptions()
BOOL_OPTIONS = ("allow_split_merge", "detect_moves", "split_spacing", "split_indent", "split_short_line",
                "split_list_items", "require_sentence_end", "join_pages", "use_bookmarks")


def similarity(a: Sequence[str], b: Sequence[str]) -> float:
    """Nota de 0 a 1: proporção das palavras que aparecem nos dois textos, na mesma ordem."""
    if not a or not b:
        return 0.0
    if tuple(a) == tuple(b):
        return 1.0
    return SequenceMatcher(None, list(a), list(b), autojunk=False).ratio()


def _bound(x: Counter, y: Counter, nx: int, ny: int) -> float:
    """Limite superior rápido da nota (mesmas palavras, sem olhar a ordem)."""
    return 2 * sum((x & y).values()) / (nx + ny) if nx + ny else 0.0


def _candidates(pa: Sequence[Paragraph], pb: Sequence[Paragraph], threshold: float,
                options: AlignOptions = DEFAULT_OPTIONS) -> List[Tuple[int, int, float]]:
    """Pares (i, j, nota) de parágrafos com nota a partir do limite.

    Só são comparados parágrafos que compartilham palavras pouco frequentes
    (índice invertido), e só os que passam pelos limites rápidos de tamanho e de
    palavras em comum têm a nota calculada.
    """
    exact: Dict[Tuple[str, ...], List[int]] = defaultdict(list)
    bags = [Counter(p.words) for p in pb]
    frequency = Counter(w for bag in bags for w in bag)
    common = max(20, len(pb) // 20)
    postings: Dict[str, List[int]] = defaultdict(list)
    for j, p in enumerate(pb):
        if not p.words:
            continue
        exact[p.words].append(j)
        if len(p.words) < options.short_words:
            continue
        for w in bags[j]:
            if frequency[w] <= common:
                postings[w].append(j)
    out: List[Tuple[int, int, float]] = []
    for i, p in enumerate(pa):
        n = len(p.words)
        if n == 0:
            continue
        same = exact.get(p.words, ())
        if len(same) <= options.max_repeats:      # iguais (texto padrão muito repetido fica para a ordem)
            out += [(i, j, 1.0) for j in same]
        if n < options.short_words:
            continue
        bag = Counter(p.words)
        shared: Counter = Counter()
        for w in bag:
            for j in postings.get(w, ()):
                shared[j] += 1
        found = []
        for j, _ in shared.most_common(options.candidates * 4):
            if j in same:
                continue
            m = len(pb[j].words)
            if 2 * min(n, m) / (n + m) < threshold or _bound(bag, bags[j], n, m) < threshold:
                continue
            score = similarity(p.words, pb[j].words)
            if score >= threshold:
                found.append((score, j))
        found.sort(reverse=True)
        out += [(i, j, score) for score, j in found[:options.candidates]]
    return out


Span = Tuple[int, int, int, int]   # parágrafos [i0, i1) do a pareados com [j0, j1) do b


def sentences(lines: Sequence[Line], options: Optional[AlignOptions] = None) -> List[Paragraph]:
    """Divide cada parágrafo em frases (fim de frase em qualquer ponto da linha).

    Uma frase vai da linha onde começa até a linha onde termina; duas frases
    na mesma linha compartilham essa linha.
    """
    out: List[Paragraph] = []
    for p in paragraphs(lines, options=options):
        words: List[str] = []
        first = p.first
        for k in range(p.first, p.last):
            keys, raws = lines[k].key.split(), lines[k].text.split()
            if len(keys) != len(raws):          # não dá para saber onde a frase termina: linha inteira
                raws = [""] * (len(keys) - 1) + [lines[k].text]
            for key, raw in zip(keys, raws):
                if not words:
                    first = k
                words.append(key)
                if _SENTENCE_END.search(raw):
                    out.append(Paragraph(first, k + 1, tuple(words)))
                    words = []
        if words:
            out.append(Paragraph(first, p.last, tuple(words)))
    return out


def units(lines: Sequence[Line], options: Optional[AlignOptions] = None) -> List[Paragraph]:
    """Unidades do alinhamento (parágrafos, frases ou linhas; ver `AlignOptions.unit`)."""
    o = options or DEFAULT_OPTIONS
    if o.unit == UNIT_LINE:
        return [Paragraph(k, k + 1, tuple(line.key.split())) for k, line in enumerate(lines)]
    if o.unit == UNIT_SENTENCE:
        return sentences(lines, o)
    return paragraphs(lines, options=o)


def _words_of(ps: Sequence[Paragraph], start: int, end: int) -> Tuple[str, ...]:
    return tuple(w for p in ps[start:end] for w in p.words)


def _gap_spans(pa, pb, i0: int, i1: int, j0: int, j1: int, low: float,
               max_cells: int = GAP_CELLS, split_merge: bool = True) -> Optional[List[Span]]:
    """Pareia em ordem os parágrafos que sobraram entre dois pares (1:1, 1:2 ou 2:1).

    Devolve None se o trecho for grande demais (aí a comparação é feita por linhas).
    """
    n, m = i1 - i0, j1 - j0
    if n <= 0 or m <= 0:
        return []
    if n * m > max_cells:
        return None
    memo: Dict[Span, float] = {}

    def gain(a0: int, a1: int, b0: int, b1: int) -> float:
        key = (a0, a1, b0, b1)
        if key not in memo:
            wa, wb = _words_of(pa, a0, a1), _words_of(pb, b0, b1)
            value = 0.0
            if wa and wb and 2 * min(len(wa), len(wb)) / (len(wa) + len(wb)) >= low \
                    and _bound(Counter(wa), Counter(wb), len(wa), len(wb)) >= low:
                score = similarity(wa, wb)
                if score >= low:
                    value = score * (len(wa) + len(wb)) / 2
            memo[key] = value
        return memo[key]

    moves = ((1, 1), (1, 2), (2, 1)) if split_merge else ((1, 1),)
    best = [[0.0] * (m + 2) for _ in range(n + 2)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            value = max(best[i + 1][j], best[i][j + 1])
            for di, dj in moves:
                if i + di <= n and j + dj <= m:
                    g = gain(i0 + i, i0 + i + di, j0 + j, j0 + j + dj)
                    if g > 0:
                        value = max(value, g + best[i + di][j + dj])
            best[i][j] = value
    out: List[Span] = []
    i = j = 0
    while i < n and j < m:
        for di, dj in moves:
            if i + di <= n and j + dj <= m:
                g = gain(i0 + i, i0 + i + di, j0 + j, j0 + j + dj)
                if g > 0 and abs(best[i][j] - (g + best[i + di][j + dj])) < 1e-9:
                    out.append((i0 + i, i0 + i + di, j0 + j, j0 + j + dj))
                    i, j = i + di, j + dj
                    break
        else:
            if abs(best[i][j] - best[i + 1][j]) < 1e-9:
                i += 1
            else:
                j += 1
    return out


def _absorb(spans: List[Span], pa, pb, free_a: Set[int], free_b: Set[int]) -> List[Span]:
    """Junta a um par o parágrafo vizinho que sobrou, se a nota melhorar (parágrafo dividido)."""
    out = []
    for i0, i1, j0, j1 in spans:
        score = similarity(_words_of(pa, i0, i1), _words_of(pb, j0, j1))
        for side in ("b", "a"):
            k = j1 if side == "b" else i1
            if k not in (free_b if side == "b" else free_a):
                continue
            wider = (i0, i1, j0, j1 + 1) if side == "b" else (i0, i1 + 1, j0, j1)
            new = similarity(_words_of(pa, wider[0], wider[1]), _words_of(pb, wider[2], wider[3]))
            if new > score + 0.02:
                (free_b if side == "b" else free_a).discard(k)
                i0, i1, j0, j1 = wider
                score = new
        out.append((i0, i1, j0, j1))
    return out


@dataclass(frozen=True)
class Move:
    """Parágrafo que mudou de lugar: está em `a` no PDF a e em `b` no PDF b.

    `a_target`: onde ele estaria no a, seguindo a ordem do b (é ali que aparece
    o espaço do conteúdo que o b tem a mais); `b_target`: o mesmo no b.
    """

    a: Tuple[int, float, int, float]       # (pág. início, y, pág. fim, y)
    b: Tuple[int, float, int, float]
    a_target: Tuple[int, float]
    b_target: Tuple[int, float]
    score: float
    text_a: str = ""
    text_b: str = ""


@dataclass
class PairMatch:
    """Resultado da comparação entre dois PDFs (a parte demorada; fica em memória)."""

    pages_a: int
    pages_b: int
    anchors: List[Anchor]
    votes: Dict[Tuple[int, int], int] = field(default_factory=dict)
    words_a: List[frozenset] = field(default_factory=list)   # palavras de cada página (pareamento das sobras)
    words_b: List[frozenset] = field(default_factory=list)
    moves: List[Move] = field(default_factory=list)
    paired: int = 0                                            # parágrafos do a pareados em ordem
    options: AlignOptions = DEFAULT_OPTIONS                    # opções usadas nesta comparação


def _page_words(lines: Sequence[Line], pages: int) -> List[frozenset]:
    words: List[set] = [set() for _ in range(pages)]
    for line in lines:
        if 0 <= line.page < pages:
            words[line.page].update(line.key.split())
    return [frozenset(w) for w in words]


def _link_lines(la: Sequence[Line], lb: Sequence[Line], a0: int, a1: int, b0: int, b1: int, paired: bool,
                anchors: Set[Anchor], votes: Dict[Tuple[int, int], int]) -> None:
    """Compara as linhas [a0, a1) do a com [b0, b1) do b: âncoras e votos de páginas.

    `paired`: as linhas são de parágrafos pareados; o início deles também é
    âncora e as linhas trocadas também votam (a página continua a mesma).
    """
    if a0 >= a1 or b0 >= b1:
        return
    if paired:
        anchors.add((la[a0].page, la[a0].cut, lb[b0].page, lb[b0].cut))
    matcher = SequenceMatcher(None, [l.key for l in la[a0:a1]], [l.key for l in lb[b0:b1]], autojunk=False)
    for tag, x1, x2, y1, y2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(x2 - x1):
                x, y = la[a0 + x1 + k], lb[b0 + y1 + k]
                # âncoras: início de cada trecho igual e primeira linha de cada página dentro dele
                if k == 0 or x.page != la[a0 + x1 + k - 1].page or y.page != lb[b0 + y1 + k - 1].page:
                    anchors.add((x.page, x.cut, y.page, y.cut))
                votes[(x.page, y.page)] = votes.get((x.page, y.page), 0) + 1
        elif tag == "replace" and paired:
            for x, y in _pair_changed_lines(la[a0 + x1:a0 + x2], lb[b0 + y1:b0 + y2]):
                key = (la[a0 + x1 + x].page, lb[b0 + y1 + y].page)
                votes[key] = votes.get(key, 0) + 1


def _pair_changed_lines(xs: Sequence[Line], ys: Sequence[Line], low: float = 0.5) -> List[Tuple[int, int]]:
    """Linhas alteradas que se correspondem (em ordem, pela semelhança das palavras)."""
    n, m = len(xs), len(ys)
    if n * m > 400:
        return list(zip(range(n), range(m)))
    score = [[similarity(x.key.split(), y.key.split()) for y in ys] for x in xs]
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            take = score[i][j] + best[i + 1][j + 1] if score[i][j] >= low else 0.0
            best[i][j] = max(take, best[i + 1][j], best[i][j + 1])
    out, i, j = [], 0, 0
    while i < n and j < m:
        if score[i][j] >= low and abs(best[i][j] - (score[i][j] + best[i + 1][j + 1])) < 1e-9:
            out.append((i, j))
            i, j = i + 1, j + 1
        elif abs(best[i][j] - best[i + 1][j]) < 1e-9:
            i += 1
        else:
            j += 1
    return out


def _span_lines(ps: Sequence[Paragraph], start: int, end: int) -> Tuple[int, int]:
    return (ps[start].first, ps[end - 1].last) if start < end else (0, 0)


def match_lines(a: DocumentIndex, b: DocumentIndex, threshold: Optional[float] = None,
                options: Optional[AlignOptions] = None) -> PairMatch:
    """Compara os dois PDFs por parágrafos (ver o início do módulo).

    `threshold`, se dado, substitui `options.threshold` (atalho usado nos testes).
    """
    options = options or DEFAULT_OPTIONS
    if threshold is not None:
        options = replace(options, threshold=threshold)
    options = options.normalized()
    threshold = options.threshold
    la, lb = document_lines(a), document_lines(b)
    if options.unit == UNIT_PAGE:
        return _match_pages(a, b, la, lb, options)
    pa, pb = units(la, options), units(lb, options)
    candidates = _candidates(pa, pb, threshold, options)
    weights = [(i, j, score * (len(pa[i].words) + len(pb[j].words)) / 2) for i, j, score in candidates]
    chain = _increasing_subset(weights)

    spans: List[Span] = []
    by_lines: List[Span] = []      # trechos grandes demais: comparados linha a linha
    last_i = last_j = 0
    for i, j in chain + [(len(pa), len(pb))]:
        gap = _gap_spans(pa, pb, last_i, i, last_j, j, threshold * options.gap_factor,
                         options.gap_cells, options.allow_split_merge)
        if gap is None:
            by_lines.append((last_i, i, last_j, j))
        else:
            spans += gap
        if i < len(pa):
            spans.append((i, i + 1, j, j + 1))
        last_i, last_j = i + 1, j + 1
    spans.sort()
    taken_a = {k for s in spans for k in range(s[0], s[1])} | {k for s in by_lines for k in range(s[0], s[1])}
    taken_b = {k for s in spans for k in range(s[2], s[3])} | {k for s in by_lines for k in range(s[2], s[3])}
    free_a, free_b = set(range(len(pa))) - taken_a, set(range(len(pb))) - taken_b
    if options.allow_split_merge:
        spans = _absorb(spans, pa, pb, free_a, free_b)

    anchors: Set[Anchor] = set()
    votes: Dict[Tuple[int, int], int] = {}
    for i0, i1, j0, j1 in spans:
        _link_lines(la, lb, *_span_lines(pa, i0, i1), *_span_lines(pb, j0, j1), True, anchors, votes)
    for i0, i1, j0, j1 in by_lines:
        _link_lines(la, lb, *_span_lines(pa, i0, i1), *_span_lines(pb, j0, j1), False, anchors, votes)

    moves = _find_moves(candidates, la, lb, pa, pb, spans, free_a, free_b, options.min_moved_words) \
        if options.detect_moves else []
    return PairMatch(a.page_count, b.page_count, sorted(anchors), votes,
                     _page_words(la, a.page_count), _page_words(lb, b.page_count), moves,
                     sum(i1 - i0 for i0, i1, _, _ in spans), options)


def _match_pages(a: DocumentIndex, b: DocumentIndex, la: Sequence[Line], lb: Sequence[Line],
                 options: AlignOptions) -> PairMatch:
    """Unidade "página": pareia as páginas inteiras, em ordem, pela semelhança das palavras."""
    match = PairMatch(a.page_count, b.page_count, [], {}, _page_words(la, a.page_count),
                      _page_words(lb, b.page_count), [], 0, options)
    anchors = []
    for pa, pb in _pair_leftovers(match, list(range(a.page_count)), list(range(b.page_count))):
        if pa is not None and pb is not None:
            match.votes[(pa, pb)] = 1
            anchors.append((pa, 0.0, pb, 0.0))      # topo das páginas pareadas lado a lado
    match.anchors = sorted(anchors)
    match.paired = len(anchors)
    return match


def _find_moves(candidates, la, lb, pa, pb, spans: Sequence[Span], free_a: Set[int], free_b: Set[int],
                min_words: int = MIN_MOVED_WORDS) -> List[Move]:
    """Candidatos que sobraram fora de ordem e são inconfundíveis (cada um só se parece com o outro)."""
    per_a = Counter(i for i, _, _ in candidates)
    per_b = Counter(j for _, j, _ in candidates)
    chosen = []
    for i, j, score in sorted(candidates, key=lambda c: -c[2] * (len(pa[c[0]].words) + len(pb[c[1]].words))):
        if i not in free_a or j not in free_b or per_a[i] != 1 or per_b[j] != 1:
            continue
        if min(len(pa[i].words), len(pb[j].words)) < min_words:
            continue
        free_a.discard(i)
        free_b.discard(j)
        chosen.append((i, j, score))

    def where(lines: Sequence[Line], ps: Sequence[Paragraph], k: int) -> Tuple[int, float, int, float]:
        first, last = lines[ps[k].first], lines[ps[k].last - 1]
        return (first.page, first.cut, last.page, last.bottom)

    def target(lines: Sequence[Line], ps: Sequence[Paragraph], k: Optional[int]) -> Tuple[int, float]:
        if k is None:
            end = lines[-1]
            return (end.page, end.bottom + 2.0)
        line = lines[ps[k].first]
        return (line.page, line.cut)

    def text(lines: Sequence[Line], p: Paragraph) -> str:
        return " ".join(l.text for l in lines[p.first:p.last])

    out = []
    for i, j, score in sorted(chosen):
        after_i = next((s for s in spans if s[0] > i), None)     # próximo par em ordem depois de i (no a)
        after_j = next((s for s in sorted(spans, key=lambda s: s[2]) if s[2] > j), None)
        out.append(Move(where(la, pa, i), where(lb, pb, j),
                        target(la, pa, after_j[0] if after_j else None),
                        target(lb, pb, after_i[2] if after_i else None),
                        round(score, 4), text(la, pa[i]), text(lb, pb[j])))
    return out


def _similarity(x: frozenset, y: frozenset) -> float:
    if not x or not y:
        return 0.0
    return len(x & y) / len(x | y)


def _pair_leftovers(match: PairMatch, left_a: List[int], left_b: List[int]) -> List[PagePair]:
    """Pareia as páginas que sobraram entre duas âncoras, em ordem, pela semelhança.

    Cada par vale um pouco mesmo sem palavras em comum, então páginas sem texto
    ainda são pareadas na ordem (como antes de existir o alinhamento).
    """
    n, m = len(left_a), len(left_b)
    if n == 0 or m == 0 or n * m > match.options.max_leftover_cells or not (match.words_a and match.words_b):
        k = min(n, m)
        return [(left_a[i], left_b[i]) for i in range(k)] + [(p, None) for p in left_a[k:]] \
            + [(None, p) for p in left_b[k:]]
    bonus = 0.05
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            take = bonus + _similarity(match.words_a[left_a[i]], match.words_b[left_b[j]]) + score[i + 1][j + 1]
            score[i][j] = max(take, score[i + 1][j], score[i][j + 1])
    out: List[PagePair] = []
    i = j = 0
    while i < n and j < m:
        take = bonus + _similarity(match.words_a[left_a[i]], match.words_b[left_b[j]]) + score[i + 1][j + 1]
        if score[i][j] == take:
            out.append((left_a[i], left_b[j]))
            i += 1
            j += 1
        elif score[i][j] == score[i + 1][j]:
            out.append((left_a[i], None))
            i += 1
        else:
            out.append((None, left_b[j]))
            j += 1
    out += [(p, None) for p in left_a[i:]] + [(None, p) for p in left_b[j:]]
    return out


def _increasing_subset(candidates: Sequence[Tuple[int, int, float]]) -> List[Tuple[int, int]]:
    """Maior conjunto (por peso) de pares (pa, pb) com pa e pb crescentes. O(n log n)."""
    items = sorted(candidates)
    if not items:
        return []
    size = max(pb for _, pb, _ in items) + 2
    tree = [(0.0, -1)] * (size + 1)      # árvore de Fenwick: melhor (peso, item) com pb <= x

    def query(x: int) -> Tuple[float, int]:
        best = (0.0, -1)
        x += 1
        while x > 0:
            if tree[x][0] > best[0]:
                best = tree[x]
            x -= x & -x
        return best

    def update(x: int, value: Tuple[float, int]) -> None:
        x += 1
        while x <= size:
            if value[0] > tree[x][0]:
                tree[x] = value
            x += x & -x

    best_total, best_end = 0.0, -1
    prev = [-1] * len(items)
    k = 0
    while k < len(items):   # mesmo pa: consulta antes de atualizar (pa estritamente crescente)
        group = [g for g in range(k, len(items)) if items[g][0] == items[k][0]]
        results = []
        for g in group:
            _, pb, w = items[g]
            score, before = query(pb - 1)
            results.append((g, pb, score + w, before))
        for g, pb, total, before in results:
            prev[g] = before
            update(pb, (total, g))
            if total > best_total:
                best_total, best_end = total, g
        k = group[-1] + 1
    chosen = []
    while best_end >= 0:
        chosen.append((items[best_end][0], items[best_end][1]))
        best_end = prev[best_end]
    return chosen[::-1]


MANUAL_WEIGHT = 1e9
HINT_WEIGHT = 1e6     # pares sugeridos (marcadores): valem mais que os votos e menos que os do usuário


def align_pages(match: PairMatch, manual: Sequence[Tuple[int, int]] = (),
                hints: Sequence[Tuple[int, int]] = ()) -> List[PagePair]:
    """Sequência de pares de páginas (a, b), em ordem, cobrindo todas as páginas dos dois PDFs.

    `manual`: pares fixados pelo usuário; `hints`: pares sugeridos (ex.: marcadores de mesmo título).
    """
    best: Dict[int, Tuple[int, int]] = {}
    for (pa, pb), n in match.votes.items():
        if pa not in best or n > best[pa][1] or (n == best[pa][1] and abs(pb - pa) < abs(best[pa][0] - pa)):
            best[pa] = (pb, n)
    fixed_a = {pa for pa, _ in manual}
    fixed_b = {pb for _, pb in manual}
    candidates = [(pa, pb, float(n)) for pa, (pb, n) in best.items() if pa not in fixed_a and pb not in fixed_b]
    candidates += [(pa, pb, MANUAL_WEIGHT) for pa, pb in manual
                   if 0 <= pa < match.pages_a and 0 <= pb < match.pages_b]
    fixed = {pa for pa, _, w in candidates if w >= HINT_WEIGHT} | fixed_a
    fixed_b2 = {pb for _, pb, w in candidates if w >= HINT_WEIGHT} | fixed_b
    hinted = [(pa, pb, HINT_WEIGHT) for pa, pb in hints
              if 0 <= pa < match.pages_a and 0 <= pb < match.pages_b and pa not in fixed and pb not in fixed_b2]
    if hinted:
        taken_a, taken_b = {pa for pa, _, _ in hinted}, {pb for _, pb, _ in hinted}
        candidates = [c for c in candidates if c[2] >= HINT_WEIGHT or (c[0] not in taken_a and c[1] not in taken_b)]
        candidates += hinted
    matched = _increasing_subset(candidates)

    pairs: List[PagePair] = []
    last_a = last_b = -1
    for pa, pb in matched + [(match.pages_a, match.pages_b)]:
        pairs += _pair_leftovers(match, list(range(last_a + 1, pa)), list(range(last_b + 1, pb)))
        if pa < match.pages_a:
            pairs.append((pa, pb))
        last_a, last_b = pa, pb
    return pairs


def build_rows(page_counts: Sequence[int], primary: int, pairs: Dict[int, Sequence[PagePair]]) -> List[Row]:
    """Linhas da visualização alinhada: a página de cada PDF em cada posição.

    `pairs[i]` alinha o PDF principal (a) com o PDF i (b). As páginas incluídas
    em PDFs diferentes no mesmo ponto ficam lado a lado.
    """
    n = len(page_counts)
    ref_pages = page_counts[primary]
    matched: Dict[int, Dict[int, Optional[int]]] = {}      # PDF -> página do principal -> página
    inserted: Dict[int, Dict[int, List[int]]] = {}         # PDF -> antes da página do principal -> incluídas
    for doc in range(n):
        if doc == primary:
            continue
        m: Dict[int, Optional[int]] = {}
        ins: Dict[int, List[int]] = {}
        pending: List[int] = []
        for pa, pb in pairs.get(doc, []):
            if pa is None:
                pending.append(pb)
            else:
                ins[pa] = pending
                pending = []
                m[pa] = pb
        ins[ref_pages] = pending
        matched[doc], inserted[doc] = m, ins
    rows: List[Row] = []
    for r in range(ref_pages + 1):
        extra = max((len(inserted[d].get(r, [])) for d in inserted), default=0)
        for k in range(extra):
            row = [None] * n
            for d in inserted:
                block = inserted[d].get(r, [])
                if k < len(block):
                    row[d] = block[k]
            rows.append(tuple(row))
        if r < ref_pages:
            row = [None] * n
            row[primary] = r
            for d in matched:
                row[d] = matched[d].get(r)
            rows.append(tuple(row))
    return rows


def _consistent(x: Anchor, y: Anchor) -> bool:
    """Duas âncoras podem valer juntas: mesma ordem nos dois PDFs e pontos diferentes no a."""
    return ((x[0], x[1]) < (y[0], y[1])) == ((x[2], x[3]) < (y[2], y[3])) and (x[0], x[1]) != (y[0], y[1])


def combined_anchors(match: PairMatch, manual: Sequence[Anchor] = (), hints: Sequence[Anchor] = ()) -> List[Anchor]:
    """Âncoras automáticas mais as definidas pelo usuário ("Alinhar este trecho com…", seleções).

    As automáticas que ficariam fora de ordem em relação a uma manual são descartadas.
    `hints` (ex.: marcadores) ficam entre as duas: valem mais que as automáticas e
    são descartadas se ficarem fora de ordem em relação a uma manual.
    """
    hints = [h for h in hints if all(_consistent(h, m) for m in manual)]
    forced = list(manual) + hints
    keep = [a for a in match.anchors if all(_consistent(a, m) for m in forced)]
    return sorted(set(keep) | set(forced))


# trecho alinhado por seleção: início e fim no a, início e fim no b (cada ponto: página, y)
Block = Tuple[int, float, int, float, int, float, int, float]


def block_anchors(block: Sequence) -> List[Anchor]:
    """Um trecho alinhado vira duas âncoras forçadas: o início e o fim dele nos dois PDFs."""
    pa0, ya0, pa1, ya1, pb0, yb0, pb1, yb1 = block
    start, end = (pa0, ya0, pb0, yb0), (pa1, ya1, pb1, yb1)
    return [start, end] if _consistent(start, end) else [start]


def rows_key(rows: Sequence[Row]) -> str:
    return hashlib.sha1(repr(list(rows)).encode()).hexdigest()


GapEntry = Tuple[int, float, float, bool, bool]   # (página, y, altura em pontos, fixo, travado)
STORE_KEYS = ("pages", "gaps", "lines", "blocks")


class AlignmentStore:
    """Ajustes manuais de alinhamento, por par de PDFs (identificados pelo conteúdo).

    Guarda os pares de páginas fixados pelo usuário, os espaços da rolagem
    contínua (ajustados, removidos ou travados), as linhas e os trechos
    alinhados à mão. Reaparecem ao abrir os mesmos PDFs de novo.
    """

    def __init__(self, folder: Path | str) -> None:
        self.folder = Path(folder)
        self._cache: Dict[str, dict] = {}

    @staticmethod
    def key(fingerprint_a: str, fingerprint_b: str) -> str:
        return hashlib.sha256(f"{fingerprint_a}|{fingerprint_b}".encode()).hexdigest()

    def _load(self, key: str) -> dict:
        if key not in self._cache:
            try:
                data = json.loads((self.folder / f"{key}.json").read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    data = {}
            except (OSError, ValueError):
                data = {}
            self._cache[key] = data
        return self._cache[key]

    def _save(self, key: str) -> None:
        data = self._cache.get(key, {})
        path = self.folder / f"{key}.json"
        try:
            if not any(data.get(k) for k in STORE_KEYS):
                path.unlink(missing_ok=True)
                return
            self.folder.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data), encoding="utf-8")
            tmp.replace(path)
        except OSError:
            pass

    # pares de páginas fixados à mão
    def manual_pages(self, key: str) -> List[Tuple[int, int]]:
        try:
            return [(int(a), int(b)) for a, b in self._load(key).get("pages", [])]
        except (TypeError, ValueError):
            return []

    def fix_pages(self, key: str, page_a: int, page_b: int) -> None:
        """Fixa a página b com a página a. Remove os pares que ficariam fora de ordem."""
        kept = [(a, b) for a, b in self.manual_pages(key)
                if a != page_a and b != page_b and (a < page_a) == (b < page_b)]
        self._load(key)["pages"] = sorted(kept + [(page_a, page_b)])
        self._save(key)

    # espaços da rolagem contínua: (página, y, altura em pontos, fixo, travado)
    def manual_gaps(self, key: str) -> List[GapEntry]:
        out: List[GapEntry] = []
        for item in self._load(key).get("gaps", []):
            try:   # versões anteriores guardavam só (página, y, ajuste)
                p, y, h, *flags = item
                out.append((int(p), float(y), float(h), bool(flags[0]) if flags else False,
                            bool(flags[1]) if len(flags) > 1 else False))
            except (TypeError, ValueError):
                continue
        return out

    def gap_entry(self, key: str, page: int, y: float) -> Optional[GapEntry]:
        return next((g for g in self.manual_gaps(key) if g[0] == page and abs(g[1] - y) < 1.0), None)

    def set_gap(self, key: str, page: int, y: float, height: float,
                fixed: Optional[bool] = None, locked: Optional[bool] = None) -> None:
        """Ajuste (ou altura final, se fixo) do espaço em (página, y). None mantém o que já era."""
        current = self.gap_entry(key, page, y)
        fixed = (current[3] if current else False) if fixed is None else fixed
        locked = (current[4] if current else False) if locked is None else locked
        gaps = [g for g in self.manual_gaps(key) if not (g[0] == page and abs(g[1] - y) < 1.0)]
        if fixed or locked or abs(height) >= 0.5:
            gy = current[1] if current else round(y, 1)
            gaps.append((page, gy, round(height, 1), bool(fixed), bool(locked)))
        self._load(key)["gaps"] = [list(g) for g in sorted(gaps)]
        self._save(key)

    def remove_gap(self, key: str, page: int, y: float, locked: Optional[bool] = None) -> None:
        """O espaço fica com altura zero e o alinhamento não o recria logo abaixo."""
        self.set_gap(key, page, y, 0.0, fixed=True, locked=locked)

    def lock_gap(self, key: str, page: int, y: float, height: float, locked: bool = True) -> None:
        """Trava (ou destrava) o espaço com a altura que ele tem agora."""
        self.set_gap(key, page, y, height, fixed=True, locked=locked)

    def has_locked(self, key: str) -> bool:
        return any(g[4] for g in self.manual_gaps(key))

    def unlock_all(self, key: str) -> None:
        gaps = [(p, y, h, f, False) for p, y, h, f, _ in self.manual_gaps(key)]
        self._load(key)["gaps"] = [list(g) for g in gaps if g[3] or abs(g[2]) >= 0.5]
        self._save(key)

    # linhas alinhadas à mão na rolagem contínua: (página a, y a, página b, y b)
    def manual_lines(self, key: str) -> List[Anchor]:
        try:
            return [(int(a), float(ya), int(b), float(yb)) for a, ya, b, yb in self._load(key).get("lines", [])]
        except (TypeError, ValueError):
            return []

    def _drop_crossing(self, key: str, new: Sequence[Anchor]) -> None:
        """Tira as linhas e os trechos que ficariam fora de ordem em relação às novas âncoras."""
        data = self._load(key)
        data["lines"] = [list(l) for l in self.manual_lines(key) if all(_consistent(l, a) for a in new)]
        data["blocks"] = [list(b) for b in self.manual_blocks(key)
                          if all(_consistent(x, a) for x in block_anchors(b) for a in new)]

    def add_line(self, key: str, anchor: Anchor) -> None:
        pa, ya, pb, yb = anchor
        anchor = (pa, round(ya, 1), pb, round(yb, 1))
        self._drop_crossing(key, [anchor])
        self._load(key)["lines"] = [list(l) for l in sorted(self.manual_lines(key) + [anchor])]
        self._save(key)

    # trechos alinhados por seleção (ver Block)
    def manual_blocks(self, key: str) -> List[Block]:
        out: List[Block] = []
        for item in self._load(key).get("blocks", []):
            try:
                pa0, ya0, pa1, ya1, pb0, yb0, pb1, yb1 = item
            except (TypeError, ValueError):
                continue
            out.append((int(pa0), float(ya0), int(pa1), float(ya1), int(pb0), float(yb0), int(pb1), float(yb1)))
        return out

    def add_block(self, key: str, start_a: Tuple[int, float], end_a: Tuple[int, float],
                  start_b: Tuple[int, float], end_b: Tuple[int, float]) -> None:
        block = (start_a[0], round(start_a[1], 1), end_a[0], round(end_a[1], 1),
                 start_b[0], round(start_b[1], 1), end_b[0], round(end_b[1], 1))
        self._drop_crossing(key, block_anchors(block))
        self._load(key)["blocks"] = [list(b) for b in sorted(self.manual_blocks(key) + [block])]
        self._save(key)

    def remove_block(self, key: str, block: Sequence) -> None:
        target = tuple(block)
        self._load(key)["blocks"] = [list(b) for b in self.manual_blocks(key) if b != target]
        self._save(key)

    def forced_anchors(self, key: str) -> List[Anchor]:
        """Âncoras que o usuário definiu: linhas e início/fim dos trechos alinhados."""
        out = list(self.manual_lines(key))
        for block in self.manual_blocks(key):
            out += block_anchors(block)
        return sorted(set(out))

    def has_manual(self, key: str) -> bool:
        """Há ajustes que "Realinhar" desfaz (os espaços travados ficam)."""
        data = self._load(key)
        if any(data.get(k) for k in ("pages", "lines", "blocks")):
            return True
        return any(not g[4] for g in self.manual_gaps(key))

    def clear(self, key: str, keep_locked: bool = True) -> None:
        locked = [list(g) for g in self.manual_gaps(key) if g[4]] if keep_locked else []
        self._cache[key] = {"gaps": locked} if locked else {}
        self._save(key)
