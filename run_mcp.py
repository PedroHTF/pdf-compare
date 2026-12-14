"""Lançador do servidor MCP do PDF Compare (Claude Desktop, Claude Code e outros agentes).

Use o caminho completo deste arquivo na configuração do cliente MCP, por exemplo:
    python E:\\Claude_Projects\\pdf-compare\\run_mcp.py
"""

import sys

from app.mcp_server import main

if __name__ == "__main__":
    sys.exit(main())
