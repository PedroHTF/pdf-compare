"""v0.6.0, etapa 3: unidade do alinhamento (página, parágrafo, frase, linha) e nível da marcação."""

import random

import fitz
import pytest

from app.services.compare_profiles import BUILTIN, TABLES, ComparisonProfile
from app.services.content_align import (
    UNIT_LINE,
    UNIT_PAGE,
    UNIT_PARAGRAPH,
    UNIT_SENTENCE,
    AlignOptions,
    Line,
    align_pages,
    match_lines,
    sentences,
    units,
)
from app.services.text_diff import (
    ADDED,
    CHANGED,
    MARK_CHAR,
    MARK_PARAGRAPH,
    MARK_SENTENCE,
    MARK_WORD,
    TextOptions,
    diff_pair,
)
from app.services.text_index import DocumentIndex


def _line(page, y, text, right=520.0):
    return Line(page, y, text.lower().replace(".", "").replace(",", ""), y + 12, y - 1, 72.0, right, text)


def _pages(*pages) -> DocumentIndex:
    doc = fitz.open()
    for lines in pages:
        page = doc.new_page()
        for k, text in enumerate(lines):
            page.insert_text((72, 72 + 16 * k), text, fontsize=11)
    return DocumentIndex.build(doc)


# --- unidades -------------------------------------------------------------------------------------------
def test_sentences_split_inside_lines():
    lines = [_line(0, 100, "Primeira frase. Segunda frase que"),
             _line(0, 113, "continua aqui. Terceira", right=300)]
    out = sentences(lines)
    assert [p.words for p in out] == [("primeira", "frase"), ("segunda", "frase", "que", "continua", "aqui"),
                                      ("terceira",)]
    assert [(p.first, p.last) for p in out] == [(0, 1), (0, 2), (1, 2)]


def test_units_by_option():
    lines = [_line(0, 100, "Uma frase. Outra frase que vai até a margem direita"),
             _line(0, 113, "e termina.", right=200), _line(0, 140, "Novo parágrafo.")]
    assert len(units(lines, AlignOptions(unit=UNIT_PARAGRAPH))) == 2
    assert len(units(lines, AlignOptions(unit=UNIT_SENTENCE))) == 3
    assert len(units(lines, AlignOptions(unit=UNIT_LINE))) == 3
    assert AlignOptions(unit="??").normalized().unit == UNIT_PARAGRAPH


VOCAB = ("contrato parte servico prazo valor multa pagamento obrigacao clausula rescisao foro entrega "
         "garantia sigilo dados aviso termo aditivo reajuste indice anual mensal fiscal nota").split()


def _words(k, n=12):
    rnd = random.Random(k)
    return " ".join(rnd.choice(VOCAB) for _ in range(n))


def test_page_unit_pairs_whole_pages():
    pages = [[f"pagina {k} " + _words(k)] for k in range(5)]
    a = _pages(*pages)
    b = _pages(*(pages[:2] + [["pagina nova " + _words(99)]] + pages[2:]))      # página incluída no b
    m = match_lines(a, b, options=AlignOptions(unit=UNIT_PAGE))
    assert m.moves == [] and m.paired == 5
    assert align_pages(m) == [(0, 0), (1, 1), (None, 2), (2, 3), (3, 4), (4, 5)]
    assert (2, 0.0, 3, 0.0) in m.anchors


@pytest.mark.parametrize("unit", [UNIT_PARAGRAPH, UNIT_SENTENCE, UNIT_LINE])
def test_text_units_find_the_inserted_page(unit):
    pages = [[f"Pagina {k}. " + _words(k) + "."] for k in range(5)]
    a = _pages(*pages)
    b = _pages(*(pages[:2] + [["Pagina nova. " + _words(99) + "."]] + pages[2:]))
    pairs = align_pages(match_lines(a, b, options=AlignOptions(unit=unit)))
    assert (None, 2) in pairs and (4, 5) in pairs


def test_tables_profile_aligns_by_page():
    assert BUILTIN[TABLES].align.unit == UNIT_PAGE
    data = BUILTIN[TABLES].to_dict()
    data["text"]["mark_level"] = "??"
    assert ComparisonProfile.from_dict(data).text.mark_level == MARK_WORD


# --- nível da marcação ----------------------------------------------------------------------------------
def test_mark_levels():
    a = _pages(["Primeira frase igual. O prazo é de trinta dias.", "Outra linha igual."])
    b = _pages(["Primeira frase igual. O prazo é de trinta e cinco dias.", "Outra linha igual."])
    word_a, word_b = diff_pair(a, b)
    assert [m.kind for m in word_b] == [ADDED]
    _, sentence_b = diff_pair(a, b, text=TextOptions(mark_level=MARK_SENTENCE))
    assert len(sentence_b) == 1 and len(sentence_b[0].rects) == 8        # "O prazo é de trinta e cinco dias."
    _, para_b = diff_pair(a, b, text=TextOptions(mark_level=MARK_PARAGRAPH))
    assert len(para_b) == 1 and len(para_b[0].rects) >= 11               # o parágrafo inteiro


def test_char_marks_only_the_changed_letters():
    a = _pages(["Valor de 1500 reais"])
    b = _pages(["Valor de 1800 reais"])
    _, word_b = diff_pair(a, b)
    _, char_b = diff_pair(a, b, text=TextOptions(mark_level=MARK_CHAR))
    [word], [char] = word_b, char_b
    assert char.kind == CHANGED and len(char.rects) == 1
    wx0, _, wx1, _ = word.rects[0]
    cx0, _, cx1, _ = char.rects[0]
    assert wx0 < cx0 and cx1 < wx1 and abs((cx1 - cx0) - (wx1 - wx0) / 4) < 0.5   # 1 de 4 algarismos


def test_char_level_falls_back_to_words_when_counts_differ():
    a = _pages(["um dois tres"])
    b = _pages(["um quatro cinco seis tres"])
    assert diff_pair(a, b, text=TextOptions(mark_level=MARK_CHAR)) == diff_pair(a, b)


def test_tab_unit_and_mark_level(qtbot):
    from app.ui.align_settings import AlignSettingsTab

    tab = AlignSettingsTab(BUILTIN[TABLES])
    qtbot.addWidget(tab)
    assert tab.unit_combo.currentData() == UNIT_PAGE and not tab.detect_moves_check.isEnabled()
    tab.unit_combo.setCurrentIndex(tab.unit_combo.findData(UNIT_SENTENCE))
    tab.mark_combo.setCurrentIndex(tab.mark_combo.findData(MARK_CHAR))
    profile = tab.profile()
    assert profile.align.unit == UNIT_SENTENCE and profile.text.mark_level == MARK_CHAR
    assert tab.detect_moves_check.isEnabled() and tab.profile_combo.currentData() == ""
