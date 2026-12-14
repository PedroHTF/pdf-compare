"""Funções do servidor MCP (sem o protocolo): informações, texto, pesquisa, comparação e relatório."""

import fitz
import pytest

from app.services import mcp_tools
from app.services.mcp_tools import ToolInputError


def test_pdf_info(make_pdf):
    path = make_pdf("a.pdf", texts=["Primeira página", ""])
    info = mcp_tools.pdf_info(str(path))
    assert info["name"] == "a.pdf"
    assert info["pages"] == 2
    assert info["encrypted"] is False
    assert info["pages_without_text"] == [2]


def test_missing_file_is_a_clear_error(tmp_path):
    with pytest.raises(ToolInputError, match="not found"):
        mcp_tools.pdf_info(str(tmp_path / "nada.pdf"))


def test_password(make_pdf):
    path = make_pdf("s.pdf", texts=["segredo"], user_pw="1234")
    with pytest.raises(ToolInputError):
        mcp_tools.pdf_info(str(path))
    with pytest.raises(ToolInputError):
        mcp_tools.pdf_info(str(path), password="errada")
    assert mcp_tools.pdf_info(str(path), password="1234")["encrypted"] is True


def test_extract_text_pages_and_limit(make_pdf):
    path = make_pdf("t.pdf", texts=["um", "dois", "tres"])
    out = mcp_tools.extract_text(str(path), pages="3, 1")
    assert [p["page"] for p in out["text"]] == [3, 1]
    assert "tres" in out["text"][0]["text"]
    assert mcp_tools.extract_text(str(path), max_chars=2)["truncated"] is True
    with pytest.raises(ToolInputError):
        mcp_tools.extract_text(str(path), pages="9")


def test_search_ignores_case_and_accents_by_default(make_pdf):
    a = make_pdf("a.pdf", texts=["A Ação foi proposta", "outra acao aqui"])
    b = make_pdf("b.pdf", texts=["nada"])
    out = mcp_tools.search_pdfs([str(a), str(b)], "acao")
    assert [r["count"] for r in out["results"]] == [2, 0]
    assert [m["page"] for m in out["results"][0]["matches"]] == [1, 2]
    assert "[Ação]" in out["results"][0]["matches"][0]["snippet"]
    assert mcp_tools.search_pdfs([str(a)], "acao", match_accents=True)["results"][0]["count"] == 1


def test_compare_two_versions(make_pdf):
    a = make_pdf("v1.pdf", texts=["O prazo é de 30 dias corridos"])
    b = make_pdf("v2.pdf", texts=["O prazo é de 45 dias corridos"])
    out = mcp_tools.compare_pdfs([str(a), str(b)])
    [pair] = out["comparisons"]
    assert (pair["base"], pair["compared"]) == ("v1.pdf", "v2.pdf")
    assert pair["counts"] == {"added": 0, "removed": 0, "changed": 1}
    assert pair["changes"] == [{"type": "changed", "page_base": 1, "text_base": "30",
                                "page_compared": 1, "text_compared": "45"}]


def test_identical_files(make_pdf):
    a = make_pdf("a.pdf", texts=["mesmo texto"])
    b = make_pdf("b.pdf", texts=["mesmo texto"])
    [pair] = mcp_tools.compare_pdfs([str(a), str(b)])["comparisons"]
    assert pair["identical"] is True and pair["changes"] == []


def test_chain_and_reference_modes(make_pdf):
    paths = [str(make_pdf(f"v{i}.pdf", texts=[f"versao numero {i}"])) for i in (1, 2, 3)]
    chain = mcp_tools.compare_pdfs(paths, mode="chain")["comparisons"]
    assert [(c["base"], c["compared"]) for c in chain] == [("v1.pdf", "v2.pdf"), ("v2.pdf", "v3.pdf")]
    ref = mcp_tools.compare_pdfs(paths, reference=3)["comparisons"]
    assert [(c["base"], c["compared"]) for c in ref] == [("v3.pdf", "v1.pdf"), ("v3.pdf", "v2.pdf")]
    with pytest.raises(ToolInputError):
        mcp_tools.compare_pdfs(paths, reference=4)
    with pytest.raises(ToolInputError):
        mcp_tools.compare_pdfs(paths[:1])


def test_options_override_the_profile(make_pdf):
    a = make_pdf("a.pdf", texts=["Valor total de 1.000,00 reais"])
    b = make_pdf("b.pdf", texts=["valor total de 1000 reais"])
    out = mcp_tools.compare_pdfs([str(a), str(b)])
    assert out["comparisons"][0]["counts"]["changed"] >= 1
    same = mcp_tools.compare_pdfs([str(a), str(b)], ignore_case=True, ignore_number_format=True)
    assert same["comparisons"][0]["identical"] is True
    assert same["options"]["ignore_case"] is True
    with pytest.raises(ToolInputError, match="profile"):
        mcp_tools.compare_pdfs([str(a), str(b)], profile="nenhum")


def test_max_changes_truncates(make_pdf):
    a = make_pdf("a.pdf", texts=["um dois tres quatro cinco seis sete oito"])
    b = make_pdf("b.pdf", texts=["um 2 tres 4 cinco 6 sete 8"])
    [pair] = mcp_tools.compare_pdfs([str(a), str(b)], max_changes=1)["comparisons"]
    assert len(pair["changes"]) == 1 and pair["truncated"] is True


def test_save_report_formats_and_no_overwrite(make_pdf, tmp_path):
    a = make_pdf("a.pdf", texts=["O prazo é de 30 dias"])
    b = make_pdf("b.pdf", texts=["O prazo é de 45 dias"])
    csv_path = tmp_path / "relatorio.csv"
    out = mcp_tools.save_difference_report([str(a), str(b)], str(csv_path))
    assert out["format"] == "csv" and csv_path.is_file()
    assert "45" in csv_path.read_text(encoding="utf-8-sig")
    with pytest.raises(ToolInputError, match="exists"):
        mcp_tools.save_difference_report([str(a), str(b)], str(csv_path))
    mcp_tools.save_difference_report([str(a), str(b)], str(csv_path), overwrite=True)

    pdf_path = tmp_path / "relatorio.pdf"
    mcp_tools.save_difference_report([str(a), str(b)], str(pdf_path))
    with fitz.open(str(pdf_path)) as doc:
        assert "45" in doc[0].get_text()

    with pytest.raises(ToolInputError):
        mcp_tools.save_difference_report([str(a), str(b)], str(tmp_path / "relatorio.docx"))
    with pytest.raises(ToolInputError):
        mcp_tools.save_difference_report([str(a), str(b)], "relativo.csv")


def test_visual_difference(make_pdf, qapp, tmp_path):
    a = make_pdf("a.pdf", texts=["igual"])
    path_b = tmp_path / "b.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "igual", fontsize=12)
    page.draw_rect(fitz.Rect(300, 400, 400, 500), color=(0, 0, 0), fill=(0, 0, 0))
    doc.save(str(path_b))
    doc.close()

    out = mcp_tools.visual_difference(str(a), str(path_b))
    assert out["different"] is True
    x0, y0, x1, y1 = out["b"]["areas"][0]
    assert x0 < 400 and x1 > 300 and y0 < 500 and y1 > 400
    assert mcp_tools.visual_difference(str(a), str(a))["different"] is False
    with pytest.raises(ToolInputError):
        mcp_tools.visual_difference(str(a), str(path_b), page_a=2)
