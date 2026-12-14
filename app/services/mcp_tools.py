"""Funções do PDF Compare para agentes (servidor MCP), sem interface gráfica.

Cada função abre os PDFs, usa os mesmos serviços da janela (índice de texto,
pesquisa, comparação de texto, marcadores, relatório e diferença visual) e
devolve dicionários simples, prontos para virar JSON. Páginas são contadas a
partir de 1 nas entradas e nas saídas (como o usuário vê).

Erros esperados (arquivo inexistente, senha, página fora do PDF, opção
inválida) levantam `ToolInputError`, com uma mensagem para quem chamou.

O servidor em `app/mcp_server.py` só registra estas funções no protocolo MCP.
"""

from __future__ import annotations

from contextlib import ExitStack
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import List, Mapping, Optional, Sequence, Tuple

from app.i18n import language, tr
from app.model.session import DocumentSession, PdfOpenError
from app.services import bookmarks as bm
from app.services.compare_profiles import BUILTIN, DEFAULT_PROFILE, ComparisonProfile
from app.services.compare_scope import CompareScope, MAX_ZONE, detect_bands, merge_detected, page_geometry, \
    scoped_index
from app.services.page_edit import EditError, parse_order
from app.services.report import FORMATS, PairReport, make_report, write_report
from app.services.search import SearchOptions, hit_snippet, search_index
from app.services.tables import CELLS, WithoutTables, detect_tables
from app.services.text_diff import ADDED, CHANGED, REMOVED, ReportEntry, TextOptions, report_entries
from app.services.text_index import DocumentIndex, extract_tokens

MAX_FILES = 6                 # como na janela
MODES = ("reference", "chain")
KIND_NAMES = {ADDED: "added", REMOVED: "removed", CHANGED: "changed"}


class ToolInputError(ValueError):
    """Pedido inválido ou PDF que não abre: a mensagem vai para quem chamou a ferramenta."""


# --- abrir PDFs ------------------------------------------------------------------------------------------
def _open(path: str, password: Optional[str] = None) -> DocumentSession:
    file = Path(str(path)).expanduser()
    if not file.is_file():
        raise ToolInputError(f"File not found: {path}")
    try:
        return DocumentSession.open(file, password=password or None)
    except PdfOpenError as exc:
        raise ToolInputError(str(exc)) from exc


def _paths(paths: Sequence[str], minimum: int = 1) -> List[str]:
    paths = [str(p) for p in (paths or []) if str(p).strip()]
    if len(paths) < minimum:
        raise ToolInputError(f"Give at least {minimum} PDF path(s).")
    if len(paths) > MAX_FILES:
        raise ToolInputError(f"At most {MAX_FILES} PDFs at a time (got {len(paths)}).")
    return paths


def _password_for(path: str, passwords: Optional[Mapping[str, str]]) -> Optional[str]:
    if not passwords:
        return None
    if path in passwords:
        return passwords[path]
    return passwords.get(Path(path).name)


def _index(session: DocumentSession, tables: bool = False) -> DocumentIndex:
    """Texto de todas as páginas (e as tabelas, se pedido). Páginas danificadas ficam sem texto."""
    doc = session.doc
    index = DocumentIndex(doc.page_count)
    if tables:
        index.tables = []
    for page_no, page in enumerate(doc):
        try:
            tokens = extract_tokens(page)
        except Exception:
            tokens = []
        if tables:
            try:
                index.tables.append(detect_tables(page, page_no))
            except Exception:
                index.tables.append([])
        index.add_page(tokens)
    return index


def _page_list(text: Optional[str], page_count: int) -> List[int]:
    if text is None or not str(text).strip():
        return list(range(page_count))
    try:
        return parse_order(str(text), page_count)
    except EditError as exc:
        raise ToolInputError(str(exc)) from exc


def _one_based(page: Optional[int]) -> Optional[int]:
    return None if page is None or page < 0 else page + 1


# --- informações e texto ---------------------------------------------------------------------------------
def pdf_info(path: str, password: Optional[str] = None) -> dict:
    """Páginas, metadados, marcadores e quantas páginas não têm texto (prováveis escaneadas)."""
    session = _open(path, password)
    try:
        doc = session.doc
        without_text = []
        for page_no, page in enumerate(doc):
            try:
                has_text = bool(page.get_text("text").strip())
            except Exception:
                has_text = False
            if not has_text:
                without_text.append(page_no + 1)
        meta = {k: v for k, v in (doc.metadata or {}).items() if v and k in ("title", "author", "subject",
                                                                               "creator", "producer",
                                                                               "creationDate", "modDate")}
        first = doc[0].rect
        return {
            "file": str(session.path),
            "name": session.name,
            "pages": doc.page_count,
            "encrypted": session.encrypted,
            "first_page_size_pt": [round(first.width, 1), round(first.height, 1)],
            "metadata": meta,
            "bookmarks": len(bm.read_bookmarks(doc)),
            "pages_without_text": without_text,
            "note": "Pages without text are probably scanned images; their text needs OCR in the app."
            if without_text else "",
        }
    finally:
        session.close()


def extract_text(path: str, pages: Optional[str] = None, password: Optional[str] = None,
                 max_chars: int = 20000) -> dict:
    """Texto das páginas pedidas ("1-3, 7"; vazio = todas), até `max_chars` caracteres no total."""
    session = _open(path, password)
    try:
        doc = session.doc
        out, used, truncated = [], 0, False
        for page_no in _page_list(pages, doc.page_count):
            text = doc[page_no].get_text("text")
            if used + len(text) > max_chars:
                text = text[:max(max_chars - used, 0)]
                truncated = True
            out.append({"page": page_no + 1, "text": text})
            used += len(text)
            if truncated:
                break
        return {"file": str(session.path), "pages": doc.page_count, "text": out, "truncated": truncated}
    finally:
        session.close()


# --- pesquisa --------------------------------------------------------------------------------------------
def search_pdfs(paths: Sequence[str], query: str, match_case: bool = False, whole_word: bool = False,
                match_accents: bool = False, max_results: int = 100,
                passwords: Optional[Mapping[str, str]] = None) -> dict:
    """Ocorrências de uma palavra ou frase em cada PDF (mesma pesquisa da janela)."""
    if not (query or "").strip():
        raise ToolInputError("The search text is empty.")
    options = SearchOptions(case_sensitive=match_case, whole_word=whole_word, ignore_accents=not match_accents)
    results = []
    for path in _paths(paths):
        session = _open(path, _password_for(path, passwords))
        try:
            index = _index(session)
        finally:
            session.close()
        hits = search_index(index, query, options)
        results.append({
            "file": str(session.path),
            "name": session.name,
            "count": len(hits),
            "matches": [{"page": h.page + 1, "snippet": hit_snippet(index, h)} for h in hits[:max_results]],
            "truncated": len(hits) > max_results,
        })
    return {"query": query, "results": results}


# --- comparação de texto ---------------------------------------------------------------------------------
def _profile(name: Optional[str]) -> ComparisonProfile:
    key = (name or DEFAULT_PROFILE).strip().lower()
    if key not in BUILTIN:
        raise ToolInputError(f"Unknown profile “{name}”. Use one of: {', '.join(BUILTIN)}.")
    return BUILTIN[key]


def _text_options(profile: ComparisonProfile, overrides: Mapping[str, Optional[bool]]) -> TextOptions:
    """Opções do perfil com o que foi pedido por cima (None = como no perfil)."""
    text = profile.text
    if overrides.get("ignore_case") is not None:
        text = replace(text, case_sensitive=not overrides["ignore_case"])
    for name in ("ignore_accents", "ignore_punctuation", "ignore_number_format", "compare_bookmarks"):
        if overrides.get(name) is not None:
            text = replace(text, **{name: bool(overrides[name])})
    return text


def _pairs(count: int, mode: str, reference: int) -> List[Tuple[int, int]]:
    if mode not in MODES:
        raise ToolInputError(f"Unknown mode “{mode}”. Use “reference” or “chain”.")
    if mode == "chain":
        return [(i - 1, i) for i in range(1, count)]
    if not 1 <= reference <= count:
        raise ToolInputError(f"reference must be between 1 and {count}.")
    ref = reference - 1
    return [(ref, i) for i in range(count) if i != ref]


def _bookmark_entries(a: Sequence[bm.Bookmark], b: Sequence[bm.Bookmark]) -> List[ReportEntry]:
    """Diferenças dos marcadores como linhas do relatório (como na janela, sem alinhamento de páginas)."""
    out = []
    for change in bm.bookmark_changes(a, b):
        x = a[change.a] if change.a is not None else None
        y = b[change.b] if change.b is not None else None
        text_a = tr("Marcador: {title}", title=x.title) if x else ""
        text_b = tr("Marcador: {title}", title=y.title) if y else ""
        if change.kind == bm.PAGE:
            text_b += " " + tr("(página diferente da esperada: p. {page})", page=(change.expected_page or 0) + 1)
        kind = {bm.ADDED: ADDED, bm.REMOVED: REMOVED}.get(change.kind, CHANGED)
        out.append(ReportEntry(kind, x.page if x and x.page >= 0 else None, text_a,
                               y.page if y and y.page >= 0 else None, text_b))
    return out


def _compare(paths: Sequence[str], mode: str, reference: int, profile: Optional[str],
             ignore_header_footer: bool, passwords: Optional[Mapping[str, str]],
             overrides: Mapping[str, Optional[bool]]) -> Tuple[List[str], str, List[PairReport], dict]:
    """Abre, indexa e compara. Devolve nomes, descrição do modo, os pares e as opções usadas."""
    paths = _paths(paths, minimum=2)
    chosen = _profile(profile)
    text = _text_options(chosen, overrides)
    tables = chosen.tables
    pairs = _pairs(len(paths), mode, reference)

    names, indexes, geometries, marks = [], [], [], []
    with ExitStack() as stack:
        for path in paths:
            session = _open(path, _password_for(path, passwords))
            stack.callback(session.close)
            names.append(session.name)
            indexes.append(_index(session, tables=tables.separates))
            geometries.append(page_geometry(session.doc))
            marks.append(bm.read_bookmarks(session.doc) if text.compare_bookmarks else [])

    scope = CompareScope()
    if ignore_header_footer:
        header, footer = merge_detected(detect_bands(idx, geo, MAX_ZONE) for idx, geo in zip(indexes, geometries))
        scope = CompareScope(header=header, footer=footer)
    compared = []
    for idx, geo in zip(indexes, geometries):
        source = WithoutTables(idx) if tables.separates else idx
        compared.append(scoped_index(source, scope, geo) if scope.active else source)

    reports = []
    for a, b in pairs:
        entries = report_entries(compared[a], compared[b], text=text,
                                 tables=tables if tables.mode == CELLS else None)
        if text.compare_bookmarks:
            entries += _bookmark_entries(marks[a], marks[b])
        reports.append(PairReport(names[a], names[b], entries))

    if mode == "chain":
        described = tr("Em cadeia (cada PDF com o anterior)")
    else:
        described = tr("Referência: {name}", name=names[reference - 1])
    used = {
        "profile": chosen.name,
        "ignore_case": not text.case_sensitive,
        "ignore_accents": text.ignore_accents,
        "ignore_punctuation": text.ignore_punctuation,
        "ignore_number_format": text.ignore_number_format,
        "compare_bookmarks": text.compare_bookmarks,
        "tables": tables.mode,
        "ignored_header_percent": scope.header,
        "ignored_footer_percent": scope.footer,
    }
    return names, described, reports, used


def compare_pdfs(paths: Sequence[str], mode: str = "reference", reference: int = 1,
                 profile: Optional[str] = DEFAULT_PROFILE, ignore_case: Optional[bool] = None,
                 ignore_accents: Optional[bool] = None, ignore_punctuation: Optional[bool] = None,
                 ignore_number_format: Optional[bool] = None, compare_bookmarks: Optional[bool] = None,
                 ignore_header_footer: bool = False, max_changes: int = 200,
                 passwords: Optional[Mapping[str, str]] = None) -> dict:
    """Diferenças de texto entre 2 a 6 PDFs: cada um com a referência, ou em cadeia (v1→v2→v3)."""
    overrides = dict(ignore_case=ignore_case, ignore_accents=ignore_accents, ignore_punctuation=ignore_punctuation,
                     ignore_number_format=ignore_number_format, compare_bookmarks=compare_bookmarks)
    names, described, reports, used = _compare(paths, mode, reference, profile, ignore_header_footer,
                                               passwords, overrides)
    max_changes = max(int(max_changes), 0)
    comparisons = []
    for pair in reports:
        counts = pair.counts()
        comparisons.append({
            "base": pair.base,
            "compared": pair.other,
            "identical": not pair.entries,
            "counts": {KIND_NAMES[k]: v for k, v in counts.items()},
            "changes": [{
                "type": KIND_NAMES.get(e.kind, e.kind),
                "page_base": _one_based(e.page_a) if e.kind != ADDED else None,
                "text_base": e.text_a,
                "page_compared": _one_based(e.page_b) if e.kind != REMOVED else None,
                "text_compared": e.text_b,
            } for e in pair.entries[:max_changes]],
            "truncated": len(pair.entries) > max_changes,
        })
    return {"files": names, "mode": described, "options": used, "comparisons": comparisons}


def save_difference_report(paths: Sequence[str], output_path: str, mode: str = "reference", reference: int = 1,
                           profile: Optional[str] = DEFAULT_PROFILE, ignore_case: Optional[bool] = None,
                           ignore_accents: Optional[bool] = None, ignore_punctuation: Optional[bool] = None,
                           ignore_number_format: Optional[bool] = None, compare_bookmarks: Optional[bool] = None,
                           ignore_header_footer: bool = False, overwrite: bool = False,
                           passwords: Optional[Mapping[str, str]] = None) -> dict:
    """Grava o relatório de diferenças (PDF, HTML ou CSV, pela extensão de `output_path`)."""
    out = Path(str(output_path)).expanduser()
    suffix = out.suffix.lower().lstrip(".")
    if (("html" if suffix == "htm" else suffix) not in FORMATS):
        raise ToolInputError("output_path must end in .pdf, .html or .csv.")
    if not out.is_absolute():
        raise ToolInputError("output_path must be an absolute path.")
    if out.exists() and not overwrite:
        raise ToolInputError(f"{out} already exists. Choose another name or pass overwrite=true.")
    if not out.parent.is_dir():
        raise ToolInputError(f"Folder not found: {out.parent}")
    overrides = dict(ignore_case=ignore_case, ignore_accents=ignore_accents, ignore_punctuation=ignore_punctuation,
                     ignore_number_format=ignore_number_format, compare_bookmarks=compare_bookmarks)
    names, described, reports, _ = _compare(paths, mode, reference, profile, ignore_header_footer,
                                            passwords, overrides)
    created = datetime.now().strftime("%d/%m/%Y %H:%M" if language() == "pt" else "%Y-%m-%d %H:%M")
    try:
        fmt = write_report(out, make_report(created, described, names, reports))
    except (OSError, RuntimeError) as exc:
        raise ToolInputError(f"Could not save the report: {exc}") from exc
    return {
        "saved": str(out),
        "format": fmt,
        "comparisons": [{"base": p.base, "compared": p.other,
                         "counts": {KIND_NAMES[k]: v for k, v in p.counts().items()}} for p in reports],
    }


# --- diferença visual ------------------------------------------------------------------------------------
def visual_difference(path_a: str, path_b: str, page_a: int = 1, page_b: Optional[int] = None,
                      sensitivity: int = 50, password_a: Optional[str] = None,
                      password_b: Optional[str] = None) -> dict:
    """Áreas que mudaram na aparência entre uma página de cada PDF (imagens, assinaturas, carimbos)."""
    from app.services.visual_diff import page_difference   # usa o Qt (QImage), só quando pedida

    page_b = page_a if page_b is None else page_b
    with ExitStack() as stack:
        sa = _open(path_a, password_a)
        stack.callback(sa.close)
        sb = _open(path_b, password_b)
        stack.callback(sb.close)
        for session, page in ((sa, page_a), (sb, page_b)):
            if not 1 <= int(page) <= session.page_count:
                raise ToolInputError(f"Page {page} is outside “{session.name}” ({session.page_count} pages).")
        rects_a, rects_b = page_difference(sa.doc[page_a - 1], sb.doc[page_b - 1], sensitivity)

    def boxes(rects) -> List[List[float]]:
        return [[round(v, 1) for v in r] for r in rects]

    return {
        "a": {"file": sa.name, "page": page_a, "areas": boxes(rects_a)},
        "b": {"file": sb.name, "page": page_b, "areas": boxes(rects_b)},
        "different": bool(rects_a),
        "sensitivity": max(1, min(int(sensitivity), 100)),
        "units": "PDF points (x0, y0, x1, y1), origin at the top-left of the unrotated page",
    }

