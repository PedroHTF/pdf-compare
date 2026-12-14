# PDF Compare

[English](README.md) · **Português**

Aplicativo para Windows que exibe de **2 a 6 PDFs lado a lado**, pesquisa em todos ao
mesmo tempo e avança ou retrocede página por página, em todos juntos ou em cada um separadamente.
Também destaca as diferenças de texto entre as versões, permite marcar as páginas (destaques,
formas, caixas de texto, balões, carimbos e notas) sem alterar os arquivos e exporta a
comparação como PDF ou PNG.
Os arquivos são processados somente no computador local.

Código-fonte: <https://github.com/PedroHTF/pdf-compare>

Gostou? [☕ Pague um café para o autor](https://www.buymeacoffee.com/phtf)

## Download

Baixe a versão mais recente em **[Releases](https://github.com/PedroHTF/pdf-compare/releases/latest)**:

- `PDFCompare-Setup-<versão>.exe`: instalador para Windows (recomendado). Cria atalho no Menu Iniciar,
  aparece em "Abrir com" para PDFs e abre arquivos de sessão `.pdfcompare` com duplo clique.
- `PDFCompare-<versão>-portable.zip`: versão portátil; extraia e rode `PDFCompare.exe`.
- `codigo-fonte-PDFCompare-<versão>.zip`: código-fonte completo (AGPL-3.0).

Na primeira execução o Windows SmartScreen pode avisar que o programa não é reconhecido
(ele não tem assinatura digital paga): clique em **Mais informações › Executar assim mesmo**.

## Como usar

| Quero… | Como |
|---|---|
| Abrir PDFs | Arraste os arquivos para a janela, ou **Adicionar PDFs…** (Ctrl+O). Até 6. |
| Abrir uma pasta inteira | **Arquivo › Abrir pasta…** (Ctrl+Shift+O): abre os PDFs da pasta em ordem de nome (até 6) |
| Reabrir arquivos usados antes | **Arquivo › Abertos recentemente** (PDFs e sessões) |
| Salvar e retomar o trabalho | **Arquivo › Salvar sessão…** (Ctrl+S) guarda os PDFs, a página de cada um e o zoom num arquivo `.pdfcompare`. **Abrir sessão…** restaura tudo |
| Abrir PDF com senha | O programa pede a senha (3 tentativas). **Pular este arquivo** abre os demais. A senha não é guardada. |
| Avançar/voltar **todos** juntos | **◀ Anterior / Próxima ▶** na barra, ou setas ← → / Page Up / Page Down |
| Avançar/voltar **um** PDF só | **◀ ▶** no cabeçalho do painel, ou digite o número da página no campo do painel |
| Desfazer ajustes individuais | **Realinhar** (Ctrl+L): todos voltam a mostrar a mesma página |
| Pesquisar em todos | Digite na caixa **Pesquisar** (Ctrl+F). Cada painel mostra quantas ocorrências tem |
| Ir à próxima ocorrência em **todos** | Enter ou F3 (Shift+Enter / Shift+F3 volta) |
| Ir à próxima ocorrência em **um** PDF | **▲ ▼** na etiqueta amarela do painel |
| Ver todas as ocorrências em lista | **Lista de ocorrências** (Ctrl+Shift+F): trecho e página de cada uma; clique para ir até ela |
| Ver as diferenças de texto | **Comparar texto** (Ctrl+D). F7 / Shift+F7 vão para a próxima / anterior diferença |
| Ver diferenças de imagem, assinatura, carimbo ou página escaneada | **Ferramentas › Diferença visual** (Ctrl+Shift+V): áreas diferentes ganham contorno tracejado. Funciona com ou sem **Comparar texto**; sensibilidade em **Configurações › Comparação** |
| Gerar a lista de mudanças | **Arquivo › Relatório de diferenças…** (Ctrl+Shift+R): página, texto antes e depois, em PDF, HTML ou CSV |
| Escolher o PDF de referência | Botão direito em um PDF › **Usar como referência da comparação**, ou **Ferramentas › Referência da comparação** |
| Comparar cada versão com a anterior | **Ferramentas › Referência da comparação › Em cadeia** (v1→v2→v3) |
| Alinhar páginas pelo conteúdo | **Alinhar por conteúdo** (Ctrl+Shift+L): páginas incluídas ou removidas aparecem com o painel vazio ao lado. ◀ ▶ de um painel escolhem qual página fica ao lado da referência; **Realinhar** desfaz |
| Ver todas as páginas em sequência | **Rolagem contínua** (Ctrl+Shift+C) |
| Ajustar o alinhamento na rolagem contínua | Arraste a alça embaixo de um espaço; botão direito › **Inserir espaço aqui**, **Remover este espaço** ou **Alinhar este trecho com…** (e clique no trecho correspondente em outro PDF) |
| Impedir que o alinhamento automático mude um espaço | Botão direito › **Travar este espaço** ou **Remover e travar este espaço**; **Navegar › Destravar todos os espaços** desfaz |
| Ver parágrafos que mudaram de lugar | **Navegar › Parágrafos movidos** (Ctrl+Shift+P), ou o selo roxo na rolagem contínua: os dois textos lado a lado, com as palavras alteradas em destaque |
| Forçar o alinhamento de trechos escolhidos | **Alinhar seleções** (Ctrl+Shift+A): arraste sobre um trecho em um PDF e depois sobre o correspondente em outro |
| Deixar cabeçalho/rodapé (e laterais) fora da comparação | Detectados ao abrir os PDFs; arraste as linhas tracejadas na página para ajustar, ou **Configurações › O que comparar** |
| Deixar páginas fora da comparação (capa, índice) | Botão direito na página › **Ignorar esta página na comparação**, ou **Ferramentas › Páginas ignoradas na comparação…** |
| Comparar só a página à vista | ▾ do botão **Comparar texto** › **Comparar só a página atual** |
| Passar de página rolando (uma página por vez) | Role além do fim da página; **Exibir › Rolar para a próxima página** liga/desliga; quantos dentes da roda em **Configurações › Geral** |
| Comparar PDFs grandes por partes | A comparação é feita em lotes de páginas (padrão: 50). **Comparar próximo lote ▶** (F8) na barra de status; Shift+F8 volta |
| Destacar, sublinhar ou tachar um trecho | Escolha a ferramenta na **barra de marcação** (Destacar: Ctrl+H) e arraste sobre o texto |
| Desenhar retângulo, elipse, linha, seta ou à mão livre | Escolha a ferramenta e arraste na página |
| Desenhar um polígono | Clique em cada vértice e dê duplo clique para terminar (Esc cancela) |
| Escrever na página | **Caixa de texto** (arraste a área) ou **Balão** (arraste do ponto indicado até onde fica o texto) |
| Carimbar ("Aprovado", "Revisar"…) | **Carimbo** — a seta ao lado escolhe o texto ou permite digitar outro |
| Adicionar uma nota | **Nota** (Ctrl+M) e clique no ponto da página. Passe o mouse sobre a nota para ler |
| Mover, redimensionar ou editar | Ferramenta **Selecionar** (ou Esc): arraste a marcação ou as alças dos cantos; duplo clique edita o texto |
| Copiar, colar, excluir | Ctrl+C, Ctrl+V (cola na página à vista), Delete. Botão direito mostra as opções |
| Desfazer / refazer | Ctrl+Z / Ctrl+Y |
| Trocar cor, preenchimento, espessura, opacidade, fonte | Barra de marcação: vale para as próximas marcações e para a selecionada |
| Ver todas as marcações | **Exibir › Lista de marcações** (Ctrl+Shift+P), com filtro por tipo e cor |
| Configurações (idiomas, cores, estilo padrão) | **Editar › Configurações…** (Ctrl+,) |
| Escolher como os PDFs são alinhados e comparados | **Editar › Configurações… › Alinhamento e comparação**: perfil (Padrão, Contratos, Tabelas e relatórios financeiros, PDFs escaneados, ou os seus), alinhar por parágrafo, frase, linha ou página inteira, limites de semelhança, como separar parágrafos, parágrafos movidos, destacar por caractere, palavra, frase ou parágrafo, e o que não conta como diferença (maiúsculas, acentos, pontuação, formato dos números) |
| Comparar tabelas célula a célula | **Configurações › Alinhamento e comparação › Tabelas**: *célula a célula* (linhas pela ordem, pela 1ª coluna ou em qualquer ordem; só números; tolerância numérica) ou *ignorar as tabelas* |
| Ver e comparar os marcadores (bookmarks) | **Exibir › Marcadores** (Ctrl+Shift+B): o sumário de cada PDF, com o que é novo, renomeado, removido ou está em outra página; um clique leva todos os PDFs ao marcador correspondente. Marcadores de mesmo título também podem ser pontos de alinhamento |
| Extrair, excluir, girar, reordenar, inserir, separar ou juntar páginas | **Arquivo › Editar páginas…** (Ctrl+Shift+E): em um PDF ou em **todos os PDFs abertos, pelo alinhamento** (páginas escolhidas na referência). Sempre gera arquivos novos, com os marcadores |
| Exportar | **Exportar…** (Ctrl+E): comparação lado a lado (posição atual ou todas), página atual de cada PDF, ou cada PDF com as anotações. PDF ou PNG |
| Pesquisar em PDF escaneado | **Ferramentas › Reconhecer texto em PDFs escaneados (OCR)** — requer o Tesseract (veja abaixo) |
| Zoom | Ctrl + roda do mouse, Ctrl++ / Ctrl+-, ou a lista de zoom (largura, página inteira, %) |
| Rolagem acompanhada | **Rolagem vinculada** (ligada por padrão): rolar um PDF rola os outros |
| Trocar o idioma (English / Português) | **Ferramentas › Idioma / Language** e reinicie o programa |
| Ver todos os atalhos | F1 |
| Saber se há versão nova | O programa avisa na barra de status (no máximo uma vez por dia; desligue em **Editar › Configurações… › Geral**). **Ajuda › Verificar atualizações agora** consulta na hora |

**Modelo de navegação.** Todos os PDFs compartilham uma posição. Os botões de um painel
deslocam só aquele documento. Depois disso, ao avançar todos juntos, a diferença é mantida,
o que permite comparar versões com páginas a mais ou a menos. Quando um PDF não tem página
naquela posição, o painel avisa e indica como trazê-lo de volta.

**Pesquisa.** Por padrão ignora maiúsculas e acentos ("acao" encontra "Ação"). Em **Opções**
dá para diferenciar maiúsculas, exigir palavra inteira ou considerar acentos. Também encontra
frases e palavras hifenizadas na quebra de linha. PDFs escaneados (somente imagem) passam a
ser pesquisáveis com o OCR ligado.

**Idioma.** A interface existe em inglês e em português. Na primeira execução o programa usa o
idioma do Windows (português se o sistema estiver em português; inglês nos demais casos). Para
trocar, use **Ferramentas › Idioma / Language** e reinicie o programa.

**Comparar texto.** O primeiro PDF aberto é a referência; cada um dos outros é comparado com ele,
palavra por palavra. Cores: **verde** = incluído, **vermelho** (tachado) = removido,
**azul** = alterado. A comparação ignora quebras de linha e de página (texto que só mudou de
página não aparece como diferença) e a pontuação nas bordas das palavras; maiúsculas e acentos
contam (tudo isso pode ser mudado em **Configurações › Alinhamento e comparação**, junto com destacar
por caractere, frase ou parágrafo). A barra de status mostra o total por PDF. As cores podem ser trocadas em
**Editar › Configurações… › Comparação**.

**Diferença visual (opcional).** Compara a aparência das páginas pixel a pixel: renderiza as duas
páginas lado a lado em tons de cinza, calcula a diferença e agrupa as áreas alteradas. Encontra o que a
comparação de texto não vê (imagens, assinaturas, carimbos, tabelas desenhadas, PDFs escaneados sem OCR).
É calculada para as páginas à vista e fica em memória; a sensibilidade (1–100 %) e a cor ficam em
**Configurações › Comparação**.

**Relatório de diferenças.** Lista cada mudança de texto (incluído, removido, alterado) com as páginas e o
texto antes e depois, para cada comparação (referência ou cadeia). **PDF** para enviar ou imprimir,
**HTML** para abrir no navegador e **CSV** para o Excel (separador ";" em português).

**Referência e cadeia.** Por padrão, cada PDF é comparado com o 1º. Dá para escolher outro PDF
como referência (etiqueta **Referência** no cabeçalho) ou comparar **em cadeia**: o 2º com o 1º,
o 3º com o 2º, e assim por diante.

**Alinhamento por conteúdo.** O texto de cada PDF é dividido em parágrafos (um parágrafo cortado
por uma quebra de página é juntado de novo) e cada parágrafo recebe uma nota de semelhança, palavra
por palavra, com os parágrafos do outro PDF. A partir de 70% (ajustável em Configurações ›
Alinhamento e comparação, onde também dá para alinhar por frase, linha ou página inteira e ligar ou
desligar cada etapa) eles são considerados o mesmo parágrafo. Os pares
que seguem a ordem nos dois PDFs são alinhados; entre eles, parágrafos muito reescritos, divididos em
dois ou juntados em um também são pareados pela ordem. Os que mudaram de lugar aparecem como
**parágrafos movidos**: na rolagem contínua, o parágrafo e o lugar onde ele estava ganham um selo
roxo, e um clique abre a comparação lado a lado (também em Navegar › Parágrafos movidos, Ctrl+Shift+P).
Cada página fica ao lado da página da referência com que mais compartilha conteúdo. Páginas que
existem só em um PDF aparecem com o painel vazio nos outros, com uma explicação. Páginas sem texto
são pareadas pela ordem. Os ajustes manuais (◀ ▶ do painel, página digitada,
espaços e trechos) ficam salvos para aqueles PDFs (pelo conteúdo) e voltam ao abri-los de novo;
**Realinhar** desfaz todos.

**Rolagem contínua.** Mostra as páginas uma embaixo da outra (**Exibir › Rolagem contínua**). Com o
alinhamento por conteúdo ligado, entram **espaços de alinhamento** do tamanho do conteúdo incluído
ou removido, no lugar onde ele estaria, para que os trechos iguais fiquem na mesma altura em todos os
PDFs. Quando as páginas quebram em pontos diferentes, também entram espaços nas quebras. Quando o
alinhamento automático erra (ex.: PDFs escaneados), arraste a alça de um espaço, insira ou remova um
espaço, ou use **Alinhar este trecho com…**. Um espaço aumentado ou inserido à mão vale até o próximo
trecho igual; um espaço removido (ou diminuído) não é recriado mais abaixo enquanto a diferença
continuar. Um espaço **travado** (cadeado) não muda com o alinhamento automático e continua depois de
**Realinhar**. Com **Alinhar seleções** (Ctrl+Shift+A), arraste sobre um trecho em um PDF e depois
sobre o trecho correspondente em outro: o início e o fim dos dois ficam na mesma altura (barra verde
na margem; botão direito sobre ela desfaz).

**Comparação em lotes.** Em PDFs grandes a comparação é dividida em lotes de páginas do 1º PDF
(os outros acompanham o alinhamento de cada painel). A barra de status mostra "Lote 2 de 8 ·
páginas 51–100", com **◀** e **Comparar próximo lote ▶** (F8). Ela roda em segundo plano, com
progresso e botão **Cancelar**, sem travar o programa. Em **Editar › Configurações… › Comparação**:
- **Páginas por lote** (ou "Tudo de uma vez");
- **Comparar o próximo lote:** ao clicar, ou automaticamente em segundo plano, escolhendo
  quantos lotes preparar à frente e se deve pausar enquanto você rola as páginas ou faz marcações;
- **Quando o alinhamento mudar** (◀ ▶ de um painel, página digitada ou Realinhar): o programa
  espera você terminar de ajustar e mostra **Recomparar** na barra de lotes; até lá, a comparação
  atual continua na tela. Também dá para escolher recomparar automaticamente. Lotes com as mesmas
  páginas vêm do cache, e ir à próxima diferença (F7) nunca refaz a comparação;
- **Comparações salvas:** os lotes comparados ficam guardados (`%APPDATA%\PDFCompare\PDF Compare\comparacoes`),
  identificados pelo conteúdo dos PDFs, e são reaproveitados ao reabrir os mesmos arquivos.
  Os não usados são apagados depois de N dias (ou nunca); **Limpar cache agora** apaga tudo.

**Marcações.** Destaques, formas, textos, carimbos e notas ficam guardados na pasta de dados do programa
(`%APPDATA%\PDFCompare\PDF Compare\anotacoes`), um arquivo por documento, identificado pelo
conteúdo do PDF — reaparecem mesmo se o arquivo for renomeado ou movido. **O PDF original
nunca é alterado.** Para levar as anotações junto, use **Exportar… › Cada PDF inteiro com as
anotações** (gera um novo PDF com anotações de verdade, editáveis em outros leitores) ou marque
**Incluir minhas marcações** nas outras opções de exportação.

**Exportar.** Em PDF o texto continua selecionável; em PNG gera uma imagem por posição
(`comparacao_001.png`, `comparacao_002.png`…), com a resolução escolhida.

**OCR (opcional).** Usa o [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) por meio do
PyMuPDF. Ele não vem com o programa: instale-o à parte (no Windows, o instalador da
[UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)); o inglês já vem incluído e,
para PDFs em português, marque também o idioma **Portuguese** na instalação.
O programa procura o Tesseract na variável `TESSDATA_PREFIX` e nas pastas padrão de instalação.
O idioma padrão do OCR é o inglês, `eng` (mude em **Editar › Configurações…** ou **Ferramentas › Idioma do OCR…**, por exemplo
`por` ou `eng+por`).
Só as páginas sem texto e com imagem passam pelo OCR, que leva alguns segundos por página; o
resultado serve para pesquisar e comparar, e o PDF não é alterado. Sem o Tesseract, o programa
avisa e continua funcionando normalmente.

## Uso com o Claude e outros agentes de IA (MCP)

O PDF Compare tem um **servidor MCP** (Model Context Protocol): o Claude Desktop, o Claude Code e
outros agentes podem usá-lo no seu computador. Ele roda como um processo separado, a partir do
código-fonte, e conversa com o agente pelo stdin/stdout. Os arquivos não saem do seu computador por ele.

| Ferramenta | O que faz |
|---|---|
| `pdf_info` | Páginas, tamanho, metadados, marcadores e quais páginas não têm texto (provavelmente escaneadas) |
| `extract_text` | Texto das páginas escolhidas (`1-3, 7`) |
| `search_pdfs` | Procura uma palavra ou frase em 1 a 6 PDFs, com a página e o trecho |
| `compare_pdfs` | Diferenças de texto entre 2 a 6 versões (com uma referência ou em cadeia), com a página e o texto antes e depois. Aceita os perfis de comparação e as opções de "o que não conta como diferença" |
| `save_difference_report` | Grava o relatório de diferenças em PDF, HTML ou CSV (nunca substitui um arquivo sem pedir) |
| `visual_difference` | Áreas com aparência diferente entre duas páginas (imagens, assinaturas, carimbos, páginas escaneadas) |

**Instalar** (uma vez, na pasta do projeto):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-mcp.txt
```

**Claude Code** (troque os caminhos pela sua pasta):

```bash
claude mcp add pdf-compare -- E:\Claude_Projects\pdf-compare\.venv\Scripts\python.exe E:\Claude_Projects\pdf-compare\run_mcp.py
```

**Claude Desktop:** **Settings › Developer › Edit Config** abre o `claude_desktop_config.json`
(`%APPDATA%\Claude`). Inclua o servidor e reinicie o Claude Desktop:

```json
{
  "mcpServers": {
    "pdf-compare": {
      "command": "E:\\Claude_Projects\\pdf-compare\\.venv\\Scripts\\python.exe",
      "args": ["E:\\Claude_Projects\\pdf-compare\\run_mcp.py"]
    }
  }
}
```

Depois é só pedir, por exemplo: *"Compare E:\contratos\v1.pdf e E:\contratos\v2.pdf e liste o que mudou"*.
Os caminhos precisam ser completos. As mensagens de erro seguem `PDFCOMPARE_LANG` (`en` por padrão, `pt` em português).
Para testar o servidor sem o Claude: `npx @modelcontextprotocol/inspector .venv\Scripts\python.exe run_mcp.py`.

## Licença

Software livre sob a **GNU AGPL v3 ou posterior** (arquivo [LICENSE](LICENSE)). A licença é
obrigatória porque o programa usa o PyMuPDF/MuPDF, que é AGPL. No programa: **Ajuda › Licença e créditos…**.

- **Pode:** usar para qualquer fim (inclusive comercial), estudar, modificar e distribuir, de graça ou cobrando.
- **Ao distribuir:** entregar o código-fonte completo, manter os avisos de copyright e a licença,
  e manter versões modificadas sob a AGPL. Usar sem distribuir não gera obrigação.
- **Como cumprir:** o `build.ps1` já coloca `LICENCA.txt` e `codigo-fonte-PDFCompare-<versão>.zip`
  dentro de `dist\PDFCompare`. Distribuindo a pasta inteira, o código-fonte vai junto.
  O código também está publicado em <https://github.com/PedroHTF/pdf-compare>, e o link
  aparece no programa (**Sobre** e **Licença e créditos**).
- **Autoria:** troque "Os autores do PDF Compare" pelo seu nome em `app/__init__.py` (`__author__`).

Componentes de terceiros e licenças: PyMuPDF/MuPDF (AGPL-3.0), PySide6/Qt (LGPL-3.0), Python (PSF)
e o carregador do PyInstaller (GPL-2.0 com exceção). Os textos completos estão em `licenses/`.
O Tesseract OCR (Apache-2.0) é opcional, instalado pelo usuário e não é distribuído com o programa.
As versões exatas usadas no build estão em `requirements-lock.txt`.

## Desenvolvimento

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m app.main                      # executar
python -m app.main a.pdf b.pdf          # executar já abrindo arquivos
python -m app.main trabalho.pdfcompare  # executar abrindo uma sessão salva
python -m pytest                        # testes (lógica e interface, sem abrir janelas)
                                        # os testes de OCR real só rodam se o Tesseract estiver instalado
```

### Gerar o executável

```bash
powershell -ExecutionPolicy Bypass -File build.ps1
```

O build roda os testes antes e gera `dist\PDFCompare\PDFCompare.exe`. Para distribuir,
copie a pasta `dist\PDFCompare` inteira.

### Gerar o instalador

Com o [Inno Setup 6](https://jrsoftware.org/isinfo.php) instalado, depois do `build.ps1`:

```bash
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DAppVersion=0.4.0 installer.iss
```

O instalador fica em `dist\installer\`.

### Publicar uma versão

O GitHub gera tudo sozinho (`.github/workflows/release.yml`): testes, executável, instalador,
pacote portátil e código-fonte. Para lançar:

1. Atualize `__version__` em `app/__init__.py` e escreva as novidades em `CHANGELOG.md`: uma seção
   `## [versão]` com `### Resumo` (português) e `### Summary` (inglês) curtos, que viram o "O que mudou"
   da Release, junto com os passos de download de `.github/release-template.md`. Faça o merge na `main`.
2. Crie e envie a tag com o mesmo número:
   ```bash
   git tag v0.4.0
   git push origin v0.4.0
   ```
3. Em alguns minutos a Release aparece em **Releases**, com os arquivos para download.
   Se a tag não bater com `__version__`, o workflow para com erro.

Em cada pull request o mesmo workflow roda sem publicar nada; os arquivos gerados ficam em
**Actions › (execução) › Artifacts**, para testar antes do lançamento.

### Estrutura

```
app/
  main.py                  ponto de entrada
  model/session.py         PDF aberto (arquivo + deslocamento de alinhamento)
  services/navigation.py   posição global, ajustes por PDF, ocorrências (sem Qt)
  services/text_index.py   extração de palavras com posição, normalização de texto
  services/search.py       pesquisa de palavras e frases
  services/indexer.py      indexação em segundo plano sem travar a interface (e OCR, se ligado)
  services/text_diff.py    comparação de texto palavra por palavra
  services/diff_batches.py lotes de páginas e cache das comparações em disco
  services/batch_runner.py execução dos lotes em segundo plano
  services/content_align.py alinhamento por conteúdo (páginas e linhas iguais) e ajustes manuais
  services/strip_layout.py disposição da rolagem contínua com os espaços de alinhamento
  services/visual_diff.py  diferença visual (pixel a pixel) entre páginas
  services/report.py       relatório de diferenças em PDF, HTML e CSV
  services/updates.py      aviso de nova versão (consulta a última Release no GitHub)
  services/annotations.py  marcações (destaques, formas, textos, carimbos, notas) fora do PDF; PDF anotado
  services/preferences.py  cores da comparação e estilo padrão das marcações
  services/export.py       exportação lado a lado e das páginas atuais (PDF/PNG)
  services/workspace.py    abrir pasta, arquivos recentes e sessões (.pdfcompare)
  services/ocr.py          OCR opcional com Tesseract (detecção e reconhecimento)
  i18n.py                  idioma da interface (tr); i18n_en.py tem as traduções para o inglês
  ui/main_window.py        janela, menus, barras, grade, arrastar e soltar
  ui/pane.py               painel de um PDF (renderização, destaques, controles)
  ui/continuous.py         desenho da rolagem contínua (páginas cortadas nos espaços)
  ui/search_bar.py         barra de pesquisa
  ui/results_panel.py      lista de ocorrências (trecho + página)
  ui/marks_panel.py        lista de marcações com filtros
  ui/mark_widgets.py       botão de cor e barra de estilo das marcações
  ui/settings_dialog.py    janela de Configurações
  ui/export_dialog.py      diálogo de exportação
  ui/widgets.py            componentes auxiliares
  ui/style.py              estilos (tema claro e escuro)
  ui/resources.py          acesso ao ícone e ao logo
  resources/logo.svg       logo (fonte); app.ico e logo_256.png são gerados a partir dele
  legal.py                 dados de licença e componentes de terceiros
  ui/license_dialog.py     janela "Licença e créditos"
tools/make_icon.py         regenera app.ico e logo_256.png após editar o logo.svg
installer.iss              configuração do instalador (Inno Setup)
.github/workflows/         build automático e publicação de Releases
tools/make_source_zip.py   gera o pacote de código-fonte que acompanha o .exe
licenses/                  textos completos das licenças (AGPL, LGPL, GPL, PSF, PyInstaller)
tests/                     testes de cada serviço e da interface
samples/                   PDFs de exemplo
```

### Decisões técnicas

- **PyMuPDF** para renderização e extração de texto com coordenadas (necessárias para destacar).
- A indexação roda em fatias de tempo na thread principal, porque o PyMuPDF não suporta
  múltiplas threads. A interface continua respondendo e a pesquisa já funciona com as páginas
  indexadas, atualizando quando termina.
- Renderização só da página visível, com cache pequeno por painel e nitidez em telas de alta resolução.
- Preferências (zoom, opções de pesquisa, tamanho da janela, última pasta, listas laterais,
  recentes, OCR, cores e estilo das marcações) ficam salvas entre execuções.
- A comparação de texto é feita em dois níveis (linhas, depois palavras dentro das linhas
  diferentes) com `difflib`, para continuar rápida em documentos longos. Ela roda em uma thread
  separada sobre as palavras já extraídas (nunca o PyMuPDF), lote a lote, com cache em disco.
- Os textos do código são escritos em português e passam por `tr()`; as traduções para o inglês
  ficam em `app/i18n_en.py`. O teste `tests/test_i18n.py` falha se algum texto ficar sem tradução.
- Toda a lógica nova (diferenças, marcações, exportação, sessões, OCR) fica em `app/services`,
  sem Qt, e é testada diretamente.
