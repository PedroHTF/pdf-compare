"""Painel lateral com os marcadores (bookmarks) de cada PDF e as diferenças em relação à referência."""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QCheckBox, QLabel, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget

from app.i18n import tr
from app.services.bookmarks import ADDED, PAGE, REMOVED, RENAMED, Bookmark, BookmarkChange

# Cada documento: (nome, marcadores, diferenças em relação à referência — vazia na própria referência)
Documents = Sequence[Tuple[str, Sequence[Bookmark], Sequence[BookmarkChange]]]
ROLE = Qt.ItemDataRole.UserRole


def _page_text(page: int) -> str:
    return tr("p. {page}", page=page + 1) if page >= 0 else tr("fora do PDF")


class BookmarksPanel(QWidget):
    bookmark_activated = Signal(int, int)   # (índice do PDF, índice do marcador)

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.sync_check = QCheckBox(tr("Levar os outros PDFs ao marcador correspondente"))
        self.sync_check.setChecked(True)
        self.sync_check.setToolTip(tr("Ao clicar num marcador, os outros PDFs vão ao marcador de mesmo título "
                                      "(ou parecido). Com o alinhamento por conteúdo, todos já acompanham."))
        self.info = QLabel()
        self.info.setObjectName("muted")
        self.info.setWordWrap(True)
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setAccessibleName(tr("Marcadores"))
        self.tree.itemActivated.connect(self._on_item)
        self.tree.itemClicked.connect(self._on_item)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.addWidget(self.sync_check)
        layout.addWidget(self.tree, 1)
        layout.addWidget(self.info)
        self.set_documents([])

    @property
    def sync(self) -> bool:
        return self.sync_check.isChecked()

    def set_documents(self, documents: Documents, reference: Optional[str] = None,
                      reference_marks: Sequence[Bookmark] = ()) -> None:
        """Mostra os marcadores; `changes` de cada PDF são em relação a `reference_marks` (a referência)."""
        self.tree.clear()
        total = 0
        for doc, (name, marks, changes) in enumerate(documents):
            top = QTreeWidgetItem([name])
            font = QFont(top.font(0))
            font.setBold(True)
            top.setFont(0, font)
            self.tree.addTopLevelItem(top)
            by_b: Dict[int, List[BookmarkChange]] = {}
            for change in changes:
                if change.b is not None:
                    by_b.setdefault(change.b, []).append(change)
            parents: List[QTreeWidgetItem] = [top]
            for k, mark in enumerate(marks):
                notes = [self._note(c, reference) for c in by_b.get(k, [])]
                label = f"{mark.title}  —  {_page_text(mark.page)}"
                item = QTreeWidgetItem([label + (f"  [{'; '.join(notes)}]" if notes else "")])
                item.setData(0, ROLE, (doc, k))
                item.setToolTip(0, "\n".join([mark.title] + notes))
                if notes:
                    f = QFont(item.font(0))
                    f.setItalic(True)
                    item.setFont(0, f)
                depth = max(1, min(mark.level, len(parents)))
                parents = parents[:depth]
                parents[-1].addChild(item)
                parents.append(item)
            removed = [c for c in changes if c.kind == REMOVED]
            if removed:
                group = QTreeWidgetItem([tr("Só em {name}: {n} marcador(es)", name=reference or "", n=len(removed))])
                group.setToolTip(0, tr("Marcadores da referência que não existem neste PDF"))
                top.addChild(group)
                for change in removed:
                    mark = reference_marks[change.a] if change.a is not None and change.a < len(reference_marks) \
                        else None
                    group.addChild(QTreeWidgetItem([f"{mark.title}  —  {_page_text(mark.page)}" if mark else "?"]))
            if not marks:
                empty = QTreeWidgetItem([tr("Sem marcadores")])
                empty.setFlags(Qt.ItemFlag.NoItemFlags)
                top.addChild(empty)
            total += len(marks)
            top.setExpanded(True)
        self.tree.expandAll()
        self.info.setText(tr("Nenhum PDF com marcadores.") if documents and total == 0 else "")

    @staticmethod
    def _note(change: BookmarkChange, reference: Optional[str] = None) -> str:
        if change.kind == ADDED:
            return tr("novo")
        if change.kind == RENAMED:
            return tr("renomeado")
        if change.kind == PAGE and change.expected_page is not None:
            return tr("página diferente (esperada: p. {page})", page=change.expected_page + 1)
        return ""

    def _on_item(self, item: QTreeWidgetItem, _column: int = 0) -> None:
        data = item.data(0, ROLE)
        if data:
            self.bookmark_activated.emit(int(data[0]), int(data[1]))
