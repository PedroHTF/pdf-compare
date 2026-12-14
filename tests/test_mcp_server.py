"""Servidor MCP: ferramentas registradas e chamadas pelo protocolo (cliente em memória)."""

import json

import pytest

pytest.importorskip("mcp")
anyio = pytest.importorskip("anyio")

from mcp import Client  # noqa: E402

from app.mcp_server import create_server  # noqa: E402

EXPECTED = {"pdf_info", "extract_text", "search_pdfs", "compare_pdfs", "save_difference_report",
            "visual_difference"}


def _call(name, arguments):
    async def go():
        async with Client(create_server()) as client:
            return await client.call_tool(name, arguments)

    return anyio.run(go)


def _payload(result) -> dict:
    if getattr(result, "structured_content", None):
        return result.structured_content
    return json.loads(result.content[0].text)


def test_tools_are_listed_with_annotations():
    async def go():
        async with Client(create_server()) as client:
            return (await client.list_tools()).tools

    tools = {t.name: t for t in anyio.run(go)}
    assert set(tools) == EXPECTED
    assert tools["compare_pdfs"].annotations.read_only_hint is True
    assert tools["save_difference_report"].annotations.read_only_hint is False


def test_compare_through_the_protocol(make_pdf):
    a = make_pdf("v1.pdf", texts=["O prazo é de 30 dias"])
    b = make_pdf("v2.pdf", texts=["O prazo é de 45 dias"])
    result = _call("compare_pdfs", {"paths": [str(a), str(b)]})
    assert not result.is_error
    data = _payload(result)
    assert data["comparisons"][0]["changes"][0]["text_compared"] == "45"


def test_errors_reach_the_client(tmp_path):
    result = _call("pdf_info", {"path": str(tmp_path / "nada.pdf")})
    assert result.is_error
    assert "not found" in result.content[0].text
