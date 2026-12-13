"""v0.6.0, etapa 5: marcadores (bookmarks): leitura, painel, sincronização, alinhamento e relatório."""

import random
from dataclasses import replace

import fitz

from app.services.bookmarks import (
    ADDED,
    PAGE,
    REMOVED,
    RENAMED,
    Bookmark,
    bookmark_changes,
    bookmark_hints,
    pair_bookmarks,
    read_bookmarks,
)
from app.services.content_align import HINT_WEIGHT, PairMatch, align_pages, combined_anchors

VOCAB = ("contrato parte servico prazo valor multa pagamento obrigacao clausula rescisao foro entrega "
         "garantia sigilo dados aviso termo aditivo reajuste indice anual mensal fiscal nota").split()


def _pdf(path, chapters, toc_titles=None):
    """Um capítulo por página; marcadores com os títulos dados (padrão: os dos capítulos)."""
    doc = fitz.open()
    for k, title in enumerate(chapters):
        page = doc.new_page()
        rnd = random.Random(title)
        page.insert_text((72, 90), title, fontsize=14)
        page.insert_textbox(fitz.Rect(72, 110, 520, 700), " ".join(rnd.choice(VOCAB) for _ in range(60)) + ".",
                            fontsize=11)
    titles = toc_titles if toc_titles is not None else chapters
    doc.set_toc([[1, t, k + 1, {"kind": fitz.LINK_GOTO, "page": k, "to": fitz.Point(72, 80)}]
                 for k, t in enumerate(titles) if t])
    doc.save(str(path))
    return path


def _marks(*titles, start=0):
    return [Bookmark(1, t, start + k) for k, t in enumerate(titles)]


def test_read_bookmarks(tmp_path):
    path = _pdf(tmp_path / "a.pdf", ["Introdução", "Objeto", "Prazo"])
    marks = read_bookmarks(fitz.open(path))
    assert [(m.level, m.title, m.page) for m in marks] == [(1, "Introdução", 0), (1, "Objeto", 1), (1, "Prazo", 2)]
    assert read_bookmarks(fitz.open()) == []


def test_pairs_and_changes():
    a = _marks("Introdução", "Objeto", "Prazo de entrega", "Multa")
    b = [Bookmark(1, "Introdução", 0), Bookmark(1, "Objeto do contrato", 1), Bookmark(1, "Preço", 2),
         Bookmark(1, "Prazo de entrega", 4)]
    assert pair_bookmarks(a, b) == [(0, 0), (1, 1), (None, 2), (2, 3), (3, None)]
    kinds = [(c.kind, c.a, c.b) for c in bookmark_changes(a, b)]
    assert kinds == [(RENAMED, 1, 1), (ADDED, None, 2), (PAGE, 2, 3), (REMOVED, 3, None)]
    # com o alinhamento das páginas (uma página incluída no b antes da 2), "Prazo" está onde devia
    page_map = {0: 0, 1: 1, 2: 4, 3: 5}
    assert [c.kind for c in bookmark_changes(a, b, page_map)] == [RENAMED, ADDED, REMOVED]


def test_hints_only_same_title_in_order():
    a = _marks("A", "B", "C")
    b = [Bookmark(1, "A", 0, 10.0), Bookmark(1, "C", 2), Bookmark(1, "B", 5)]
    anchors, pages = bookmark_hints(a, b)
    assert anchors[0] == (0, 0.0, 0, 10.0) and pages[0] == (0, 0)
    assert all(x[2] <= y[2] for x, y in zip(anchors, anchors[1:]))


def test_hints_in_align_pages_and_anchors():
    match = PairMatch(4, 4, [(0, 0.0, 0, 0.0), (1, 100.0, 1, 100.0)], {(0, 0): 5, (1, 1): 5, (2, 2): 5, (3, 3): 5})
    assert align_pages(match) == [(0, 0), (1, 1), (2, 2), (3, 3)]
    hinted = align_pages(match, hints=[(2, 3)])
    assert (2, 3) in hinted and (3, None) in hinted
    assert align_pages(match, manual=[(2, 2)], hints=[(2, 3)]) == [(0, 0), (1, 1), (2, 2), (3, 3)]   # usuário vence
    assert HINT_WEIGHT < 1e9
    anchors = combined_anchors(match, hints=[(1, 50.0, 1, 200.0)])
    assert (1, 50.0, 1, 200.0) in anchors and (1, 100.0, 1, 100.0) not in anchors


def test_panel_lists_bookmarks_and_differences(window, tmp_path, qtbot):
    w = window
    a = _pdf(tmp_path / "a.pdf", ["Introdução", "Objeto", "Prazo", "Multa"])
    b = _pdf(tmp_path / "b.pdf", ["Introdução", "Objeto do contrato", "Preço", "Prazo"])
    w.add_files([a, b])
    tree = w.bookmarks_panel.tree
    assert tree.topLevelItemCount() == 2
    second = tree.topLevelItem(1)
    labels = [second.child(k).text(0) for k in range(second.childCount())]
    assert any("renomeado" in t for t in labels) and any("novo" in t for t in labels)
    assert any("Só em a.pdf" in t for t in labels)
    w.bookmarks_dock.show()
    assert w.act_bookmarks_panel.isChecked()


def test_click_takes_other_pdfs_to_matching_bookmark(window, tmp_path, qtbot):
    w = window
    a = _pdf(tmp_path / "a.pdf", ["Introdução", "Objeto", "Prazo", "Multa"])
    b = _pdf(tmp_path / "b.pdf", ["Capa", "Introdução", "Objeto", "Preço", "Prazo", "Multa"])
    w.add_files([a, b])
    w.go_to_bookmark(0, 2)                                     # "Prazo": p. 3 no a, p. 5 no b
    assert (w.nav.page_for(0), w.nav.page_for(1)) == (2, 4)
    w.bookmarks_panel.sync_check.setChecked(False)
    w.go_to_bookmark(0, 0)
    assert w.nav.page_for(0) == 0 and w.nav.page_for(1) != 1


def test_bookmarks_as_alignment_points(window, tmp_path, qtbot):
    w = window
    chapters = ["Introdução", "Objeto", "Prazo", "Multa"]
    a = _pdf(tmp_path / "a.pdf", chapters)
    b = _pdf(tmp_path / "b.pdf", ["Introdução", "Objeto", "Anexo novo", "Prazo", "Multa"])
    w.add_files([a, b])
    qtbot.waitUntil(lambda: not w.indexer.busy, timeout=10000)
    w.act_content_align.trigger()
    without = list(w.nav.rows)
    w.set_compare_settings(replace(w.compare, align=replace(w.compare.align, use_bookmarks=True)))
    assert w.alignment.options.use_bookmarks
    rows = list(w.nav.rows)
    assert (2, 3) in rows and (None, 2) in rows
    assert without == rows or (None, 2) in without


def test_report_lists_bookmark_changes(window, tmp_path, qtbot):
    from app.services.text_diff import TextOptions

    w = window
    a = _pdf(tmp_path / "a.pdf", ["Introdução", "Objeto"])
    b = _pdf(tmp_path / "b.pdf", ["Introdução", "Objeto"], toc_titles=["Introdução", "Objeto do contrato"])
    w.add_files([a, b])
    qtbot.waitUntil(lambda: not w.indexer.busy, timeout=10000)
    entries = w._bookmark_report(0, 1)
    assert [(e.kind, e.text_a, e.text_b) for e in entries] == [
        ("changed", "Marcador: Objeto", "Marcador: Objeto do contrato")]
    assert "Marcador: Objeto do contrato" in [e.text_b for p in w.build_report().pairs for e in p.entries]
    w.set_compare_settings(replace(w.compare, text=TextOptions(compare_bookmarks=False)))
    report = w.build_report()
    assert "Objeto do contrato" not in repr(report)
