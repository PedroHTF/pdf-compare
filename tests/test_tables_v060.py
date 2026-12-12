"""v0.6.0, etapa 4: tabelas (detecção, célula a célula, ignorar)."""

from dataclasses import replace

import fitz
import pytest

from app.services.compare_profiles import BUILTIN, TABLES, ComparisonProfile
from app.services.tables import (
    CELLS,
    IGNORE,
    ROWS_ANY_ORDER,
    ROWS_BY_KEY,
    TEXT,
    TableOptions,
    WithoutTables,
    compare_tables,
    detect_tables,
    number_value,
    table_changes,
)
from app.services.text_diff import ADDED, CHANGED, REMOVED, TextOptions, diff_pair, report_entries
from app.services.text_index import DocumentIndex, extract_tokens

TXT = TextOptions()


def _draw_table(page, rows, top=100.0, widths=(130, 130, 130)):
    xs = [72.0]
    for w in widths[:len(rows[0])]:
        xs.append(xs[-1] + w)
    ys = [top + 20 * k for k in range(len(rows) + 1)]
    for x in xs:
        page.draw_line((x, ys[0]), (x, ys[-1]))
    for y in ys:
        page.draw_line((xs[0], y), (xs[-1], y))
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            page.insert_text((xs[c] + 4, ys[r] + 14), text, fontsize=10)
    return ys[-1]


def _doc(*pages):
    """Cada página: lista de itens; str = linha de texto, list = tabela."""
    doc = fitz.open()
    for items in pages:
        page = doc.new_page()
        y = 80.0
        for item in items:
            if isinstance(item, str):
                page.insert_text((72, y + 12), item, fontsize=11)
                y += 24
            else:
                y = _draw_table(page, item, top=y) + 20
    return doc


def _index(doc, tables=True) -> DocumentIndex:
    index = DocumentIndex(doc.page_count)
    if tables:
        index.tables = []
    for n, page in enumerate(doc):
        if tables:
            index.tables.append(detect_tables(page, n))
        index.add_page(extract_tokens(page))
    return index


PRICES = [["Item", "Qtd", "Valor"], ["Caneta", "10", "1.000,00"], ["Papel", "5", "250,00"],
          ["Total", "15", "1.250,00"]]


def test_detect_tables():
    [table] = detect_tables(_doc([PRICES])[0], 0)
    assert table.page == 0 and table.header == ("Item", "Qtd", "Valor") and len(table.rows) == 4
    assert table.rows[1][2].text == "1.000,00"
    assert detect_tables(_doc(["Só texto, sem tabela."])[0], 0) == []


@pytest.mark.parametrize("text,value", [("1.000,00", 1000.0), ("R$ 1.234,50", 1234.5), ("12,5%", 12.5),
                                        ("(3,00)", -3.0), ("abc", None), ("", None)])
def test_number_value(text, value):
    assert number_value(text) == value


def _table(rows):
    return detect_tables(_doc([rows])[0], 0)[0]


def test_changed_cell_and_added_row():
    a = _table(PRICES)
    b = _table(PRICES[:2] + [["Papel", "5", "275,00"], ["Clipes", "3", "9,00"], ["Total", "18", "1.284,00"]])
    changes = compare_tables(a, b, TableOptions(CELLS), TXT)
    assert sorted((c.kind, c.text_a, c.text_b) for c in changes) == [
        (ADDED, "", "Clipes | 3 | 9,00"), (CHANGED, "1.250,00", "1.284,00"), (CHANGED, "15", "18"),
        (CHANGED, "250,00", "275,00")]


def test_rows_by_key_and_any_order():
    shuffled = [PRICES[0], PRICES[2], PRICES[1], PRICES[3]]
    a, b = _table(PRICES), _table(shuffled)
    assert compare_tables(a, b, TableOptions(CELLS, ROWS_BY_KEY), TXT) == []
    assert compare_tables(a, b, TableOptions(CELLS, ROWS_ANY_ORDER), TXT) == []
    assert compare_tables(a, b, TableOptions(CELLS), TXT) != []                   # pela ordem: diferente


def test_numbers_only_and_tolerance():
    a = _table([["Item", "Valor"], ["Caneta", "100,00"], ["Papel", "250,00"]])
    b = _table([["Produto", "Valor"], ["Caneta azul", "100,01"], ["Papel", "250,00"]])
    kinds = {c.text_b for c in compare_tables(a, b, TableOptions(CELLS), TXT)}
    assert kinds == {"Produto", "Caneta azul", "100,01"}
    only = compare_tables(a, b, TableOptions(CELLS, numbers_only=True), TXT)
    assert [c.text_b for c in only] == ["100,01"]
    assert compare_tables(a, b, TableOptions(CELLS, numbers_only=True, tolerance=0.01), TXT) == []
    assert compare_tables(a, b, TableOptions(CELLS, numbers_only=True, tolerance_percent=0.02), TXT) == []


def test_added_column():
    a = _table([["Item", "Valor"], ["Caneta", "10"]])
    b = _table([["Item", "Cor", "Valor"], ["Caneta", "azul", "10"]])
    [change] = compare_tables(a, b, TableOptions(CELLS), TXT)
    assert change.kind == ADDED and change.text_b == "Cor | azul" and len(change.rects_b) == 2


def test_tables_are_paired_and_extra_tables_reported():
    other = [["Nome", "Cargo"], ["Ana", "Diretora"]]
    a = _index(_doc([PRICES, "Texto"], [other]))
    b = _index(_doc([PRICES, "Texto"], [[["Prazo", "Dias"], ["Entrega", "30"]]], [other]))
    changes = table_changes(a, b, TableOptions(CELLS), TXT)
    assert [(c.kind, c.page_b, c.text_b) for c in changes] == [(ADDED, 1, "Prazo | Dias")]
    assert table_changes(a, b, TableOptions(TEXT), TXT) == []
    assert table_changes(a, b, TableOptions(CELLS), TXT, ref_pages=(0, 1), other_pages=(0, 1)) == []


def test_without_tables_index_and_diff_pair():
    a = _index(_doc(["Antes da tabela.", PRICES, "Depois da tabela."]))
    b = _index(_doc(["Antes da tabela.", PRICES[:2] + [["Papel", "5", "275,00"]] + PRICES[3:],
                     "Depois da tabela mudou."]))
    words = [t.text for t in WithoutTables(a).pages[0]]
    assert words == ["Antes", "da", "tabela", "Depois", "da", "tabela"]
    assert WithoutTables(a).tables is a.tables
    text_only = diff_pair(WithoutTables(a), WithoutTables(b))[1]
    assert [m.kind for m in text_only] == [ADDED]                                    # "mudou"
    _, marks_b = diff_pair(WithoutTables(a), WithoutTables(b), tables=TableOptions(CELLS))
    assert sorted(m.kind for m in marks_b) == [ADDED, CHANGED]
    entries = report_entries(WithoutTables(a), WithoutTables(b), tables=TableOptions(CELLS))
    assert ("250,00", "275,00") in [(e.text_a, e.text_b) for e in entries]


def test_options_key_and_profile():
    assert TableOptions().key() == "" and TableOptions(IGNORE).key() != TableOptions(CELLS).key()
    assert TableOptions("??", "??", tolerance=-1).normalized() == TableOptions()
    assert BUILTIN[TABLES].tables.mode == CELLS and BUILTIN[TABLES].tables.rows == ROWS_BY_KEY
    profile = replace(BUILTIN[TABLES], tables=TableOptions(CELLS, numbers_only=True, tolerance=0.5))
    assert ComparisonProfile.from_dict(profile.to_dict()) == profile
    assert ComparisonProfile.from_dict({"tables": {"mode": "xx"}}).tables == TableOptions()


def test_tab_table_widgets(qtbot):
    from app.ui.align_settings import AlignSettingsTab

    tab = AlignSettingsTab(BUILTIN[TABLES])
    qtbot.addWidget(tab)
    assert tab.table_mode_combo.currentData() == CELLS and tab.table_rows_combo.isEnabled()
    tab.table_mode_combo.setCurrentIndex(tab.table_mode_combo.findData(IGNORE))
    assert not tab.table_rows_combo.isEnabled() and tab.profile().tables.mode == IGNORE


def test_window_compares_tables_cell_by_cell(window, tmp_path, qtbot):
    from app.services.preferences import DEFAULT_COMPARE

    w = window
    a = _doc(["Antes da tabela.", PRICES])
    b = _doc(["Antes da tabela.", PRICES[:2] + [["Papel", "5", "275,00"]] + PRICES[3:]])
    a.save(str(tmp_path / "a.pdf"))
    b.save(str(tmp_path / "b.pdf"))
    w.add_files([tmp_path / "a.pdf", tmp_path / "b.pdf"])
    qtbot.waitUntil(lambda: not w.indexer.busy, timeout=10000)
    assert w.indexer.index_for(w.sessions[0]).tables is None                         # padrão: não procura
    w.act_diff.trigger()
    qtbot.waitUntil(lambda: not w.runner.busy, timeout=10000)
    words = w.nav.total_diffs
    w.set_compare_settings(replace(w.compare, tables=TableOptions(CELLS)))
    qtbot.waitUntil(lambda: not w.indexer.busy, timeout=10000)
    w.update_diff()
    qtbot.waitUntil(lambda: not w.runner.busy, timeout=10000)
    assert w.indexer.detect_tables and len(w.indexer.index_for(w.sessions[0]).tables[0]) == 1
    marks = w.nav.diffs[1]
    assert words >= 1 and len(marks) == 1 and marks[0].kind == CHANGED and len(marks[0].rects) == 1
    report = w.build_report()
    assert "275,00" in str(report.__dict__) or "275,00" in repr(report)
    w.set_compare_settings(replace(w.compare, tables=TableOptions(IGNORE)))
    w.update_diff()
    qtbot.waitUntil(lambda: not w.runner.busy, timeout=10000)
    assert w.nav.total_diffs == 0
    assert DEFAULT_COMPARE.tables.mode == TEXT
