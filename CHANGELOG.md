# Novidades / Changelog

Cada versão tem um `### Resumo` (português) e um `### Summary` (inglês) curtos: eles viram o texto
"O que mudou" / "What's new" da Release no GitHub (`tools/release_notes.py`). Os detalhes vêm depois.

## [Não lançado]

### Resumo

- **Servidor MCP:** o Claude Desktop, o Claude Code e outros agentes de IA podem usar o PDF Compare para ver informações e o texto de PDFs, pesquisar, comparar versões, gravar o relatório de diferenças e achar diferenças visuais (`run_mcp.py`, veja o README).

### Summary

- **MCP server:** Claude Desktop, Claude Code and other AI agents can use PDF Compare to read PDF details and text, search, compare versions, save the difference report and find visual differences (`run_mcp.py`, see the README).

## [0.6.0] - 2026-12-12

### Resumo

- **Alinhamento e comparação sob seu controle:** nova aba nas Configurações com perfis (Padrão, Contratos, Tabelas e relatórios financeiros, PDFs escaneados, ou os seus) e cada opção do alinhamento: alinhar por parágrafo, frase, linha ou página inteira, limites de semelhança, como separar parágrafos e parágrafos movidos.
- **O que conta como diferença:** ignorar maiúsculas, acentos, pontuação ou o formato dos números (1.000,00 = 1000), e destacar por caractere, palavra, frase ou parágrafo.
- **Tabelas:** comparadas célula a célula (linhas pela ordem, pela 1ª coluna ou em qualquer ordem, só números, com tolerância) ou deixadas de fora.
- **Marcadores (bookmarks):** painel com o sumário de cada PDF e as diferenças; um clique leva todos ao mesmo capítulo; podem servir de pontos de alinhamento e entram no relatório.
- **Editar páginas:** extrair, excluir, girar, reordenar, inserir, separar e juntar, em um PDF ou em todos os alinhados de uma vez. Sempre gera arquivos novos.

### Summary

- **Alignment and comparison under your control:** a new Settings tab with profiles (Default, Contracts, Tables and financial reports, Scanned PDFs, or your own) and every alignment option: align by paragraph, sentence, line or whole page, similarity thresholds, how paragraphs are split, and moved paragraphs.
- **What counts as a difference:** ignore case, accents, punctuation or number format (1.000,00 = 1000), and highlight by character, word, sentence or paragraph.
- **Tables:** compared cell by cell (rows by order, by the 1st column or in any order, numbers only, with tolerance) or left out.
- **Bookmarks:** a panel with each PDF's outline and its differences; a click takes every PDF to the same chapter; they can be alignment points and appear in the report.
- **Edit pages:** extract, delete, rotate, reorder, insert, split and merge, in one PDF or in all aligned PDFs at once. Always creates new files.

### Português

**Configurações › Alinhamento e comparação** (nova aba)
- Perfis prontos e perfis salvos por você (Salvar como…, Excluir). Mexer numa opção muda o perfil para
  "Personalizado"; a sessão salva (.pdfcompare) guarda o perfil em uso e o reaplica ao abrir.
- Alinhar por: parágrafo (padrão), frase, linha ou página inteira (só pareia as páginas).
- Semelhança mínima (saiu de "O que comparar"), limite entre parágrafos já pareados, títulos curtos,
  aceitar parágrafo dividido/juntado, detectar parágrafos movidos e tamanho mínimo, ignorar texto
  repetido.
- Como separar parágrafos: espaço entre linhas, recuo, linha curta, itens de lista, exigir fim de
  frase, juntar na quebra de página, tamanho máximo.
- Destacar as diferenças por caractere (só as letras trocadas; posição estimada), palavra, frase
  inteira ou parágrafo inteiro.
- Não conta como diferença: maiúsculas, acentos, pontuação nas pontas, formato dos números.
- Avançado (escondido): limites de desempenho.
- Os padrões são o comportamento da v0.5.0, e os resultados já salvos no cache continuam valendo.

**Tabelas**
- Como texto corrido (padrão), célula a célula ou ignoradas. Nos dois últimos modos, o texto das
  tabelas sai do alinhamento por parágrafos. As tabelas são procuradas pela grade desenhada; tabelas
  sem linhas continuam como texto.
- Célula a célula: tabelas e colunas pareadas pelo cabeçalho; linhas pela ordem, pela 1ª coluna
  (chave) ou pelo conteúdo em qualquer ordem; só valores numéricos; tolerância absoluta e relativa.
  Células alteradas, linhas e colunas incluídas ou removidas são destacadas e entram no relatório.

**Marcadores (Exibir › Marcadores, Ctrl+Shift+B)**
- Árvore de marcadores de cada PDF, com novo, renomeado, página diferente da esperada e os que só
  existem na referência.
- Clique leva à página; os outros PDFs vão ao marcador correspondente (opção no painel).
- Opção para usar marcadores de mesmo título como pontos de alinhamento (os ajustes feitos à mão
  têm prioridade) e para listar as diferenças no relatório.

**Editar páginas (Arquivo › Editar páginas…, Ctrl+Shift+E)**
- Extrair, excluir, girar, reordenar, inserir páginas de outro PDF, separar (por intervalos, a cada N
  páginas ou por marcadores) e juntar (em sequência ou intercalando as páginas correspondentes).
- Em um PDF ou em todos os PDFs abertos, pelo alinhamento: as páginas são escolhidas na referência e,
  em cada versão, entram as correspondentes (também as páginas incluídas no meio do trecho).
- Prévia antes de salvar; os PDFs abertos não mudam; arquivos novos, sem sobrescrever, com os
  marcadores das páginas mantidas.

### English

**Settings › Alignment and comparison** (new tab)
- Built-in profiles and profiles you save (Save as…, Delete). Changing an option switches the profile
  to "Custom"; a saved session (.pdfcompare) keeps the profile in use and applies it when opened.
- Align by: paragraph (default), sentence, line or whole page (pairs pages only).
- Minimum similarity (moved from "What to compare"), threshold between paired paragraphs, short
  titles, accept split/merged paragraphs, detect moved paragraphs and minimum size, ignore repeated text.
- How to split paragraphs: line spacing, indent, short line, list items, require a sentence end, join
  across page breaks, maximum length.
- Highlight differences by character (only the changed letters; estimated position), word, whole
  sentence or whole paragraph.
- Not a difference: case, accents, punctuation at word ends, number format.
- Advanced (hidden): performance limits.
- Defaults are the v0.5.0 behavior, and results already in the cache stay valid.

**Tables**
- As running text (default), cell by cell or ignored. In the last two modes the table text leaves the
  paragraph alignment. Tables are found by their drawn grid; tables without lines stay as text.
- Cell by cell: tables and columns paired by header; rows by order, by the 1st column (key) or by
  content in any order; numbers only; absolute and relative tolerance. Changed cells and added or
  removed rows and columns are highlighted and listed in the report.

**Bookmarks (View › Bookmarks, Ctrl+Shift+B)**
- Each PDF's bookmark tree, with new, renamed, unexpected page and the ones only in the reference.
- A click goes to the page; the other PDFs go to the matching bookmark (option in the panel).
- Option to use same-title bookmarks as alignment points (manual adjustments take priority) and to
  list the differences in the report.

**Edit pages (File › Edit pages…, Ctrl+Shift+E)**
- Extract, delete, rotate, reorder, insert pages from another PDF, split (by ranges, every N pages or
  by bookmarks) and merge (in sequence or interleaving the matching pages).
- In one PDF or in all open PDFs following the alignment: pages are chosen in the reference and each
  version gets the matching ones (including pages added inside the range).
- Preview before saving; the open PDFs are not changed; new files, never overwriting, with the
  bookmarks of the kept pages.

## [0.5.0] - 2026-12-02

### Resumo

- **Alinhamento por parágrafos:** o alinhamento por conteúdo agora compara parágrafos inteiros, com uma nota de semelhança palavra por palavra (70% por padrão, ajustável). Parágrafos reescritos, divididos ou juntados continuam alinhados.
- **Parágrafos movidos:** quando um parágrafo muda de lugar, ele e o lugar onde estava ganham um selo roxo na rolagem contínua; um clique abre a comparação lado a lado, com as palavras alteradas em destaque.

### Summary

- **Paragraph alignment:** align by content now compares whole paragraphs with a word-by-word similarity score (70% by default, adjustable). Rewritten, split or merged paragraphs stay aligned.
- **Moved paragraphs:** when a paragraph changes place, it and the place where it was get a purple badge in continuous scrolling; a click opens a side-by-side comparison with the changed words highlighted.

### Português

**Alinhamento por conteúdo**
- O texto é dividido em parágrafos (espaço entre linhas, recuo, fim de frase, itens de lista; um
  parágrafo cortado pela quebra de página é juntado). Antes, as linhas eram comparadas uma a uma, em
  ordem, e um trecho que mudava de lugar se perdia (virava "removido" num ponto e "incluído" em outro).
- Cada parágrafo recebe uma nota de semelhança com os do outro PDF, palavra por palavra e na ordem.
  A partir do limite (Configurações › O que comparar › Semelhança mínima entre parágrafos, 70% por
  padrão) eles são o mesmo parágrafo. Títulos curtos só valem se forem iguais.
- Fica a maior sequência de pares que segue a ordem nos dois PDFs. Entre esses pares, o que sobrou é
  pareado pela ordem com um limite menor, aceitando um parágrafo dividido em dois ou dois juntados em um.
- Parágrafos movidos: pares fora de ordem e inconfundíveis (texto padrão repetido não conta). Na
  rolagem contínua, o parágrafo ganha uma barra roxa e o selo "comparar"; o lugar onde ele estaria no
  outro PDF (normalmente um espaço de alinhamento) ganha o mesmo selo. Clique no selo, use o botão
  direito › Comparar o parágrafo movido ou Navegar › Parágrafos movidos (Ctrl+Shift+P): a lista mostra
  os dois textos lado a lado, com as palavras alteradas em destaque, e leva até cada um.
- As páginas lado a lado passam a ser escolhidas pelos parágrafos pareados (também os alterados).

### English

**Align by content**
- The text is split into paragraphs (line spacing, indentation, sentence end, list items; a paragraph
  cut by a page break is joined). Before, lines were compared one by one, in order, and a passage that
  changed place was lost (shown as "removed" in one place and "added" in another).
- Each paragraph gets a similarity score against the other PDF's paragraphs, word by word and in
  order. From the threshold on (Settings › What to compare › Minimum similarity between paragraphs, 70% by
  default) they are the same paragraph. Short titles only count when equal.
- The longest sequence of pairs that follows the order in both PDFs is kept. Between those pairs, what
  is left is paired by order with a lower threshold, accepting a paragraph split in two or two merged
  into one.
- Moved paragraphs: out-of-order pairs that cannot be mistaken (repeated boilerplate does not count).
  In continuous scrolling the paragraph gets a purple bar and a "compare" badge; the place where it
  would be in the other PDF (usually an alignment space) gets the same badge. Click the badge, use
  right-click › Compare the moved paragraph or Navigate › Moved paragraphs (Ctrl+Shift+P): the list
  shows both texts side by side, with the changed words highlighted, and takes you to each one.
- Side-by-side pages are now chosen from the paired paragraphs (changed ones included).

## [0.4.0] — 2026-11

### Resumo

- **Alinhamento corrigido e com mais controle:** remover um espaço agora o remove de fato; espaços podem ser **travados** (o alinhamento automático não os muda nem recria); e **Alinhar seleções** (Ctrl+Shift+A) força dois trechos escolhidos por você a ficarem lado a lado.
- **Escolha o que comparar:** cabeçalho, rodapé e laterais podem ficar de fora. O cabeçalho e o rodapé são detectados ao abrir os PDFs, e as linhas se ajustam arrastando na própria página. Páginas inteiras (capa, índice) também podem ser ignoradas.
- **A comparação segue o seu alinhamento:** trechos e páginas que você alinhou à mão são comparados entre si.
- **Comparar só a página atual:** pelo menu ▾ do botão Comparar texto; acompanha quando você muda de página.
- **Uma página por vez:** a roda do mouse passa para a página seguinte ao chegar ao fim (quantos dentes, nas Configurações).

### Summary

- **Alignment fixed and more control:** removing a space really removes it; spaces can be **locked**; **Align selections** (Ctrl+Shift+A) lines up two passages you choose.
- **Choose what to compare:** leave out header, footer and sides (header/footer detected automatically, lines draggable on the page) and whole pages such as covers or contents.
- **The comparison follows your manual alignment.**
- **Compare only the current page**, following as you navigate.
- **One page at a time:** the mouse wheel turns to the next page at the end (number of notches in Settings).

### Português

**Alinhamento por conteúdo (rolagem contínua)**
- Correção: remover um espaço de alinhamento agora o remove de fato. Antes, o alinhamento automático
  recriava o espaço logo abaixo (na âncora seguinte) e podia sobrar uma faixa laranja. Agora a diferença
  é aceita até os PDFs voltarem a coincidir sozinhos. Diminuir um espaço pela alça segue a mesma regra.
- Travar espaços (botão direito › Travar este espaço / Remover e travar este espaço): um espaço travado
  não é alterado nem recriado pelo alinhamento automático, não se arrasta por engano e continua depois
  de "Realinhar". Aparece com um cadeado; Navegar › Destravar todos os espaços desfaz.
- Alinhar seleções (Ctrl+Shift+A): arraste sobre um trecho em um PDF e depois sobre o trecho
  correspondente em outro. O início e o fim dos dois trechos ficam na mesma altura, com prioridade sobre
  o alinhamento automático. Os trechos alinhados ganham uma barra verde na margem; botão direito sobre
  eles desfaz.

**O que entra na comparação**
- Ignorar cabeçalho e/ou rodapé (Configurações › Comparação): faixas no topo e na base de cada página,
  em % da altura, ficam fora da comparação de texto, do relatório, da diferença visual e do alinhamento
  por conteúdo. Aparecem sombreadas nas páginas.
- Ignorar páginas (botão direito na página › Ignorar esta página na comparação, ou Ferramentas › Páginas
  ignoradas na comparação…, ex.: "1-3, 7"): para capa, índice etc. Lembradas ao reabrir o mesmo PDF.
- A comparação segue o alinhamento feito à mão (opção, ligada por padrão): cada trecho alinhado por
  seleção (ou página fixada ao lado da referência) é comparado com o trecho correspondente.
- Comparar só a página atual: menu ▾ do botão "Comparar texto" (ou Ferramentas › Abrangência da
  comparação). A comparação acompanha quando você muda de página.

- Faixas na própria página: com a comparação ligada, as linhas do cabeçalho e do rodapé podem ser
  arrastadas na página (a partir da borda, para criar uma faixa).
- Cabeçalho e rodapé detectados ao abrir os PDFs: texto que se repete no topo e na base das páginas
  (números trocados, ex.: "Página 3 de 10"), até 40% do topo e da base. Pode ser desligado em
  Configurações › O que comparar.
- Faixas nas laterais (esquerda e direita), desligadas por padrão.

**Visualização**
- Uma página por vez: rolar com a roda do mouse além do fim da página abre a seguinte (e além do início,
  a anterior, mostrando o fim dela). Exibir › Rolar para a próxima página liga/desliga; em Configurações ›
  Geral, escolha quantos dentes da roda (1 a 10) passam de página.

### English

**Content alignment (continuous scrolling)**
- Fix: removing an alignment space now really removes it. Previously, automatic alignment recreated it
  just below (at the next anchor) and an orange strip could be left behind. The difference is now
  accepted until the PDFs line up again on their own. Shrinking a space with its handle follows the same rule.
- Lock spaces (right-click › Lock this space / Remove and lock this space): a locked space is not changed
  or recreated by automatic alignment, can't be dragged by accident and is kept by "Realign". It shows a
  padlock; Navigate › Unlock all spaces undoes it.
- Align selections (Ctrl+Shift+A): drag over a passage in one PDF, then over the matching passage in
  another. The start and end of both passages are lined up, overriding automatic alignment. Aligned
  passages get a green bar in the margin; right-click on it to undo.

**What is compared**
- Ignore header and/or footer (Settings › Comparison): bands at the top and bottom of every page, in % of
  its height, are left out of the text comparison, the report, the visual difference and content
  alignment. They are shaded on the pages.
- Ignore pages (right-click a page › Ignore this page in the comparison, or Tools › Ignored pages…,
  e.g. "1-3, 7"): for covers, tables of contents etc. Remembered when the same PDF is opened again.
- The comparison follows manual alignment (option, on by default): each passage aligned by selection
  (or page pinned next to the reference) is compared with its matching passage.
- Compare only the current page: ▾ menu of the "Compare text" button (or Tools › Comparison scope).
  The comparison follows as you change pages.

- Bands on the page itself: with the comparison on, the header and footer lines can be dragged on the
  page (from the edge, to create a band).
- Header and footer detected when opening PDFs: text repeated at the top and bottom of the pages
  (numbers ignored, e.g. "Page 3 of 10"), up to 40% from the top and bottom. Can be turned off in
  Settings › What to compare.
- Side bands (left and right), off by default.

**Viewing**
- One page at a time: scrolling the mouse wheel past the end of a page opens the next one (and past
  the top, the previous one, showing its end). View › Scroll to the next page turns it on/off; in
  Settings › General, choose how many wheel notches (1 to 10) turn the page.

## [0.3.0] — 2026-11

### Resumo

- **Marcações completas:** além de destacar, agora dá para sublinhar, tachar, desenhar retângulos, círculos, setas e à mão livre, escrever caixas de texto e balões, e carimbar ("Aprovado", "Revisar"…). Tudo pode ser movido, redimensionado e desfeito (Ctrl+Z), e há uma lista com todas as marcações.
- **Escolha a referência:** compare todos com qualquer um dos PDFs, ou cada versão com a anterior (em cadeia).
- **Alinhar por conteúdo:** páginas incluídas ou removidas são detectadas, e as páginas iguais ficam lado a lado.
- **Rolagem contínua:** veja as páginas em sequência; com o alinhamento ligado, aparecem espaços onde há texto a mais ou a menos, para os trechos iguais ficarem na mesma altura.
- **Diferença visual (opcional):** encontra mudanças em imagens, assinaturas, carimbos e páginas escaneadas.
- **Relatório de diferenças:** a lista de mudanças em PDF, HTML ou CSV (Excel).
- **PDFs grandes:** a comparação é feita por partes, sem travar o programa, e o resultado fica salvo para a próxima vez.
- **Configurações** (Ctrl+,) para idiomas, cores e estilo, e **aviso de nova versão** (pode ser desligado).

### Summary

- **Full markup tools:** underline, strikeout, shapes, arrows, pen, text boxes, callouts and stamps; move, resize, undo; marks list.
- **Choose the reference** PDF or compare **in a chain** (each version with the previous one).
- **Align by content:** added or removed pages are detected and matching pages sit side by side.
- **Continuous scrolling** with alignment spaces that keep matching passages at the same height.
- **Optional visual difference** for images, signatures, stamps and scanned pages.
- **Difference report** as PDF, HTML or CSV.
- **Large PDFs** are compared in batches in the background, with results cached.
- **Settings** window and a **new-version notice** (can be turned off).

### Português

**Marcações**
- Barra de marcação com destaque, sublinhado, tachado e ondulado; retângulo, elipse, linha, seta,
  polígono e caneta; caixa de texto, balão e carimbos (Aprovado, Revisar, Divergência, OK, Rejeitado,
  Confidencial ou texto próprio).
- Selecionar, mover e redimensionar; duplo clique edita o texto; copiar, colar e excluir;
  desfazer e refazer (Ctrl+Z / Ctrl+Y).
- Estilo (cor, preenchimento, espessura, opacidade, fonte) para as novas marcações e para a selecionada.
- Lista de marcações (Ctrl+Shift+P) com filtros por tipo e cor.
- Na exportação, todas viram anotações PDF editáveis em outros leitores. O PDF original continua intacto.

**Comparação**
- Escolha do PDF de referência ou comparação em cadeia (cada PDF com o anterior).
- Comparação em lotes de páginas, em segundo plano, com progresso e Cancelar; modo "ao clicar" ou
  automático; cache em disco dos lotes já comparados, com limpeza configurável.
- Alinhamento por conteúdo (Ctrl+Shift+L): páginas incluídas ou removidas aparecem lado a lado com o
  painel vazio; ajustes manuais salvos para os mesmos PDFs.
- Diferença visual opcional (Ctrl+Shift+V): áreas com aparência diferente (imagens, assinaturas,
  carimbos, páginas escaneadas), com sensibilidade ajustável.
- Relatório de diferenças (Ctrl+Shift+R) em PDF, HTML ou CSV.

**Visualização**
- Rolagem contínua (Ctrl+Shift+C) além de uma página por vez; com o alinhamento por conteúdo, espaços
  do tamanho do conteúdo incluído ou removido mantêm os trechos iguais na mesma altura. Os espaços podem
  ser ajustados, inseridos ou removidos, e trechos podem ser alinhados à mão.

**Geral**
- Janela de Configurações (Ctrl+,): idiomas, comparação, cores e estilo das marcações.
- Aviso de nova versão (no máximo uma vez por dia; pode ser desligado) e Ajuda › Verificar atualizações agora.
- Novo menu Editar. README em inglês, com versão em português.

### English

**Marks**
- Markup toolbar with highlight, underline, strikeout and squiggly; rectangle, ellipse, line, arrow,
  polygon and pen; text box, callout and stamps (Approved, Review, Discrepancy, OK, Rejected,
  Confidential or your own text).
- Select, move and resize; double-click edits the text; copy, paste and delete; undo and redo.
- Style (color, fill, width, opacity, font) for new marks and the selected one.
- Marks list (Ctrl+Shift+P) filtered by type and color.
- On export they become PDF annotations editable in other readers. The original PDF is never changed.

**Comparison**
- Choose the reference PDF, or compare in a chain (each PDF with the previous one).
- Batch comparison in the background, with progress and Cancel; "on click" or automatic mode; on-disk
  cache of compared batches with configurable cleanup.
- Align by content (Ctrl+Shift+L): added or removed pages appear side by side with an empty pane;
  manual adjustments are saved for the same PDFs.
- Optional visual difference (Ctrl+Shift+V): areas that look different (images, signatures, stamps,
  scanned pages), with adjustable sensitivity.
- Difference report (Ctrl+Shift+R) as PDF, HTML or CSV.

**Viewing**
- Continuous scrolling (Ctrl+Shift+C) besides one page at a time; with content alignment, spaces the size
  of the added or removed content keep matching passages at the same height. Spaces can be adjusted,
  inserted or removed, and passages can be aligned by hand.

**General**
- Settings window (Ctrl+,): languages, comparison, colors and mark style.
- New-version notice (at most once a day; can be turned off) and Help › Check for updates now.
- New Edit menu. README in English, with a Portuguese version.

## [0.2.0]

Exportação, anotações (destaques e notas), comparação de texto, lista de ocorrências, sessões e pastas
recentes, OCR opcional, interface em inglês e português.
