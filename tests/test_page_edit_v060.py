"""v0.6.0, etapa 6: edição de páginas em um PDF ou em todos os alinhados."""

import fitz
import pytest

from app.services import page_edit as pe


def _doc(texts, toc=None):
    doc = fitz.open()
    for text in texts:
        doc.new_page().insert_text((72, 72), text, fontsize=12)
    if toc:
        doc.set_toc(toc)
    return doc


def _texts(path):
    with fitz.open(path) as doc:
        return [page.get_text().strip() for page in doc]


def _req(action, names=("v1", "v2"), counts=(4, 5), targets=(0,), **kw):
    return pe.Request(action, list(names), list(counts), list(targets), **kw)


# v1: A B C D ; v2: A B X C D (X incluída no v2 depois de B)
ROWS = [(0, 0), (1, 1), (None, 2), (2, 3), (3, 4)]


def test_parse_order_and_groups():
    assert pe.parse_order("3, 1-2, 5", 5) == [2, 0, 1, 4]
    assert pe.parse_order("4-2", 5) == [3, 2, 1]
    assert pe.parse_groups("1-2; 3-5", 5) == [[0, 1], [2, 3, 4]]
    for bad in ("", "0", "6", "a-b"):
        with pytest.raises(pe.EditError):
            pe.parse_order(bad, 5)


def test_mapping_includes_inserted_pages_inside_selection():
    m = pe.Mapping(ROWS, 0)
    assert m.pages(1, [0, 1]) == [0, 1]
    assert m.pages(1, [1, 2]) == [1, 2, 3]            # B, X (incluída entre B e C), C
    assert m.pages(1, [2]) == [3]
    assert m.pages(0, [3, 1]) == [3, 1]
    trailing = pe.Mapping([(0, 0), (1, 1), (None, 2)], 0)
    assert trailing.pages(1, [1]) == [1, 2]            # incluída depois da última página da referência
    offsets = pe.Mapping.by_offsets([4, 5], [0, -1], 0)   # v2 deslocado: página p do v1 = p+1 do v2
    assert offsets.pages(1, [0, 1]) == [1, 2]


def test_extract_delete_rotate_reorder_plans():
    m = pe.Mapping(ROWS, 0)
    [one] = pe.build_plan(_req(pe.EXTRACT, pages="2-3", mapping=m))
    assert one.name == "v1_paginas.pdf" and [s.page for s in one.pages] == [1, 2]
    both = pe.build_plan(_req(pe.EXTRACT, targets=(0, 1), pages="2-3", mapping=m))
    assert [[s.page for s in o.pages] for o in both] == [[1, 2], [1, 2, 3]]
    [deleted] = pe.build_plan(_req(pe.DELETE, pages="1"))
    assert [s.page for s in deleted.pages] == [1, 2, 3]
    with pytest.raises(pe.EditError):
        pe.build_plan(_req(pe.DELETE, pages="1-4"))
    [rotated] = pe.build_plan(_req(pe.ROTATE, pages="2", angle=90))
    assert [s.rotate for s in rotated.pages] == [0, 90, 0, 0]
    [all_rotated] = pe.build_plan(_req(pe.ROTATE, pages="", angle=180))
    assert {s.rotate for s in all_rotated.pages} == {180}
    [order] = pe.build_plan(_req(pe.REORDER, pages="3, 1"))
    assert [s.page for s in order.pages] == [2, 0, 1, 3]
    with pytest.raises(pe.EditError):
        pe.build_plan(_req(pe.EXTRACT, targets=(1, 0), pages="1", mapping=m))   # seleção fora da referência


def test_split_plans():
    m = pe.Mapping(ROWS, 0)
    ranges = pe.build_plan(_req(pe.SPLIT, targets=(0, 1), pages="1-2; 3-4", mapping=m))
    assert [(o.name, [s.page for s in o.pages]) for o in ranges] == [
        ("v1_parte1.pdf", [0, 1]), ("v2_parte1.pdf", [0, 1]), ("v1_parte2.pdf", [2, 3]),
        ("v2_parte2.pdf", [3, 4])]
    every = pe.build_plan(_req(pe.SPLIT, split_mode=pe.SPLIT_EVERY, every=3))
    assert [[s.page for s in o.pages] for o in every] == [[0, 1, 2], [3]]
    marks = [[(1, "Capa", 0), (1, "Cláusula 1: Objeto", 1), (2, "Item", 1), (1, "Prazo", 3)], []]
    chapters = pe.build_plan(_req(pe.SPLIT, split_mode=pe.SPLIT_BOOKMARKS, bookmarks=marks))
    assert [(o.name, [s.page for s in o.pages]) for o in chapters] == [
        ("v1_01 Capa.pdf", [0]), ("v1_02 Cláusula 1 Objeto.pdf", [1, 2]), ("v1_03 Prazo.pdf", [3])]
    with pytest.raises(pe.EditError):
        pe.build_plan(_req(pe.SPLIT, split_mode=pe.SPLIT_BOOKMARKS, bookmark_level=3, bookmarks=marks))


def test_merge_and_insert_plans():
    m = pe.Mapping(ROWS, 0)
    [seq] = pe.build_plan(_req(pe.MERGE, targets=(0, 1)))
    assert [(s.doc, s.page) for s in seq.pages][:5] == [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0)]
    [inter] = pe.build_plan(_req(pe.MERGE, targets=(0, 1), merge_mode=pe.MERGE_INTERLEAVE, mapping=m))
    assert [(s.doc, s.page) for s in inter.pages] == [(0, 0), (1, 0), (0, 1), (1, 1), (1, 2), (0, 2), (1, 3),
                                                      (0, 3), (1, 4)]
    with pytest.raises(pe.EditError):
        pe.build_plan(_req(pe.MERGE, targets=(0,)))
    [ins] = pe.build_plan(_req(pe.INSERT, insert_doc=1, insert_pages="3", insert_after=2))
    assert [(s.doc, s.page) for s in ins.pages] == [(0, 0), (0, 1), (1, 2), (0, 2), (0, 3)]
    both = pe.build_plan(_req(pe.INSERT, targets=(0, 1), insert_doc=0, insert_pages="1", insert_after=2,
                              mapping=m))
    assert [(s.doc, s.page) for s in both[1].pages][:4] == [(1, 0), (1, 1), (0, 0), (1, 2)]


def test_write_plan_never_overwrites_and_keeps_bookmarks(tmp_path):
    v1 = _doc(["A", "B", "C", "D"], [[1, "Início", 1], [1, "Meio", 2], [2, "Sub", 3], [1, "Fim", 4]])
    v2 = _doc(["A", "B", "X", "C", "D"])
    plan = pe.build_plan(_req(pe.EXTRACT, pages="2-4"))
    [first] = pe.write_plan(plan, [v1, v2], tmp_path)
    [second] = pe.write_plan(plan, [v1, v2], tmp_path)
    assert first.name == "v1_paginas.pdf" and second.name == "v1_paginas (2).pdf"
    assert _texts(first) == ["B", "C", "D"]
    with fitz.open(first) as doc:
        assert doc.get_toc() == [[1, "Meio", 1], [2, "Sub", 2], [1, "Fim", 3]]
    [rotated] = pe.write_plan(pe.build_plan(_req(pe.ROTATE, pages="1", angle=270)), [v1, v2], tmp_path)
    with fitz.open(rotated) as doc:
        assert [p.rotation for p in doc] == [270, 0, 0, 0]
    [merged] = pe.write_plan(pe.build_plan(_req(pe.MERGE, targets=(0, 1))), [v1, v2], tmp_path)
    assert _texts(merged) == ["A", "B", "C", "D", "A", "B", "X", "C", "D"]
    assert "v1" in pe.describe(plan, ["v1", "v2"])[0] and "2-4" in pe.describe(plan, ["v1", "v2"])[0]


def test_dialog_preview_and_window(window, make_pdf, tmp_path, qtbot):
    from app.ui.page_edit_dialog import PageEditDialog

    w = window
    w.add_files([make_pdf("v1.pdf", texts=["A", "B", "C", "D"]), make_pdf("v2.pdf", texts=["A", "B", "X", "C", "D"])])
    assert w.act_edit_pages.isEnabled()
    dialog = PageEditDialog(["v1.pdf", "v2.pdf"], [4, 5], 0, [0, 0], pe.Mapping(ROWS, 0), [[], []],
                            str(tmp_path / "saida"))
    qtbot.addWidget(dialog)
    dialog.pages_edit.setText("2-3")
    dialog.all_aligned.setChecked(True)
    assert "v1_paginas.pdf" in dialog.preview.toPlainText() and "v2_paginas.pdf" in dialog.preview.toPlainText()
    assert dialog.buttons.button(dialog.buttons.StandardButton.Save).isEnabled()
    dialog.pages_edit.setText("9")
    assert not dialog.plan and "fora do PDF" in dialog.error.text()
    dialog.action_combo.setCurrentIndex(dialog.action_combo.findData(pe.MERGE))
    assert dialog.merge_combo.isVisible() or not dialog.isVisible()
    plan = pe.build_plan(pe.Request(pe.EXTRACT, ["v1", "v2"], [4, 5], [0, 1], w.page_mapping(), pages="1"))
    written = w.run_page_edit(plan, str(tmp_path / "out"), open_results=True)
    assert [p.name for p in written] == ["v1_paginas.pdf", "v2_paginas.pdf"]
    assert len(w.sessions) == 4
