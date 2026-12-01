"""Parágrafos movidos: lista e comparação lado a lado, palavra por palavra.

Aberto pelo selo "comparar" que aparece na rolagem contínua junto de um
parágrafo movido (ou do lugar onde ele estava), ou por Navegar › Parágrafos movidos.
"""

from __future__ import annotations

import html
from difflib import SequenceMatcher
from typing import Callable, Dict, List, Sequence, Tuple

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from app.i18n import tr
from app.services.content_align import Move
from app.services.text_diff import ADDED, CHANGED, REMOVED
from app.services.text_index import clean, fold


def diff_html(text_a: str, text_b: str, colors: Dict[str, str]) -> Tuple[str, str]:
    """Os dois textos em HTML, com as palavras removidas, incluídas e alteradas destacadas."""
    words_a, words_b = text_a.split(), text_b.split()
    keys_a = [fold(clean(w), False, True) for w in words_a]     # sem pontuação, como na comparação
    keys_b = [fold(clean(w), False, True) for w in words_b]

    def span(words: Sequence[str], kind: str = "") -> str:
        text = html.escape(" ".join(words))
        if not kind or not words:
            return text
        return f'<span style="background-color:{colors[kind]}">{text}</span>'

    out_a: List[str] = []
    out_b: List[str] = []
    for tag, a0, a1, b0, b1 in SequenceMatcher(None, keys_a, keys_b, autojunk=False).get_opcodes():
        if tag == "equal":
            out_a.append(span(words_a[a0:a1]))
            out_b.append(span(words_b[b0:b1]))
        elif tag == "delete":
            out_a.append(span(words_a[a0:a1], REMOVED))
        elif tag == "insert":
            out_b.append(span(words_b[b0:b1], ADDED))
        else:
            out_a.append(span(words_a[a0:a1], CHANGED))
            out_b.append(span(words_b[b0:b1], CHANGED))
    return " ".join(p for p in out_a if p), " ".join(p for p in out_b if p)


MovedItem = Tuple[int, Move]   # (PDF comparado com a referência, parágrafo movido)


class MovedDialog(QDialog):
    """Lista dos parágrafos movidos e a comparação do escolhido.

    `names`: nome de cada PDF; `primary`: a referência (o "a" de cada Move).
    `show`(número, lado "a"/"b"): leva a visualização até o parágrafo.
    """

    def __init__(self, items: Sequence[MovedItem], names: Sequence[str], primary: int,
                 colors: Dict[str, str], show: Callable[[int, str], None], parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("Parágrafos movidos"))
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.resize(980, 560)
        self.items = list(items)
        self.names = list(names)
        self.primary = primary
        self.colors = colors
        self._show = show

        layout = QVBoxLayout(self)
        intro = QLabel(tr("Parágrafos que mudaram de lugar entre os PDFs. Na rolagem contínua, cada parágrafo "
                          "movido e o lugar onde ele estava ganham um selo roxo; clique no selo para voltar aqui."))
        intro.setWordWrap(True)
        intro.setObjectName("muted")
        layout.addWidget(intro)
        split = QSplitter(Qt.Orientation.Horizontal)
        self.list = QListWidget()
        self.list.setMinimumWidth(220)
        split.addWidget(self.list)
        body = QWidget()
        grid = QGridLayout(body)
        grid.setContentsMargins(6, 0, 0, 0)
        self.title_a, self.title_b = QLabel(), QLabel()
        self.text_a, self.text_b = QTextBrowser(), QTextBrowser()
        self.go_a = QPushButton(tr("Mostrar no documento"))
        self.go_b = QPushButton(tr("Mostrar no documento"))
        self.go_a.clicked.connect(lambda: self._go("a"))
        self.go_b.clicked.connect(lambda: self._go("b"))
        for col, (title, text, go) in enumerate(((self.title_a, self.text_a, self.go_a),
                                                 (self.title_b, self.text_b, self.go_b))):
            title.setWordWrap(True)
            grid.addWidget(title, 0, col)
            grid.addWidget(text, 1, col)
            grid.addWidget(go, 2, col, Qt.AlignmentFlag.AlignLeft)
        self.score = QLabel()
        self.score.setObjectName("muted")
        grid.addWidget(self.score, 3, 0, 1, 2)
        split.addWidget(body)
        split.setStretchFactor(1, 1)
        layout.addWidget(split, 1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        layout.addWidget(buttons)
        self.list.currentRowChanged.connect(self._select)
        self.set_items(self.items, self.names, self.primary)

    def set_items(self, items: Sequence[MovedItem], names: Sequence[str], primary: int, current: int = 0) -> None:
        self.items, self.names, self.primary = list(items), list(names), primary
        self.list.blockSignals(True)
        self.list.clear()
        for doc, move in self.items:
            label = tr("pág. {a} → pág. {b} ({name})", a=move.a[0] + 1, b=move.b[0] + 1, name=self.names[doc])
            item = QListWidgetItem(label)
            item.setToolTip(move.text_a[:300])
            self.list.addItem(item)
        self.list.blockSignals(False)
        if self.items:
            self.list.setCurrentRow(max(0, min(current, len(self.items) - 1)))
            self._select(self.list.currentRow())
        else:
            self._select(-1)

    def select(self, number: int) -> None:
        if 0 <= number < len(self.items):
            self.list.setCurrentRow(number)

    def _select(self, row: int) -> None:
        valid = 0 <= row < len(self.items)
        self.go_a.setEnabled(valid)
        self.go_b.setEnabled(valid)
        if not valid:
            for widget in (self.title_a, self.title_b, self.score):
                widget.setText("")
            self.text_a.setHtml("")
            self.text_b.setHtml("")
            return
        doc, move = self.items[row]
        self.title_a.setText(tr("<b>{name}</b> — pág. {page}", name=html.escape(self.names[self.primary]),
                                page=move.a[0] + 1))
        self.title_b.setText(tr("<b>{name}</b> — pág. {page}", name=html.escape(self.names[doc]),
                                page=move.b[0] + 1))
        left, right = diff_html(move.text_a, move.text_b, self.colors)
        self.text_a.setHtml(left)
        self.text_b.setHtml(right)
        if move.score >= 0.9999:
            self.score.setText(tr("Texto igual nos dois PDFs; só mudou de lugar."))
        else:
            self.score.setText(tr("Semelhança: {pct}% (palavras alteradas em destaque).", pct=round(move.score * 100)))

    def _go(self, side: str) -> None:
        row = self.list.currentRow()
        if 0 <= row < len(self.items):
            self._show(row, side)
