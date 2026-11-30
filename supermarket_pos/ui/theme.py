from PyQt5.QtGui import QFont, QFontDatabase
from PyQt5.QtWidgets import QApplication

from utils.paths import APP_DIR


RETAIL_QSS = r"""
/* ============================================================
   RETAIL POS — Complete QSS Theme (matches the Figma "POS Tokens")
   Palette:
     App BG       #f4f6fa
     Surface      #ffffff
     Surface Alt  #f8fafc
     Primary      #2563eb
     Primary Soft #eef4ff
     Success      #16a34a
     Danger       #dc2626
     Text         #0f172a
     Text Muted   #64748b
     Border       #e4e8ef
   Font: Cairo (bundled in assets/fonts)
   ============================================================ */

/* ---------- Global Reset ---------- */
/* Removed unsupported 'box-sizing' to avoid Qt warnings */
* {
    margin: 0;
    padding: 0;
}

QWidget {
    background-color: #f8fafc;
    color: #0f172a;
    font-family: 'Cairo', 'Segoe UI', 'Tahoma', 'Arial', sans-serif;
    font-size: 14px;
    outline: none;
    selection-background-color: #dbeafe;
    selection-color: #1d4ed8;
}

QMainWindow, QDialog {
    background: #f4f6fa;
}

QScrollBar:vertical {
    background: #f8fafc;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 4px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover { background: #94a3b8; }
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical { height: 0; }

QScrollBar:horizontal {
    background: #f8fafc;
    height: 8px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #cbd5e1;
    border-radius: 4px;
    min-width: 24px;
}
QScrollBar::handle:horizontal:hover { background: #94a3b8; }
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal { width: 0; }

/* ============================================================
   SIDEBAR
   ============================================================ */
QFrame#sidebar {
    background: #ffffff;
    border: none;
    border-left: 1px solid #e4e8ef;
    border-radius: 0;
}
QFrame#sidebar QLabel { background: transparent; }

QLabel#brandTitleLabel {
    font-size: 17px;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: 0.3px;
}

QToolButton#sidebarToggleBtn {
    background: transparent;
    border: none;
    color: #64748b;
    font-size: 17px;
    font-weight: 900;
    padding: 4px 6px;
    border-radius: 6px;
}
QToolButton#sidebarToggleBtn:hover {
    background: #eff6ff;
    color: #2563eb;
}

QLabel#menuSectionLabel {
    color: #94a3b8;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.8px;
    padding: 12px 10px 4px 10px;
    background: transparent;
    border-radius: 0;
}

QPushButton#navMenuBtn {
    text-align: right;
    background: transparent;
    color: #64748b;
    border: none;
    border-radius: 10px;
    padding: 10px 14px;
    font-weight: 600;
    font-size: 14px;
}
QPushButton#navMenuBtn:hover {
    background: #f8fafc;
    color: #0f172a;
}
QPushButton#navMenuBtn:checked {
    background: #eef4ff;
    color: #2563eb;
    font-weight: 700;
}
QPushButton#navMenuBtn:disabled {
    color: #cbd5e1;
}

QFrame#profileCard {
    background: #f8fafc;
    border: none;
    border-radius: 12px;
}
QLabel#profileName { font-weight: 700; color: #0f172a; font-size: 14px; }
QLabel#profileRole { color: #64748b; font-size: 12px; }
QFrame#sidebar QLabel#profileAvatar {
    background: #eef4ff;
    border-radius: 18px;
}
QFrame#sidebar QLabel#brandLogo {
    background: #2563eb;
    border-radius: 12px;
}
QLabel#brandName { font-size: 16px; font-weight: 700; color: #0f172a; }
QLabel#brandSub { font-size: 12px; color: #64748b; }

QLabel#sidebarFooterLabel {
    color: #22c55e;
    font-size: 11px;
    font-weight: 700;
    padding: 6px 10px;
    background: transparent;
    border-radius: 0;
}

/* ============================================================
   TOP HEADER BAR
   ============================================================ */
QFrame#topHeaderCard {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 10px;
    min-height: 52px;
}

QLineEdit#globalSearchInput {
    background: #f8fafc;
    border: 1px solid #e4e8ef;
    border-radius: 8px;
    padding: 9px 12px;
    color: #334155;
    font-size: 13px;
}
QLineEdit#globalSearchInput:focus {
    background: #ffffff;
    border: 1.5px solid #2563eb;
}
QLineEdit#globalSearchInput::placeholder {
    color: #94a3b8;
}

QToolButton#iconGhostBtn {
    background: #f8fafc;
    border: 1px solid #e4e8ef;
    border-radius: 8px;
    padding: 7px 9px;
    color: #475569;
    font-size: 15px;
}
QToolButton#iconGhostBtn:hover {
    background: #eff6ff;
    border-color: #93c5fd;
    color: #2563eb;
}

QPushButton#profilePillBtn {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 999px;
    color: #1e293b;
    padding: 7px 14px;
    font-weight: 700;
    font-size: 13px;
}
QPushButton#profilePillBtn:hover {
    background: #eff6ff;
    border-color: #93c5fd;
    color: #1d4ed8;
}

QLabel#breadcrumbLabel {
    color: #64748b;
    font-size: 12px;
    font-weight: 600;
    padding: 2px 6px;
    background: transparent;
    border-radius: 0;
}

/* ============================================================
   CARDS & CONTAINERS
   ============================================================ */
QFrame#pageCard,
QFrame#invoicePreviewCard,
QFrame#posLeftPanel,
QFrame#posRightPanel,
QFrame#posSummaryBox {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 10px;
}

QGroupBox {
    background: #ffffff;
    border: 1.5px solid #e4e8ef;
    border-radius: 10px;
    margin-top: 16px;
    padding: 16px 12px 12px 12px;
    font-weight: 700;
    font-size: 13px;
    color: #1e293b;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    color: #334155;
    font-weight: 800;
    font-size: 13px;
}

/* ============================================================
   STAT DASHBOARD CARDS
   ============================================================ */
QFrame[card="stat"] {
    border-radius: 12px;
    border: 1px solid transparent;
    min-height: 110px;
}
/* Top stat palettes with higher contrast */
QFrame[cardVariant="products"] {
    background: #ffffff;
    border: 1px solid #e6eefc;
}
QFrame[cardVariant="sales"] {
    background: #2563eb; /* vibrant blue */
    border: 1px solid #1e40af;
}
QFrame[cardVariant="low_stock"], QFrame[cardVariant="low_stock"] QLabel {
    /* low stock soft yellow */
    background: #fefce8;
    border: 1px solid #fde047;
}
QFrame[cardVariant="out_of_stock"] {
    background: #fef2f2; /* soft red */
    border: 1px solid #fca5a5;
}

QLabel#statIconLabel {
    font-size: 26px;
    background: transparent;
}
QLabel#statTitleLabel {
    font-size: 12px;
    font-weight: 800;
    color: #1e293b;
    background: transparent;
    letter-spacing: 0.5px;
}
QLabel#statValueLabel {
    font-size: 32px;
    font-weight: 900;
    color: #1e293b;
    background: transparent;
}
QLabel#statSubLabel {
    font-size: 11px;
    font-weight: 600;
    color: #475569;
    background: transparent;
}

/* Specific overrides for palette choices */
QFrame[cardVariant="sales"] QLabel#statValueLabel { color: #ffffff; }
QFrame[cardVariant="sales"] QLabel#statTitleLabel { color: #ffffff; }
QFrame[cardVariant="products"] QLabel#statValueLabel { color: #1e293b; }
QFrame[cardVariant="low_stock"] QLabel#statValueLabel { color: #a16207; }
QFrame[cardVariant="out_of_stock"] QLabel#statValueLabel { color: #dc2626; }

/* Shortcut action cards sizing */
QPushButton#shortcutCard {
    min-height: 85px;
    max-height: 100px;
}

/* Table item spacing */
QTableWidget {
    gridline-color: #f1f5f9;
}
QTableWidget::item {
    padding: 8px 12px;
}

/* Modern pill-style tabs for Reports */
QTabWidget::pane {
    border: 1px solid #e2e8f0;
    background: #ffffff;
    border-radius: 12px;
    top: -1px;
}
QTabBar::tab {
    background: #f1f5f9;
    color: #64748b;
    padding: 10px 20px;
    margin-right: 6px;
    border-radius: 8px;
    font-weight: bold;
    font-size: 13px;
}
QTabBar::tab:selected {
    background: #2563eb;
    color: #ffffff;
}
QTabBar::tab:hover:!selected {
    background: #e2e8f0;
    color: #1e293b;
}

/* ============================================================
   INPUTS & FORM ELEMENTS
   ============================================================ */
QLineEdit,
QComboBox,
QDateEdit,
QSpinBox,
QDoubleSpinBox,
QTextEdit {
    background: #f8fafc;
    border: 1px solid #e4e8ef;
    border-radius: 10px;
    padding: 9px 12px;
    color: #0f172a;
    font-size: 14px;
    min-height: 18px;
    selection-background-color: #dbeafe;
}
QLineEdit:focus,
QComboBox:focus,
QDateEdit:focus,
QSpinBox:focus,
QDoubleSpinBox:focus,
QTextEdit:focus {
    background: #ffffff;
    border: 1.5px solid #2563eb;
}
QLineEdit:hover,
QComboBox:hover,
QDateEdit:hover {
    border-color: #93c5fd;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
    padding-right: 6px;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 8px;
    selection-background-color: #eff6ff;
    selection-color: #1d4ed8;
    padding: 4px;
}

QCheckBox {
    color: #334155;
    font-weight: 600;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1.5px solid #cbd5e1;
    border-radius: 4px;
    background: #ffffff;
}
QCheckBox::indicator:checked {
    background: #2563eb;
    border-color: #2563eb;
}

/* ============================================================
   BUTTONS
   ============================================================ */
QPushButton {
    background: #64748b;
    color: #ffffff;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 700;
    font-size: 14px;
}
QPushButton:hover { background: #475569; }
QPushButton:pressed { background: #334155; }
QPushButton:disabled {
    background: #e2e8f0;
    color: #94a3b8;
}

QPushButton[variant="primary"] {
    background: #2563eb;
    color: #ffffff;
}
QPushButton[variant="primary"]:hover { background: #1d4ed8; }
QPushButton[variant="primary"]:pressed { background: #1e40af; }

QPushButton[variant="success"] {
    background: #16a34a;
    color: #ffffff;
}
QPushButton[variant="success"]:hover { background: #15803d; }
QPushButton[variant="success"]:pressed { background: #166534; }

QPushButton[variant="danger-soft"] {
    background: #fef2f2;
    color: #dc2626;
}
QPushButton[variant="danger-soft"]:hover { background: #fee2e2; }
QPushButton[variant="danger-soft"]:pressed { background: #fecaca; }

QPushButton[variant="ghost"] {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #e4e8ef;
}
QPushButton[variant="ghost"]:hover {
    background: #f8fafc;
    border-color: #2563eb;
    color: #2563eb;
}

QPushButton[variant="danger"] {
    background: #ef4444;
    color: #ffffff;
}
QPushButton[variant="danger"]:hover { background: #dc2626; }
QPushButton[variant="danger"]:pressed { background: #b91c1c; }

QPushButton[variant="orange"] {
    background: #f97316;
    color: #ffffff;
}
QPushButton[variant="orange"]:hover { background: #ea580c; }
QPushButton[variant="orange"]:pressed { background: #c2410c; }

QPushButton[variant="dark"] {
    background: #0f172a;
    color: #ffffff;
}
QPushButton[variant="dark"]:hover { background: #1e293b; }
QPushButton[variant="dark"]:pressed { background: #020617; }

QPushButton[variant="outline"] {
    background: transparent;
    color: #475569;
    border: 1px solid #e4e8ef;
}
QPushButton[variant="outline"]:hover {
    background: #f8fafc;
    border-color: #2563eb;
    color: #2563eb;
}

QPushButton[variant="cyan"] {
    background: #06b6d4;
    color: #ffffff;
}
QPushButton[variant="cyan"]:hover { background: #0891b2; }

QPushButton[variant="purple"] {
    background: #8b5cf6;
    color: #ffffff;
}
QPushButton[variant="purple"]:hover { background: #7c3aed; }

/* Nav category / payment method pills */
QPushButton#categoryTabBtn,
QPushButton#payMethodBtn {
    background: #f8fafc;
    color: #475569;
    border: 1px solid #e4e8ef;
    border-radius: 999px;
    padding: 6px 14px;
    font-weight: 600;
    font-size: 12px;
}
QPushButton#categoryTabBtn:checked,
QPushButton#payMethodBtn:checked {
    background: #eff6ff;
    color: #1d4ed8;
    border-color: #93c5fd;
    font-weight: 700;
}
QPushButton#categoryTabBtn:hover,
QPushButton#payMethodBtn:hover {
    background: #f1f5f9;
    border-color: #93c5fd;
}

/* Report filter pills */
QPushButton#reportPillBtn {
    background: #f8fafc;
    color: #475569;
    border: 1px solid #e4e8ef;
    border-radius: 8px;
    padding: 7px 12px;
    font-weight: 700;
    font-size: 12px;
}
QPushButton#reportPillBtn:checked {
    background: #ef4444;
    color: #ffffff;
    border-color: #ef4444;
}
QPushButton#reportPillBtn:hover { background: #f1f5f9; }

/* Action icon buttons in tables */
QPushButton#actionViewBtn {
    background: #e0f2fe;
    color: #0369a1;
    border: none;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
    font-weight: 700;
}
QPushButton#actionEditBtn {
    background: #cffafe;
    color: #0e7490;
    border: none;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
    font-weight: 700;
}
QPushButton#actionDeleteBtn {
    background: #fee2e2;
    color: #b91c1c;
    border: none;
    border-radius: 6px;
    padding: 5px 8px;
    font-size: 12px;
    font-weight: 700;
}
QPushButton#actionViewBtn:hover { background: #bae6fd; }
QPushButton#actionEditBtn:hover { background: #a5f3fc; }
QPushButton#actionDeleteBtn:hover { background: #fecaca; }

/* ============================================================
   TABLES
   ============================================================ */
QTableWidget {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 10px;
    gridline-color: #f1f5f9;
    selection-background-color: #eff6ff;
    selection-color: #1d4ed8;
    alternate-background-color: #f8fafc;
    font-size: 13px;
    color: #334155;
}

QHeaderView {
    background: transparent;
    border-radius: 0;
}
QHeaderView::section {
    background: #f8fafc;
    color: #64748b;
    padding: 10px 12px;
    border: none;
    border-bottom: 1.5px solid #e4e8ef;
    font-weight: 800;
    font-size: 11px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
QHeaderView::section:hover {
    background: #f1f5f9;
    color: #334155;
}

QTableWidget::item {
    padding: 10px 12px;
    border-bottom: 1px solid #f1f5f9;
}
QTableWidget::item:selected {
    background: #eff6ff;
    color: #1d4ed8;
}

/* ============================================================
   LABELS / TYPOGRAPHY
   ============================================================ */
QLabel#pageTitleLabel {
    font-size: 22px;
    font-weight: 800;
    color: #0f172a;
    background: transparent;
    border-radius: 0;
}
QLabel#pageSubtitleLabel {
    font-size: 12px;
    color: #64748b;
    background: transparent;
    border-radius: 0;
}
QLabel#sectionTitleLabel {
    font-size: 15px;
    font-weight: 700;
    color: #0f172a;
    background: transparent;
    border-radius: 0;
}
QLabel[role="muted"] {
    color: #64748b;
    background: transparent;
    border-radius: 0;
}
QLabel[role="value"] {
    font-size: 22px;
    font-weight: 800;
    color: #0f172a;
    background: transparent;
    border-radius: 0;
}

/* Invoice badges */
QLabel#invoiceBadgeBlue {
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 12px;
    font-weight: 700;
}

QLabel#statusBadgeGreen {
    background: #d1fae5;
    color: #065f46;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#statusBadgeRed {
    background: #fee2e2;
    color: #b91c1c;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#statusBadgeYellow {
    background: #fef3c7;
    color: #92400e;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 700;
}
QLabel#statusBadgeBlue {
    background: #dbeafe;
    color: #1e40af;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 700;
}

/* QR Preview */
QLabel#qrPreview {
    background: #f8fafc;
    border: 1.5px dashed #cbd5e1;
    border-radius: 10px;
    color: #64748b;
    font-weight: 600;
    padding: 12px;
}

/* POS Product Cards */
QFrame#squareProductCard {
    background-color: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 12px;
}
QFrame#squareProductCard:hover {
    background-color: #f8fafc;
    border: 1.5px solid #2563eb;
}
QFrame#squareProductCard:pressed {
    background-color: #eff6ff;
    border: 1.5px solid #1d4ed8;
}
QLabel#squareCardTitle {
    font-weight: 700;
    font-size: 14px;
    color: #0f172a;
    background: transparent;
    border-radius: 0;
}
QLabel#squareCardPrice {
    font-weight: 800;
    font-size: 12px;
    color: #1d4ed8;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 6px;
    padding: 3px 6px;
}
QLabel#squareCardStockOk {
    font-weight: 700;
    font-size: 11px;
    color: #047857;
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    border-radius: 6px;
    padding: 3px 6px;
}
QLabel#squareCardStockLow {
    font-weight: 700;
    font-size: 11px;
    color: #b45309;
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-radius: 6px;
    padding: 3px 6px;
}
QLabel#squareCardStockOut {
    font-weight: 800;
    font-size: 11px;
    color: #dc2626;
    background: #fee2e2;
    border: 1px solid #fca5a5;
    border-radius: 6px;
    padding: 3px 6px;
}
QLabel#posHintLabel {
    color: #64748b;
    font-weight: 600;
    background: transparent;
    border-radius: 0;
}

/* POS Receipt Mode Toggle Switch */
QCheckBox#receiptModeToggle {
    font-size: 13px;
    font-weight: 700;
    color: #1e293b;
    padding: 6px 12px;
    background-color: #f1f5f9;
    border: 1.5px solid #cbd5e1;
    border-radius: 8px;
}
QCheckBox#receiptModeToggle:hover {
    background-color: #e2e8f0;
    border-color: #94a3b8;
}
QCheckBox#receiptModeToggle:checked {
    background-color: #eff6ff;
    color: #1d4ed8;
    border: 1.5px solid #93c5fd;
}

/* Invoice dark header */
QFrame#invoiceDarkHeader {
    background: #1e293b;
    border-radius: 10px;
}
QLabel#invoiceHeaderText {
    color: #ffffff;
    font-weight: 700;
    background: transparent;
    border-radius: 0;
}
QLabel#invoiceHeaderTitle {
    color: #f1f5f9;
    font-size: 24px;
    font-weight: 900;
    background: transparent;
    border-radius: 0;
}

/* Compact shortcut cards */
QFrame#shortcutCard {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 10px;
}

/* Activity / log items */
QFrame#activityItem {
    background: #f8fafc;
    border: 1px solid #f1f5f9;
    border-radius: 8px;
    padding: 2px;
}

/* ============================================================
   LOGIN DIALOG
   ============================================================ */
QDialog#loginDialog {
    background: #f4f6fa;
}
QFrame#loginCard {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 20px;
}
QFrame#loginCard QLabel { background: transparent; }
QFrame#loginCard QLabel#loginLogo { background: #2563eb; border-radius: 16px; }
QLabel#loginTitle { font-size: 24px; font-weight: 700; color: #0f172a; }
QLabel#loginSubtitle, QLabel#loginFootnote { color: #64748b; font-size: 14px; }
QLabel#loginFootnote { font-size: 12px; }
QLabel#fieldLabel { color: #64748b; font-size: 13px; font-weight: 600; }
QFrame#loginCard QLineEdit { min-height: 28px; font-size: 15px; }

/* ============================================================
   MISC
   ============================================================ */
QSplitter::handle {
    background: #e2e8f0;
    width: 2px;
    height: 2px;
}
QSplitter::handle:hover { background: #93c5fd; }

QAbstractScrollArea {
    background: #ffffff;
    border-radius: 10px;
}

QToolTip {
    background: #0f172a;
    color: #f8fafc;
    border: none;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 600;
}

QMessageBox {
    background: #ffffff;
}
QMessageBox QPushButton {
    min-width: 80px;
}

QProgressBar {
    background: #e2e8f0;
    border-radius: 4px;
    height: 8px;
    border: none;
}
QProgressBar::chunk {
    background: #2563eb;
    border-radius: 4px;
}

/* ============================================================
   POS SALE SCREEN (Figma: "POS — Sale screen")
   ============================================================ */
QWidget#clear { background: transparent; }
QLabel#posTitle { font-size: 26px; font-weight: 700; color: #0f172a; background: transparent; }
QLabel#posSubtitle { font-size: 13px; color: #64748b; background: transparent; }

QFrame#posCard {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 16px;
}
QFrame#posCard QLabel, QFrame#posCard QCheckBox { background: transparent; }
QFrame#posCard QLabel#fieldLabel { color: #64748b; font-size: 13px; font-weight: 600; }
QLabel#cartTitle { font-size: 18px; font-weight: 700; color: #0f172a; }
QFrame#posCard QLabel#countBadge {
    background: #eef4ff;
    color: #2563eb;
    border-radius: 11px;
    padding: 1px 10px;
    font-size: 12px;
    font-weight: 700;
}
QLabel#scanHint { color: #64748b; font-size: 13px; }

QLineEdit#barcodeInput {
    background: #ffffff;
    border: 2px solid #2563eb;
    border-radius: 12px;
    padding: 10px 14px;
    font-size: 16px;
    min-height: 26px;
}
QLineEdit#qtyInput, QLineEdit#priceInput {
    border-radius: 12px;
    font-size: 17px;
    font-weight: 700;
    min-height: 26px;
}
QLineEdit#priceInput { color: #64748b; }
QPushButton#addToCartBtn { border-radius: 12px; font-size: 15px; min-height: 30px; }
QPushButton#linkBtn {
    background: transparent;
    color: #2563eb;
    border: none;
    padding: 4px 6px;
    font-weight: 700;
    font-size: 13px;
}
QPushButton#linkBtn:hover { color: #1d4ed8; text-decoration: underline; }
QLineEdit#amountInput { padding: 5px 10px; min-height: 16px; font-size: 13px; }

QTableWidget#cartTable {
    background: #ffffff;
    border: none;
    border-top: 1px solid #e4e8ef;
    border-radius: 0;
    alternate-background-color: #ffffff;
    font-size: 15px;
    color: #0f172a;
    gridline-color: transparent;
}
QTableWidget#cartTable::item {
    padding: 0 12px;
    border-bottom: 1px solid #eef1f5;
}
QTableWidget#cartTable::item:selected {
    background: #eef4ff;
    color: #0f172a;
}
QTableWidget#cartTable QHeaderView::section {
    background: #f8fafc;
    color: #64748b;
    font-size: 12px;
    font-weight: 600;
    padding: 8px 12px;
    border: none;
    border-bottom: 1px solid #e4e8ef;
}

QFrame#summaryPanel {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 16px;
}
QFrame#summaryPanel QLabel, QFrame#summaryPanel QCheckBox { background: transparent; }
QLabel#summaryTitle { font-size: 20px; font-weight: 700; color: #0f172a; }
QLabel#summaryKey { font-size: 15px; color: #64748b; }
QLabel#summaryValue { font-size: 16px; font-weight: 600; color: #0f172a; }
QLabel#summaryDiscount { font-size: 16px; font-weight: 600; color: #dc2626; }
QFrame#summaryDivider { background: #e4e8ef; border: none; max-height: 1px; min-height: 1px; }
QFrame#grandTotalBox {
    background: #eef4ff;
    border: none;
    border-radius: 14px;
}
QLabel#grandTotalLabel { color: #2563eb; font-size: 14px; font-weight: 600; }
QDoubleSpinBox#grandTotalSpin {
    background: transparent;
    border: none;
    color: #2563eb;
    font-size: 34px;
    font-weight: 700;
    padding: 0;
    min-height: 48px;
}
QDoubleSpinBox#grandTotalSpin:focus { background: #ffffff; border-radius: 10px; }
QDoubleSpinBox#grandTotalSpin:disabled { color: #2563eb; }
QDoubleSpinBox#grandTotalSpin::up-button, QDoubleSpinBox#grandTotalSpin::down-button { width: 0; border: none; }
QLabel#grandTotalHint { color: #64748b; font-size: 12px; }

QFrame#receiptToggleRow {
    background: #ffffff;
    border: 1px solid #e4e8ef;
    border-radius: 12px;
}
QCheckBox#receiptModeToggle {
    font-size: 14px;
    font-weight: 600;
    color: #0f172a;
    padding: 0;
    background: transparent;
    border: none;
    spacing: 12px;
}
QCheckBox#receiptModeToggle:hover, QCheckBox#receiptModeToggle:checked {
    background: transparent;
    border: none;
    color: #0f172a;
}
QPushButton#checkoutBtn { font-size: 17px; border-radius: 12px; min-height: 40px; }
"""


def _load_bundled_fonts() -> str:
    """Register the bundled Cairo font files and return the family name to use."""
    fonts_dir = APP_DIR / "assets" / "fonts"
    family = ""
    if fonts_dir.exists():
        for font_file in sorted(fonts_dir.glob("*.ttf")):
            font_id = QFontDatabase.addApplicationFont(str(font_file))
            families = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
            if families and not family:
                family = families[0]
    return family


def _switch_indicator_qss() -> str:
    """Toggle-switch look for the receipt checkbox (needs absolute image paths)."""
    icons_dir = APP_DIR / "assets" / "ui"
    on = (icons_dir / "switch_on.svg").as_posix()
    off = (icons_dir / "switch_off.svg").as_posix()
    return (
        "QCheckBox#receiptModeToggle::indicator { width: 44px; height: 24px; border: none; background: transparent; }"
        f"QCheckBox#receiptModeToggle::indicator:unchecked {{ image: url({off}); }}"
        f"QCheckBox#receiptModeToggle::indicator:checked {{ image: url({on}); }}"
    )


def apply_bootstrap_theme(app: QApplication) -> None:
    family = _load_bundled_fonts()
    if family:
        font = QFont(family, 10)
        font.setStyleStrategy(QFont.PreferAntialias)
        app.setFont(font)
    app.setStyleSheet(RETAIL_QSS + _switch_indicator_qss())
