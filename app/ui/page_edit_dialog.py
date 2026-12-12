"""Janela "Editar páginas": extrair, excluir, girar, reordenar, inserir, separar e juntar PDFs.

A ação vale para um PDF ou para todos os PDFs alinhados (a seleção é feita no
PDF de referência e levada aos outros pelo alinhamento). Sempre grava arquivos
novos numa pasta escolhida; os PDFs abertos não mudam.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence, Tuple

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.i18n import tr
from app.services import page_edit as pe

Bookmarks = Sequence[Sequence[Tuple[int, str, int]]]


class PageEditDialog(QDialog):
    def __init__(self, names: Sequence[str], page_counts: Sequence[int], reference: int, current_pages: Sequence[int],
                 mapping: Optional[pe.Mapping], bookmarks: Bookmarks, folder: str = "",
                 parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Editar páginas"))
        self.setMinimumWidth(620)
        self.names = [Path(n).stem for n in names]
        self.page_counts = list(page_counts)
        self.reference = reference
        self.current_pages = list(current_pages)
        self.mapping = mapping
        self.bookmarks = bookmarks
        self.plan: pe.Plan = []

        form = QFormLayout()
        self.action_combo = QComboBox()
        for action, label in ((pe.EXTRACT, tr("Extrair páginas para um PDF novo")),
                              (pe.DELETE, tr("Excluir páginas")),
                              (pe.ROTATE, tr("Girar páginas")),
                              (pe.REORDER, tr("Reordenar páginas")),
                              (pe.INSERT, tr("Inserir páginas de outro PDF")),
                              (pe.SPLIT, tr("Separar em vários PDFs")),
                              (pe.MERGE, tr("Juntar PDFs"))):
            self.action_combo.addItem(label, action)
        form.addRow(tr("Ação"), self.action_combo)

        self.doc_combo = QComboBox()
        for k, name in enumerate(names):
            self.doc_combo.addItem(name + (" " + tr("(referência)") if k == reference else ""), k)
        self.doc_combo.setCurrentIndex(reference)
        form.addRow(tr("PDF"), self.doc_combo)
        self.only_one = QRadioButton(tr("Só neste PDF"))
        self.all_aligned = QRadioButton(tr("Em todos os PDFs abertos, pelo alinhamento"))
        self.only_one.setChecked(True)
        self.all_aligned.setEnabled(len(names) > 1)
        self.all_aligned.setToolTip(tr("As páginas são escolhidas no PDF de referência; nos outros PDFs entram as "
                                       "páginas correspondentes (mesmo com números diferentes)."))
        scope = QHBoxLayout()
        scope.addWidget(self.only_one)
        scope.addWidget(self.all_aligned)
        scope.addStretch(1)
        form.addRow(tr("Aplicar"), scope)

        self.pages_edit = QLineEdit()
        self.pages_edit.setPlaceholderText(tr("ex.: 1-3, 7"))
        self.pages_label = QLabel(tr("Páginas"))
        form.addRow(self.pages_label, self.pages_edit)
        self.angle_combo = QComboBox()
        for angle in (90, 180, 270):
            self.angle_combo.addItem(f"{angle}°", angle)
        form.addRow(tr("Girar"), self.angle_combo)
        self.split_combo = QComboBox()
        self.split_combo.addItem(tr("Por intervalos (ex.: 1-3; 4-10)"), pe.SPLIT_RANGES)
        self.split_combo.addItem(tr("A cada N páginas"), pe.SPLIT_EVERY)
        self.split_combo.addItem(tr("Por marcadores (um PDF por capítulo)"), pe.SPLIT_BOOKMARKS)
        form.addRow(tr("Separar"), self.split_combo)
        self.every_spin = QSpinBox()
        self.every_spin.setRange(1, 10000)
        self.every_spin.setSuffix(tr(" página(s) por arquivo"))
        form.addRow(tr("Tamanho"), self.every_spin)
        self.level_spin = QSpinBox()
        self.level_spin.setRange(1, 10)
        form.addRow(tr("Nível dos marcadores"), self.level_spin)
        self.merge_combo = QComboBox()
        self.merge_combo.addItem(tr("Um PDF depois do outro"), pe.MERGE_SEQUENCE)
        self.merge_combo.addItem(tr("Intercalar as páginas correspondentes"), pe.MERGE_INTERLEAVE)
        form.addRow(tr("Juntar"), self.merge_combo)
        self.insert_combo = QComboBox()
        for k, name in enumerate(names):
            self.insert_combo.addItem(name, k)
        self.insert_combo.setCurrentIndex(1 if len(names) > 1 else 0)
        form.addRow(tr("Páginas de"), self.insert_combo)
        self.insert_pages_edit = QLineEdit()
        self.insert_pages_edit.setPlaceholderText(tr("todas"))
        form.addRow(tr("Páginas inseridas"), self.insert_pages_edit)
        self.after_spin = QSpinBox()
        self.after_spin.setSpecialValueText(tr("No início"))
        form.addRow(tr("Depois da página"), self.after_spin)

        folder_row = QHBoxLayout()
        self.folder_edit = QLineEdit(folder)
        browse = QPushButton(tr("Escolher…"))
        browse.clicked.connect(self._browse)
        folder_row.addWidget(self.folder_edit, 1)
        folder_row.addWidget(browse)
        form.addRow(tr("Salvar na pasta"), folder_row)
        self.open_check = QCheckBox(tr("Abrir os PDFs gerados"))
        form.addRow(self.open_check)

        self.preview = QPlainTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setMaximumHeight(150)
        self.error = QLabel()
        self.error.setObjectName("error")
        self.error.setWordWrap(True)
        note = QLabel(tr("Os PDFs abertos não são alterados: o resultado é sempre gravado em arquivos novos, "
                         "com os marcadores das páginas mantidas."))
        note.setObjectName("muted")
        note.setWordWrap(True)

        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(QLabel(tr("Prévia")))
        layout.addWidget(self.preview)
        layout.addWidget(self.error)
        layout.addWidget(note)
        layout.addWidget(self.buttons)
        self._rows = {w: form.labelForField(w) for w in (self.angle_combo, self.split_combo, self.every_spin,
                                                          self.level_spin, self.merge_combo, self.insert_combo,
                                                          self.insert_pages_edit, self.after_spin)}
        for widget in (self.action_combo, self.doc_combo, self.angle_combo, self.split_combo, self.merge_combo,
                       self.insert_combo):
            widget.currentIndexChanged.connect(self.update_preview)
        for widget in (self.pages_edit, self.insert_pages_edit, self.folder_edit):
            widget.textChanged.connect(self.update_preview)
        for widget in (self.every_spin, self.level_spin, self.after_spin):
            widget.valueChanged.connect(self.update_preview)
        self.only_one.toggled.connect(self.update_preview)
        self.pages_edit.setText(self._current_pages_text())
        self.update_preview()

    # --- valores ----------------------------------------------------------------------
    def _current_pages_text(self) -> str:
        doc = self.doc_combo.currentData()
        page = self.current_pages[doc] if doc < len(self.current_pages) else None
        return str(page + 1) if page is not None else "1"

    def _browse(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, tr("Salvar na pasta"), self.folder_edit.text())
        if folder:
            self.folder_edit.setText(folder)

    def request(self) -> pe.Request:
        action = self.action_combo.currentData()
        doc = self.doc_combo.currentData()
        everyone = self.all_aligned.isChecked() or action == pe.MERGE
        if everyone:
            source = self.reference if action != pe.MERGE else doc
            targets = [source] + [k for k in range(len(self.names)) if k != source]
        else:
            targets = [doc]
        return pe.Request(
            action, self.names, self.page_counts, targets, self.mapping, self.pages_edit.text(),
            self.angle_combo.currentData(), self.split_combo.currentData(), self.every_spin.value(),
            self.level_spin.value(), self.bookmarks, self.merge_combo.currentData(),
            self.insert_combo.currentData(), self.insert_pages_edit.text(), self.after_spin.value())

    def update_preview(self) -> None:
        action = self.action_combo.currentData()
        everyone = self.all_aligned.isChecked()
        if everyone and self.doc_combo.currentData() != self.reference and action != pe.MERGE:
            self.doc_combo.blockSignals(True)
            self.doc_combo.setCurrentIndex(self.reference)          # a seleção é feita na referência
            self.doc_combo.blockSignals(False)
        split = action == pe.SPLIT
        mode = self.split_combo.currentData()
        visible = {
            self.angle_combo: action == pe.ROTATE,
            self.split_combo: split,
            self.every_spin: split and mode == pe.SPLIT_EVERY,
            self.level_spin: split and mode == pe.SPLIT_BOOKMARKS,
            self.merge_combo: action == pe.MERGE,
            self.insert_combo: action == pe.INSERT,
            self.insert_pages_edit: action == pe.INSERT,
            self.after_spin: action == pe.INSERT,
        }
        for widget, show in visible.items():
            widget.setVisible(show)
            if self._rows.get(widget) is not None:
                self._rows[widget].setVisible(show)
        uses_pages = action in (pe.EXTRACT, pe.DELETE, pe.ROTATE, pe.REORDER) or \
            (split and mode == pe.SPLIT_RANGES)
        self.pages_edit.setVisible(uses_pages)
        self.pages_label.setVisible(uses_pages)
        self.pages_label.setText(tr("Intervalos") if split else tr("Nova ordem") if action == pe.REORDER
                                 else tr("Páginas") + (" " + tr("(vazio = todas)") if action == pe.ROTATE else ""))
        self.doc_combo.setEnabled(not (everyone and action != pe.MERGE))
        self.only_one.setEnabled(action != pe.MERGE)
        self.all_aligned.setEnabled(action != pe.MERGE and len(self.names) > 1)
        self.after_spin.setRange(0, self.page_counts[self.doc_combo.currentData()])
        try:
            self.plan = pe.build_plan(self.request())
            self.preview.setPlainText("\n".join(pe.describe(self.plan, self.names)))
            self.error.setText("" if self.folder_edit.text().strip() else tr("Escolha a pasta onde salvar."))
        except pe.EditError as exc:
            self.plan = []
            self.preview.setPlainText("")
            self.error.setText(str(exc))
        save = self.buttons.button(QDialogButtonBox.StandardButton.Save)
        save.setEnabled(bool(self.plan) and bool(self.folder_edit.text().strip()))

    def folder(self) -> str:
        return self.folder_edit.text().strip()
