"""Edição de páginas: extrair, excluir, girar, reordenar, inserir, separar e juntar.

Cada ação gera um **plano** (`Plan`): a lista de arquivos novos e, em cada um,
as páginas de origem na ordem final (com a rotação a aplicar). O plano pode ser
mostrado como prévia antes de gravar. Os PDFs originais nunca são alterados:
`write_plan` grava arquivos novos, sem sobrescrever nada que já exista.

Em vários PDFs alinhados, a ação é definida sobre a **referência** e levada aos
outros pelo alinhamento (`Mapping`): por exemplo, extrair o capítulo 3 da
referência extrai, de cada versão, as páginas que correspondem a ele, mesmo com
números diferentes. Os marcadores (bookmarks) das páginas mantidas são preservados.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import fitz

from app.i18n import tr

EXTRACT = "extract"
DELETE = "delete"
ROTATE = "rotate"
REORDER = "reorder"
INSERT = "insert"
SPLIT = "split"
MERGE = "merge"
ACTIONS = (EXTRACT, DELETE, ROTATE, REORDER, INSERT, SPLIT, MERGE)

SPLIT_RANGES = "ranges"         # "1-3; 4-10"
SPLIT_EVERY = "every"           # a cada N páginas
SPLIT_BOOKMARKS = "bookmarks"   # um arquivo por marcador de um nível

MERGE_SEQUENCE = "sequence"     # um PDF depois do outro
MERGE_INTERLEAVE = "interleave"  # página da referência, depois as correspondentes dos outros, e assim por diante


class EditError(ValueError):
    """Pedido inválido (páginas fora do PDF, nada a fazer…)."""


@dataclass(frozen=True)
class Source:
    """Uma página de origem: (documento, página, rotação extra em graus)."""

    doc: int              # índice na lista de documentos passada a write_plan
    page: int
    rotate: int = 0


@dataclass
class Output:
    name: str                                   # nome do arquivo (sem pasta)
    pages: List[Source] = field(default_factory=list)
    bookmarks_from: List[int] = field(default_factory=list)   # documentos cujos marcadores são levados


Plan = List[Output]


# --- páginas no texto ------------------------------------------------------------------------------------
def parse_order(text: str, page_count: int) -> List[int]:
    """ "3, 1-2, 5" -> [2, 0, 1, 4] (na ordem escrita, contando a partir de 1). EditError se inválido."""
    pages: List[int] = []
    for part in re.split(r"[,;\s]+", text.strip()):
        if not part:
            continue
        match = re.fullmatch(r"(\d+)(?:\s*[-–]\s*(\d+))?", part)
        if match is None:
            raise EditError(tr("Páginas inválidas: “{part}”", part=part))
        first, last = int(match.group(1)), int(match.group(2) or match.group(1))
        if not (1 <= first <= page_count and 1 <= last <= page_count):
            raise EditError(tr("Página fora do PDF: “{part}” (o PDF tem {n} páginas)", part=part, n=page_count))
        step = 1 if last >= first else -1
        pages += list(range(first - 1, last - 1 + step, step))
    if not pages:
        raise EditError(tr("Informe as páginas (ex.: 1-3, 7)."))
    return pages


def parse_groups(text: str, page_count: int) -> List[List[int]]:
    """ "1-3; 4-10" -> [[0, 1, 2], [3..9]] (grupos separados por ";" ou por linha)."""
    groups = [parse_order(part, page_count) for part in re.split(r"[;\n]+", text) if part.strip()]
    if not groups:
        raise EditError(tr("Informe os intervalos (ex.: 1-3; 4-10)."))
    return groups


# --- correspondência entre PDFs alinhados ----------------------------------------------------------------
class Mapping:
    """Leva páginas da referência a cada outro PDF, pelas linhas do alinhamento.

    `rows`: página de cada PDF em cada posição (ver content_align.build_rows);
    uma linha sem página da referência é uma página incluída no outro PDF.
    """

    def __init__(self, rows: Sequence[Sequence[Optional[int]]], reference: int) -> None:
        self.rows = [tuple(r) for r in rows]
        self.reference = reference
        self._row_of = {r[reference]: k for k, r in enumerate(self.rows) if r[reference] is not None}

    @classmethod
    def by_offsets(cls, page_counts: Sequence[int], offsets: Sequence[int], reference: int) -> "Mapping":
        """Sem alinhamento por conteúdo: `offsets` são os deslocamentos dos PDFs na navegação
        (página do PDF i na posição c = c - offsets[i])."""
        rows = []
        for p in range(page_counts[reference]):
            row = []
            for i, count in enumerate(page_counts):
                q = p + offsets[reference] - offsets[i] if i != reference else p
                row.append(q if 0 <= q < count else None)
            rows.append(row)
        return cls(rows, reference)

    def pages(self, doc: int, ref_pages: Sequence[int]) -> List[int]:
        """Páginas do PDF `doc` que correspondem às páginas da referência, na ordem dada.

        Entre duas páginas seguidas da referência (e antes da primeira / depois
        da última página dela), entram também as páginas incluídas no outro PDF.
        """
        if doc == self.reference:
            return list(ref_pages)
        ref = self.reference
        last_ref = max((r[ref] for r in self.rows if r[ref] is not None), default=-1)
        out: List[int] = []

        def inserted(first: int, stop: int) -> None:
            out.extend(self.rows[r][doc] for r in range(first, stop)
                       if self.rows[r][ref] is None and self.rows[r][doc] is not None)

        for k, p in enumerate(ref_pages):
            row = self._row_of.get(p)
            if row is None:
                continue
            if p == 0:
                inserted(0, row)                                   # páginas incluídas antes da primeira
            elif k > 0 and ref_pages[k - 1] == p - 1 and (p - 1) in self._row_of:
                inserted(self._row_of[p - 1] + 1, row)             # incluídas entre duas selecionadas
            if self.rows[row][doc] is not None:
                out.append(self.rows[row][doc])
            if p == last_ref:
                inserted(row + 1, len(self.rows))                  # incluídas depois da última
        seen, unique = set(), []
        for page in out:
            if page not in seen:
                seen.add(page)
                unique.append(page)
        return unique


# --- planos ---------------------------------------------------------------------------------------------
@dataclass
class Request:
    action: str
    names: Sequence[str]                 # nome (sem extensão) de cada PDF aberto
    page_counts: Sequence[int]
    targets: Sequence[int]               # PDFs que recebem a ação (o primeiro é a origem da seleção)
    mapping: Optional[Mapping] = None    # para levar a seleção da origem aos outros
    pages: str = ""                      # páginas (extrair, excluir, girar, reordenar, inserir: posição)
    angle: int = 90
    split_mode: str = SPLIT_RANGES
    every: int = 1
    bookmark_level: int = 1
    bookmarks: Optional[Sequence[Sequence[Tuple[int, str, int]]]] = None   # (nível, título, página) por PDF
    merge_mode: str = MERGE_SEQUENCE
    insert_doc: Optional[int] = None     # índice do PDF de onde vêm as páginas inseridas
    insert_pages: str = ""
    insert_after: int = 0                # inserir depois desta página (0 = no início)


def _selection(req: Request, doc: int, pages: Sequence[int]) -> List[int]:
    source = req.targets[0]
    if doc == source:
        return list(pages)
    if req.mapping is None:
        raise EditError(tr("Para aplicar em vários PDFs é preciso saber quais páginas se correspondem."))
    if req.mapping.reference != source:
        raise EditError(tr("A seleção de páginas precisa ser feita no PDF de referência."))
    return req.mapping.pages(doc, pages)


def _safe(text: str) -> str:
    text = re.sub(r"[^\w\s.-]", "", text, flags=re.UNICODE).strip()
    return re.sub(r"\s+", " ", text)[:60] or "parte"


def build_plan(req: Request) -> Plan:
    """Arquivos que a ação vai gerar (não grava nada)."""
    if req.action not in ACTIONS:
        raise EditError(tr("Ação desconhecida."))
    if not req.targets:
        raise EditError(tr("Escolha pelo menos um PDF."))
    source = req.targets[0]
    plan: Plan = []
    if req.action == MERGE:
        return _merge_plan(req)
    if req.action == SPLIT:
        return _split_plan(req)
    for doc in req.targets:
        name, count = req.names[doc], req.page_counts[doc]
        if req.action == INSERT:
            plan.append(_insert_output(req, doc))
            continue
        chosen = _selection(req, doc, parse_order(req.pages, req.page_counts[source])) if req.pages.strip() \
            else []
        if req.action == EXTRACT:
            if not chosen:
                raise EditError(tr("Nenhuma página de {name} corresponde à seleção.", name=name))
            plan.append(Output(f"{name}_paginas.pdf", [Source(doc, p) for p in chosen], [doc]))
        elif req.action == DELETE:
            kept = [p for p in range(count) if p not in set(chosen)]
            if not kept:
                raise EditError(tr("Excluir todas as páginas de {name} deixaria o PDF vazio.", name=name))
            plan.append(Output(f"{name}_sem_paginas.pdf", [Source(doc, p) for p in kept], [doc]))
        elif req.action == ROTATE:
            if req.angle % 90 or req.angle % 360 == 0:
                raise EditError(tr("Escolha 90°, 180° ou 270°."))
            targets = set(chosen) if chosen else set(range(count))
            plan.append(Output(f"{name}_girado.pdf",
                               [Source(doc, p, req.angle % 360 if p in targets else 0) for p in range(count)],
                               [doc]))
        elif req.action == REORDER:
            order = chosen + [p for p in range(count) if p not in set(chosen)]
            plan.append(Output(f"{name}_reordenado.pdf", [Source(doc, p) for p in order], [doc]))
    return plan


def _insert_output(req: Request, doc: int) -> Output:
    if req.insert_doc is None:
        raise EditError(tr("Escolha o PDF de onde vêm as páginas inseridas."))
    count = req.page_counts[doc]
    inserted = parse_order(req.insert_pages, req.page_counts[req.insert_doc]) if req.insert_pages.strip() \
        else list(range(req.page_counts[req.insert_doc]))
    after = req.insert_after
    if doc != req.targets[0] and req.mapping is not None and after > 0:   # mesma posição, pelo alinhamento
        mapped = req.mapping.pages(doc, [after - 1])
        after = mapped[-1] + 1 if mapped else min(after, count)
    after = max(0, min(after, count))
    pages = [Source(doc, p) for p in range(after)] + [Source(req.insert_doc, p) for p in inserted] + \
        [Source(doc, p) for p in range(after, count)]
    return Output(f"{req.names[doc]}_com_insercao.pdf", pages, [doc])


def _split_groups(req: Request) -> List[Tuple[str, List[int]]]:
    """Partes da origem: (rótulo, páginas)."""
    source = req.targets[0]
    count = req.page_counts[source]
    if req.split_mode == SPLIT_EVERY:
        n = max(int(req.every), 1)
        return [(f"parte{k // n + 1}", list(range(k, min(k + n, count)))) for k in range(0, count, n)]
    if req.split_mode == SPLIT_BOOKMARKS:
        marks = [(title, page) for level, title, page in (req.bookmarks or [[]] * (source + 1))[source]
                 if level == req.bookmark_level and 0 <= page < count]
        if not marks:
            raise EditError(tr("{name} não tem marcadores no nível {level}.", name=req.names[source],
                               level=req.bookmark_level))
        starts = sorted({page for _, page in marks})
        titles = {page: title for title, page in reversed(marks)}
        out = []
        if starts[0] > 0:
            out.append(("inicio", list(range(0, starts[0]))))
        for k, start in enumerate(starts):
            end = starts[k + 1] if k + 1 < len(starts) else count
            out.append((f"{k + 1:02d} {_safe(titles[start])}", list(range(start, end))))
        return out
    return [(f"parte{k + 1}", group) for k, group in enumerate(parse_groups(req.pages, count))]


def _split_plan(req: Request) -> Plan:
    plan: Plan = []
    for label, group in _split_groups(req):
        for doc in req.targets:
            pages = _selection(req, doc, group)
            if pages:
                plan.append(Output(f"{req.names[doc]}_{label}.pdf", [Source(doc, p) for p in pages], [doc]))
    return plan


def _merge_plan(req: Request) -> Plan:
    if len(req.targets) < 2:
        raise EditError(tr("Escolha pelo menos dois PDFs para juntar."))
    name = "_".join(req.names[d] for d in req.targets[:3]) + ("_etc" if len(req.targets) > 3 else "")
    if req.merge_mode == MERGE_INTERLEAVE:
        if req.mapping is None:
            raise EditError(tr("Intercalar precisa do alinhamento das páginas."))
        pages: List[Source] = []
        for row in req.mapping.rows:
            pages += [Source(d, row[d]) for d in req.targets if row[d] is not None]
        return [Output(f"{name}_intercalado.pdf", pages, [])]
    pages = [Source(d, p) for d in req.targets for p in range(req.page_counts[d])]
    return [Output(f"{name}_juntos.pdf", pages, list(req.targets))]


def describe(plan: Plan, names: Sequence[str]) -> List[str]:
    """Prévia legível: uma linha por arquivo."""
    from app.services.compare_scope import format_pages

    lines = []
    for out in plan:
        parts, current, pages = [], None, []
        for s in out.pages:
            if s.doc != current and pages:
                parts.append(f"{names[current]}: {format_pages(pages) if pages == sorted(pages) else _list(pages)}")
                pages = []
            current = s.doc
            pages.append(s.page)
        if pages:
            parts.append(f"{names[current]}: {format_pages(pages) if pages == sorted(pages) else _list(pages)}")
        rotated = sum(1 for s in out.pages if s.rotate)
        extra = " " + tr("({n} página(s) girada(s))", n=rotated) if rotated else ""
        lines.append(tr("{file} — {n} página(s): {parts}", file=out.name, n=len(out.pages),
                        parts=" + ".join(parts)) + extra)
    return lines


def _list(pages: Sequence[int]) -> str:
    return ", ".join(str(p + 1) for p in pages)


# --- gravação -------------------------------------------------------------------------------------------
def free_path(folder: Path, name: str) -> Path:
    """Caminho que ainda não existe: "x.pdf", "x (2).pdf", "x (3).pdf"…"""
    path = folder / name
    k = 2
    while path.exists():
        path = folder / f"{Path(name).stem} ({k}){Path(name).suffix}"
        k += 1
    return path


def _toc_for(docs: Sequence[fitz.Document], out: Output) -> list:
    """Marcadores das páginas mantidas, apontando para a nova posição (níveis coerentes)."""
    position: Dict[Tuple[int, int], int] = {}
    for k, s in enumerate(out.pages):
        position.setdefault((s.doc, s.page), k)
    toc = []
    for d in out.bookmarks_from:
        try:
            items = docs[d].get_toc(simple=True)
        except Exception:
            continue
        for level, title, page in items:
            target = position.get((d, page - 1))
            if target is not None:
                toc.append([level, title, target + 1])
    if len(out.bookmarks_from) > 1:
        toc.sort(key=lambda item: item[2])
    fixed, previous = [], 0
    for level, title, page in toc:
        level = max(1, min(level, previous + 1))
        fixed.append([level, title, page])
        previous = level
    return fixed


def write_plan(plan: Plan, docs: Sequence[fitz.Document], folder: Path | str,
               progress: Optional[Callable[[int, int], None]] = None) -> List[Path]:
    """Grava os arquivos do plano na pasta (nunca sobrescreve). Devolve os caminhos criados."""
    folder = Path(folder)
    written: List[Path] = []
    try:
        folder.mkdir(parents=True, exist_ok=True)
        for n, out in enumerate(plan):
            result = fitz.open()
            try:
                for s in out.pages:
                    result.insert_pdf(docs[s.doc], from_page=s.page, to_page=s.page, links=True, annots=True)
                    if s.rotate:
                        page = result[result.page_count - 1]
                        page.set_rotation((page.rotation + s.rotate) % 360)
                toc = _toc_for(docs, out)
                if toc:
                    result.set_toc(toc)
                path = free_path(folder, out.name)
                result.save(str(path), garbage=3, deflate=True)
                written.append(path)
            finally:
                result.close()
            if progress is not None:
                progress(n + 1, len(plan))
    except OSError as exc:
        raise EditError(tr("Não foi possível gravar na pasta “{name}”: {error}", name=folder.name,
                           error=exc.strerror or exc)) from exc
    return written
