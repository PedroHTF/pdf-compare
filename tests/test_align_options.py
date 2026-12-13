"""v0.6.0, etapa 1: opções do alinhamento (AlignOptions) e o motor de alinhamento (AlignmentEngine)."""

import random

import fitz

from app.services import content_align as ca
from app.services.alignment import AlignmentEngine
from app.services.content_align import AlignOptions, match_lines
from app.services.preferences import DEFAULT_COMPARE, CompareSettings
from app.services.text_index import DocumentIndex

VOCAB = ("contrato parte servico prazo valor multa pagamento obrigacao clausula rescisao foro entrega "
         "garantia sigilo dados aviso termo aditivo reajuste indice anual mensal fiscal nota").split()


def _paragraph(k: int, words: int = 40) -> str:
    rnd = random.Random(k)
    return f"Item {k}. " + " ".join(rnd.choice(VOCAB) for _ in range(words)) + f" referencia {k * 13}."


def _index(texts) -> DocumentIndex:
    doc = fitz.open()
    page, y = doc.new_page(), 72.0
    for text in texts:
        left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11) if y < 740 else -1
        if left < 0:
            page, y = doc.new_page(), 72.0
            left = page.insert_textbox(fitz.Rect(72, y, 520, 780), text, fontsize=11)
        y = 780 - left + 14.0
    return DocumentIndex.build(doc)


def _moved_pair():
    base = [_paragraph(k) for k in range(10)]
    other = list(base)
    other.insert(7, other.pop(2))
    return _index(base), _index(other)


# --- AlignOptions ------------------------------------------------------------------------------------
def test_defaults_are_the_v050_behaviour():
    o = AlignOptions()
    assert (o.threshold, o.gap_factor, o.short_words, o.min_moved_words, o.max_repeats) == (0.70, 0.5, 4, 6, 50)
    assert (o.max_paragraph_lines, o.candidates, o.gap_cells, o.max_leftover_cells) == (40, 8, 1_600, 40_000)
    assert o == ca.DEFAULT_OPTIONS == o.normalized()


def test_normalized_keeps_values_in_range():
    o = AlignOptions(threshold=0.1, gap_factor=3, short_words=0, min_moved_words=-2, max_repeats=0,
                     max_paragraph_lines=0, candidates=0, gap_cells=0, max_leftover_cells=0).normalized()
    assert o.threshold == ca.MIN_THRESHOLD and o.gap_factor == 1.0
    assert min(o.short_words, o.min_moved_words, o.max_repeats, o.max_paragraph_lines,
               o.candidates, o.gap_cells, o.max_leftover_cells) == 1
    assert AlignOptions(threshold=2).normalized().threshold == 1.0


def test_key_is_stable_and_changes_with_any_option():
    assert AlignOptions().key() == AlignOptions().key()
    assert AlignOptions(threshold=0.1).key() == AlignOptions(threshold=ca.MIN_THRESHOLD).key()   # normalizada
    keys = {AlignOptions().key(), AlignOptions(threshold=0.8).key(), AlignOptions(short_words=3).key(),
            AlignOptions(min_moved_words=10).key(), AlignOptions(gap_cells=10).key()}
    assert len(keys) == 5


# --- match_lines com opções ----------------------------------------------------------------------------
def test_match_lines_uses_the_options():
    a, b = _moved_pair()
    default = match_lines(a, b)
    assert len(default.moves) == 1 and default.options == AlignOptions()
    assert match_lines(a, b, options=AlignOptions()).anchors == default.anchors
    big = match_lines(a, b, options=AlignOptions(min_moved_words=1000))
    assert big.moves == [] and big.options.min_moved_words == 1000


def test_threshold_argument_overrides_options():
    a, b = _moved_pair()
    m = match_lines(a, b, threshold=0.9, options=AlignOptions(threshold=0.5))
    assert m.options.threshold == 0.9


def test_paragraph_line_limit():
    lines = [ca.Line(0, 100 + 13 * k, f"linha {k}", 112 + 13 * k, 99 + 13 * k, 72, 520, f"linha {k}")
             for k in range(10)]
    assert len(ca.paragraphs(lines)) == 1
    assert len(ca.paragraphs(lines, max_lines=3)) == 4


# --- AlignmentEngine ------------------------------------------------------------------------------------
def test_engine_caches_by_context_and_options(tmp_path):
    calls = []

    def matcher(a, b, options):
        calls.append(options)
        return match_lines(a, b, options=options)

    a, b = _moved_pair()
    engine = AlignmentEngine(tmp_path / "al", matcher=matcher)
    first = engine.pair_match(a, b, ("fa", "fb"))
    assert engine.pair_match(a, b, ("fa", "fb")) is first and len(calls) == 1
    engine.pair_match(a, b, ("fa", "fb", "outro escopo"))
    assert len(calls) == 2

    version = engine.version
    assert not engine.set_options(AlignOptions())                   # nada mudou
    assert engine.version == version
    assert engine.set_options(AlignOptions(threshold=0.9))
    assert engine.version == version + 1
    again = engine.pair_match(a, b, ("fa", "fb"))
    assert again is not first and again.options.threshold == 0.9 and len(calls) == 3
    engine.set_options(AlignOptions())                              # volta: usa o resultado guardado
    assert engine.pair_match(a, b, ("fa", "fb")) is first and len(calls) == 3


def test_engine_align_rows_moves_and_manual_pages(tmp_path):
    a, b = _moved_pair()
    engine = AlignmentEngine(tmp_path / "al")
    match = engine.pair_match(a, b, "ctx")
    key = engine.store.key("fa", "fb")
    result = engine.align([a.page_count, b.page_count], 0, {1: (match, key)})
    assert result.rows == ca.build_rows([a.page_count, b.page_count], 0, {1: ca.align_pages(match)})
    assert [j for j, _ in result.moved] == [1]
    assert not engine.has_manual([key, None]) and not engine.has_locked([key])
    engine.store.fix_pages(key, 0, 0)
    assert engine.has_manual([None, key])


# --- preferências ------------------------------------------------------------------------------------
def test_compare_settings_give_align_options():
    assert DEFAULT_COMPARE.align_options == AlignOptions()
    assert CompareSettings(align_similarity=85).align_options.threshold == 0.85
