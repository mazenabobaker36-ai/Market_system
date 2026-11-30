"""Small shared helpers so every page follows the same FreshMart-style look."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QAbstractItemView, QFrame, QTableWidget

_SKIP = {"cartTable", "dashTable"}


def polish_tables(root, row_height: int = 44) -> None:
    """Give every data table the same clean look: taller rows, no grid, no row numbers."""
    for table in root.findChildren(QTableWidget):
        if table.objectName() in _SKIP:
            continue
        vh = table.verticalHeader()
        vh.setDefaultSectionSize(max(vh.defaultSectionSize(), row_height))
        vh.setMinimumSectionSize(row_height - 8)
        vh.setVisible(False)
        table.setShowGrid(False)
        table.setAlternatingRowColors(False)
        table.setFrameShape(QFrame.NoFrame)
        table.setWordWrap(False)
        table.setProperty("polished", True)
        hh = table.horizontalHeader()
        hh.setHighlightSections(False)
        hh.setMinimumHeight(40)
        if table.selectionBehavior() != QAbstractItemView.SelectRows:
            table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setFocusPolicy(Qt.NoFocus)


class FormGrid:
    """Drop-in for QFormLayout.addRow that lays fields out in a grid, label above input."""

    def __init__(self, parent, cols: int = 2):
        from PyQt5.QtWidgets import QGridLayout, QVBoxLayout
        self._outer = QVBoxLayout(parent)
        self._outer.setContentsMargins(4, 6, 4, 4)
        self._outer.setSpacing(12)
        self._grid = QGridLayout()
        self._grid.setHorizontalSpacing(14)
        self._grid.setVerticalSpacing(10)
        self._outer.addLayout(self._grid)
        for c in range(cols):
            self._grid.setColumnStretch(c, 1)
        self._cols = cols
        self._count = 0

    def addRow(self, label, field=None):
        from PyQt5.QtWidgets import QLabel, QLayout, QVBoxLayout, QWidget
        if field is None:
            # A full-width row (buttons etc.)
            if isinstance(label, QLayout):
                from PyQt5.QtWidgets import QBoxLayout
                if isinstance(label, QBoxLayout) and not any(
                    label.itemAt(i).spacerItem() for i in range(label.count())
                ):
                    label.addStretch()
                self._outer.addLayout(label)
            elif isinstance(label, QWidget):
                self._outer.addWidget(label)
            return
        box = QVBoxLayout()
        box.setSpacing(5)
        raw = str(label).strip()
        text = raw.rstrip(":").rstrip("：").strip()
        try:  # keep the English translation working once the colon is dropped
            from utils.i18n_en import EN
            if text not in EN and raw in EN:
                EN[text] = EN[raw].rstrip(":").strip()
        except Exception:
            pass
        lbl = QLabel(text)
        lbl.setObjectName("fieldLabel")
        box.addWidget(lbl)
        if isinstance(field, QLayout):
            box.addLayout(field)
        else:
            box.addWidget(field)
        r, c = divmod(self._count, self._cols)
        self._grid.addLayout(box, r, c)
        self._count += 1

    def setSpacing(self, *_):
        pass

    def setHorizontalSpacing(self, *_):
        pass

    def setVerticalSpacing(self, *_):
        pass

    def setContentsMargins(self, *args):
        self._outer.setContentsMargins(*args)


def page_header(title: str, subtitle: str = "", *actions):
    """Title + subtitle on one side, action buttons on the other."""
    from PyQt5.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout
    row = QHBoxLayout()
    row.setSpacing(10)
    col = QVBoxLayout()
    col.setSpacing(2)
    t = QLabel(title)
    t.setObjectName("pageTitleLabel")
    col.addWidget(t)
    if subtitle:
        s = QLabel(subtitle)
        s.setObjectName("pageSubtitleLabel")
        col.addWidget(s)
    row.addLayout(col)
    row.addStretch()
    for a in actions:
        row.addWidget(a)
    return row


def cell(widget, center: bool = True):
    """Wrap a widget for QTableWidget.setCellWidget so it sits centred, not stretched."""
    from PyQt5.QtWidgets import QHBoxLayout, QWidget
    holder = QWidget()
    lay = QHBoxLayout(holder)
    lay.setContentsMargins(6, 0, 6, 0)
    if center:
        lay.addStretch()
    lay.addWidget(widget, 0, Qt.AlignVCenter)
    lay.addStretch()
    return holder
