"""Arabic / English switch.

The UI code is written in Arabic. In English mode the visible widget texts are swapped
at runtime using utils.i18n_en, and the layout flips to left-to-right. Only display
texts are touched (labels, buttons, titles, placeholders, tooltips, tab and table
header captions); combo-box items and table cells are left alone because the code
reads them back.
"""
from PyQt5.QtCore import QEvent, QObject, Qt, QTimer
from PyQt5.QtWidgets import (
    QAbstractButton,
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QGroupBox,
    QLabel,
    QLineEdit,
    QTableWidget,
    QTabWidget,
    QWidget,
)

from utils import settings
from utils.i18n_en import EN, FRAGMENTS

LANGUAGES = {"ar": "العربية", "en": "English"}
_state = {"lang": "ar"}
_HEADER_SRC_ROLE = Qt.UserRole + 771


def language() -> str:
    return _state["lang"]


def is_en() -> bool:
    return _state["lang"] == "en"


def tr(text: str) -> str:
    """Translate one UI string for the current language (Arabic passes through)."""
    if not is_en() or not text:
        return text
    hit = EN.get(text)
    if hit is not None:
        return hit
    stripped = text.strip()
    if stripped != text and stripped in EN:
        return text.replace(stripped, EN[stripped])
    out = text
    for frag in FRAGMENTS:
        if frag in out:
            out = out.replace(frag, EN.get(frag, frag))
    return out


def direction():
    return Qt.LeftToRight if is_en() else Qt.RightToLeft


# ---------------------------------------------------------------------------
# Widget-tree translation
# ---------------------------------------------------------------------------
def _swap(widget: QWidget, key: str, getter, setter) -> None:
    try:
        current = getter()
    except RuntimeError:
        return
    if not isinstance(current, str):
        return
    src = widget.property("_i18n_src_" + key)
    out = widget.property("_i18n_out_" + key)
    source = src if (out is not None and current == out) else current
    wanted = tr(source)
    if wanted != current:
        setter(wanted)
    widget.setProperty("_i18n_src_" + key, source)
    widget.setProperty("_i18n_out_" + key, wanted)


def _translate_widget(w: QWidget) -> None:
    if isinstance(w, QLabel):
        if w.pixmap() is None or w.pixmap().isNull():
            _swap(w, "text", w.text, w.setText)
    elif isinstance(w, QAbstractButton):
        # "&" marks a keyboard mnemonic on buttons, so a literal ampersand is doubled.
        _swap(w, "text", lambda: w.text().replace("&&", "&"), lambda t: w.setText(t.replace("&", "&&")))
    elif isinstance(w, QAbstractSpinBox) and hasattr(w, "suffix"):
        _swap(w, "suffix", w.suffix, w.setSuffix)
    elif isinstance(w, QGroupBox):
        _swap(w, "title", lambda: w.title().replace("&&", "&"), lambda t: w.setTitle(t.replace("&", "&&")))
    elif isinstance(w, QLineEdit):
        _swap(w, "ph", w.placeholderText, w.setPlaceholderText)
    if isinstance(w, QComboBox):
        _swap(w, "ph", w.placeholderText, w.setPlaceholderText)
    if isinstance(w, QTabWidget):
        for i in range(w.count()):
            _swap(w, f"tab{i}", lambda i=i: w.tabText(i).replace("&&", "&"), lambda t, i=i: w.setTabText(i, t.replace("&", "&&")))
    if isinstance(w, QTableWidget):
        for i in range(w.columnCount()):
            item = w.horizontalHeaderItem(i)
            if item is None:
                continue
            src = item.data(_HEADER_SRC_ROLE)
            out = item.data(_HEADER_SRC_ROLE + 1)
            source = src if (out is not None and item.text() == out) else item.text()
            wanted = tr(source)
            if wanted != item.text():
                item.setText(wanted)
            item.setData(_HEADER_SRC_ROLE, source)
            item.setData(_HEADER_SRC_ROLE + 1, wanted)
    if w.toolTip():
        _swap(w, "tip", w.toolTip, w.setToolTip)
    if w.isWindow() and w.windowTitle():
        _swap(w, "title_w", w.windowTitle, w.setWindowTitle)


def translate_tree(root: QWidget) -> None:
    if root is None:
        return
    _translate_widget(root)
    for child in root.findChildren(QWidget):
        _translate_widget(child)


class _Watcher(QObject):
    """Re-translates windows as they appear and after user actions (debounced)."""

    def __init__(self, app):
        super().__init__(app)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(60)
        self._timer.timeout.connect(self._run)

    def _run(self):
        for w in QApplication.topLevelWidgets():
            if w.isVisible():
                translate_tree(w)

    def eventFilter(self, obj, event):
        if is_en():
            et = event.type()
            if et == QEvent.Show and isinstance(obj, QWidget) and obj.isWindow():
                translate_tree(obj)
                self._timer.start()
            elif et in (QEvent.MouseButtonRelease, QEvent.KeyRelease, QEvent.ShowToParent):
                self._timer.start()
        return False


def init(app: QApplication) -> None:
    lang = settings.get("language") or "ar"
    _state["lang"] = lang if lang in LANGUAGES else "ar"
    app.setLayoutDirection(direction())
    watcher = _Watcher(app)
    app.installEventFilter(watcher)
    app._i18n_watcher = watcher


def set_language(app: QApplication, lang: str) -> None:
    if lang not in LANGUAGES:
        return
    _state["lang"] = lang
    settings.set_value("language", lang)
    app.setLayoutDirection(direction())
    for w in QApplication.topLevelWidgets():
        translate_tree(w)
