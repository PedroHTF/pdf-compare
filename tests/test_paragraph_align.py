"""Alinhamento por parágrafos: divisão em parágrafos, notas, ordem e parágrafos movidos."""

import random

import fitz
import pytest
from PySide6.QtCore import Qt

from app.services.content_align import (
    Line,
    align_pages,
    document_lines,
    match_lines,
    paragraphs,
    similarity,
)
from app.services.text_index import DocumentIndex

VOCAB = ("contrato parte servico prazo valor multa pagamento obrigacao clausula rescisao foro entrega "
         "garantia sigilo dados aviso termo aditivo reajuste indice anual mensal fiscal nota").split()


def _paragraph(k: int, words: int = 40) -> str:
    rnd = random.Random(k)
    return f"Item {k}. " + " ".join(rnd.choice(VOCAB) for _ in range(words)) + f" referencia {k * 13}."


def _index(texts, gap: float = 14.0) -> DocumentIndex:
    """PDF com um parágrafo por texto (quebra de página quando não cabe)."""
    doc = fitz.open()
    page, y = doc.new_page(), 72.0
    for text in texts:
        left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11) if y < 740 else -1
        if left < 0:
            page, y = doc.new_page(), 72.0
            left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11)
        y = 780 - left + gap
    return DocumentIndex.build(doc)


def _line(page, y, text, left=72.0, right=520.0, height=12.0):
    return Line(page, y, text.lower(), y + height, y - 1, left, right, text)


# --- parágrafos -------------------------------------------------------------------------------------
def test_paragraphs_split_by_spacing_and_join_across_pages():
    lines = [
        _line(0, 100, "Primeiro parágrafo que ocupa a linha"),
        _line(0, 113, "inteira e termina aqui.", right=300),
        _line(0, 140, "Segundo parágrafo, depois de um espaço maior, que vai"),
        _line(1, 72, "continuando na página seguinte (minúscula) até o fim."),
        _line(1, 100, "Terceiro parágrafo."),
    ]
    assert [(p.first, p.last) for p in paragraphs(lines)] == [(0, 2), (2, 4), (4, 5)]


def test_paragraphs_split_justified_text_and_lists():
    lines = [
        _line(0, 100, "Texto corrido sem espaço extra entre parágrafos, linha"),
        _line(0, 113, "que termina a frase.", right=250),                # curta e com ponto: fim
        _line(0, 126, "Outro parágrafo começa logo abaixo e segue até a"),
        _line(0, 139, "margem direita sem terminar a frase aqui e"),
        _line(0, 152, "termina nesta linha:"),
        _line(0, 165, "a) primeiro item da lista;"),
        _line(0, 178, "b) segundo item da lista."),
    ]
    assert [(p.first, p.last) for p in paragraphs(lines)] == [(0, 2), (2, 5), (5, 6), (6, 7)]


def test_page_change_after_finished_sentence_starts_new_paragraph():
    lines = [_line(0, 700, "Fim do parágrafo."), _line(1, 72, "Novo parágrafo na outra página.")]
    assert len(paragraphs(lines)) == 2


def test_similarity_follows_word_order():
    a = "a contratada pagara multa de dez por cento".split()
    assert similarity(a, a) == 1.0
    assert similarity(a, a[:4]) == pytest.approx(2 * 4 / 12)
    assert similarity(a, a[::-1]) < 0.3                   # mesmas palavras, ordem trocada
    assert similarity([], a) == 0.0


# --- pareamento ------------------------------------------------------------------------------------
def test_moved_paragraph_is_detected_and_others_stay_in_order():
    base = [_paragraph(k) for k in range(12)]
    other = list(base)
    moved = other.pop(2)
    other.insert(9, moved)                                 # parágrafo 2 passou para depois do 9
    a, b = _index(base), _index(other)
    m = match_lines(a, b)
    assert m.paired == 11 and len(m.moves) == 1
    move = m.moves[0]
    assert move.score == 1.0 and move.text_a.startswith("Item 2.") and move.text_b.startswith("Item 2.")
    pa, pb = paragraphs(document_lines(a)), paragraphs(document_lines(b))
    la, lb = document_lines(a), document_lines(b)
    assert (move.a[0], move.a[1]) == (la[pa[2].first].page, la[pa[2].first].cut)
    assert (move.b[0], move.b[1]) == (lb[pb[9].first].page, lb[pb[9].first].cut)
    # no b, o parágrafo estaria onde agora começa o 3 (logo depois do 1); no a, onde está o 10
    assert move.b_target == (lb[pb[2].first].page, lb[pb[2].first].cut)
    assert move.a_target == (la[pa[10].first].page, la[pa[10].first].cut)


def test_moved_paragraph_with_small_edits_is_still_found():
    base = [_paragraph(k) for k in range(10)]
    other = list(base)
    moved = other.pop(7).replace("Item 7.", "Item 7 (revisado).")
    other.insert(1, moved)
    m = match_lines(_index(base), _index(other))
    assert len(m.moves) == 1 and 0.7 <= m.moves[0].score < 1.0


def test_repeated_boilerplate_is_not_reported_as_moved():
    boiler = "Paragrafo unico. O descumprimento de qualquer obrigacao sujeitara a parte infratora a multa."
    base = []
    for k in range(6):
        base += [_paragraph(k), boiler]
    other = base[:4] + base[6:]                            # um bloco (com o texto padrão) removido
    m = match_lines(_index(base), _index(other))
    assert m.moves == []


def test_split_paragraph_is_paired_with_both_halves():
    base = [_paragraph(k, 60) for k in range(5)]
    words = base[2].split(" ")
    other = base[:2] + [" ".join(words[:30]) + ".", " ".join(words[30:])] + base[3:]
    a, b = _index(base), _index(other)
    m = match_lines(a, b)
    assert m.paired == 5 and m.moves == []
    # as duas metades no b estão dentro do mesmo par: nenhuma linha do b fica sem par
    lb = document_lines(b)
    assert sum(m.votes.values()) >= len(lb) - 1


def test_rewritten_paragraph_is_paired_by_order():
    base = [_paragraph(k) for k in range(5)]
    other = list(base)
    rnd = random.Random(99)
    words = base[2].split(" ")
    for k in rnd.sample(range(len(words)), len(words) // 2):   # metade das palavras trocadas
        words[k] = "novo"
    other[2] = " ".join(words)
    a, b = _index(base), _index(other)
    m = match_lines(a, b)
    assert similarity(base[2].lower().split(), other[2].lower().split()) < 0.7
    assert m.paired == 5 and m.moves == []
    la, lb = document_lines(a), document_lines(b)
    pa, pb = paragraphs(la), paragraphs(lb)
    start = (la[pa[2].first].page, la[pa[2].first].cut, lb[pb[2].first].page, lb[pb[2].first].cut)
    assert start in m.anchors                              # o início dos dois fica na mesma altura


def test_inserted_paragraph_creates_no_pair_and_pages_follow():
    base = [_paragraph(k) for k in range(30)]
    other = base[:15] + ["Paragrafo totalmente novo. " + " ".join(VOCAB)] + base[15:]
    a, b = _index(base), _index(other)
    m = match_lines(a, b)
    assert m.paired == 30 and m.moves == []
    pairs = align_pages(m)
    assert all(x is not None for x, _ in pairs[:a.page_count])


def test_threshold_is_configurable():
    base = [_paragraph(k) for k in range(8)]
    other = list(base)
    moved = other.pop(1)
    words = moved.split(" ")
    words[5:20] = ["trocado"] * 15                         # nota em torno de 0,65
    other.insert(6, " ".join(words))
    a, b = _index(base), _index(other)
    score = similarity(moved.lower().split(), " ".join(words).lower().split())
    assert 0.5 < score < 0.7
    assert match_lines(a, b, threshold=0.7).moves == []
    assert len(match_lines(a, b, threshold=0.5).moves) == 1


def test_short_titles_only_match_when_equal():
    a = _index(["CLAUSULA 1", _paragraph(1), "CLAUSULA 2", _paragraph(2)], gap=20)
    b = _index(["CLAUSULA 2", _paragraph(2), "CLAUSULA 1", _paragraph(1)], gap=20)
    m = match_lines(a, b)
    # um dos blocos fica em ordem; do outro, só o parágrafo longo é marcado como movido
    assert len(m.moves) == 1 and m.moves[0].text_a.startswith("Item")


# --- interface: selos, diálogo e configuração -----------------------------------------------------------
def _save(texts, path):
    doc = fitz.open()
    page, y = doc.new_page(), 72.0
    for text in texts:
        left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11) if y < 740 else -1
        if left < 0:
            page, y = doc.new_page(), 72.0
            left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11)
        y = 780 - left + 14
    doc.save(str(path))
    return path


@pytest.fixture
def moved_pdfs(window, tmp_path, qtbot):
    base = [_paragraph(k) for k in range(14)]
    other = list(base)
    moved = other.pop(2).replace("Item 2.", "Item 2 revisado.")
    other.insert(11, moved)
    window.add_files([_save(base, tmp_path / "v1.pdf"), _save(other, tmp_path / "v2.pdf")])
    qtbot.waitUntil(lambda: not window.indexer.busy, timeout=10000)
    window.act_content_align.trigger()
    window.act_continuous.trigger()
    return window


def test_moved_paragraph_badges_and_dialog(moved_pdfs, qtbot):
    w = moved_pdfs
    assert len(w._moved) == 1 and w.act_moved.isEnabled()
    for pane in w.panes:
        assert sorted(m[4] for m in pane.region_marks if m[4].startswith("moved")) == ["moved", "moved_to"]
    badges = w.panes[1].canvas.moved_badges()
    assert len(badges) == 2 and all("comparar" in text for _, _, _, text, _ in badges)
    # o lugar onde o parágrafo estava no v2 é um espaço de alinhamento: o selo fica dentro dele
    target = next(b for b in badges if b[2] == "moved_to")
    assert target[4] is None

    rect = badges[0][0]
    clicked = []
    w.panes[1].moved_clicked.connect(lambda index, number: clicked.append((index, number)))
    from PySide6.QtCore import QPoint
    from PySide6.QtTest import QTest
    QTest.mouseClick(w.panes[1].canvas, Qt.MouseButton.LeftButton, pos=QPoint(int(rect.center().x()),
                                                                              int(rect.center().y())))
    assert clicked == [(1, 0)]
    dialog = w._moved_dialog
    assert dialog is not None and dialog.isVisible() and dialog.list.count() == 1
    assert "background-color" in dialog.text_b.toHtml()          # "revisado" em destaque
    assert "Semelhança" in dialog.score.text()

    dialog.go_b.click()                                         # leva a rolagem até o parágrafo no v2
    move = w._moved[0][1]
    top = w._layouts[1].to_strip(move.b[0], move.b[1])
    value = w.panes[1].strip_value()
    assert value <= top <= value + w.panes[1].scroll.viewport().height()


def test_similarity_setting_recomputes_alignment(moved_pdfs):
    from dataclasses import replace

    w = moved_pdfs
    assert len(w._moved) == 1
    w.set_compare_settings(replace(w.compare, align_similarity=100))   # só parágrafos idênticos
    assert w._moved == [] and not w.act_moved.isEnabled()
    w.set_compare_settings(replace(w.compare, align_similarity=70))
    assert len(w._moved) == 1


def test_moved_word_diff_html():
    from app.ui.moved_dialog import diff_html

    colors = {"added": "#0f0", "removed": "#f00", "changed": "#ff0"}
    left, right = diff_html("A multa é de 10% ao mês.", "A multa é de 2% ao mês, corrigida.", colors)
    assert 'background-color:#ff0">10%' in left and 'background-color:#ff0">2%' in right
    assert "corrigida" in right and "#f00" not in right
