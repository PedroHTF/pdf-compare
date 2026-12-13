"""v0.6.0, etapa 2: aba "Alinhamento e comparação", opções do texto, perfis e sessão."""

import json
import random
from dataclasses import replace

import fitz
import pytest

from app.services.compare_profiles import (
    BUILTIN,
    CONTRACTS,
    CUSTOM,
    DEFAULT_PROFILE,
    SCANNED,
    ComparisonProfile,
    ProfileStore,
    matching_profile,
)
from app.services.content_align import DEFAULT_OPTIONS, AlignOptions, Line, match_lines, paragraphs
from app.services.preferences import DEFAULT_COMPARE, Preferences
from app.services.text_diff import ADDED, CHANGED, TextOptions, diff_pair, number_key, report_entries
from app.services.text_index import DocumentIndex
from app.services.workspace import SessionData, SessionFile, load_session, save_session


class _Settings(dict):
    def value(self, key, default=None):
        return self.get(key, default)

    def setValue(self, key, value):  # noqa: N802
        self[key] = value


def _line(page, y, text, left=72.0, right=520.0, height=12.0):
    return Line(page, y, text.lower(), y + height, y - 1, left, right, text)


def _index(*pages) -> DocumentIndex:
    doc = fitz.open()
    for lines in pages:
        page = doc.new_page()
        for k, text in enumerate(lines):
            page.insert_text((72, 72 + 16 * k), text, fontsize=11)
    return DocumentIndex.build(doc)


# --- separação de parágrafos ---------------------------------------------------------------------
def test_paragraph_signals_can_be_turned_off():
    lines = [
        _line(0, 100, "Primeiro parágrafo que ocupa a linha"),
        _line(0, 113, "inteira e termina aqui.", right=300),
        _line(0, 140, "Segundo parágrafo, depois de um espaço maior, que vai"),
        _line(1, 72, "continuando na página seguinte (minúscula) até o fim."),
        _line(1, 100, "Terceiro parágrafo."),
    ]
    assert len(paragraphs(lines)) == 3
    no_spacing = replace(DEFAULT_OPTIONS, split_spacing=False)
    # sem o espaço, o 3º (que vem depois de uma linha cheia, sem recuo) se junta ao 2º
    assert [(p.first, p.last) for p in paragraphs(lines, options=no_spacing)] == [(0, 2), (2, 5)]
    # sem espaço nem linha curta, tudo vira um parágrafo só
    joined = replace(no_spacing, split_short_line=False)
    assert [(p.first, p.last) for p in paragraphs(lines, options=joined)] == [(0, 5)]
    # sem juntar páginas, o 2º para na quebra de página
    no_join = replace(DEFAULT_OPTIONS, join_pages=False)
    assert [(p.first, p.last) for p in paragraphs(lines, options=no_join)] == [(0, 2), (2, 3), (3, 4), (4, 5)]


def test_list_items_and_sentence_end():
    lines = [
        _line(0, 100, "Texto que termina com dois pontos e segue até a margem"),
        _line(0, 113, "a) primeiro item da lista que vai até a margem direita"),
        _line(0, 126, "b) segundo item da lista."),
    ]
    assert len(paragraphs(lines)) == 1                       # sem fim de frase, o item não separa
    loose = replace(DEFAULT_OPTIONS, require_sentence_end=False)
    assert len(paragraphs(lines, options=loose)) == 3
    assert len(paragraphs(lines, options=replace(loose, split_list_items=False))) == 1


VOCAB = ("contrato parte servico prazo valor multa pagamento obrigacao clausula rescisao foro entrega "
         "garantia sigilo dados aviso termo aditivo reajuste indice anual mensal fiscal nota").split()


def _paragraph(k: int, words: int = 40) -> str:
    rnd = random.Random(k)
    return f"Item {k}. " + " ".join(rnd.choice(VOCAB) for _ in range(words)) + f" referencia {k * 13}."


def _text_index(texts) -> DocumentIndex:
    doc = fitz.open()
    page, y = doc.new_page(), 72.0
    for text in texts:
        left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11) if y < 740 else -1
        if left < 0:
            page, y = doc.new_page(), 72.0
            left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11)
        y = 780 - left + 14.0
    return DocumentIndex.build(doc)


def test_moves_and_split_merge_can_be_turned_off():
    base = [_paragraph(k) for k in range(10)]
    other = list(base)
    other.insert(7, other.pop(2))
    a, b = _text_index(base), _text_index(other)
    assert len(match_lines(a, b).moves) == 1
    assert match_lines(a, b, options=AlignOptions(detect_moves=False)).moves == []


def test_split_merge_can_be_turned_off():
    from app.services.content_align import Paragraph, _gap_spans

    words = tuple(_paragraph(4).lower().split())
    pa = [Paragraph(0, 2, words)]
    pb = [Paragraph(0, 1, words[:20]), Paragraph(1, 2, words[20:])]       # dividido em dois
    assert _gap_spans(pa, pb, 0, 1, 0, 2, 0.35) == [(0, 1, 0, 2)]
    assert _gap_spans(pa, pb, 0, 1, 0, 2, 0.35, split_merge=False) in ([(0, 1, 0, 1)], [(0, 1, 1, 2)], [])


# --- texto ------------------------------------------------------------------------------------------
@pytest.mark.parametrize("word,key", [("1.000,00", "1000"), ("1,000.00", "1000"), ("1000", "1000"),
                                      ("12,50%", "12.5%"), ("(3,00)", "-3"), ("abc", "abc"), ("2026", "2026")])
def test_number_key(word, key):
    assert number_key(word) == key


def test_text_options_change_what_is_a_difference():
    a = _index(["Valor total: 1.000,00 reais", "Prazo de Entrega: trinta dias"])
    b = _index(["Valor total: 1000 reais", "Prazo de entrega trinta dias"])
    marks_a, marks_b = diff_pair(a, b)                                 # padrão: maiúsculas contam
    assert len(marks_b) == 2
    _, marks_b = diff_pair(a, b, text=TextOptions(case_sensitive=False, ignore_number_format=True))
    assert marks_b == []
    _, marks_b = diff_pair(a, b, text=TextOptions(case_sensitive=False, ignore_punctuation=False,
                                                  ignore_number_format=True))
    assert [m.kind for m in marks_b] == [CHANGED]                     # "Entrega:" x "entrega"
    entries = report_entries(a, b, text=TextOptions(case_sensitive=False))
    assert [e.kind for e in entries] == [CHANGED]


def test_text_options_key():
    assert TextOptions().key() == ""
    assert TextOptions(ignore_accents=True).key() != TextOptions(case_sensitive=False).key()


def test_default_text_options_match_previous_defaults():
    a = _index(["Ação", "x"])
    b = _index(["acao", "x y"])
    assert diff_pair(a, b) == diff_pair(a, b, text=TextOptions())
    assert [m.kind for m in diff_pair(a, b)[1]] == [CHANGED, ADDED]


# --- perfis ------------------------------------------------------------------------------------------
def test_profile_roundtrip_and_bad_values():
    profile = BUILTIN[SCANNED]
    again = ComparisonProfile.from_dict(json.loads(json.dumps(profile.to_dict())))
    assert again == profile
    broken = ComparisonProfile.from_dict({"name": "x", "similarity": "?", "align": {"short_words": "a",
                                          "detect_moves": "false"}, "text": 3})
    assert broken.similarity == 70 and broken.align.short_words == 4 and not broken.align.detect_moves
    assert ComparisonProfile.from_dict(None) == ComparisonProfile()
    assert ComparisonProfile.from_dict({"similarity": 5}).similarity == 40


def test_profile_store_and_matching():
    store = ProfileStore(_Settings())
    assert store.user_profiles() == [] and store.get(CONTRACTS) is BUILTIN[CONTRACTS]
    mine = replace(BUILTIN[DEFAULT_PROFILE], name="Meu", similarity=88)
    store.save(mine)
    assert [p.name for p in store.user_profiles()] == ["Meu"] and store.get("Meu") == mine
    with pytest.raises(ValueError):
        store.save(replace(mine, name=CONTRACTS))
    assert matching_profile(replace(mine, name=""), store) == "Meu"
    assert matching_profile(replace(BUILTIN[CONTRACTS], name=""), store) == CONTRACTS
    assert matching_profile(replace(mine, similarity=41), store) == CUSTOM
    store.delete("Meu")
    assert store.get("Meu") is None


def test_preferences_keep_profile_options():
    prefs = Preferences(_Settings())
    assert prefs.compare_settings() == DEFAULT_COMPARE
    c = DEFAULT_COMPARE.with_profile(BUILTIN[SCANNED])
    prefs.set_compare_settings(c)
    again = prefs.compare_settings()
    assert again == c and again.profile == SCANNED and again.align_options.threshold == 0.55
    assert again.comparison_profile.same_options(BUILTIN[SCANNED])


def test_session_keeps_comparison_profile(tmp_path):
    a = tmp_path / "a.pdf"
    a.write_bytes(b"x")
    profile = BUILTIN[CONTRACTS].to_dict()
    saved = save_session(tmp_path / "s", SessionData([SessionFile(a)], comparison=profile))
    data, _ = load_session(saved)
    assert data.comparison == profile
    plain = save_session(tmp_path / "p", SessionData([SessionFile(a)]))
    assert "comparison" not in json.loads(plain.read_text(encoding="utf-8"))
    assert load_session(plain)[0].comparison is None


# --- interface ---------------------------------------------------------------------------------------
def test_align_tab_shows_and_reads_profile(qtbot):
    from app.ui.align_settings import AlignSettingsTab

    tab = AlignSettingsTab(BUILTIN[SCANNED], content_align=True)
    qtbot.addWidget(tab)
    assert tab.profile_combo.currentData() == SCANNED
    assert tab.profile().same_options(BUILTIN[SCANNED]) and tab.content_align() is True
    tab.indent_check.setChecked(False)                              # mexeu: vira "Personalizado"
    assert tab.profile_combo.currentData() == CUSTOM and not tab.profile().align.split_indent
    tab.indent_check.setChecked(True)                               # voltou: reconhece o perfil
    assert tab.profile_combo.currentData() == SCANNED
    tab.profile_combo.setCurrentIndex(tab.profile_combo.findData(CONTRACTS))
    tab._profile_chosen()
    assert tab.numbers_check.isChecked() and tab.similarity_spin.value() == 65
    hidden = AlignSettingsTab(ComparisonProfile())
    qtbot.addWidget(hidden)
    assert hidden.content_align() is None


def test_save_and_delete_user_profile(qtbot, monkeypatch):
    from PySide6.QtWidgets import QInputDialog

    from app.ui.align_settings import AlignSettingsTab

    store = ProfileStore(_Settings())
    tab = AlignSettingsTab(ComparisonProfile(), store=store)
    qtbot.addWidget(tab)
    tab.similarity_spin.setValue(90)
    monkeypatch.setattr(QInputDialog, "getText", lambda *a, **k: ("Revisões", True))
    tab.save_profile()
    assert store.get("Revisões").similarity == 90 and tab.profile_combo.currentData() == "Revisões"
    assert tab.delete_button.isEnabled()
    tab.delete_profile()
    assert store.get("Revisões") is None and tab.profile_combo.currentData() == CUSTOM


def test_settings_dialog_applies_alignment_and_text_options(window, make_pdf, qtbot):
    from app.ui.settings_dialog import SettingsDialog, SettingsValues

    w = window
    w.add_files([make_pdf("a.pdf", texts=["Valor 1.000,00"]), make_pdf("b.pdf", texts=["valor 1000"])])
    qtbot.waitUntil(lambda: not w.indexer.busy, timeout=10000)
    w.act_diff.trigger()
    qtbot.waitUntil(lambda: not w.runner.busy, timeout=10000)
    assert w.nav.total_diffs > 0
    values = SettingsValues("pt", "eng", w.prefs.diff_colors(), w.mark_style, w.compare, True,
                            w.wheel_notches(), w.act_content_align.isChecked())
    dialog = SettingsDialog(values, profiles=w.profiles)
    qtbot.addWidget(dialog)
    tab = dialog.align_tab
    tab.case_check.setChecked(True)
    tab.numbers_check.setChecked(True)
    tab.detect_moves_check.setChecked(False)
    tab.content_align_check.setChecked(True)
    w.apply_settings(dialog.values())
    qtbot.waitUntil(lambda: not w.runner.busy, timeout=10000)
    assert w.compare.text == TextOptions(case_sensitive=False, ignore_number_format=True)
    assert not w.alignment.options.detect_moves and w.compare.profile == CUSTOM
    assert w.act_content_align.isChecked() and w.nav.total_diffs == 0
    assert w.prefs.compare_settings() == w.compare                 # guardado


def test_session_reopens_with_its_profile(window, make_pdf, tmp_path, qtbot):
    w = window
    w.add_files([make_pdf("a.pdf", texts=["x"]), make_pdf("b.pdf", texts=["y"])])
    w.set_compare_settings(w.compare.with_profile(BUILTIN[CONTRACTS]))
    saved = w.save_session_to(tmp_path / "s")
    w.set_compare_settings(w.compare.with_profile(BUILTIN[DEFAULT_PROFILE]))
    w.open_session(saved)
    assert w.compare.profile == CONTRACTS and w.alignment.options.threshold == 0.65
