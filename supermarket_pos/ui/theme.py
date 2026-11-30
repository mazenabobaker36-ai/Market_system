from PyQt5.QtGui import QFont, QFontDatabase
import re

from PyQt5.QtWidgets import QApplication, QWidget

from utils import settings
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
QDialog#loginDialog { background: #ffffff; }
QFrame#loginBrand { background: transparent; border: none; }
QFrame#loginBrand QLabel { background: transparent; }
QLabel#loginBrandTitle { color: #f8fafc; font-size: 30px; font-weight: 800; }
QLabel#loginBrandText { color: #94a3b8; font-size: 15px; }
QLabel#loginBrandFeature { color: #cbd5e1; font-size: 14px; font-weight: 600; }
QFrame#loginFormSide { background: transparent; border: none; }
QFrame#loginFormSide QLabel, QFrame#loginFormSide QCheckBox { background: transparent; }
QFrame#loginFormSide QLabel#loginTitle { font-size: 26px; font-weight: 800; color: #0f172a; }
QFrame#loginFormSide QLineEdit { min-height: 30px; font-size: 15px; border-radius: 10px; }
QPushButton#loginButton { font-size: 16px; border-radius: 12px; }
QCheckBox#loginShowPassword { font-size: 13px; color: #64748b; font-weight: 600; }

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

/* ============================================================
   CASHIER SCREEN — FreshMart layout
   ============================================================ */
QFrame#posCard { border-radius: 12px; border: 1px solid #e2e8f0; }
QLineEdit#barcodeInput {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 8px 12px;
    font-size: 15px;
    min-height: 24px;
}
QLineEdit#barcodeInput:focus { border: 2px solid #2563eb; }
QLineEdit#qtyInput { border-radius: 10px; font-size: 16px; min-height: 24px; }
QPushButton#addToCartBtn { border-radius: 10px; font-size: 14px; min-height: 28px; padding: 8px 16px; }
QScrollArea#chipScroll { background: transparent; border: none; }
QPushButton#categoryChip {
    background: #f1f5f9;
    color: #64748b;
    border: none;
    border-radius: 14px;
    padding: 5px 14px;
    font-size: 13px;
    font-weight: 600;
    min-height: 18px;
}
QPushButton#categoryChip:hover { background: #e2e8f0; color: #0f172a; }
QPushButton#categoryChip:checked { background: #2563eb; color: #ffffff; }

QTabWidget#productTabs::pane { border: none; background: transparent; top: 0; }
QTabWidget#productTabs QTabBar::tab {
    background: #f1f5f9;
    color: #64748b;
    border: none;
    padding: 7px 18px;
    margin: 0 2px 8px 2px;
    border-radius: 8px;
    font-weight: 600;
    font-size: 13px;
}
QTabWidget#productTabs QTabBar::tab:selected { background: #ffffff; color: #0f172a; border: 1px solid #e2e8f0; }

QFrame#productTile {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}
QFrame#productTile:hover { border: 1px solid #2563eb; background: #ffffff; }
QFrame#productTile[state="out"] { background: #f8fafc; }
QFrame#productTile QLabel { background: transparent; border: none; }
QLabel#productTileName { font-size: 13px; font-weight: 700; color: #0f172a; }
QLabel#productTileMeta { font-size: 11px; color: #64748b; }
QLabel#productTilePrice { font-size: 15px; font-weight: 800; color: #2563eb; }
QFrame#productTile[state="out"] QLabel#productTilePrice { color: #94a3b8; }
QPushButton#weightChip {
    background: #ffffff;
    color: #2563eb;
    border: 1px solid #bfdbfe;
    border-radius: 6px;
    padding: 2px 0;
    font-size: 12px;
    font-weight: 700;
    min-height: 18px;
}
QPushButton#weightChip:hover { background: #eff6ff; }
QLabel#gridEmpty { color: #64748b; padding: 32px; font-weight: 600; }

QLabel#pill {
    border-radius: 10px;
    padding: 2px 9px;
    font-size: 11px;
    font-weight: 700;
    background: #f1f5f9;
    color: #475569;
}
QLabel#pill[tone="green"] { background: #dbeafe; color: #1d4ed8; }
QLabel#pill[tone="yellow"] { background: #fef3c7; color: #a16207; }
QLabel#pill[tone="red"] { background: #fee2e2; color: #b91c1c; }
QLabel#pill[tone="success"] { background: #d1fae5; color: #047857; }

QFrame#cartPanel {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}
QFrame#cartPanel QLabel, QFrame#cartPanel QCheckBox { background: transparent; }
QFrame#cartSection {
    background: transparent;
    border: none;
    border-top: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    border-radius: 0;
}
QComboBox#customerCombo { border: none; background: transparent; font-size: 13px; padding: 4px 2px; }
QPushButton#cartClearBtn {
    background: transparent;
    color: #64748b;
    border: none;
    padding: 4px 8px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton#cartClearBtn:hover { background: #f1f5f9; color: #0f172a; border-radius: 6px; }
QLabel#cartEmpty { color: #94a3b8; font-size: 14px; padding: 24px; }

QTableWidget#cartTable {
    background: #ffffff;
    border: none;
    border-radius: 0;
    gridline-color: transparent;
}
QTableWidget#cartTable::item { border-bottom: 1px solid #f1f5f9; padding: 0; }
QTableWidget#cartTable::item:selected { background: #eff6ff; color: #0f172a; }
QLabel#cartLineName { font-size: 13px; font-weight: 700; color: #0f172a; }
QLabel#cartLineMeta { font-size: 12px; color: #64748b; }
QLabel#cartLineQty { font-size: 14px; font-weight: 700; color: #0f172a; }
QLabel#cartLineTotal { font-size: 14px; font-weight: 800; color: #0f172a; }
QPushButton#qtyStepBtn {
    background: #f1f5f9;
    color: #334155;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 0;
    font-size: 15px;
    font-weight: 700;
}
QPushButton#qtyStepBtn[tone="primary"] { background: #eff6ff; color: #2563eb; border: 1px solid #2563eb; }
QPushButton#qtyStepBtn:hover { background: #e2e8f0; }
QPushButton#qtyStepBtn[tone="primary"]:hover { background: #dbeafe; }
QPushButton#cartRemoveBtn {
    background: transparent;
    color: #94a3b8;
    border: none;
    border-radius: 6px;
    padding: 0;
    font-size: 12px;
}
QPushButton#cartRemoveBtn:hover { background: #fee2e2; color: #dc2626; }

QFrame#cartSummary {
    background: transparent;
    border: none;
    border-top: 1px solid #e2e8f0;
    border-radius: 0;
}
QLabel#summaryKey { font-size: 13px; color: #64748b; }
QLabel#summaryValue { font-size: 13px; font-weight: 600; color: #0f172a; }
QLabel#summaryDiscount { font-size: 13px; font-weight: 600; color: #dc2626; }
QPushButton#discountChip {
    background: transparent;
    color: #64748b;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 3px 8px;
    font-size: 12px;
    font-weight: 700;
    min-height: 16px;
}
QPushButton#discountChip:hover { border-color: #93c5fd; }
QPushButton#discountChip:checked { background: #eff6ff; color: #2563eb; border: 1px solid #2563eb; }
QLabel#grandTotalLabel { font-size: 16px; font-weight: 800; color: #0f172a; }
QDoubleSpinBox#grandTotalSpin {
    background: transparent;
    border: none;
    color: #2563eb;
    font-size: 22px;
    font-weight: 800;
    padding: 0;
    min-height: 34px;
}
QDoubleSpinBox#grandTotalSpin:disabled { color: #2563eb; }
QDoubleSpinBox#grandTotalSpin:focus { background: #f8fafc; border-radius: 8px; }
QLineEdit#cashInput { border-radius: 10px; font-size: 14px; padding: 7px 10px; }
QLabel#changeLabel { font-size: 13px; font-weight: 800; }
QLabel#changeLabel[tone="green"] { color: #047857; }
QLabel#changeLabel[tone="red"] { color: #b91c1c; }
QPushButton#checkoutBtn { font-size: 16px; font-weight: 800; border-radius: 12px; min-height: 30px; padding: 10px; }
QCheckBox#receiptModeToggle { font-size: 13px; }

/* ============================================================
   DASHBOARD — FreshMart layout
   ============================================================ */
QWidget#dashboardBody { background: transparent; }
QLabel#dashTitle { font-size: 24px; font-weight: 800; color: #0f172a; background: transparent; }
QLabel#dashSubtitle { font-size: 13px; color: #64748b; background: transparent; }
QFrame#metricCard, QFrame#dashCard {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}
QFrame#metricCard[clickable="true"]:hover { border: 1px solid #2563eb; }
QFrame#metricCard QLabel, QFrame#dashCard QLabel { background: transparent; border: none; }
QLabel#metricTitle { font-size: 12px; font-weight: 700; color: #64748b; }
QLabel#metricValue { font-size: 22px; font-weight: 800; color: #0f172a; }
QLabel#metricSub { font-size: 12px; color: #64748b; }
QLabel#metricSub[trend="up"] { color: #047857; }
QLabel#metricSub[trend="down"] { color: #b91c1c; }
QLabel#dashCardTitle { font-size: 15px; font-weight: 700; color: #0f172a; }
QLabel#dashMuted { font-size: 12px; color: #64748b; }
QLabel#dashStrong { font-size: 13px; font-weight: 700; color: #0f172a; }
QPushButton#dashLinkBtn {
    background: transparent;
    color: #64748b;
    border: none;
    padding: 4px 8px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton#dashLinkBtn:hover { color: #2563eb; background: #f1f5f9; border-radius: 6px; }
QTableWidget#dashTable {
    background: #ffffff;
    border: none;
    gridline-color: transparent;
    font-size: 13px;
    color: #0f172a;
}
QTableWidget#dashTable::item { border-bottom: 1px solid #f1f5f9; padding: 0 8px; }
QTableWidget#dashTable::item:selected { background: #eff6ff; color: #0f172a; }
QTableWidget#dashTable QHeaderView::section {
    background: #f8fafc;
    color: #64748b;
    font-size: 11px;
    font-weight: 700;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #e2e8f0;
}
QProgressBar#stockBar { background: #f1f5f9; border: none; border-radius: 4px; }
QProgressBar#stockBar::chunk { border-radius: 4px; background: #22c55e; }
QProgressBar#stockBar[tone="orange"]::chunk { background: #f59e0b; }
QProgressBar#stockBar[tone="red"]::chunk { background: #ef4444; }
QPushButton#quickAction {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    text-align: left;
}
QPushButton#quickAction:hover { border: 1px solid #2563eb; background: #ffffff; }
QLabel#quickActionText { font-size: 14px; font-weight: 700; color: #0f172a; background: transparent; }
QLabel#rankBadge { background: #f1f5f9; color: #64748b; border-radius: 8px; font-weight: 700; font-size: 12px; }
QFrame#activityItem { background: transparent; border: none; border-bottom: 1px solid #f1f5f9; border-radius: 0; }
QLabel#activityText { font-size: 13px; font-weight: 600; color: #334155; }

/* ============================================================
   SHARED PAGE LOOK — FreshMart (all admin pages)
   ============================================================ */
QLabel#pageTitleLabel { font-size: 24px; font-weight: 800; color: #0f172a; background: transparent; }
QLabel#pageSubtitleLabel { font-size: 13px; color: #64748b; background: transparent; }
QFrame#pageCard, QFrame#invoicePreviewCard {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}
QGroupBox {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    margin-top: 22px;
    padding: 18px 14px 14px 14px;
    font-size: 13px;
    color: #0f172a;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 6px;
    padding: 0 4px 4px 4px;
    color: #0f172a;
    font-weight: 800;
    font-size: 14px;
    background: transparent;
}
QTableWidget {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    gridline-color: transparent;
    font-size: 13px;
    color: #0f172a;
}
QTableWidget::item { padding: 0 12px; border-bottom: 1px solid #f1f5f9; }
QTableWidget::item:selected { background: #eff6ff; color: #0f172a; }
QTableWidget QHeaderView::section {
    background: #f8fafc;
    color: #64748b;
    padding: 10px 12px;
    border: none;
    border-bottom: 1px solid #e2e8f0;
    font-weight: 700;
    font-size: 11px;
}
QTableWidget QPushButton {
    padding: 4px 12px;
    min-height: 0;
    font-size: 12px;
    font-weight: 700;
    border-radius: 6px;
    background: #f1f5f9;
    color: #334155;
    border: 1px solid #e2e8f0;
}
QTableWidget QPushButton:hover { background: #e2e8f0; }
QTableWidget QPushButton[variant="primary"], QTableWidget QPushButton#actionEditBtn {
    background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe;
}
QTableWidget QPushButton[variant="primary"]:hover, QTableWidget QPushButton#actionEditBtn:hover { background: #dbeafe; }
QTableWidget QPushButton[variant="danger"], QTableWidget QPushButton#actionDeleteBtn {
    background: #fef2f2; color: #dc2626; border: 1px solid #fecaca;
}
QTableWidget QPushButton[variant="danger"]:hover, QTableWidget QPushButton#actionDeleteBtn:hover { background: #fee2e2; }
QTableWidget QLabel { background: transparent; }
QTableWidget QLabel#pill { margin: 0 6px; }
QTabWidget::pane { border: none; background: transparent; }
QGroupBox QLabel, QGroupBox QCheckBox { background: transparent; }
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


# ----------------------------------------------------------------------------
# Themes
# ----------------------------------------------------------------------------
# The stylesheet above is written in the default "blue" palette. Every other theme
# is produced by remapping those hex values, so one stylesheet serves all themes.
# The same remap is applied to inline widget stylesheets (see _install_inline_hook),
# which keeps older screens consistent without editing each of them.

_BLUE = ["#2563eb", "#1d4ed8", "#1e40af", "#eff6ff", "#eef4ff", "#dbeafe", "#bfdbfe", "#93c5fd"]
_ACCENTS = {
    "blue": _BLUE,
    "green": ["#16a34a", "#15803d", "#166534", "#f0fdf4", "#ecfdf3", "#dcfce7", "#bbf7d0", "#86efac"],
    "teal": ["#0d9488", "#0f766e", "#115e59", "#f0fdfa", "#effcf9", "#ccfbf1", "#99f6e4", "#5eead4"],
    "purple": ["#7c3aed", "#6d28d9", "#5b21b6", "#f5f3ff", "#f3f0ff", "#ede9fe", "#ddd6fe", "#c4b5fd"],
    "orange": ["#ea580c", "#c2410c", "#9a3412", "#fff7ed", "#fff4ec", "#ffedd5", "#fed7aa", "#fdba74"],
}

# Dark mode: backgrounds/borders and text colors are remapped separately so that
# white text on a coloured button stays white while white surfaces turn dark.
_DARK_SURFACES = {
    "#ffffff": "#1e2533", "#f8fafc": "#252d3d", "#f4f6fa": "#151a24", "#eef2f6": "#151a24",
    "#f1f5f9": "#2a3344", "#eef1f5": "#2a3344", "#e4e8ef": "#334056", "#e2e8f0": "#334056",
    "#e6eefc": "#334056", "#cbd5e1": "#475569", "#94a3b8": "#64748b",
    "#eff6ff": "#1e2a45", "#eef4ff": "#1e2a45", "#dbeafe": "#23345a", "#bfdbfe": "#2c4170",
    "#fef2f2": "#3a2024", "#fee2e2": "#4a2329", "#fecaca": "#5a2a31", "#fca5a5": "#7f2f38",
    "#ecfdf5": "#173327", "#ecfdf3": "#173327", "#d1fae5": "#1b3d2d", "#a7f3d0": "#22543d",
    "#fefce8": "#3a3220", "#fffbeb": "#3a3220", "#fef3c7": "#433a22", "#fde68a": "#5c4a1e",
    "#fde047": "#6b5a1c", "#e0f2fe": "#17324a", "#bae6fd": "#1e4060", "#cffafe": "#163a40",
    "#a5f3fc": "#1d4d55", "#d4edda": "#173327", "#f8f9fa": "#252d3d", "#fff": "#1e2533",
}
_DARK_TEXT = {
    "#0f172a": "#e8edf5", "#1e293b": "#e2e8f0", "#334155": "#cbd5e1", "#475569": "#a8b3c5",
    "#64748b": "#94a3b8", "#94a3b8": "#7c879a", "#1d4ed8": "#93c5fd", "#1e40af": "#93c5fd",
    "#065f46": "#6ee7b7", "#047857": "#6ee7b7", "#b91c1c": "#fca5a5", "#92400e": "#fcd34d",
    "#a16207": "#fcd34d", "#b45309": "#fcd34d", "#0369a1": "#7dd3fc", "#0e7490": "#67e8f9",
    "#000000": "#e8edf5", "#333": "#e2e8f0", "#333333": "#e2e8f0", "#555": "#cbd5e1",
}

THEMES = {
    "blue": {"label_ar": "أزرق (افتراضي)", "label_en": "Blue (default)", "accent": "blue", "dark": False},
    "green": {"label_ar": "أخضر طازج", "label_en": "Fresh green", "accent": "green", "dark": False},
    "teal": {"label_ar": "فيروزي", "label_en": "Teal", "accent": "teal", "dark": False},
    "purple": {"label_ar": "بنفسجي", "label_en": "Purple", "accent": "purple", "dark": False},
    "orange": {"label_ar": "برتقالي", "label_en": "Orange", "accent": "orange", "dark": False},
    "dark": {"label_ar": "داكن", "label_en": "Dark", "accent": "blue", "dark": True},
}

_current = {"name": "blue"}
_HEX = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")
_DECL = re.compile(r"([a-zA-Z-]+)(\s*:\s*)([^;{}]*)")


def current_theme() -> str:
    return _current["name"]


def _accent_map(name: str) -> dict:
    target = _ACCENTS[THEMES[name]["accent"]]
    if THEMES[name]["dark"]:
        # Keep the accent readable on dark surfaces.
        return {_BLUE[0]: "#3b82f6", _BLUE[1]: "#2563eb", _BLUE[2]: "#1d4ed8"}
    return {src: dst for src, dst in zip(_BLUE, target) if src != dst}


def remap_colors(qss: str, name: str = None) -> str:
    """Rewrite a blue-palette stylesheet into the given theme."""
    name = name or _current["name"]
    if name == "blue" or not qss or "#" not in qss:
        return qss
    accent = _accent_map(name)
    dark = THEMES[name]["dark"]

    def fix_value(prop: str, value: str) -> str:
        is_text = prop in ("color", "selection-color")

        def sub(m):
            h = m.group(0).lower()
            if h in accent and not (dark and not is_text and h in _DARK_SURFACES):
                return accent[h]
            if dark:
                table = _DARK_TEXT if is_text else _DARK_SURFACES
                return table.get(h, h)
            return h

        return _HEX.sub(sub, value)

    return _DECL.sub(lambda m: m.group(1) + m.group(2) + fix_value(m.group(1).lower(), m.group(3)), qss)


def color(role: str) -> str:
    """Palette colour for code that paints (icons etc.)."""
    name = _current["name"]
    dark = THEMES[name]["dark"]
    accent = _ACCENTS[THEMES[name]["accent"]]
    roles = {
        "primary": "#3b82f6" if dark else accent[0],
        "text": "#e8edf5" if dark else "#0f172a",
        "muted": "#94a3b8" if dark else "#64748b",
        "danger": "#f87171" if dark else "#dc2626",
        "on_primary": "#ffffff",
    }
    return roles.get(role, roles["text"])


def _direction_qss() -> str:
    """QSS text-align is not mirrored by Qt, so flip it for left-to-right (English)."""
    from utils import i18n

    if i18n.is_en():
        return "QPushButton#navMenuBtn { text-align: left; }"
    return ""


def _switch_indicator_qss() -> str:
    """Toggle-switch look for the receipt checkbox (needs absolute image paths)."""
    icons_dir = APP_DIR / "assets" / "ui"
    on = (icons_dir / f"switch_on_{_current['name']}.svg").as_posix()
    if not (icons_dir / f"switch_on_{_current['name']}.svg").exists():
        on = (icons_dir / "switch_on.svg").as_posix()
    off = (icons_dir / "switch_off.svg").as_posix()
    return (
        "QCheckBox#receiptModeToggle::indicator { width: 44px; height: 24px; border: none; background: transparent; }"
        f"QCheckBox#receiptModeToggle::indicator:unchecked {{ image: url({off}); }}"
        f"QCheckBox#receiptModeToggle::indicator:checked {{ image: url({on}); }}"
    )


_INLINE_PROP = "_themeSourceQss"


def _install_inline_hook() -> None:
    """Route every widget.setStyleSheet() through the theme remap, remembering the source."""
    if getattr(QWidget, "_theme_hooked", False):
        return
    original = QWidget.setStyleSheet

    def themed_set_style_sheet(widget, qss):
        try:
            widget.setProperty(_INLINE_PROP, qss)
        except RuntimeError:
            pass
        original(widget, remap_colors(qss))

    QWidget._theme_original_set_style_sheet = original
    QWidget.setStyleSheet = themed_set_style_sheet
    QWidget._theme_hooked = True


def apply_theme(app: QApplication, name: str) -> None:
    """Switch the whole running app to another theme."""
    if name not in THEMES:
        name = "blue"
    _current["name"] = name
    app.setStyleSheet(remap_colors(RETAIL_QSS) + _switch_indicator_qss() + _direction_qss())
    original = getattr(QWidget, "_theme_original_set_style_sheet", None)
    if original is None:
        return
    for widget in app.allWidgets():
        src = widget.property(_INLINE_PROP)
        if src:
            original(widget, remap_colors(src))


def apply_bootstrap_theme(app: QApplication) -> None:
    family = _load_bundled_fonts()
    if family:
        font = QFont(family, 10)
        font.setStyleStrategy(QFont.PreferAntialias)
        app.setFont(font)
    _install_inline_hook()
    apply_theme(app, settings.get("theme") or "blue")
