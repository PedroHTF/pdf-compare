"""Servidor MCP (Model Context Protocol) do PDF Compare.

Deixa o Claude Desktop, o Claude Code e outros agentes usarem o PDF Compare:
ver informações e o texto de um PDF, pesquisar, comparar versões, gravar o
relatório de diferenças e achar diferenças visuais. Roda no computador do
usuário, como um processo separado da janela, falando pelo stdin/stdout (stdio).

Uso: python run_mcp.py   (ou: python -m app.mcp_server, na pasta do projeto)
Requer o pacote "mcp" (pip install -r requirements-mcp.txt).

As funções ficam em app/services/mcp_tools.py; aqui só são registradas.
"""

from __future__ import annotations

import os
import sys
import threading
from typing import Annotated, Dict, List, Literal, Optional

from pydantic import Field

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from app import __version__, i18n
from app.services import mcp_tools
from app.services.compare_profiles import BUILTIN

INSTRUCTIONS = """\
PDF Compare tools work on PDF files on this computer, given by absolute path.
Pages are numbered from 1. To compare versions of a document, call compare_pdfs with
2 to 6 paths (the first one is the reference unless you choose another, or use mode
"chain" to compare each version with the previous one). Use save_difference_report to
write the list of changes as PDF, HTML or CSV, and visual_difference for changes that
are not text (images, signatures, stamps, scanned pages)."""

# O PyMuPDF não pode ser usado por várias threads ao mesmo tempo; as ferramentas rodam em threads.
_lock = threading.Lock()

READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True,
                            open_world_hint=False)
WRITES_FILE = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True,
                              open_world_hint=False)

Paths = Annotated[List[str], Field(description="Absolute paths of 2 to 6 PDF files, in version order.")]
Passwords = Annotated[Optional[Dict[str, str]],
                      Field(description="Passwords of protected PDFs, keyed by path or file name.")]
Profile = Annotated[str, Field(description="Comparison profile: " + ", ".join(BUILTIN) + ".")]
Mode = Annotated[Literal["reference", "chain"],
                 Field(description="reference: each PDF against the reference; chain: each PDF against "
                                   "the previous one (v1→v2→v3).")]
Reference = Annotated[int, Field(ge=1, le=6, description="Which PDF (1-based) is the reference in mode "
                                                         "'reference'.")]
OptionalFlag = Optional[bool]


def _run(fn, *args, **kwargs):
    with _lock:
        try:
            return fn(*args, **kwargs)
        except mcp_tools.ToolInputError as exc:
            raise ToolError(str(exc)) from exc


def create_server() -> MCPServer:
    server = MCPServer(
        name="pdf-compare",
        title="PDF Compare",
        version=__version__,
        instructions=INSTRUCTIONS,
        website_url="https://github.com/PedroHTF/pdf-compare",
    )

    @server.tool(annotations=READ_ONLY)
    def pdf_info(path: Annotated[str, Field(description="Absolute path of the PDF.")],
                 password: Optional[str] = None) -> dict:
        """Page count, size, metadata, number of bookmarks and which pages have no text (probably scanned)."""
        return _run(mcp_tools.pdf_info, path, password)

    @server.tool(annotations=READ_ONLY)
    def extract_text(path: Annotated[str, Field(description="Absolute path of the PDF.")],
                     pages: Annotated[Optional[str], Field(description="Pages such as '1-3, 7'. Empty = all.")]
                     = None,
                     password: Optional[str] = None,
                     max_chars: Annotated[int, Field(ge=1, le=200_000)] = 20_000) -> dict:
        """Plain text of the chosen pages of a PDF."""
        return _run(mcp_tools.extract_text, path, pages, password, max_chars)

    @server.tool(annotations=READ_ONLY)
    def search_pdfs(paths: Annotated[List[str], Field(description="Absolute paths of 1 to 6 PDFs.")],
                    query: Annotated[str, Field(description="Word or phrase to find.")],
                    match_case: bool = False,
                    whole_word: bool = False,
                    match_accents: bool = False,
                    max_results: Annotated[int, Field(ge=1, le=1000)] = 100,
                    passwords: Passwords = None) -> dict:
        """Find a word or phrase in each PDF. By default ignores case and accents ("acao" finds "Ação")."""
        return _run(mcp_tools.search_pdfs, paths, query, match_case, whole_word, match_accents, max_results,
                    passwords)

    @server.tool(annotations=READ_ONLY)
    def compare_pdfs(paths: Paths,
                     mode: Mode = "reference",
                     reference: Reference = 1,
                     profile: Profile = "default",
                     ignore_case: OptionalFlag = None,
                     ignore_accents: OptionalFlag = None,
                     ignore_punctuation: OptionalFlag = None,
                     ignore_number_format: OptionalFlag = None,
                     compare_bookmarks: OptionalFlag = None,
                     ignore_header_footer: Annotated[bool, Field(description="Detect repeated headers and "
                                                                             "footers and leave them out.")]
                     = False,
                     max_changes: Annotated[int, Field(ge=0, le=5000, description="Changes listed per pair.")]
                     = 200,
                     passwords: Passwords = None) -> dict:
        """Text differences between versions of a document, word by word, with the page and the text before
        and after each change (added, removed, changed). Line and page breaks are not differences.
        The ignore_* flags override the profile when given."""
        return _run(mcp_tools.compare_pdfs, paths, mode, reference, profile, ignore_case, ignore_accents,
                    ignore_punctuation, ignore_number_format, compare_bookmarks, ignore_header_footer,
                    max_changes, passwords)

    @server.tool(annotations=WRITES_FILE)
    def save_difference_report(paths: Paths,
                               output_path: Annotated[str, Field(description="Absolute path ending in .pdf, "
                                                                             ".html or .csv.")],
                               mode: Mode = "reference",
                               reference: Reference = 1,
                               profile: Profile = "default",
                               ignore_case: OptionalFlag = None,
                               ignore_accents: OptionalFlag = None,
                               ignore_punctuation: OptionalFlag = None,
                               ignore_number_format: OptionalFlag = None,
                               compare_bookmarks: OptionalFlag = None,
                               ignore_header_footer: bool = False,
                               language: Annotated[Literal["en", "pt"],
                                                   Field(description="Language of the report.")] = "en",
                               overwrite: Annotated[bool, Field(description="Replace an existing file.")] = False,
                               passwords: Passwords = None) -> dict:
        """Write the difference report (the same as File › Difference report in the app) as PDF, HTML or CSV.
        Never replaces an existing file unless overwrite is true."""
        def in_language(*args):
            previous = i18n.language()
            i18n.set_language(language)
            try:
                return mcp_tools.save_difference_report(*args)
            finally:
                i18n.set_language(previous)

        return _run(in_language, paths, output_path, mode, reference, profile, ignore_case, ignore_accents,
                    ignore_punctuation, ignore_number_format, compare_bookmarks, ignore_header_footer, overwrite,
                    passwords)

    @server.tool(annotations=READ_ONLY)
    def visual_difference(path_a: Annotated[str, Field(description="Absolute path of the first PDF.")],
                          path_b: Annotated[str, Field(description="Absolute path of the second PDF.")],
                          page_a: Annotated[int, Field(ge=1)] = 1,
                          page_b: Annotated[Optional[int], Field(ge=1, description="Default: same as page_a.")]
                          = None,
                          sensitivity: Annotated[int, Field(ge=1, le=100)] = 50,
                          password_a: Optional[str] = None,
                          password_b: Optional[str] = None) -> dict:
        """Areas that look different between one page of each PDF, pixel by pixel. Finds what text comparison
        cannot see: images, signatures, stamps, drawn tables and scanned pages."""
        return _run(mcp_tools.visual_difference, path_a, path_b, page_a, page_b, sensitivity, password_a,
                    password_b)

    return server


def _quiet_pymupdf() -> None:
    """O stdout é o canal do protocolo: mensagens do MuPDF vão para o stderr."""
    try:
        import fitz
    except ImportError:
        return
    for quiet in (lambda: fitz.set_messages(fd=2),
                  lambda: fitz.TOOLS.mupdf_display_errors(False),
                  lambda: fitz.TOOLS.mupdf_display_warnings(False)):
        try:
            quiet()
        except Exception:
            pass


def _start_qt() -> None:
    """A diferença visual usa QImage/QPainter; cria o aplicativo Qt sem janela, na thread principal."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from PySide6.QtGui import QGuiApplication

        if QGuiApplication.instance() is None:
            _start_qt.app = QGuiApplication(["pdf-compare-mcp"])
    except Exception:
        pass


def main() -> int:
    i18n.set_language(os.environ.get("PDFCOMPARE_LANG", "en"))
    _quiet_pymupdf()
    _start_qt()
    create_server().run("stdio")
    return 0


if __name__ == "__main__":
    sys.exit(main())
