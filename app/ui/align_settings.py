"""Aba "Alinhamento e comparação" das Configurações: perfis e cada opção do alinhamento e do texto."""

from __future__ import annotations

from dataclasses import replace
from typing import List, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.i18n import tr
from app.services.compare_profiles import (
    BUILTIN,
    CONTRACTS,
    CUSTOM,
    DEFAULT_PROFILE,
    MIN_SIMILARITY,
    SCANNED,
    TABLES,
    ComparisonProfile,
    ProfileStore,
    matching_profile,
)
from app.services.content_align import (
    DEFAULT_OPTIONS,
    UNIT_LINE,
    UNIT_PAGE,
    UNIT_PARAGRAPH,
    UNIT_SENTENCE,
)
from app.services.tables import (
    CELLS,
    IGNORE,
    ROWS_ANY_ORDER,
    ROWS_BY_KEY,
    ROWS_BY_ORDER,
    TEXT,
    TableOptions,
)
from app.services.text_diff import MARK_CHAR, MARK_PARAGRAPH, MARK_SENTENCE, MARK_WORD, TextOptions


def profile_label(name: str) -> str:
    labels = {
        DEFAULT_PROFILE: tr("Padrão"),
        CONTRACTS: tr("Contratos"),
        TABLES: tr("Tabelas e relatórios financeiros"),
        SCANNED: tr("PDFs escaneados (OCR)"),
        CUSTOM: tr("Personalizado"),
    }
    return labels.get(name, name)


class _MemorySettings(dict):
    def value(self, key, default=None):
        return self.get(key, default)

    def setValue(self, key, value):   # noqa: N802 (mesma interface do QSettings)
        self[key] = value


def _muted(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("muted")
    label.setWordWrap(True)
    return label


class AlignSettingsTab(QScrollArea):
    """Mostra um `ComparisonProfile`; `profile()` devolve o que está na tela."""

    def __init__(self, profile: ComparisonProfile, content_align: Optional[bool] = None,
                 store: Optional[ProfileStore] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.store = store or ProfileStore(_MemorySettings())
        self._loading = False
        self._hidden_align = profile.align       # opções que não têm controle na tela são mantidas
        self.setWidgetResizable(True)
        self.setFrameShape(QScrollArea.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(self._profile_group())
        layout.addWidget(self._align_group(content_align))
        layout.addWidget(self._paragraph_group())
        layout.addWidget(self._text_group())
        layout.addWidget(self._tables_group())
        self.advanced_check = QCheckBox(tr("Mostrar opções avançadas (desempenho)"))
        layout.addWidget(self.advanced_check)
        self.advanced = self._advanced_group()
        self.advanced.setVisible(False)
        self.advanced_check.toggled.connect(self.advanced.setVisible)
        layout.addWidget(self.advanced)
        reset = QPushButton(tr("Restaurar padrão"))
        reset.clicked.connect(lambda: self.show_profile(BUILTIN[DEFAULT_PROFILE]))
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(reset)
        layout.addLayout(row)
        layout.addStretch(1)
        self.setWidget(page)
        for widget in self._option_widgets():
            signal = (widget.toggled if isinstance(widget, QCheckBox) else
                      widget.currentIndexChanged if isinstance(widget, QComboBox) else widget.valueChanged)
            signal.connect(self._option_changed)
        self.detect_moves_check.toggled.connect(self._sync_enabled)
        self.unit_combo.currentIndexChanged.connect(self._sync_enabled)
        self.table_mode_combo.currentIndexChanged.connect(self._sync_enabled)
        self._fill_profiles()
        self.show_profile(profile)

    # --- grupos ----------------------------------------------------------------------
    def _profile_group(self) -> QGroupBox:
        box = QGroupBox(tr("Perfil"))
        form = QFormLayout(box)
        self.profile_combo = QComboBox()
        self.profile_combo.activated.connect(self._profile_chosen)
        self.save_button = QPushButton(tr("Salvar como…"))
        self.save_button.clicked.connect(self.save_profile)
        self.delete_button = QPushButton(tr("Excluir"))
        self.delete_button.clicked.connect(self.delete_profile)
        row = QHBoxLayout()
        row.addWidget(self.profile_combo, 1)
        row.addWidget(self.save_button)
        row.addWidget(self.delete_button)
        form.addRow(tr("Usar o perfil"), row)
        form.addRow(_muted(tr("Um perfil guarda todas as opções desta aba. A sessão salva (.pdfcompare) guarda o "
                              "perfil em uso.")))
        return box

    def _align_group(self, content_align: Optional[bool]) -> QGroupBox:
        box = QGroupBox(tr("Alinhamento por conteúdo"))
        form = QFormLayout(box)
        self._content_align = content_align
        self.content_align_check = QCheckBox(tr("Alinhar por conteúdo (Ctrl+Shift+L)"))
        self.content_align_check.setChecked(bool(content_align))
        self.content_align_check.setVisible(content_align is not None)
        form.addRow(self.content_align_check)
        self.unit_combo = QComboBox()
        self.unit_combo.addItem(tr("Parágrafo"), UNIT_PARAGRAPH)
        self.unit_combo.addItem(tr("Frase"), UNIT_SENTENCE)
        self.unit_combo.addItem(tr("Linha"), UNIT_LINE)
        self.unit_combo.addItem(tr("Página inteira"), UNIT_PAGE)
        self.unit_combo.setToolTip(tr("O que é comparado com o quê para alinhar os PDFs. Página inteira: só "
                                      "pareia as páginas (sem parágrafos movidos nem espaços dentro da página)."))
        form.addRow(tr("Alinhar por"), self.unit_combo)
        self.similarity_spin = QSpinBox()
        self.similarity_spin.setRange(MIN_SIMILARITY, 100)
        self.similarity_spin.setSuffix(" %")
        self.similarity_spin.setToolTip(tr("Alinhar por conteúdo: dois parágrafos são considerados o mesmo "
                                           "(em ordem ou movido) a partir desta semelhança, palavra por palavra. "
                                           "Mais baixo: acha parágrafos mais alterados, com mais risco de engano."))
        form.addRow(tr("Semelhança mínima"), self.similarity_spin)
        self.gap_spin = QSpinBox()
        self.gap_spin.setRange(0, 100)
        self.gap_spin.setSuffix(tr(" % da semelhança mínima"))
        self.gap_spin.setToolTip(tr("Entre dois parágrafos já pareados, os que sobraram são pareados pela ordem "
                                    "com um limite menor. 100% = o mesmo limite."))
        form.addRow(tr("Entre parágrafos já pareados"), self.gap_spin)
        self.short_spin = QSpinBox()
        self.short_spin.setRange(1, 50)
        self.short_spin.setSuffix(tr(" palavras"))
        self.short_spin.setToolTip(tr("Parágrafos com menos palavras (títulos) só são pareados se forem iguais"))
        form.addRow(tr("Títulos: exigir texto igual abaixo de"), self.short_spin)
        self.split_merge_check = QCheckBox(tr("Aceitar parágrafo dividido em dois ou dois juntados em um"))
        form.addRow(self.split_merge_check)
        self.detect_moves_check = QCheckBox(tr("Detectar parágrafos movidos"))
        form.addRow(self.detect_moves_check)
        self.min_moved_spin = QSpinBox()
        self.min_moved_spin.setRange(1, 500)
        self.min_moved_spin.setSuffix(tr(" palavras"))
        form.addRow(tr("Tamanho mínimo de um parágrafo movido"), self.min_moved_spin)
        self.repeats_spin = QSpinBox()
        self.repeats_spin.setRange(1, 10000)
        self.repeats_spin.setSuffix(tr(" vezes"))
        self.repeats_spin.setToolTip(tr("Texto padrão repetido mais vezes que isso (ex.: \"Em branco\") não é usado "
                                        "para alinhar"))
        form.addRow(tr("Ignorar texto repetido mais de"), self.repeats_spin)
        return box

    def _paragraph_group(self) -> QGroupBox:
        box = QGroupBox(tr("Como separar parágrafos"))
        form = QFormLayout(box)
        self.spacing_check = QCheckBox(tr("Espaço entre linhas maior que o normal"))
        self.indent_check = QCheckBox(tr("Recuo na primeira linha"))
        self.short_line_check = QCheckBox(tr("Linha anterior curta (fim de parágrafo justificado)"))
        self.list_check = QCheckBox(tr("Itens de lista (a), 1., •)"))
        self.sentence_check = QCheckBox(tr("Recuo, linha curta e item só separam depois de um fim de frase"))
        self.join_pages_check = QCheckBox(tr("Juntar o parágrafo cortado pela quebra de página"))
        self.bookmarks_check = QCheckBox(tr("Usar os marcadores (bookmarks) de mesmo título como pontos de "
                                            "alinhamento"))
        self.bookmarks_check.setToolTip(tr("Os capítulos com o mesmo título ficam lado a lado. Os ajustes feitos "
                                           "à mão têm prioridade."))
        for check in (self.spacing_check, self.indent_check, self.short_line_check, self.list_check,
                      self.sentence_check, self.join_pages_check):
            form.addRow(check)
        form.addRow(self.bookmarks_check)
        self.max_lines_spin = QSpinBox()
        self.max_lines_spin.setRange(1, 1000)
        self.max_lines_spin.setSuffix(tr(" linhas"))
        self.max_lines_spin.setToolTip(tr("Parágrafos maiores são divididos (texto corrido sem espaçamento)"))
        form.addRow(tr("Tamanho máximo de um parágrafo"), self.max_lines_spin)
        return box

    def _text_group(self) -> QGroupBox:
        box = QGroupBox(tr("Comparação de texto"))
        form = QFormLayout(box)
        self.mark_combo = QComboBox()
        self.mark_combo.addItem(tr("Caractere"), MARK_CHAR)
        self.mark_combo.addItem(tr("Palavra"), MARK_WORD)
        self.mark_combo.addItem(tr("Frase inteira"), MARK_SENTENCE)
        self.mark_combo.addItem(tr("Parágrafo inteiro"), MARK_PARAGRAPH)
        self.mark_combo.setToolTip(tr("Caractere: numa palavra trocada, só as letras diferentes (posição "
                                      "estimada). Frase/parágrafo: destaca o trecho inteiro que tem alguma "
                                      "diferença."))
        form.addRow(tr("Destacar as diferenças por"), self.mark_combo)
        form.addRow(QLabel(tr("Não conta como diferença:")))
        self.case_check = QCheckBox(tr("Maiúsculas e minúsculas"))
        self.accents_check = QCheckBox(tr("Acentos"))
        self.punctuation_check = QCheckBox(tr("Pontuação nas pontas das palavras"))
        self.numbers_check = QCheckBox(tr("Formato dos números (1.000,00 = 1000 = 1,000.00)"))
        for check in (self.case_check, self.accents_check, self.punctuation_check, self.numbers_check):
            form.addRow(check)
        form.addRow(_muted(tr("A palavra hifenizada no fim da linha sempre é juntada.")))
        self.report_bookmarks_check = QCheckBox(tr("Listar no relatório as diferenças dos marcadores"))
        form.addRow(self.report_bookmarks_check)
        return box

    def _tables_group(self) -> QGroupBox:
        box = QGroupBox(tr("Tabelas"))
        form = QFormLayout(box)
        self.table_mode_combo = QComboBox()
        self.table_mode_combo.addItem(tr("Comparar como texto corrido"), TEXT)
        self.table_mode_combo.addItem(tr("Comparar célula a célula"), CELLS)
        self.table_mode_combo.addItem(tr("Ignorar as tabelas"), IGNORE)
        self.table_mode_combo.setToolTip(tr("Célula a célula e Ignorar tiram o texto das tabelas do alinhamento "
                                            "por parágrafos. As tabelas são procuradas ao ler os PDFs."))
        form.addRow(tr("Tabelas"), self.table_mode_combo)
        self.table_rows_combo = QComboBox()
        self.table_rows_combo.addItem(tr("Pela ordem"), ROWS_BY_ORDER)
        self.table_rows_combo.addItem(tr("Pela 1ª coluna (chave)"), ROWS_BY_KEY)
        self.table_rows_combo.addItem(tr("Pelo conteúdo, em qualquer ordem"), ROWS_ANY_ORDER)
        form.addRow(tr("Parear as linhas"), self.table_rows_combo)
        self.numbers_only_check = QCheckBox(tr("Só valores numéricos contam como diferença"))
        form.addRow(self.numbers_only_check)
        self.tolerance_spin = QDoubleSpinBox()
        self.tolerance_spin.setRange(0, 1e9)
        self.tolerance_spin.setDecimals(4)
        self.tolerance_spin.setSpecialValueText(tr("Nenhuma"))
        form.addRow(tr("Tolerância numérica (absoluta)"), self.tolerance_spin)
        self.tolerance_pct_spin = QDoubleSpinBox()
        self.tolerance_pct_spin.setRange(0, 100)
        self.tolerance_pct_spin.setDecimals(2)
        self.tolerance_pct_spin.setSuffix(" %")
        self.tolerance_pct_spin.setSpecialValueText(tr("Nenhuma"))
        form.addRow(tr("Tolerância numérica (relativa)"), self.tolerance_pct_spin)
        form.addRow(_muted(tr("Números que diferem até a tolerância não são marcados (ex.: 100,00 e 100,01 com tolerância 0,01).")))
        return box

    def _advanced_group(self) -> QGroupBox:
        box = QGroupBox(tr("Avançado"))
        form = QFormLayout(box)
        self.candidates_spin = QSpinBox()
        self.candidates_spin.setRange(1, 100)
        form.addRow(tr("Candidatos guardados por parágrafo"), self.candidates_spin)
        self.gap_cells_spin = QSpinBox()
        self.gap_cells_spin.setRange(1, 1_000_000)
        self.gap_cells_spin.setSingleStep(100)
        self.gap_cells_spin.setToolTip(tr("Trechos maiores entre parágrafos pareados são comparados linha a linha"))
        form.addRow(tr("Limite do trecho entre pares"), self.gap_cells_spin)
        self.leftover_spin = QSpinBox()
        self.leftover_spin.setRange(1, 10_000_000)
        self.leftover_spin.setSingleStep(1000)
        self.leftover_spin.setToolTip(tr("Acima disso, as páginas que sobraram são pareadas só pela ordem"))
        form.addRow(tr("Limite das páginas que sobraram"), self.leftover_spin)
        form.addRow(_muted(tr("Valores maiores acham mais correspondências em documentos longos, mas demoram mais.")))
        return box

    def _option_widgets(self) -> List[QWidget]:
        return [self.table_mode_combo, self.table_rows_combo, self.numbers_only_check, self.tolerance_spin,
                self.tolerance_pct_spin, self.unit_combo, self.mark_combo, self.similarity_spin, self.gap_spin, self.short_spin, self.split_merge_check,
                self.detect_moves_check, self.min_moved_spin, self.repeats_spin, self.spacing_check,
                self.indent_check, self.short_line_check, self.list_check, self.sentence_check,
                self.join_pages_check, self.bookmarks_check, self.report_bookmarks_check, self.max_lines_spin,
                self.case_check, self.accents_check,
                self.punctuation_check, self.numbers_check, self.candidates_spin, self.gap_cells_spin,
                self.leftover_spin]

    # --- perfis ------------------------------------------------------------------------
    def _fill_profiles(self) -> None:
        self.profile_combo.clear()
        for name in BUILTIN:
            self.profile_combo.addItem(profile_label(name), name)
        for profile in self.store.user_profiles():
            self.profile_combo.addItem(profile.name, profile.name)
        self.profile_combo.addItem(profile_label(CUSTOM), CUSTOM)

    def _select(self, name: str) -> None:
        self.profile_combo.setCurrentIndex(max(self.profile_combo.findData(name), 0))
        self.delete_button.setEnabled(bool(name) and name not in BUILTIN)

    def _profile_chosen(self) -> None:
        name = self.profile_combo.currentData()
        profile = self.store.get(name) if name else None
        if profile is not None:
            self.show_profile(profile)
        else:
            self._select(CUSTOM)

    def _option_changed(self) -> None:
        if not self._loading:
            self._select(matching_profile(replace(self.profile(), name=self.profile_combo.currentData() or ""),
                                          self.store))

    def save_profile(self) -> None:
        current = self.profile_combo.currentData()
        start = current if current and current not in BUILTIN else ""
        name, ok = QInputDialog.getText(self, tr("Salvar perfil"), tr("Nome do perfil:"), text=start)
        name = name.strip()
        if not ok or not name:
            return
        if name in BUILTIN or name in {profile_label(n) for n in BUILTIN} | {profile_label(CUSTOM)}:
            QMessageBox.warning(self, tr("Salvar perfil"), tr("Esse nome é de um perfil pronto. Escolha outro."))
            return
        self.store.save(replace(self.profile(), name=name))
        self._fill_profiles()
        self._select(name)

    def delete_profile(self) -> None:
        name = self.profile_combo.currentData()
        if name and name not in BUILTIN:
            self.store.delete(name)
            self._fill_profiles()
            self._select(CUSTOM)

    # --- valores -----------------------------------------------------------------------
    def show_profile(self, profile: ComparisonProfile) -> None:
        a, t, tab = profile.align, profile.text, profile.tables.normalized()
        self._hidden_align = a
        self._loading = True
        try:
            self.unit_combo.setCurrentIndex(max(self.unit_combo.findData(a.unit), 0))
            self.mark_combo.setCurrentIndex(max(self.mark_combo.findData(t.mark_level), 0))
            self.similarity_spin.setValue(profile.similarity)
            self.gap_spin.setValue(round(a.gap_factor * 100))
            self.short_spin.setValue(a.short_words)
            self.split_merge_check.setChecked(a.allow_split_merge)
            self.detect_moves_check.setChecked(a.detect_moves)
            self.min_moved_spin.setValue(a.min_moved_words)
            self.repeats_spin.setValue(a.max_repeats)
            self.spacing_check.setChecked(a.split_spacing)
            self.indent_check.setChecked(a.split_indent)
            self.short_line_check.setChecked(a.split_short_line)
            self.list_check.setChecked(a.split_list_items)
            self.sentence_check.setChecked(a.require_sentence_end)
            self.join_pages_check.setChecked(a.join_pages)
            self.bookmarks_check.setChecked(a.use_bookmarks)
            self.report_bookmarks_check.setChecked(t.compare_bookmarks)
            self.max_lines_spin.setValue(a.max_paragraph_lines)
            self.case_check.setChecked(not t.case_sensitive)
            self.accents_check.setChecked(t.ignore_accents)
            self.punctuation_check.setChecked(t.ignore_punctuation)
            self.numbers_check.setChecked(t.ignore_number_format)
            self.table_mode_combo.setCurrentIndex(max(self.table_mode_combo.findData(tab.mode), 0))
            self.table_rows_combo.setCurrentIndex(max(self.table_rows_combo.findData(tab.rows), 0))
            self.numbers_only_check.setChecked(tab.numbers_only)
            self.tolerance_spin.setValue(tab.tolerance)
            self.tolerance_pct_spin.setValue(tab.tolerance_percent)
            self.candidates_spin.setValue(a.candidates)
            self.gap_cells_spin.setValue(a.gap_cells)
            self.leftover_spin.setValue(a.max_leftover_cells)
        finally:
            self._loading = False
        self._sync_enabled()
        self._select(matching_profile(profile, self.store))

    def profile(self) -> ComparisonProfile:
        align = replace(
            self._hidden_align,
            gap_factor=self.gap_spin.value() / 100, short_words=self.short_spin.value(),
            allow_split_merge=self.split_merge_check.isChecked(), detect_moves=self.detect_moves_check.isChecked(),
            min_moved_words=self.min_moved_spin.value(), max_repeats=self.repeats_spin.value(),
            split_spacing=self.spacing_check.isChecked(), split_indent=self.indent_check.isChecked(),
            split_short_line=self.short_line_check.isChecked(), split_list_items=self.list_check.isChecked(),
            require_sentence_end=self.sentence_check.isChecked(), join_pages=self.join_pages_check.isChecked(),
            use_bookmarks=self.bookmarks_check.isChecked(),
            max_paragraph_lines=self.max_lines_spin.value(), candidates=self.candidates_spin.value(),
            gap_cells=self.gap_cells_spin.value(), max_leftover_cells=self.leftover_spin.value(),
            threshold=DEFAULT_OPTIONS.threshold, unit=self.unit_combo.currentData(),
        )
        text = TextOptions(case_sensitive=not self.case_check.isChecked(),
                           ignore_accents=self.accents_check.isChecked(),
                           ignore_punctuation=self.punctuation_check.isChecked(),
                           ignore_number_format=self.numbers_check.isChecked(),
                           mark_level=self.mark_combo.currentData(),
                           compare_bookmarks=self.report_bookmarks_check.isChecked())
        tables = TableOptions(self.table_mode_combo.currentData(), self.table_rows_combo.currentData(),
                              self.numbers_only_check.isChecked(), self.tolerance_spin.value(),
                              self.tolerance_pct_spin.value())
        return ComparisonProfile(self.profile_combo.currentData() or CUSTOM, self.similarity_spin.value(),
                                 align, text, tables)

    def _sync_enabled(self) -> None:
        """Opções que não valem para a unidade "página inteira" (ou sem parágrafos movidos) ficam inativas."""
        by_text = self.unit_combo.currentData() != UNIT_PAGE
        for widget in (self.gap_spin, self.short_spin, self.split_merge_check, self.detect_moves_check,
                       self.repeats_spin):
            widget.setEnabled(by_text)
        self.min_moved_spin.setEnabled(by_text and self.detect_moves_check.isChecked())
        cells = self.table_mode_combo.currentData() == CELLS
        for widget in (self.table_rows_combo, self.numbers_only_check, self.tolerance_spin,
                       self.tolerance_pct_spin):
            widget.setEnabled(cells)

    def content_align(self) -> Optional[bool]:
        """Alinhar por conteúdo ligado/desligado (None: a janela não informou, não muda)."""
        return self.content_align_check.isChecked() if self._content_align is not None else None
