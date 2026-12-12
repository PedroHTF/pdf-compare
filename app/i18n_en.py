"""Traduções para o inglês (chave = texto original em português).

Ao criar um texto novo com tr(), acrescente a tradução aqui: o teste
tests/test_i18n.py falha se algum texto ficar sem tradução.
"""

EN = {
    # --- legal / licença ---------------------------------------------------------
    "Arquivo de licença não encontrado: {name}": "License file not found: {name}",
    "Os autores do PDF Compare": "The PDF Compare authors",
    "AGPL-3.0 (ou licença comercial)": "AGPL-3.0 (or commercial license)",
    "PyInstaller (carregador)": "PyInstaller (bootloader)",
    "GPL-2.0 com exceção de carregador": "GPL-2.0 with bootloader exception",
    "Equipe PyInstaller": "PyInstaller team",
    "GNU AGPL v3 (licença deste programa e do PyMuPDF/MuPDF)": "GNU AGPL v3 (license of this program and of PyMuPDF/MuPDF)",
    "GNU LGPL v3 (Qt / PySide6)": "GNU LGPL v3 (Qt / PySide6)",
    "GNU GPL v3 (referenciada pela LGPL e pela AGPL)": "GNU GPL v3 (referenced by the LGPL and the AGPL)",
    "Python Software Foundation License (Python)": "Python Software Foundation License (Python)",
    "PyInstaller (GPL v2 com exceção para o carregador)": "PyInstaller (GPL v2 with bootloader exception)",
    "O código-fonte completo desta versão está no arquivo <b>{zip}</b>, na pasta do programa "
    "(botão <i>Abrir pasta do programa</i>, abaixo).":
        "The complete source code of this version is in the file <b>{zip}</b>, in the program folder "
        "(<i>Open program folder</i> button below).",
    "Na versão executável, o código-fonte completo acompanha o programa no arquivo <b>{zip}</b>.":
        "In the executable version, the complete source code comes with the program in the file <b>{zip}</b>.",
    "Licença e créditos": "License and credits",
    "Resumo": "Summary",
    "Componentes": "Components",
    "Textos das licenças": "License texts",
    "Abrir pasta do programa": "Open program folder",
    "As bibliotecas do Qt (LGPL) ficam como arquivos separados na pasta <i>_internal</i> e podem ser "
    "substituídas por versões compatíveis. Dê dois cliques em um componente para ver o texto da licença dele.":
        "The Qt libraries (LGPL) are kept as separate files in the <i>_internal</i> folder and can be "
        "replaced with compatible versions. Double-click a component to see its license text.",
    "Componente": "Component",
    "Versão": "Version",
    "Licença": "License",
    "Responsável": "Owner",

    # --- abertura de PDFs ----------------------------------------------------------
    "“{name}” não é um PDF.": "“{name}” is not a PDF.",
    "“{name}” não contém páginas.": "“{name}” has no pages.",
    "Não foi possível abrir “{name}”: arquivo inválido ou corrompido.":
        "Could not open “{name}”: invalid or corrupted file.",
    "“{name}” está protegido por senha.": "“{name}” is password protected.",
    "Senha incorreta para “{name}”.": "Wrong password for “{name}”.",
    "Senha incorreta para “{name}” ({n} tentativas). Abra o arquivo de novo para tentar outra vez.":
        "Wrong password for “{name}” ({n} attempts). Open the file again to try once more.",
    "“{name}” está protegido por senha.\n\nDigite a senha para abri-lo:":
        "“{name}” is password protected.\n\nEnter the password to open it:",
    "Senha incorreta. Tente novamente (tentativa {attempt} de {total}).\n\nSenha de “{name}”:":
        "Wrong password. Try again (attempt {attempt} of {total}).\n\nPassword for “{name}”:",
    "PDF protegido": "Protected PDF",
    "Abrir": "Open",
    "Pular este arquivo": "Skip this file",
    "Limite atingido": "Limit reached",
    "Já há {n} PDFs abertos. Feche um para adicionar outro.": "{n} PDFs are already open. Close one to add another.",
    "Não aberto (senha não informada): {names}": "Not opened (no password given): {names}",
    "Limite de {n} PDFs: não foram abertos — {names}.": "Limit of {n} PDFs: not opened — {names}.",
    "{n} arquivo ignorado por não ser PDF.": "{n} file ignored because it is not a PDF.",
    "{n} arquivos ignorados por não serem PDF.": "{n} files ignored because they are not PDFs.",
    "Alguns arquivos não foram abertos": "Some files were not opened",
    "Adicionar PDFs": "Add PDFs",
    "Documentos PDF (*.pdf)": "PDF documents (*.pdf)",
    "Escolher PDFs…": "Choose PDFs…",
    "Arraste seus PDFs para cá": "Drag your PDFs here",
    "Compare de 2 a 6 documentos lado a lado, pesquise em todos ao mesmo tempo\n"
    "e avance página por página — em todos juntos ou em cada um separadamente.":
        "Compare 2 to 6 documents side by side, search all of them at once\n"
        "and move page by page — all together or each one separately.",
    "Adicione outro PDF": "Add another PDF",
    "para comparar lado a lado": "to compare side by side",
    "Adicionar PDF…": "Add PDF…",
    "Solte para adicionar os PDFs à comparação.": "Drop to add the PDFs to the comparison.",

    # --- ações e menus --------------------------------------------------------------
    "&Adicionar PDFs…": "&Add PDFs…",
    "Adicionar PDFs à comparação": "Add PDFs to the comparison",
    "Abrir &pasta…": "Open &folder…",
    "Abrir os PDFs de uma pasta (até 6, em ordem de nome)": "Open the PDFs in a folder (up to 6, in name order)",
    "Abrir &sessão…": "Open &session…",
    "Reabrir um conjunto de PDFs salvo, com páginas e zoom": "Reopen a saved set of PDFs, with pages and zoom",
    "&Salvar sessão…": "&Save session…",
    "Salvar os PDFs abertos, as páginas e o zoom para reabrir depois":
        "Save the open PDFs, pages and zoom to reopen later",
    "&Exportar…": "&Export…",
    "Exportar a comparação ou as páginas atuais como PDF ou PNG": "Export the comparison or the current pages as PDF or PNG",
    "&Fechar todos": "&Close all",
    "Fechar todos os PDFs": "Close all PDFs",
    "Sai&r": "E&xit",
    "Sair do programa": "Exit the program",
    "Anterior": "Previous",
    "Página anterior em todos os PDFs": "Previous page in all PDFs",
    "Próxima": "Next",
    "Próxima página em todos os PDFs": "Next page in all PDFs",
    "Início": "Start",
    "Ir para o início de todos os PDFs": "Go to the start of all PDFs",
    "Fim": "End",
    "Ir para o fim de todos os PDFs": "Go to the end of all PDFs",
    "Realinhar": "Realign",
    "Desfazer ajustes individuais: todos voltam a mostrar a mesma página":
        "Undo individual adjustments: all go back to showing the same page",
    "&Pesquisar": "&Search",
    "Pesquisar em todos os PDFs": "Search all PDFs",
    "Próxima ocorrência": "Next match",
    "Ir para a próxima ocorrência em cada PDF": "Go to the next match in each PDF",
    "Ocorrência anterior": "Previous match",
    "Ir para a ocorrência anterior em cada PDF": "Go to the previous match in each PDF",
    "Comparar &texto": "Compare &text",
    "Próxima diferença": "Next difference",
    "Ir para a próxima diferença de texto em cada PDF": "Go to the next text difference in each PDF",
    "Diferença anterior": "Previous difference",
    "Ir para a diferença de texto anterior em cada PDF": "Go to the previous text difference in each PDF",
    "&Destacar texto": "&Highlight text",
    "Arraste sobre o texto para destacá-lo": "Drag over the text to highlight it",
    "Adicionar &nota": "Add &note",
    "Clique na página para adicionar uma nota": "Click on the page to add a note",
    "Destacar": "Highlight",
    "Nota": "Note",
    "Reconhecer texto em PDFs escaneados (&OCR)": "Recognize text in scanned PDFs (&OCR)",
    "Usa o Tesseract OCR, se instalado, para pesquisar e comparar PDFs escaneados":
        "Uses Tesseract OCR, if installed, to search and compare scanned PDFs",
    "&Idioma do OCR…": "OCR &language…",
    "Ajustar à &largura": "Fit &width",
    "&Página inteira": "Whole &page",
    "&Aumentar zoom": "Zoom &in",
    "&Diminuir zoom": "Zoom &out",
    "Rolagem &vinculada": "&Linked scrolling",
    "Ao rolar a página de um PDF, os outros acompanham": "When you scroll one PDF, the others follow",
    "&Atalhos de teclado": "&Keyboard shortcuts",
    "&Licença e créditos…": "&License and credits…",
    "O que você pode fazer com este programa e licenças dos componentes":
        "What you can do with this program, and component licenses",
    "&Sobre": "&About",
    "&Arquivo": "&File",
    "Abertos &recentemente": "Open &recent",
    "&Navegar": "&Navigate",
    "&Exibir": "&View",
    "&Ferramentas": "&Tools",
    "A&juda": "&Help",
    "Barra principal": "Main toolbar",
    "Zoom de todos os PDFs (Ctrl + roda do mouse)": "Zoom of all PDFs (Ctrl + mouse wheel)",
    "Ajustar à largura": "Fit width",
    "Página inteira": "Whole page",
    "Pesquisa": "Search",

    # --- pesquisa e lista de ocorrências -------------------------------------------
    "Ocorrências": "Matches",
    "Lista de &ocorrências": "&Match list",
    "Mostrar a lista de ocorrências da pesquisa (Ctrl+Shift+F)": "Show the list of search matches (Ctrl+Shift+F)",
    "Lista": "List",
    "Preparando pesquisa… %p%": "Preparing search… %p%",
    "{hits} em {docs} de {total} — Enter vai para a próxima": "{hits} in {docs} of {total} — Enter goes to the next",
    "{n} ocorrência": "{n} match",
    "{n} ocorrências": "{n} matches",
    "{n} PDF": "{n} PDF",
    "{n} PDFs": "{n} PDFs",
    " · ainda lendo o texto dos PDFs…": " · still reading the PDFs' text…",
    "Nenhuma ocorrência encontrada": "No matches found",
    "Nenhuma ocorrência para navegar.": "No matches to navigate.",
    "&Pesquisar:": "&Search:",
    "Palavra ou frase — busca em todos os PDFs (Ctrl+F)": "Word or phrase — searches all PDFs (Ctrl+F)",
    "Ocorrência anterior em cada PDF (Shift+Enter ou Shift+F3)": "Previous match in each PDF (Shift+Enter or Shift+F3)",
    "Próxima ocorrência em cada PDF (Enter ou F3)": "Next match in each PDF (Enter or F3)",
    "Diferenciar maiúsculas e minúsculas": "Match case",
    "Somente palavras inteiras": "Whole words only",
    "Ignorar acentos (ação = acao)": "Ignore accents (é = e)",
    "Opções": "Options",
    "Opções de pesquisa": "Search options",
    "Digite algo na pesquisa para ver as ocorrências aqui.": "Type something in the search box to see the matches here.",
    "Lista de ocorrências da pesquisa": "List of search matches",
    "{n} ocorrência(s) de “{query}”. Clique para ir até ela.": "{n} match(es) for “{query}”. Click one to go to it.",
    "Nenhuma ocorrência de “{query}”.": "No matches for “{query}”.",
    "p. {page}  —  {snippet}": "p. {page}  —  {snippet}",
    "… e mais {n} (use ▲ ▼ no painel)": "… and {n} more (use ▲ ▼ in the pane)",

    # --- painel ---------------------------------------------------------------------
    "\nProtegido por senha (desbloqueado enquanto estiver aberto)": "\nPassword protected (unlocked while open)",
    "Página anterior somente neste PDF": "Previous page in this PDF only",
    "Próxima página somente neste PDF": "Next page in this PDF only",
    "Digite uma página e pressione Enter (somente neste PDF)": "Type a page and press Enter (this PDF only)",
    "Página atual deste PDF": "Current page of this PDF",
    "Ocorrências da pesquisa neste PDF": "Search matches in this PDF",
    "Ocorrência anterior neste PDF": "Previous match in this PDF",
    "Próxima ocorrência neste PDF": "Next match in this PDF",
    "Fechar este PDF": "Close this PDF",
    "nenhuma": "none",
    "Nenhuma ocorrência neste PDF": "No matches in this PDF",
    "{n} ocorr.": "{n} found",
    "{pos} de {n}": "{pos} of {n}",
    "{n} ocorrência(s) neste PDF — use ▼ para ir à próxima": "{n} match(es) in this PDF — use ▼ to go to the next",
    "Ocorrência {pos} de {n} neste PDF": "Match {pos} of {n} in this PDF",
    "Este PDF começa mais adiante.\nUse ▶ neste painel para trazê-lo para cá.":
        "This PDF starts further ahead.\nUse ▶ in this pane to bring it here.",
    "Fim do documento ({n} páginas).\nUse ◀ neste painel para voltar.":
        "End of document ({n} pages).\nUse ◀ in this pane to go back.",
    "Todos os PDFs realinhados na mesma página.": "All PDFs realigned to the same page.",

    # --- barra de status, atalhos e sobre ------------------------------------------
    "Abra ou arraste de 2 a 6 PDFs para começar  (Ctrl+O)": "Open or drag 2 to 6 PDFs to start  (Ctrl+O)",
    "Adicione pelo menos mais um PDF para comparar.": "Add at least one more PDF to compare.",
    "◀ ▶ ou setas do teclado: avançam todos juntos  ·  botões de cada painel: ajustam só aquele PDF  ·  "
    "Ctrl+F: pesquisar em todos":
        "◀ ▶ or arrow keys: move all together  ·  buttons in each pane: adjust only that PDF  ·  "
        "Ctrl+F: search all",
    "Atalhos de teclado": "Keyboard shortcuts",
    "Adicionar PDFs (ou arraste os arquivos para a janela)": "Add PDFs (or drag the files onto the window)",
    "Abrir todos os PDFs de uma pasta": "Open all PDFs in a folder",
    "Salvar sessão (PDFs, páginas e zoom)": "Save session (PDFs, pages and zoom)",
    "Exportar comparação ou páginas atuais (PDF/PNG)": "Export comparison or current pages (PDF/PNG)",
    "Início / fim de todos os PDFs": "Start / end of all PDFs",
    "Realinhar: todos na mesma página": "Realign: all on the same page",
    "Próxima ocorrência em cada PDF": "Next match in each PDF",
    "Ocorrência anterior em cada PDF": "Previous match in each PDF",
    "Mostrar/ocultar a lista de ocorrências": "Show/hide the match list",
    "Limpar a pesquisa (com o cursor na caixa de pesquisa)": "Clear the search (with the cursor in the search box)",
    "Comparar texto: destacar diferenças em relação ao 1º PDF": "Compare text: highlight differences from the 1st PDF",
    "Próxima / anterior diferença de texto em cada PDF": "Next / previous text difference in each PDF",
    "Destacar texto (arraste sobre o texto)": "Highlight text (drag over the text)",
    "Adicionar nota (clique na página)": "Add note (click on the page)",
    "Botão direito": "Right click",
    "Editar ou remover a anotação sob o cursor": "Edit or remove the annotation under the cursor",
    "Ctrl + roda do mouse": "Ctrl + mouse wheel",
    "Aumentar / diminuir zoom": "Zoom in / out",
    "Ajustar à largura / página inteira": "Fit width / whole page",
    "Sobre o {app}": "About {app}",
    "<p>Compare de 2 a 6 PDFs lado a lado, com pesquisa simultânea e navegação página a página.</p>"
    "<p>Os arquivos são processados apenas neste computador.</p>":
        "<p>Compare 2 to 6 PDFs side by side, with simultaneous search and page-by-page navigation.</p>"
        "<p>Files are processed only on this computer.</p>",
    '<p>{copyright}<br>Software livre sob a licença GNU AGPL v3.<br>Código-fonte: <a href="{url}">{url}</a></p>':
        '<p>{copyright}<br>Free software under the GNU AGPL v3 license.<br>Source code: <a href="{url}">{url}</a></p>',
    "Licença e créditos…": "License and credits…",

    # --- pasta, recentes e sessões --------------------------------------------------
    "Abrir os PDFs de uma pasta": "Open the PDFs in a folder",
    "Nenhum PDF": "No PDFs",
    "Não há arquivos PDF em “{name}”.": "There are no PDF files in “{name}”.",
    "Limpar lista": "Clear list",
    "  (sessão)": "  (session)",
    "Arquivo não encontrado": "File not found",
    "“{path}” não existe mais.": "“{path}” no longer exists.",
    "Salvar sessão": "Save session",
    "Sessão do PDF Compare (*{suffix})": "PDF Compare session (*{suffix})",
    "Sessão não salva": "Session not saved",
    "Sessão salva em “{name}”.": "Session saved to “{name}”.",
    "Abrir sessão": "Open session",
    "Sessão não aberta": "Session not opened",
    "Arquivos não encontrados": "Files not found",
    "Estes PDFs da sessão não foram encontrados:\n": "These PDFs from the session were not found:\n",
    "“{name}” não é um arquivo de sessão válido.": "“{name}” is not a valid session file.",
    "“{name}” foi criado por uma versão mais nova do programa.": "“{name}” was created by a newer version of the program.",
    "Não foi possível salvar a sessão: {error}": "Could not save the session: {error}",
    "Não foi possível ler “{name}”: {error}": "Could not read “{name}”: {error}",

    # --- anotações ------------------------------------------------------------------
    "Destacar: arraste sobre o texto. Ctrl+H de novo para sair.": "Highlight: drag over the text. Ctrl+H again to exit.",
    "Nota: clique no ponto da página. Ctrl+M de novo para sair.": "Note: click on the spot on the page. Ctrl+M again to exit.",
    "Anotação não salva": "Annotation not saved",
    "Não foi possível ler o arquivo para guardar a anotação.": "Could not read the file to store the annotation.",
    "Não foi possível gravar a anotação: {error}": "Could not save the annotation: {error}",
    "Arraste sobre o texto que deseja destacar.": "Drag over the text you want to highlight.",
    "Texto da nota:": "Note text:",
    "Editar texto da nota…": "Edit note text…",
    "Adicionar comentário…": "Add comment…",
    "Remover anotação": "Remove annotation",

    # --- comparação de texto --------------------------------------------------------
    "Comparando texto… aguardando a leitura dos PDFs": "Comparing text… waiting for the PDFs to be read",
    "Diferenças em relação a {name} — {parts}": "Differences from {name} — {parts}",
    "Nenhuma diferença de texto para navegar.": "No text differences to navigate.",

    # --- exportação -----------------------------------------------------------------
    "O que exportar": "What to export",
    "Comparação lado a lado (todos os PDFs em uma página)": "Side-by-side comparison (all PDFs on one page)",
    "Página atual de cada PDF (um arquivo por PDF)": "Current page of each PDF (one file per PDF)",
    "Cada PDF inteiro com as anotações (PDF, um arquivo por PDF)": "Each whole PDF with annotations (PDF, one file per PDF)",
    "PDF (texto continua selecionável)": "PDF (text stays selectable)",
    "PNG (imagem)": "PNG (image)",
    "Somente a posição atual": "Current position only",
    "Todas as páginas (uma página/imagem por posição)": "All pages (one page/image per position)",
    " dpi": " dpi",
    "Incluir minhas marcações (destaques, formas, textos e notas)": "Include my marks (highlights, shapes, text and notes)",
    "Formato:": "Format:",
    "Páginas:": "Pages:",
    "Resolução do PNG:": "PNG resolution:",
    "O PDF original nunca é alterado: a exportação cria arquivos novos.":
        "The original PDF is never changed: exporting creates new files.",
    "Exportar…": "Export…",
    "Exportar comparação": "Export comparison",
    "Pasta de destino": "Destination folder",
    "{n} arquivo exportado": "{n} file exported",
    "{n} arquivos exportados": "{n} files exported",
    " em {folder}": " to {folder}",
    "Exportação não concluída": "Export not completed",
    "Nenhum PDF para exportar.": "No PDF to export.",
    "Formato desconhecido: {fmt}": "Unknown format: {fmt}",
    "Não foi possível gravar “{name}”: {error}": "Could not write “{name}”: {error}",
    "{name} · página {page}": "{name} · page {page}",
    "(sem página nesta posição)": "(no page at this position)",

    # --- OCR ------------------------------------------------------------------------
    "OCR desativado: Tesseract OCR não encontrado.": "OCR turned off: Tesseract OCR not found.",
    "OCR indisponível": "OCR unavailable",
    "OCR desativado": "OCR turned off",
    "OCR ligado: páginas escaneadas serão reconhecidas (pode levar alguns segundos por página).":
        "OCR on: scanned pages will be recognized (may take a few seconds per page).",
    "nenhum (Tesseract não encontrado)": "none (Tesseract not found)",
    "Idioma do OCR": "OCR language",
    "Código do idioma do Tesseract (ex.: eng, por, eng+por).\nInstalados: {langs}":
        "Tesseract language code (e.g. eng, por, eng+por).\nInstalled: {langs}",
    "“{name}” parece escaneado (sem texto). Ative Ferramentas › OCR para pesquisar nele.":
        "“{name}” seems to be scanned (no text). Turn on Tools › OCR to search it.",
    "Para usar o OCR, instale o Tesseract OCR (para Windows: instalador da UB Mannheim, "
    "https://github.com/UB-Mannheim/tesseract/wiki) e marque os idiomas desejados durante a "
    "instalação (o inglês já vem incluído). Se ele foi instalado em outra pasta, defina a "
    "variável de ambiente TESSDATA_PREFIX com o caminho da pasta “tessdata”. Depois, "
    "reinicie o programa.":
        "To use OCR, install Tesseract OCR (for Windows: the UB Mannheim installer, "
        "https://github.com/UB-Mannheim/tesseract/wiki) and select the languages you need during "
        "installation (English is already included). If it was installed in another folder, set the "
        "TESSDATA_PREFIX environment variable to the path of the “tessdata” folder. Then restart "
        "the program.",
    "OCR disponível.": "OCR available.",
    "Tesseract OCR não encontrado.": "Tesseract OCR not found.",
    "Falha no OCR: {error}": "OCR failed: {error}",
    "O Tesseract OCR não foi encontrado neste computador.": "Tesseract OCR was not found on this computer.",
    "O Tesseract foi encontrado, mas falta o idioma “{missing}”.\nIdiomas instalados: {langs}.":
        "Tesseract was found, but the “{missing}” language is missing.\nInstalled languages: {langs}.",
    "nenhum": "none",
    # --- v0.3.0: Configurações e marcações ---
    '&Configurações…':
        '&Settings…',
    '&Copiar marcação':
        '&Copy mark',
    '&Desfazer':
        '&Undo',
    '&Excluir marcação':
        '&Delete mark',
    '&Marcações':
        '&Marks',
    '&Refazer':
        '&Redo',
    '&Selecionar e mover':
        '&Select and move',
    "<p>Comparar texto: <span style='color:{added}'>■</span> incluído, <span style='color:{removed}'>■</span> removido, <span style='color:{changed}'>■</span> alterado (cores em Ferramentas › Configurações).</p>":
        "<p>Compare text: <span style='color:{added}'>■</span> added, <span style='color:{removed}'>■</span> removed, <span style='color:{changed}'>■</span> changed (colors in Tools › Settings).</p>",
    '<p>Em cada painel: <b>◀ ▶</b> mudam só aquele PDF, <b>▲ ▼</b> navegam pelas ocorrências dele e o campo de página permite digitar o número.</p>':
        '<p>In each pane: <b>◀ ▶</b> change only that PDF, <b>▲ ▼</b> go through its matches and the page field lets you type a number.</p>',
    'A troca de idioma vale depois de reiniciar o programa.':
        'The new language takes effect after restarting the program.',
    'Alterado':
        'Changed',
    'Aplicar o estilo atual':
        'Apply current style',
    'Aprovado':
        'Approved',
    'Balão':
        'Callout',
    'Balão: arraste do ponto indicado até onde fica o texto':
        'Callout: drag from the point to where the text goes',
    'Barra de &marcação':
        '&Markup toolbar',
    'Barra de marcação':
        'Markup toolbar',
    'Caixa de texto':
        'Text box',
    'Caixa de texto: arraste para definir a área (ou clique)':
        'Text box: drag to set the area (or click)',
    'Cancelar':
        'Cancel',
    'Cancelar o desenho, desmarcar ou voltar à seleção':
        'Cancel drawing, deselect or go back to selecting',
    'Caneta':
        'Pen',
    'Caneta: desenhe à mão livre':
        'Pen: draw freehand',
    'Carimbo':
        'Stamp',
    'Carimbo “{stamp}”: clique na página. Esc para sair.':
        'Stamp “{stamp}”: click on the page. Esc to exit.',
    'Carimbo: escolha o texto e clique na página':
        'Stamp: choose the text and click on the page',
    'Co&lar marcação':
        '&Paste mark',
    'Colar a marcação copiada na página à vista do painel':
        'Paste the copied mark on the page shown in the pane',
    'Confidencial':
        'Confidential',
    'Configurações':
        'Settings',
    'Copiar':
        'Copy',
    'Copiar, colar ou excluir a marcação selecionada':
        'Copy, paste or delete the selected mark',
    'Cor':
        'Color',
    'Cor do contorno e do texto':
        'Outline and text color',
    'Cor do destaque':
        'Highlight color',
    'Desfazer / refazer alterações nas marcações':
        'Undo / redo changes to marks',
    'Desfazer a última alteração nas marcações':
        'Undo the last change to marks',
    'Destacar texto: arraste sobre o texto':
        'Highlight text: drag over the text',
    'Destaque':
        'Highlight',
    'Divergência':
        'Discrepancy',
    'Duplo clique':
        'Double-click',
    'E&ditar':
        '&Edit',
    'Editar o texto da marcação':
        'Edit the mark’s text',
    'Editar texto…':
        'Edit text…',
    'Elipse':
        'Ellipse',
    'Elipse: arraste na página':
        'Ellipse: drag on the page',
    'Esc para sair.':
        'Esc to exit.',
    'Escolher cor…':
        'Choose color…',
    'Espessura':
        'Width',
    'Espessura do contorno':
        'Outline width',
    'Este painel não tem página nesta posição.':
        'This pane has no page at this position.',
    'Fonte':
        'Font',
    'Geral':
        'General',
    'Idiomas instalados: {langs}. Use + para combinar (ex.: eng+por).':
        'Installed languages: {langs}. Use + to combine (e.g. eng+por).',
    'Idiomas, cores da comparação e estilo das marcações':
        'Languages, comparison colors and mark style',
    'Incluído':
        'Added',
    'Incluído · removido · alterado, em relação ao primeiro PDF (cores em Ferramentas › Configurações). F7 vai para a próxima diferença.':
        'Added · removed · changed, relative to the first PDF (colors in Tools › Settings). F7 goes to the next difference.',
    'Linha':
        'Line',
    'Linha: arraste na página':
        'Line: drag on the page',
    'Lista de &marcações':
        '&Marks list',
    'Lista de marcações':
        'Marks list',
    'Marcação copiada. Ctrl+V cola na página à vista.':
        'Mark copied. Ctrl+V pastes it on the page shown.',
    'Marcações':
        'Marks',
    'Mostrar a lista de todas as marcações (Ctrl+Shift+M)':
        'Show the list of all marks (Ctrl+Shift+M)',
    'Mostrar só um tipo de marcação':
        'Show only one type of mark',
    'Mostrar só uma cor':
        'Show only one color',
    'Mostrar/ocultar a lista de marcações':
        'Show/hide the marks list',
    'Nenhuma marcação ainda. Use a barra de marcação para destacar, desenhar ou escrever.':
        'No marks yet. Use the markup toolbar to highlight, draw or write.',
    'Nota: clique no ponto da página':
        'Note: click on the spot on the page',
    'Ondulado':
        'Squiggly',
    'Opacidade':
        'Opacity',
    'Outro texto…':
        'Other text…',
    'Polígono':
        'Polygon',
    'Polígono: clique em cada vértice e dê duplo clique para terminar (Esc cancela)':
        'Polygon: click each vertex and double-click to finish (Esc cancels)',
    'Preench.':
        'Fill',
    'Preenchimento das formas':
        'Shape fill',
    'Refazer a alteração desfeita':
        'Redo the undone change',
    'Rejeitado':
        'Rejected',
    'Removido':
        'Removed',
    'Restaurar cores padrão':
        'Restore default colors',
    'Restaurar estilo padrão':
        'Restore default style',
    'Retângulo':
        'Rectangle',
    'Retângulo: arraste na página':
        'Rectangle: drag on the page',
    'Revisar':
        'Review',
    'Selecionar, mover e redimensionar marcações (duplo clique edita o texto)':
        'Select, move and resize marks (double-click edits the text)',
    'Sem preenchimento':
        'No fill',
    'Seta':
        'Arrow',
    'Seta: arraste do início até a ponta':
        'Arrow: drag from the start to the tip',
    'Sublinhado':
        'Underline',
    'Sublinhado ondulado: arraste sobre o texto':
        'Squiggly underline: drag over the text',
    'Sublinhar texto: arraste sobre o texto':
        'Underline text: drag over the text',
    'Tachado':
        'Strikeout',
    'Tachar texto: arraste sobre o texto':
        'Strike out text: drag over the text',
    'Tamanho da fonte':
        'Font size',
    'Tamanho da fonte das caixas de texto, balões e carimbos':
        'Font size for text boxes, callouts and stamps',
    'Texto do carimbo:':
        'Stamp text:',
    'Texto:':
        'Text:',
    'Todas as cores':
        'All colors',
    'Todos os tipos':
        'All types',
    'p. {page}  —  {kind}':
        'p. {page}  —  {kind}',
    '{n} marcação(ões). Clique para ir até ela.':
        '{n} mark(s). Click to go to it.',
    # --- v0.3.0: comparação em lotes ---
    ' dias':
        ' days',
    ' páginas':
        ' pages',
    'Ao clicar em “Comparar próximo lote”':
        'When I click “Compare next batch”',
    'Apagar as não usadas após':
        'Delete unused results after',
    'Automaticamente, em segundo plano':
        'Automatically, in the background',
    'Cancelar a comparação em andamento (os lotes prontos continuam)':
        'Cancel the comparison in progress (finished batches are kept)',
    'Comparando texto…':
        'Comparing text…',
    'Comparar este lote':
        'Compare this batch',
    'Comparar o próximo lote':
        'Compare the next batch',
    'Comparar o próximo lote de páginas e ir até ele':
        'Compare the next batch of pages and go to it',
    'Comparar próximo lote':
        'Compare next batch',
    'Comparar próximo lote ▶':
        'Compare next batch ▶',
    'Comparação':
        'Comparison',
    'Comparação cancelada. Os lotes já comparados continuam valendo.':
        'Comparison canceled. Batches already compared are kept.',
    'Comparação em lotes':
        'Batch comparison',
    'Comparações salvas (cache)':
        'Saved comparisons (cache)',
    'Cores':
        'Colors',
    'Limpar cache agora':
        'Clear cache now',
    'Lote ainda não comparado — use “Comparar este lote” (F8)':
        'Batch not compared yet — use “Compare this batch” (F8)',
    'Lote anterior':
        'Previous batch',
    'Lote {n} de {total} · páginas {first}–{last}':
        'Batch {n} of {total} · pages {first}–{last}',
    'Lotes já comparados são reaproveitados ao reabrir os mesmos PDFs.':
        'Batches already compared are reused when the same PDFs are opened again.',
    'Lotes preparados à frente':
        'Batches prepared ahead',
    'Nunca':
        'Never',
    'Pausar enquanto eu rolo as páginas ou faço marcações':
        'Pause while I scroll pages or add marks',
    'Páginas por lote':
        'Pages per batch',
    'Todos':
        'All',
    'Tudo de uma vez':
        'All at once',
    'Voltar ao lote de páginas anterior':
        'Go back to the previous batch of pages',
    '{n} resultado(s) salvos · {size}':
        '{n} saved result(s) · {size}',
    'comparando…':
        'comparing…',
    'não comparado':
        'not compared',
    '{done} de {total} lotes comparados':
        '{done} of {total} batches compared',
    'Próximo lote ▶':
        'Next batch ▶',
    'Recomparar':
        'Recompare',
    'Refazer a comparação em lotes com o alinhamento atual dos PDFs':
        'Redo the batch comparison with the current alignment of the PDFs',
    'Mostrar “Recomparar” e esperar o meu clique':
        'Show “Recompare” and wait for my click',
    'Recomparar automaticamente':
        'Recompare automatically',
    'O que fazer quando você ajusta o alinhamento de um PDF (◀ ▶ do painel, página digitada ou Realinhar)':
        'What to do when you adjust a PDF’s alignment (pane ◀ ▶, typed page or Realign)',
    'Quando o alinhamento mudar':
        'When the alignment changes',
    'O alinhamento mudou. Clique em “Recomparar” para refazer os lotes com o novo alinhamento.':
        'The alignment changed. Click “Recompare” to redo the batches with the new alignment.',
    'alinhamento mudou':
        'alignment changed',
    '&Referência da comparação':
        'Comparison &reference',
    'Comparar em cadeia (cada PDF com o anterior)':
        'Compare in a chain (each PDF with the previous one)',
    'Comparar o 2º PDF com o 1º, o 3º com o 2º, e assim por diante':
        'Compare the 2nd PDF with the 1st, the 3rd with the 2nd, and so on',
    'Comparação com a referência.':
        'Comparing with the reference.',
    'Comparação em cadeia: cada PDF com o anterior.':
        'Chain comparison: each PDF with the previous one.',
    'Comparação em cadeia: este PDF é comparado com o anterior':
        'Chain comparison: this PDF is compared with the previous one',
    'Comparação em cadeia: início':
        'Chain comparison: start',
    'Em &cadeia (cada PDF com o anterior)':
        'In a &chain (each PDF with the previous one)',
    'Em cadeia (cada PDF com o anterior) — {parts}':
        'In a chain (each PDF with the previous one) — {parts}',
    'Os outros PDFs são comparados com este. Clique com o botão direito em outro PDF para mudar a referência.':
        'The other PDFs are compared with this one. Right-click another PDF to change the reference.',
    'Referência':
        'Reference',
    'Referência da comparação: {name}':
        'Comparison reference: {name}',
    'Texto idêntico ao da referência ({name})':
        'Text identical to the reference ({name})',
    'Texto idêntico em todos os PDFs':
        'Text identical in all PDFs',
    'Usar como referência da comparação':
        'Use as comparison reference',
    '{n}º':
        '#{n}',
    'Alinhar por &conteúdo':
        'Align by &content',
    'Mostrar lado a lado as páginas com o mesmo conteúdo, compensando páginas incluídas ou removidas':
        'Show pages with the same content side by side, compensating for added or removed pages',
    'Alinhar por conteúdo':
        'Align by content',
    'Desfazer os ajustes manuais do alinhamento por conteúdo (Ctrl+L)':
        'Undo manual adjustments to the content alignment (Ctrl+L)',
    'Ajustes manuais do alinhamento desfeitos.':
        'Manual alignment adjustments undone.',
    'Sem página correspondente neste PDF.\nO conteúdo dos outros PDFs nesta posição foi incluído neles ou removido deste.':
        'No matching page in this PDF.\nThe content of the other PDFs at this position was added to them or removed from this one.',
    'Alinhando por conteúdo… aguardando a leitura dos PDFs.':
        'Aligning by content… waiting for the PDFs to be read.',
    'Alinhado por conteúdo: {extra} posição(ões) com páginas incluídas e {missing} com páginas removidas em relação a {name}.':
        'Aligned by content: {extra} position(s) with added pages and {missing} with removed pages relative to {name}.',
    'Página {page} de {name} fixada ao lado da página {ref} de {ref_name}. Realinhar desfaz.':
        'Page {page} of {name} pinned next to page {ref} of {ref_name}. Realign undoes it.',
    '(ajustado)':
        '(adjusted)',
    'espaço de alinhamento · {pt} pt':
        'alignment space · {pt} pt',
    'Rolagem &contínua':
        '&Continuous scrolling',
    'Mostrar todas as páginas em sequência, em vez de uma de cada vez':
        'Show all pages in sequence instead of one at a time',
    'Contínua':
        'Continuous',
    'Inserir espaço aqui':
        'Insert space here',
    'Remover este espaço':
        'Remove this space',
    'Alinhar este trecho com…':
        'Align this passage with…',
    'Depois, clique no trecho correspondente em outro PDF':
        'Then click the matching passage in another PDF',
    'Alinhamento de trecho cancelado.':
        'Passage alignment canceled.',
    'Espaço ajustado. Realinhar desfaz os ajustes manuais.':
        'Space adjusted. Realign undoes manual adjustments.',
    'Espaço inserido. Arraste a alça embaixo dele para ajustar a altura.':
        'Space inserted. Drag the handle below it to adjust the height.',
    'Espaço removido. Realinhar desfaz os ajustes manuais.':
        'Space removed. Realign undoes manual adjustments.',
    'Agora clique no trecho correspondente em outro PDF (Esc cancela).':
        'Now click the matching passage in another PDF (Esc cancels).',
    'Trechos alinhados. Realinhar desfaz os ajustes manuais.':
        'Passages aligned. Realign undoes manual adjustments.',
    'Role qualquer PDF: os outros acompanham  ·  botão direito: inserir, remover ou travar espaço  ·  Ctrl+Shift+A: alinhar seleções  ·  arraste a alça de um espaço para ajustar':
        'Scroll any PDF: the others follow  ·  right-click: insert, remove or lock a space  ·  Ctrl+Shift+A: align selections  ·  drag a space handle to adjust',
    '(travado)':
        '(locked)',
    'Ajustes manuais do alinhamento desfeitos (os espaços travados foram mantidos).':
        'Manual alignment adjustments undone (locked spaces were kept).',
    'Alinhamento do trecho desfeito.':
        'Passage alignment undone.',
    'Alinhar &seleções':
        'Align &selections',
    'Alinhar seleções':
        'Align selections',
    'Alinhar seleções desligado.':
        'Align selections turned off.',
    'Alinhar seleções: arraste sobre um trecho em cada PDF':
        'Align selections: drag over a passage in each PDF',
    'Alinhar seleções: arraste sobre um trecho em um PDF e depois sobre o trecho correspondente em outro. Esc para sair.':
        'Align selections: drag over a passage in one PDF, then over the matching passage in another. Esc to exit.',
    'Arraste sobre um trecho em um PDF e depois sobre o trecho correspondente em outro: os dois ficam alinhados na rolagem contínua':
        'Drag over a passage in one PDF, then over the matching passage in another: both are lined up in continuous scrolling',
    'Desfazer o alinhamento deste trecho':
        'Undo the alignment of this passage',
    'Destravar este espaço':
        'Unlock this space',
    'Destravar todos os espaços':
        'Unlock all spaces',
    'Espaço destravado.':
        'Space unlocked.',
    'Espaço removido e travado: o alinhamento automático não o recria.':
        'Space removed and locked: automatic alignment will not recreate it.',
    'Espaço travado: o alinhamento automático não muda nem recria este espaço, e Realinhar o mantém.':
        'Space locked: automatic alignment will not change or recreate it, and Realign keeps it.',
    'O alinhamento automático não muda nem recria este espaço':
        'Automatic alignment will not change or recreate this space',
    'Os espaços travados voltam a poder ser ajustados e “Realinhar” passa a desfazê-los':
        'Locked spaces can be adjusted again and “Realign” will undo them',
    'Remover e travar este espaço':
        'Remove and lock this space',
    'Seleção cancelada. Arraste sobre um trecho para começar de novo.':
        'Selection canceled. Drag over a passage to start again.',
    'Todos os espaços foram destravados.':
        'All spaces were unlocked.',
    'Travar este espaço':
        'Lock this space',
    'Trecho escolhido. Agora arraste sobre o trecho correspondente em outro PDF (Esc cancela).':
        'Passage chosen. Now drag over the matching passage in another PDF (Esc cancels).',
    'Trechos alinhados: o início e o fim ficam na mesma altura. Botão direito na barra verde desfaz.':
        'Passages aligned: their start and end are at the same height. Right-click the green bar to undo.',
    '◀ ▶ ou setas do teclado: avançam todos juntos  ·  ◀ ▶ de um painel: escolhem qual página dele fica ao lado da referência':
        '◀ ▶ or arrow keys: move all together  ·  a pane’s ◀ ▶: choose which of its pages sits next to the reference',
    'Rolagem contínua':
        'Continuous scrolling',
    'Antes':
        'Before',
    'Base':
        'Base',
    'Comparado':
        'Compared',
    'Depois':
        'After',
    'Gerado em {date} pelo PDF Compare':
        'Generated on {date} by PDF Compare',
    'PDFs':
        'PDFs',
    'Pág.':
        'Page',
    'Página (base)':
        'Page (base)',
    'Página (comparado)':
        'Page (compared)',
    'Relatório de diferenças':
        'Difference report',
    'Texto (base)':
        'Text (base)',
    'Texto (comparado)':
        'Text (compared)',
    'Texto idêntico.':
        'Identical text.',
    'Tipo':
        'Type',
    '{added} incluído(s) · {removed} removido(s) · {changed} alterado(s)':
        '{added} added · {removed} removed · {changed} changed',
    'Diferença visual':
        'Visual difference',
    'Diferença visual (pixel a pixel)':
        'Visual difference (pixel by pixel)',
    'Mais alto: marca diferenças menores (e mais ruído em PDFs escaneados)':
        'Higher: marks smaller differences (and more noise in scanned PDFs)',
    'Sensibilidade':
        'Sensitivity',
    'Ligue em Ferramentas › Diferença visual. Encontra mudanças em imagens, assinaturas, carimbos e PDFs escaneados.':
        'Turn it on in Tools › Visual difference. Finds changes in images, signatures, stamps and scanned PDFs.',
    '&Relatório de diferenças…':
        'Difference &report…',
    'Salvar a lista de mudanças entre os PDFs (página, texto antes e depois) em PDF, HTML ou CSV':
        'Save the list of changes between the PDFs (page, text before and after) as PDF, HTML or CSV',
    'Destacar as diferenças de texto em relação à referência':
        'Highlight text differences relative to the reference',
    'Diferença &visual':
        '&Visual difference',
    'Destacar áreas com aparência diferente, pixel a pixel (imagens, assinaturas, carimbos, páginas escaneadas). Funciona com ou sem a comparação de texto.':
        'Highlight areas that look different, pixel by pixel (images, signatures, stamps, scanned pages). Works with or without the text comparison.',
    'Diferença visual ligada: áreas diferentes aparecem com contorno tracejado. A sensibilidade fica em Configurações › Comparação.':
        'Visual difference on: different areas get a dashed outline. Sensitivity is in Settings › Comparison.',
    'Diferença visual ligada':
        'Visual difference on',
    'Diferença visual: {n} área(s) nas páginas à vista':
        'Visual difference: {n} area(s) on the pages shown',
    'Áreas com aparência diferente (imagens, assinaturas, carimbos, páginas escaneadas), com contorno tracejado.':
        'Areas that look different (images, signatures, stamps, scanned pages), with a dashed outline.',
    'Aguarde terminar a leitura dos PDFs para gerar o relatório.':
        'Wait for the PDFs to finish loading to generate the report.',
    'relatorio_de_diferencas.pdf':
        'difference_report.pdf',
    'Salvar relatório de diferenças':
        'Save difference report',
    'Referência: {name}':
        'Reference: {name}',
    'Relatório não salvo':
        'Report not saved',
    'Não foi possível salvar o relatório: {error}':
        'Could not save the report: {error}',
    'Relatório salvo ({n} mudança(s)): {path}':
        'Report saved ({n} change(s)): {path}',
    'Em cadeia (cada PDF com o anterior)':
        'In a chain (each PDF with the previous one)',
    'Visual':
        'Visual',
    '&Verificar atualizações agora':
        'Check for &updates now',
    'Consultar no GitHub se há uma versão mais nova do PDF Compare':
        'Check GitHub for a newer version of PDF Compare',
    'Baixar':
        'Download',
    'Abrir a página da nova versão no navegador (downloads e novidades)':
        'Open the new version page in the browser (downloads and release notes)',
    'Ignorar esta versão':
        'Skip this version',
    'Esconder até a próxima vez que o programa abrir':
        'Hide until the program opens again',
    'Verificando atualizações…':
        'Checking for updates…',
    'Verificar atualizações':
        'Check for updates',
    'Não foi possível consultar o GitHub agora. Verifique a conexão e tente de novo.':
        'Could not reach GitHub right now. Check the connection and try again.',
    'Você já tem a versão mais recente ({version}).':
        'You already have the latest version ({version}).',
    'PDF Compare {version} disponível':
        'PDF Compare {version} available',
    'Nova versão disponível':
        'New version available',
    'O PDF Compare {new} está disponível (você tem a {current}).':
        'PDF Compare {new} is available (you have {current}).',
    'A página da versão tem o instalador, a versão portátil e as novidades.':
        'The version page has the installer, the portable version and the release notes.',
    'Abrir página da versão':
        'Open version page',
    'Agora não':
        'Not now',
    'Você não será avisado da versão {version} de novo. Ajuda › Verificar atualizações agora continua mostrando.':
        'You won’t be notified about version {version} again. Help › Check for updates now still shows it.',
    'Verificar atualizações ao abrir (no máximo uma vez por dia)':
        'Check for updates on startup (at most once a day)',
    'Só consulta no GitHub o número da última versão. Nada é baixado ou instalado sem você pedir.':
        'Only asks GitHub for the latest version number. Nothing is downloaded or installed unless you ask.',
    'Atualizações':
        'Updates',
    'Abrangência da &comparação':
        'Comparison &scope',
    'Com o alinhamento por conteúdo ligado, cada trecho é comparado com o trecho que você alinhou a ele':
        'With content alignment on, each passage is compared with the passage you aligned it to',
    'Comparando o documento inteiro.':
        'Comparing the whole document.',
    'Comparando só a página atual: a comparação acompanha a navegação.':
        'Comparing only the current page: the comparison follows as you navigate.',
    'Comparar apenas as páginas à vista; a comparação acompanha quando você muda de página':
        'Compare only the pages in view; the comparison follows when you change pages',
    'Comparar o documento inteiro':
        'Compare the whole document',
    'Comparar só a página atual':
        'Compare only the current page',
    'Comparar todas as páginas (em lotes, conforme as Configurações)':
        'Compare all pages (in batches, as set in Settings)',
    'Escolher páginas de cada PDF que ficam fora da comparação (ex.: capa, índice)':
        'Choose pages of each PDF to leave out of the comparison (e.g. cover, table of contents)',
    'Ignora o texto na base de cada página (rodapé), na comparação, no relatório e no alinhamento por conteúdo':
        'Ignores the text at the bottom of each page (footer) in the comparison, the report and content alignment',
    'Ignora o texto no topo de cada página (cabeçalho), na comparação, no relatório e no alinhamento por conteúdo':
        'Ignores the text at the top of each page (header) in the comparison, the report and content alignment',
    'Ignorar cabeçalho':
        'Ignore header',
    'Ignorar esta página na comparação':
        'Ignore this page in the comparison',
    'Ignorar rodapé':
        'Ignore footer',
    'O que comparar':
        'What to compare',
    'Página ignorada na comparação':
        'Page ignored in the comparison',
    'Página {page} de {name} ignorada na comparação.':
        'Page {page} of {name} ignored in the comparison.',
    'Página {page} de {name} voltou a ser comparada.':
        'Page {page} of {name} is compared again.',
    'Páginas &ignoradas na comparação…':
        '&Ignored pages…',
    'Páginas de cada PDF que ficam fora da comparação de texto, do relatório e do alinhamento por conteúdo (ex.: capa, índice). Exemplo: 1-3, 7':
        'Pages of each PDF left out of the text comparison, the report and content alignment (e.g. cover, table of contents). Example: 1-3, 7',
    'Páginas ignoradas atualizadas.':
        'Ignored pages updated.',
    'Páginas ignoradas na comparação':
        'Pages ignored in the comparison',
    'Páginas inteiras (ex.: índice) podem ser ignoradas pelo botão direito na página ou em Ferramentas › Páginas ignoradas na comparação.':
        'Whole pages (e.g. table of contents) can be ignored by right-clicking the page or in Tools › Ignored pages.',
    'Páginas inválidas em {name}: “{part}”':
        'Invalid pages in {name}: “{part}”',
    'Rolar para a &próxima página':
        'Scroll to the &next page',
    'Seguir o alinhamento feito à mão (trechos e páginas alinhados)':
        'Follow manual alignment (aligned passages and pages)',
    'Uma página por vez: rolar além do fim da página abre a seguinte (e além do início, a anterior)':
        'One page at a time: scrolling past the end of a page opens the next one (and past the top, the previous one)',
    'Voltar a comparar esta página':
        'Compare this page again',
    'sem cabeçalho':
        'without header',
    'sem cabeçalho e rodapé':
        'without header and footer',
    'sem rodapé':
        'without footer',
    'só a página atual':
        'current page only',
    '{name} ({n} págs.)':
        '{name} ({n} pages)',
    '{n} página ignorada':
        '{n} page ignored',
    '{n} páginas ignoradas':
        '{n} pages ignored',
    ' % da altura':
        ' % of the height',
    ' % da largura':
        ' % of the width',
    ' dente(s) da roda':
        ' wheel notch(es)',
    'Cabeçalho e rodapé detectados ({h}% / {f}%): ficam fora da comparação. Arraste as linhas na página para ajustar.':
        'Header and footer detected ({h}% / {f}%): they are left out of the comparison. Drag the lines on the page to adjust.',
    'Cabeçalho ignorado':
        'Ignored header',
    'Com a comparação ligada, as faixas aparecem sombreadas e as linhas podem ser arrastadas na própria página (a partir da borda, para criar uma faixa).':
        'With the comparison on, the bands are shaded and their lines can be dragged on the page itself (from the edge, to create a band).',
    'Ignorar também faixas nas laterais':
        'Also ignore bands on the sides',
    'Lateral direita':
        'Right side',
    'Lateral direita ignorada':
        'Ignored right side',
    'Lateral esquerda':
        'Left side',
    'Lateral esquerda ignorada':
        'Ignored left side',
    'Passar de página após':
        'Turn the page after',
    'Procura texto que se repete no topo e na base das páginas e ajusta as faixas; depois você pode arrastar as linhas na página':
        'Looks for text repeated at the top and bottom of the pages and sets the bands; you can then drag the lines on the page',
    'Rodapé ignorado':
        'Ignored footer',
    'Uma página por vez: depois de chegar ao fim (ou ao início) da página, quantos dentes a mais da roda do mouse passam para a página seguinte (ou anterior). Exibir › Rolar para a próxima página liga/desliga.':
        'One page at a time: after reaching the end (or the top) of the page, how many more mouse-wheel notches turn to the next (or previous) page. View › Scroll to the next page turns it on/off.',
    'da altura':
        'of the height',
    'da largura':
        'of the width',
    '{band}: nada (comparar tudo)':
        '{band}: none (compare everything)',
    '{band}: {pct}% {unit}':
        '{band}: {pct}% {unit}',
    'Alinhamento e páginas':
        'Alignment and pages',
    'Detectar ao abrir os PDFs (até {n}% do topo e da base)':
        'Detect when opening PDFs (up to {n}% from the top and bottom)',
    'Faixas ignoradas em todas as páginas':
        'Bands ignored on every page',
    'Não ignorar':
        'Do not ignore',
    '<b>{name}</b> — pág. {page}':
        '<b>{name}</b> — p. {page}',
    'Alinhar por conteúdo: dois parágrafos são considerados o mesmo (em ordem ou movido) a partir desta semelhança, palavra por palavra. Mais baixo: acha parágrafos mais alterados, com mais risco de engano.':
        'Align by content: two paragraphs are considered the same (in order or moved) from this similarity on, word by word. Lower: finds paragraphs that changed more, with more risk of mistakes.',
    'Comparar o parágrafo movido':
        'Compare the moved paragraph',
    'Em {name}, o parágrafo da pág. {page} fica aqui':
        'In {name}, the paragraph from p. {page} is here',
    'Em {name}, o parágrafo da pág. {page} ficava aqui':
        'In {name}, the paragraph now on p. {page} was here',
    'Mostrar no documento':
        'Show in the document',
    'Movido · em {name} estava na pág. {page}':
        'Moved · in {name} it was on p. {page}',
    'Movido · em {name} está na pág. {page}':
        'Moved · in {name} it is on p. {page}',
    'Nenhum parágrafo movido (ligue Alinhar por conteúdo).':
        'No moved paragraphs (turn on Align by content).',
    'Parágrafos &movidos…':
        '&Moved paragraphs…',
    'Parágrafos movidos':
        'Moved paragraphs',
    'Parágrafos que mudaram de lugar entre os PDFs, comparados lado a lado':
        'Paragraphs that changed place between the PDFs, compared side by side',
    'Parágrafos que mudaram de lugar entre os PDFs. Na rolagem contínua, cada parágrafo movido e o lugar onde ele estava ganham um selo roxo; clique no selo para voltar aqui.':
        'Paragraphs that changed place between the PDFs. In continuous scrolling, each moved paragraph and the place where it was get a purple badge; click the badge to come back here.',
    'Semelhança: {pct}% (palavras alteradas em destaque).':
        'Similarity: {pct}% (changed words highlighted).',
    'Texto igual nos dois PDFs; só mudou de lugar.':
        'Same text in both PDFs; only its place changed.',
    'comparar':
        'compare',
    'pág. {a} → pág. {b} ({name})':
        'p. {a} → p. {b} ({name})',
    '{n} parágrafo(s) mudou(aram) de lugar (Navegar › Parágrafos movidos).':
        '{n} paragraph(s) changed place (Navigate › Moved paragraphs).',
    # --- v0.6.0: alinhamento e comparação ---------------------------------------------
    ' % da semelhança mínima':
        ' % of the minimum similarity',
    ' linhas':
        ' lines',
    ' palavras':
        ' words',
    ' vezes':
        ' times',
    'A palavra hifenizada no fim da linha sempre é juntada.':
        'A word hyphenated at the end of a line is always joined.',
    'Aceitar parágrafo dividido em dois ou dois juntados em um':
        'Accept a paragraph split in two or two merged into one',
    'Acentos':
        'Accents',
    'Acima disso, as páginas que sobraram são pareadas só pela ordem':
        'Above this, the leftover pages are paired by order only',
    'Alinhamento e comparação':
        'Alignment and comparison',
    'Alinhamento por conteúdo':
        'Align by content',
    'Alinhar por conteúdo (Ctrl+Shift+L)':
        'Align by content (Ctrl+Shift+L)',
    'Avançado':
        'Advanced',
    'Candidatos guardados por parágrafo':
        'Candidates kept per paragraph',
    'Como separar parágrafos':
        'How to split paragraphs',
    'Contratos':
        'Contracts',
    'Detectar parágrafos movidos':
        'Detect moved paragraphs',
    'Entre dois parágrafos já pareados, os que sobraram são pareados pela ordem com um limite menor. 100% = o mesmo limite.':
        'Between two paired paragraphs, the leftover ones are paired by order with a lower threshold. 100% = the same threshold.',
    'Entre parágrafos já pareados':
        'Between paired paragraphs',
    'Espaço entre linhas maior que o normal':
        'Larger than normal space between lines',
    'Esse nome é de um perfil pronto. Escolha outro.':
        'That name belongs to a built-in profile. Choose another one.',
    'Excluir':
        'Delete',
    'Formato dos números (1.000,00 = 1000 = 1,000.00)':
        'Number format (1.000,00 = 1000 = 1,000.00)',
    'Ignorar texto repetido mais de':
        'Ignore text repeated more than',
    'Itens de lista (a), 1., •)':
        'List items (a), 1., •)',
    'Juntar o parágrafo cortado pela quebra de página':
        'Join a paragraph cut by a page break',
    'Limite das páginas que sobraram':
        'Leftover pages limit',
    'Limite do trecho entre pares':
        'Limit of the passage between pairs',
    'Linha anterior curta (fim de parágrafo justificado)':
        'Short previous line (end of a justified paragraph)',
    'Maiúsculas e minúsculas':
        'Upper and lower case',
    'Mostrar opções avançadas (desempenho)':
        'Show advanced options (performance)',
    'Nome do perfil:':
        'Profile name:',
    'PDFs escaneados (OCR)':
        'Scanned PDFs (OCR)',
    'Padrão':
        'Default',
    'Parágrafos com menos palavras (títulos) só são pareados se forem iguais':
        'Paragraphs with fewer words (titles) are only paired when equal',
    'Parágrafos maiores são divididos (texto corrido sem espaçamento)':
        'Longer paragraphs are split (running text without spacing)',
    'Perfil':
        'Profile',
    'Personalizado':
        'Custom',
    'Pontuação nas pontas das palavras':
        'Punctuation at the ends of words',
    'Recuo na primeira linha':
        'First-line indent',
    'Recuo, linha curta e item só separam depois de um fim de frase':
        'Indent, short line and list item only split after a sentence end',
    'Restaurar padrão':
        'Restore default',
    'Salvar como…':
        'Save as…',
    'Salvar perfil':
        'Save profile',
    'Tabelas e relatórios financeiros':
        'Tables and financial reports',
    'Tamanho máximo de um parágrafo':
        'Maximum paragraph length',
    'Tamanho mínimo de um parágrafo movido':
        'Minimum length of a moved paragraph',
    'Texto padrão repetido mais vezes que isso (ex.: "Em branco") não é usado para alinhar':
        'Boilerplate repeated more times than this (e.g. "Intentionally blank") is not used for alignment',
    'Trechos maiores entre parágrafos pareados são comparados linha a linha':
        'Larger passages between paired paragraphs are compared line by line',
    'Títulos: exigir texto igual abaixo de':
        'Titles: require equal text below',
    'Um perfil guarda todas as opções desta aba. A sessão salva (.pdfcompare) guarda o perfil em uso.':
        'A profile keeps every option on this tab. A saved session (.pdfcompare) keeps the profile in use.',
    'Usar o perfil':
        'Use the profile',
    'Valores maiores acham mais correspondências em documentos longos, mas demoram mais.':
        'Higher values find more matches in long documents, but take longer.',
    'Alinhar por':
        'Align by',
    'Caractere':
        'Character',
    'Caractere: numa palavra trocada, só as letras diferentes (posição estimada). Frase/parágrafo: destaca o trecho inteiro que tem alguma diferença.':
        'Character: in a replaced word, only the different letters (estimated position). Sentence/paragraph: highlights the whole passage that has any difference.',
    'Comparação de texto':
        'Text comparison',
    'Destacar as diferenças por':
        'Highlight differences by',
    'Frase':
        'Sentence',
    'Frase inteira':
        'Whole sentence',
    'Não conta como diferença:':
        'Does not count as a difference:',
    'O que é comparado com o quê para alinhar os PDFs. Página inteira: só pareia as páginas (sem parágrafos movidos nem espaços dentro da página).':
        'What is compared with what to align the PDFs. Whole page: only pairs the pages (no moved paragraphs or spaces inside the page).',
    'Palavra':
        'Word',
    'Parágrafo':
        'Paragraph',
    'Parágrafo inteiro':
        'Whole paragraph',
    'Semelhança mínima':
        'Minimum similarity',
    'Comparar como texto corrido':
        'Compare as running text',
    'Comparar célula a célula':
        'Compare cell by cell',
    'Célula a célula e Ignorar tiram o texto das tabelas do alinhamento por parágrafos. As tabelas são procuradas ao ler os PDFs.':
        'Cell by cell and Ignore take the table text out of the paragraph alignment. Tables are detected while the PDFs are read.',
    'Ignorar as tabelas':
        'Ignore tables',
    'Nenhuma':
        'None',
    'Números que diferem até a tolerância não são marcados (ex.: 100,00 e 100,01 com tolerância 0,01).':
        'Numbers that differ by up to the tolerance are not marked (e.g. 100.00 and 100.01 with tolerance 0.01).',
    'Parear as linhas':
        'Pair rows',
    'Pela 1ª coluna (chave)':
        'By the 1st column (key)',
    'Pela ordem':
        'By order',
    'Pelo conteúdo, em qualquer ordem':
        'By content, in any order',
    'Só valores numéricos contam como diferença':
        'Only numeric values count as differences',
    'Tabelas':
        'Tables',
    'Tolerância numérica (absoluta)':
        'Numeric tolerance (absolute)',
    'Tolerância numérica (relativa)':
        'Numeric tolerance (relative)',
    '(página diferente da esperada: p. {page})':
        '(page different from the expected one: p. {page})',
    'Ao clicar num marcador, os outros PDFs vão ao marcador de mesmo título (ou parecido). Com o alinhamento por conteúdo, todos já acompanham.':
        'When you click a bookmark, the other PDFs go to the bookmark with the same (or a similar) title. With align by content on, they all follow anyway.',
    'Levar os outros PDFs ao marcador correspondente':
        'Take the other PDFs to the matching bookmark',
    'Listar no relatório as diferenças dos marcadores':
        'List bookmark differences in the report',
    'Mar&cadores (bookmarks)':
        '&Bookmarks',
    'Marcador: {title}':
        'Bookmark: {title}',
    'Marcadores':
        'Bookmarks',
    'Marcadores da referência que não existem neste PDF':
        'Reference bookmarks that do not exist in this PDF',
    'Mostrar os marcadores (sumário) de cada PDF e as diferenças (Ctrl+Shift+B)':
        'Show the bookmarks (outline) of each PDF and their differences (Ctrl+Shift+B)',
    'Nenhum PDF com marcadores.':
        'No PDF has bookmarks.',
    'Os capítulos com o mesmo título ficam lado a lado. Os ajustes feitos à mão têm prioridade.':
        'Chapters with the same title are placed side by side. Manual adjustments take priority.',
    'Sem marcadores':
        'No bookmarks',
    'Só em {name}: {n} marcador(es)':
        'Only in {name}: {n} bookmark(s)',
    'Usar os marcadores (bookmarks) de mesmo título como pontos de alinhamento':
        'Use bookmarks with the same title as alignment points',
    'fora do PDF':
        'outside the PDF',
    'novo':
        'new',
    'p. {page}':
        'p. {page}',
    'página diferente (esperada: p. {page})':
        'different page (expected: p. {page})',
    'renomeado':
        'renamed',
    ' página(s) por arquivo':
        ' page(s) per file',
    '(referência)':
        '(reference)',
    '(vazio = todas)':
        '(empty = all)',
    '({n} página(s) girada(s))':
        '({n} page(s) rotated)',
    'A cada N páginas':
        'Every N pages',
    'A seleção de páginas precisa ser feita no PDF de referência.':
        'The pages must be chosen in the reference PDF.',
    'Abrir os PDFs gerados':
        'Open the generated PDFs',
    'Aplicar':
        'Apply',
    'As páginas são escolhidas no PDF de referência; nos outros PDFs entram as páginas correspondentes (mesmo com números diferentes).':
        'The pages are chosen in the reference PDF; the other PDFs use the matching pages (even with different numbers).',
    'Ação':
        'Action',
    'Ação desconhecida.':
        'Unknown action.',
    'Depois da página':
        'After page',
    'Editar &páginas…':
        'Edit &pages…',
    'Editar páginas':
        'Edit pages',
    'Editar páginas (extrair, separar, juntar…) em um PDF ou em todos os alinhados':
        'Edit pages (extract, split, merge…) in one PDF or in all aligned PDFs',
    'Em todos os PDFs abertos, pelo alinhamento':
        'In all open PDFs, following the alignment',
    'Escolha 90°, 180° ou 270°.':
        'Choose 90°, 180° or 270°.',
    'Escolha a pasta onde salvar.':
        'Choose the folder to save to.',
    'Escolha o PDF de onde vêm as páginas inseridas.':
        'Choose the PDF the inserted pages come from.',
    'Escolha pelo menos dois PDFs para juntar.':
        'Choose at least two PDFs to merge.',
    'Escolha pelo menos um PDF.':
        'Choose at least one PDF.',
    'Escolher…':
        'Choose…',
    'Excluir páginas':
        'Delete pages',
    'Excluir todas as páginas de {name} deixaria o PDF vazio.':
        'Deleting every page of {name} would leave the PDF empty.',
    'Extrair páginas para um PDF novo':
        'Extract pages to a new PDF',
    'Extrair, excluir, girar, reordenar, inserir, separar ou juntar páginas, em um PDF ou em todos os alinhados (gera arquivos novos)':
        'Extract, delete, rotate, reorder, insert, split or merge pages, in one PDF or in all aligned PDFs (creates new files)',
    'Girar':
        'Rotate',
    'Girar páginas':
        'Rotate pages',
    'Informe as páginas (ex.: 1-3, 7).':
        'Enter the pages (e.g. 1-3, 7).',
    'Informe os intervalos (ex.: 1-3; 4-10).':
        'Enter the ranges (e.g. 1-3; 4-10).',
    'Inserir páginas de outro PDF':
        'Insert pages from another PDF',
    'Intercalar as páginas correspondentes':
        'Interleave the matching pages',
    'Intercalar precisa do alinhamento das páginas.':
        'Interleaving needs the page alignment.',
    'Intervalos':
        'Ranges',
    'Juntar':
        'Merge',
    'Juntar PDFs':
        'Merge PDFs',
    'Nenhuma página de {name} corresponde à seleção.':
        'No page of {name} matches the selection.',
    'No início':
        'At the beginning',
    'Nova ordem':
        'New order',
    'Não foi possível gravar na pasta “{name}”: {error}':
        'Could not write to the folder “{name}”: {error}',
    'Nível dos marcadores':
        'Bookmark level',
    'Os PDFs abertos não são alterados: o resultado é sempre gravado em arquivos novos, com os marcadores das páginas mantidas.':
        'The open PDFs are not changed: the result is always saved to new files, with the bookmarks of the kept pages.',
    'PDF':
        'PDF',
    'Para aplicar em vários PDFs é preciso saber quais páginas se correspondem.':
        'To apply to several PDFs, the matching pages must be known.',
    'Por intervalos (ex.: 1-3; 4-10)':
        'By ranges (e.g. 1-3; 4-10)',
    'Por marcadores (um PDF por capítulo)':
        'By bookmarks (one PDF per chapter)',
    'Prévia':
        'Preview',
    'Página fora do PDF: “{part}” (o PDF tem {n} páginas)':
        'Page outside the PDF: “{part}” (the PDF has {n} pages)',
    'Páginas':
        'Pages',
    'Páginas de':
        'Pages from',
    'Páginas inseridas':
        'Inserted pages',
    'Páginas inválidas: “{part}”':
        'Invalid pages: “{part}”',
    'Páginas não gravadas':
        'Pages not saved',
    'Reordenar páginas':
        'Reorder pages',
    'Salvar na pasta':
        'Save to folder',
    'Separar':
        'Split',
    'Separar em vários PDFs':
        'Split into several PDFs',
    'Só neste PDF':
        'Only in this PDF',
    'Tamanho':
        'Size',
    'Um PDF depois do outro':
        'One PDF after the other',
    'ex.: 1-3, 7':
        'e.g. 1-3, 7',
    'todas':
        'all',
    '{file} — {n} página(s): {parts}':
        '{file} — {n} page(s): {parts}',
    '{name} não tem marcadores no nível {level}.':
        '{name} has no bookmarks at level {level}.',
    '{n} PDF(s) gravado(s) em “{folder}”.':
        '{n} PDF(s) saved to “{folder}”.',
}
