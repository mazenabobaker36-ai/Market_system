import os
from pathlib import Path
from typing import Optional

from PyQt5.QtCore import QDate, QTimer, QSize, QSizeF, Qt
from datetime import datetime, date, timedelta
from PyQt5.QtGui import QBrush, QColor, QFont, QIcon, QKeySequence, QPainter, QPixmap, QTextDocument
from PyQt5.QtPrintSupport import QPrintDialog, QPrinter, QPrinterInfo
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QShortcut,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QDoubleSpinBox,
    QDialog,
    QSpinBox,
    QTabWidget,
    QMenu,
    QAction,
    QActionGroup,
    QApplication,
)

from ui.categories_tab import CategoriesTab
from ui.dashboard_tab import DashboardTab
from ui.invoices_admin_tab import InvoicesAdminTab
from ui.stock_window import StockWindow
from ui.user_admin_tab import UserAdminTab
from utils.invoice_pdf import generate_invoice_pdf
from utils.paths import APP_DIR
from utils.products import is_weighted_product
from utils import i18n, icons, settings
from ui import kit, theme


_CATEGORY_EMOJI = {
    "مشروبات": "🥤", "Drinks": "🥤", "أطعمة": "🍟", "Food": "🍟", "Snacks": "🍟",
    "مخبوزات": "🥐", "Bakery": "🥐", "منظفات": "🧼", "Cleaning": "🧼", "ألبان": "🥛",
    "Dairy": "🥛", "حلويات": "🍫", "Sweets": "🍫", "خضروات": "🥦", "فواكه": "🍎",
    "لحوم": "🥩", "إلكترونيات": "🔌",
}


class SquareProductCard(QFrame):
    """Product tile for the cashier grid (FreshMart "pos-product-card").

    Fixed-price products are added to the cart with one click. Weighted products show
    quick weight buttons; clicking the tile itself opens the weight dialog.
    """
    def __init__(self, product: dict, on_click_callback, parent=None):
        super().__init__(parent)
        self.product = product
        self.on_click_callback = on_click_callback
        self.setObjectName("productTile")
        self.setAttribute(Qt.WA_Hover, True)
        self.setMinimumSize(150, 170)
        self.setMaximumSize(260, 200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._build_ui()

    def _build_ui(self):
        stock = float(self.product.get("stock_qty") or 0)
        is_out = stock <= 0
        self.setProperty("state", "out" if is_out else "ok")
        self.setCursor(Qt.ForbiddenCursor if is_out else Qt.PointingHandCursor)

        name = self.product.get("name") or "-"
        price = float(self.product.get("default_price") or 0.0)
        cat = (self.product.get("category") or "أخرى").strip() or "أخرى"
        barcode = self.product.get("barcode") or "-"
        weighted = is_weighted_product(self.product)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)

        self.icon_label = QLabel()
        self.icon_label.setObjectName("productTileImage")
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setFixedHeight(64)
        self.icon_label.setPixmap(self._get_card_pixmap(self.product.get("image_path"), cat))
        layout.addWidget(self.icon_label)

        self.name_label = QLabel(name)
        self.name_label.setObjectName("productTileName")
        self.name_label.setWordWrap(True)
        self.name_label.setToolTip(f"{name}\nالباركود: {barcode}\nالتصنيف: {cat}\nالسعر: {price:.2f} ج.س")
        layout.addWidget(self.name_label)

        self.category_label = QLabel(cat)
        self.category_label.setObjectName("productTileMeta")
        layout.addWidget(self.category_label)
        layout.addStretch()

        bottom = QHBoxLayout()
        bottom.setContentsMargins(0, 0, 0, 0)
        bottom.setSpacing(6)
        unit = " / كجم" if weighted else ""
        self.price_label = QLabel(f"{price:.2f} ج.س{unit}")
        self.price_label.setObjectName("productTilePrice")
        bottom.addWidget(self.price_label)
        bottom.addStretch()
        if is_out:
            self.stock_label = QLabel("نفد")
            self.stock_label.setProperty("tone", "red")
        elif stock <= 5:
            self.stock_label = QLabel("منخفض")
            self.stock_label.setProperty("tone", "yellow")
        else:
            self.stock_label = None
        if self.stock_label is not None:
            self.stock_label.setObjectName("pill")
            bottom.addWidget(self.stock_label)
        layout.addLayout(bottom)

        if weighted and not is_out:
            weight_row = QHBoxLayout()
            weight_row.setContentsMargins(0, 2, 0, 0)
            weight_row.setSpacing(4)
            for label, weight in (("¼", 0.25), ("½", 0.5), ("¾", 0.75), ("1 ك", 1.0)):
                weight_btn = QPushButton(label)
                weight_btn.setObjectName("weightChip")
                weight_btn.setToolTip(f"إضافة {label} كيلو")
                weight_btn.setCursor(Qt.PointingHandCursor)
                weight_btn.clicked.connect(
                    lambda _, value=weight: self.on_click_callback(self.product, value)
                )
                weight_row.addWidget(weight_btn)
            layout.addLayout(weight_row)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            stock = float(self.product.get("stock_qty") or 0)
            if stock > 0 and callable(self.on_click_callback):
                self.on_click_callback(self.product)
        super().mousePressEvent(event)

    def _get_card_pixmap(self, image_path: Optional[str], category: str, width: int = 120, height: int = 60) -> QPixmap:
        if image_path and os.path.isfile(image_path):
            pm = QPixmap(image_path)
            if not pm.isNull():
                return pm.scaled(width, height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        pm = QPixmap(width, height)
        pm.fill(Qt.transparent)
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing)
        font = painter.font()
        font.setPointSize(26)
        painter.setFont(font)
        painter.drawText(pm.rect(), Qt.AlignCenter, _CATEGORY_EMOJI.get(category, "📦"))
        painter.end()
        return pm


class MainWindow(QMainWindow):
    def __init__(
        self,
        db,
        current_user,
        login_history_id=None,
        store_name="سوبرماركت الخير",
    ):
        super().__init__()
        self.db = db
        self.current_user = current_user
        self.login_history_id = login_history_id
        self.store_name = store_name.strip() or "سوبرماركت الخير"
        self.current_product = None
        self.cart = []
        self.barcode_scan_timer = QTimer(self)
        self.barcode_scan_timer.setSingleShot(True)
        self.barcode_scan_timer.setInterval(180)

        raw_role = (self.current_user.get("role") or "").strip().lower()
        role_map = {
            "owner": "owner",
            "مالك": "owner",
            "admin": "admin",
            "manager": "admin",
            "مدير": "admin",
            "مدير مباشر": "admin",
            "saler": "saler",
            "seller": "saler",
            "بائع": "saler",
        }
        self.user_role = role_map.get(raw_role, raw_role)
        self.nav_buttons = {}
        self.sidebar_collapsed = False
        self._icon_specs = []

        role_display_map = {
            "owner": "المالك",
            "admin": "المدير",
            "saler": "البائع",
        }
        role_display = role_display_map.get(self.user_role, current_user.get("role", "-"))

        self.setWindowTitle(
            f"نظام إدارة السوبرماركت — {self.store_name} - "
            f"{current_user['username']} ({role_display})"
        )
        self.setWindowIcon(QIcon(str(APP_DIR / "assets" / "app_icon.ico")))
        self.setMinimumSize(1024, 680)

        # Keyboard shortcuts for Full Screen (F11) and Escape
        self.f11_shortcut = QShortcut(QKeySequence(Qt.Key_F11), self)
        self.f11_shortcut.activated.connect(self.toggle_full_screen)
        self.esc_shortcut = QShortcut(QKeySequence(Qt.Key_Escape), self)
        self.esc_shortcut.activated.connect(self._exit_fullscreen_on_esc)

        self._build_shell()
        self._build_pages()
        self._apply_role_permissions()

        # Launch window maximized by default for responsive screen support
        self.showMaximized()

        # load customers/suppliers data
        try:
            self.load_customers()
        except Exception:
            pass
        try:
            self.load_suppliers()
        except Exception:
            pass
        # populate customer combo used in POS
        try:
            self.refresh_customer_combo()
        except Exception:
            pass

        self.refresh_reports()
        kit.polish_tables(self)

    # ------------------------------------------------------------------
    # Full Screen Toggle Handler (F11 / Button)
    # ------------------------------------------------------------------
    def toggle_full_screen(self):
        """Toggle between maximized window mode and true full-screen mode (F11)."""
        if self.isFullScreen():
            self.showMaximized()
            if hasattr(self, 'fullscreen_btn'):
                self.fullscreen_btn.setText("ملء الشاشة")
                self.fullscreen_btn.setToolTip("تفعيل وضع ملء الشاشة (F11)")
        else:
            self.showFullScreen()
            if hasattr(self, 'fullscreen_btn'):
                self.fullscreen_btn.setText("نافذة عادية")
                self.fullscreen_btn.setToolTip("الخروج من ملء الشاشة (F11 أو Esc)")

    def _exit_fullscreen_on_esc(self):
        """Exit full-screen mode when Escape is pressed."""
        if self.isFullScreen():
            self.showMaximized()
            if hasattr(self, 'fullscreen_btn'):
                self.fullscreen_btn.setText("ملء الشاشة")
                self.fullscreen_btn.setToolTip("تفعيل وضع ملء الشاشة (F11)")

    def _on_invoice_refunded(self, refund_result):
        """Refresh all views affected by an invoice refund."""
        try:
            self.load_products_side_panel()
            self.stock_tab.refresh_table()
            self.dashboard_tab.refresh()
            self.refresh_reports()
        except Exception:
            pass

    def _on_categories_data_changed(self):
        """Triggered when categories are added, modified, or deleted in CategoriesTab."""
        try:
            if hasattr(self, 'stock_tab'):
                if hasattr(self.stock_tab, 'populate_category_dropdown'):
                    self.stock_tab.populate_category_dropdown()
                elif hasattr(self.stock_tab, '_refresh_categories_combo'):
                    self.stock_tab._refresh_categories_combo()
            self.load_products_side_panel()
            if hasattr(self, 'dashboard_tab'):
                self.dashboard_tab.refresh()
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Shell / Sidebar
    # ------------------------------------------------------------------
    def _build_shell(self):
        root = QWidget()
        self.setCentralWidget(root)

        main_layout = QHBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar (sits on the right because the app runs right-to-left)
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setMinimumWidth(248)
        self.sidebar.setMaximumWidth(248)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(16, 24, 16, 20)
        sidebar_layout.setSpacing(4)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        self.brand_logo = QLabel()
        self.brand_logo.setObjectName("brandLogo")
        self.brand_logo.setFixedSize(40, 40)
        self.brand_logo.setAlignment(Qt.AlignCenter)
        self._icon(self.brand_logo, "cart", "on_primary", 22, kind="pixmap")

        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        self.brand_label = QLabel(self.store_name)
        self.brand_label.setObjectName("brandName")
        self.brand_sub_label = QLabel("نظام نقاط البيع")
        self.brand_sub_label.setObjectName("brandSub")
        brand_text.addWidget(self.brand_label)
        brand_text.addWidget(self.brand_sub_label)

        self.toggle_btn = QToolButton()
        self.toggle_btn.setObjectName("sidebarToggleBtn")
        self._icon(self.toggle_btn, "menu", "muted", 18)
        self.toggle_btn.setToolTip("طي / توسيع القائمة")
        self.toggle_btn.clicked.connect(self.toggle_sidebar)

        brand_row.addWidget(self.brand_logo)
        brand_row.addLayout(brand_text, 1)
        brand_row.addWidget(self.toggle_btn)
        sidebar_layout.addLayout(brand_row)
        sidebar_layout.addSpacing(20)

        self.menu_container = QVBoxLayout()
        self.menu_container.setSpacing(4)
        sidebar_layout.addLayout(self.menu_container)
        sidebar_layout.addStretch()

        self.settings_btn = QPushButton("الإعدادات")
        self.settings_btn.setObjectName("navMenuBtn")
        self.settings_btn.setCursor(Qt.PointingHandCursor)
        self.settings_btn.setToolTip("المظهر واللغة")
        self._icon(self.settings_btn, "settings", "muted", 20)
        self.settings_btn.clicked.connect(self._open_settings_menu)
        sidebar_layout.addWidget(self.settings_btn)
        sidebar_layout.addSpacing(8)

        role_display = {"owner": "المالك", "admin": "المدير", "saler": "البائع"}.get(
            self.user_role, self.current_user.get("role", "-")
        )
        self.profile_badge = QFrame()
        self.profile_badge.setObjectName("profileCard")
        profile_layout = QHBoxLayout(self.profile_badge)
        profile_layout.setContentsMargins(12, 10, 12, 10)
        profile_layout.setSpacing(10)
        avatar = QLabel()
        avatar.setObjectName("profileAvatar")
        avatar.setFixedSize(36, 36)
        avatar.setAlignment(Qt.AlignCenter)
        self._icon(avatar, "user", "primary", 18, kind="pixmap")
        profile_text = QVBoxLayout()
        profile_text.setSpacing(0)
        name_lbl = QLabel(self.current_user.get("username", "-"))
        name_lbl.setObjectName("profileName")
        role_lbl = QLabel(role_display)
        role_lbl.setObjectName("profileRole")
        for lbl in (name_lbl, role_lbl):
            lbl.setAlignment(Qt.AlignLeading | Qt.AlignVCenter)
            profile_text.addWidget(lbl)
        profile_layout.addWidget(avatar)
        profile_layout.addLayout(profile_text, 1)
        sidebar_layout.addWidget(self.profile_badge)
        sidebar_layout.addSpacing(6)

        self.logout_btn = QPushButton("تسجيل الخروج")
        self.logout_btn.setProperty("variant", "ghost")
        self._icon(self.logout_btn, "logout", "danger", 18)
        self.logout_btn.clicked.connect(self.handle_logout)
        sidebar_layout.addWidget(self.logout_btn)

        # Content area
        self.content = QFrame()
        content_layout = QVBoxLayout(self.content)
        content_layout.setContentsMargins(16, 16, 16, 16)

        self.pages = QStackedWidget()
        content_layout.addWidget(self.pages)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content, 1)

    # ------------------------------------------------------------------
    # Themed icons, theme & language switching
    # ------------------------------------------------------------------
    def _icon(self, target, name, role="text", size=20, kind="icon", active_role=None):
        """Set an icon coloured from the current theme and remember it for theme changes."""
        spec = (target, name, role, size, kind, active_role)
        self._icon_specs.append(spec)
        self._render_icon(spec)

    @staticmethod
    def _render_icon(spec):
        target, name, role, size, kind, active_role = spec
        colour = theme.color(role)
        try:
            if kind == "pixmap":
                target.setPixmap(icons.pixmap(name, colour, size))
            elif kind == "action":
                target.setIcon(icons.icon(name, colour, size))
            else:
                active = theme.color(active_role) if active_role else None
                target.setIcon(icons.icon(name, colour, size, active_color=active))
                target.setIconSize(icons.icon_size(size))
        except RuntimeError:
            pass  # widget already deleted

    def _refresh_icons(self):
        for spec in self._icon_specs:
            self._render_icon(spec)

    def _open_settings_menu(self):
        en = i18n.is_en()
        menu = QMenu(self)
        theme_menu = menu.addMenu("Theme" if en else "المظهر")
        theme_group = QActionGroup(menu)
        for key, meta in theme.THEMES.items():
            act = QAction(meta["label_en"] if en else meta["label_ar"], theme_menu, checkable=True)
            act.setChecked(key == theme.current_theme())
            act.triggered.connect(lambda _=False, k=key: self._apply_theme(k))
            theme_group.addAction(act)
            theme_menu.addAction(act)
        lang_menu = menu.addMenu("Language" if en else "اللغة")
        lang_group = QActionGroup(menu)
        for key, label in i18n.LANGUAGES.items():
            act = QAction(label, lang_menu, checkable=True)
            act.setChecked(key == i18n.language())
            act.triggered.connect(lambda _=False, k=key: self._apply_language(k))
            lang_group.addAction(act)
            lang_menu.addAction(act)
        menu.exec_(self.settings_btn.mapToGlobal(self.settings_btn.rect().topLeft()))

    def _apply_theme(self, name):
        settings.set_value("theme", name)
        theme.apply_theme(QApplication.instance(), name)
        self._refresh_icons()
        for refresh in (
            getattr(getattr(self, "dashboard_tab", None), "refresh", None),
            getattr(getattr(self, "stock_tab", None), "refresh_table", None),
        ):
            try:
                if refresh:
                    refresh()
            except Exception:
                pass

    def _apply_language(self, lang):
        i18n.set_language(QApplication.instance(), lang)
        theme.apply_theme(QApplication.instance(), theme.current_theme())
        if hasattr(self, "pos_clock_label"):
            self._update_pos_clock()
        for refresh in (
            getattr(getattr(self, "dashboard_tab", None), "refresh", None),
            getattr(getattr(self, "stock_tab", None), "refresh_table", None),
            getattr(getattr(self, "user_admin_tab", None), "refresh_users", None),
            self.refresh_cart,
            self.load_stock_report,
        ):
            try:
                if refresh:
                    refresh()
            except Exception:
                pass
        i18n.translate_tree(self)

    _NAV_ICONS = {
        "pos": "cart",
        "dashboard": "dashboard",
        "customers": "users",
        "stock": "package",
        "categories": "tag",
        "reports": "chart",
        "invoices": "receipt",
        "users": "shield",
    }

    def _add_nav_item(self, key: str, title: str, widget: QWidget):
        index = self.pages.addWidget(widget)

        btn = QPushButton(title)
        btn.setCheckable(True)
        btn.setObjectName("navMenuBtn")
        btn.setCursor(Qt.PointingHandCursor)
        self._icon(btn, self._NAV_ICONS.get(key, "grid"), "muted", 20, active_role="primary")
        btn.clicked.connect(lambda: self.switch_page(key))

        self.menu_container.addWidget(btn)
        self.nav_buttons[key] = {"button": btn, "index": index, "title": title}

    def switch_page(self, key: str):
        # Customers and suppliers are restricted to Owner/Admin; enforce this at routing too.
        if key == "customers" and self.user_role == "saler":
            QMessageBox.warning(
                self,
                "صلاحية غير كافية",
                "عذراً، هذه الصفحة مخصصة للمدير المباشر والمالك فقط."
            )
            return

        # RBAC Check: User Management is reserved exclusively for System Owner
        if key == "users" and self.user_role != "owner":
            QMessageBox.warning(
                self,
                "صلاحية غير كافية",
                "عذراً، هذه الصفحة مخصصة لمالك النظام فقط."
            )
            return

        if key not in self.nav_buttons:
            return

        for k, meta in self.nav_buttons.items():
            meta["button"].setChecked(k == key)

        self.pages.setCurrentIndex(self.nav_buttons[key]["index"])
        # when showing POS, reload product side-panel to reflect live inventory changes
        try:
            if key == 'pos':
                self.load_products_side_panel()
            elif key == 'categories' and hasattr(self, 'categories_tab'):
                self.categories_tab.refresh_categories()
            elif key == 'dashboard' and hasattr(self, 'dashboard_tab'):
                self.dashboard_tab.refresh()
            elif key == 'stock' and hasattr(self, 'stock_tab'):
                self.stock_tab.refresh_table()
        except Exception:
            pass

    def _open_stock_alert(self, _filter_name: str):
        """Open stock management from either inventory alert card."""
        self.switch_page("stock")

    def toggle_sidebar(self):
        self.sidebar_collapsed = not self.sidebar_collapsed
        width = 84 if self.sidebar_collapsed else 248
        self.sidebar.setMinimumWidth(width)
        self.sidebar.setMaximumWidth(width)

        for meta in self.nav_buttons.values():
            meta["button"].setText("" if self.sidebar_collapsed else meta["title"])
            meta["button"].setToolTip(meta["title"] if self.sidebar_collapsed else "")

        self.brand_label.setVisible(not self.sidebar_collapsed)
        self.brand_sub_label.setVisible(not self.sidebar_collapsed)
        self.brand_logo.setVisible(not self.sidebar_collapsed)
        self.profile_badge.setVisible(not self.sidebar_collapsed)
        self.logout_btn.setText("" if self.sidebar_collapsed else "تسجيل الخروج")
        self.settings_btn.setText("" if self.sidebar_collapsed else "الإعدادات")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # سلوك قريب من off-canvas على الشاشات الصغيرة
        if self.width() < 980 and not self.sidebar_collapsed:
            self.toggle_sidebar()
        elif self.width() >= 980 and self.sidebar_collapsed:
            self.toggle_sidebar()

    # ------------------------------------------------------------------
    # Build pages
    # ------------------------------------------------------------------
    def _build_pages(self):
        self.pos_tab = self._build_pos_tab()
        self.dashboard_tab = DashboardTab(self.db, self.store_name)
        self.customer_tab = self._build_customer_tab()
        self.stock_tab = StockWindow(self.db, current_user_role=self.user_role)
        self.categories_tab = CategoriesTab(self.db, current_user_role=self.user_role, on_categories_changed=self._on_categories_data_changed)
        self.reports_tab = self._build_reports_tab()

        self._add_nav_item("pos", "نقطة البيع", self.pos_tab)
        # Ensure POS product list refreshes when inventory changes
        try:
            if hasattr(self.stock_tab, 'save_btn'):
                self.stock_tab.save_btn.clicked.connect(lambda: self.load_products_side_panel())
            if hasattr(self.stock_tab, 'refresh_btn'):
                self.stock_tab.refresh_btn.clicked.connect(lambda: self.load_products_side_panel())
        except Exception:
            pass
        self._add_nav_item("dashboard", "لوحة التحكم", self.dashboard_tab)
        self._add_nav_item("customers", "العملاء والموردين", self.customer_tab)
        self._add_nav_item("stock", "المخزون والمنتجات", self.stock_tab)
        self._add_nav_item("categories", "الأقسام والفئات", self.categories_tab)
        self._add_nav_item("reports", "التقارير والمؤشرات", self.reports_tab)

        self.invoices_admin_tab = InvoicesAdminTab(
            self.db,
            current_user_role=self.user_role,
            on_refund=self._on_invoice_refunded,
        )
        self._add_nav_item("invoices", "الفواتير والمبيعات", self.invoices_admin_tab)
        self.user_admin_tab = None

        # Restrict User Management exclusively to Owner
        if self.user_role == "owner":
            self.user_admin_tab = UserAdminTab(self.db, self.current_user)
            self._add_nav_item("users", "المستخدمين والإعدادات", self.user_admin_tab)

        # Hook dashboard quick links to invoices/reports pages
        target_tab = "invoices" if self.invoices_admin_tab else "reports"
        try:
            # Recent Activity -> Reports (Activity Logs)
            if hasattr(self.dashboard_tab, "view_all_btn"):
                self.dashboard_tab.view_all_btn.clicked.connect(lambda: self.switch_page('reports'))

            # Recent Sales -> Invoices (Sales History)
            if hasattr(self.dashboard_tab, "view_sales_btn"):
                self.dashboard_tab.view_sales_btn.clicked.connect(lambda: self.switch_page('invoices' if self.invoices_admin_tab else 'reports'))

            # new sale should go to POS
            if hasattr(self.dashboard_tab, "new_sale_btn"):
                self.dashboard_tab.new_sale_btn.clicked.connect(lambda: self.switch_page('pos'))

            # connect recent sales double-click to open invoice view
            self.dashboard_tab.recent_sales_table.doubleClicked.connect(self._open_invoice_from_sales_table)

            # connect reports sales table double-click as well
            # Total Products stat card -> Stock page navigation
            if hasattr(self.dashboard_tab, "card_total_products"):
                self.dashboard_tab.card_total_products.setCursor(Qt.PointingHandCursor)
                self.dashboard_tab.card_total_products.mousePressEvent = lambda event: self.switch_page("stock")

            if hasattr(self.dashboard_tab, "card_low_stock"):
                self.dashboard_tab.card_low_stock.clicked.connect(lambda: self._open_stock_alert("low"))
            if hasattr(self.dashboard_tab, "card_out_of_stock"):
                self.dashboard_tab.card_out_of_stock.clicked.connect(lambda: self._open_stock_alert("out"))

            # connect shortcut cards
            if hasattr(self.dashboard_tab, 'shortcut_cards'):
                for lbl, btn in self.dashboard_tab.shortcut_cards.items():
                    # Suppliers -> go to Customers page and select Suppliers tab
                    if lbl == 'Suppliers':
                        btn.clicked.connect(lambda _, mw=self: (mw.switch_page('customers'), mw.customer_tabs.setCurrentIndex(1) if hasattr(mw, 'customer_tabs') else None))
                    # Customers -> go to Customers page and select Customers tab
                    elif lbl == 'Customers':
                        btn.clicked.connect(lambda _, mw=self: (mw.switch_page('customers'), mw.customer_tabs.setCurrentIndex(0) if hasattr(mw, 'customer_tabs') else None))
                    # Categories shortcut -> navigate directly to Categories Management page
                    elif lbl == 'Categories':
                        btn.clicked.connect(lambda _, mw=self: mw.switch_page('categories'))
                    # Stock IN Today -> stock page
                    elif lbl == 'Stock IN Today':
                        btn.clicked.connect(lambda _, mw=self: mw.switch_page('stock'))
                    else:
                        # fallback
                        btn.clicked.connect(lambda _, mw=self: mw.switch_page('stock'))
        except Exception:
            pass

        # Ensure invoices table double-click also opens dialog (for admin)
        if self.invoices_admin_tab:
            try:
                self.invoices_admin_tab.invoices_table.doubleClicked.connect(lambda *_: self.invoices_admin_tab.open_selected_invoice())
            except Exception:
                pass

        self.switch_page("pos")

    def _open_invoice_from_sales_table(self, index):
        # index: QModelIndex from double click
        row = index.row()
        try:
            invoice_no_item = self.dashboard_tab.recent_sales_table.item(row, 0)
            if not invoice_no_item:
                return
            invoice_no = invoice_no_item.text()
            # find invoice id via admin list helper
            matches = self.db.list_invoices_admin(invoice_no)
            if not matches:
                QMessageBox.warning(self, "تنبيه", "تعذر العثور على الفاتورة")
                return
            invoice_id = matches[0]["id"]
            invoice = self.db.get_invoice_details(int(invoice_id))
            from ui.invoice_view_dialog import InvoiceViewDialog
            dialog = InvoiceViewDialog(invoice, self)
            dialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "خطأ", str(e))

    def _open_invoice_by_invoice_no(self, invoice_no: str):
        matches = self.db.list_invoices_admin(invoice_no)
        if not matches:
            QMessageBox.warning(self, "تنبيه", "تعذر العثور على الفاتورة")
            return
        invoice_id = matches[0]["id"]
        invoice = self.db.get_invoice_details(int(invoice_id))
        from ui.invoice_view_dialog import InvoiceViewDialog
        dialog = InvoiceViewDialog(invoice, self)
        dialog.exec_()

    def _apply_role_permissions(self):
        """Configure sidebar navigation and access permissions based on role."""
        if self.user_role in {"saler", "seller", "بائع"}:
            # Saler role: read-only stock access; customers/suppliers are restricted.
            if "customers" in self.nav_buttons:
                self.nav_buttons["customers"]["button"].setVisible(False)
                self.nav_buttons["customers"]["button"].setEnabled(False)
            if "stock" in self.nav_buttons:
                self.nav_buttons["stock"]["button"].setEnabled(True)
                self.nav_buttons["stock"]["button"].setVisible(True)
            if "reports" in self.nav_buttons:
                self.nav_buttons["reports"]["button"].setEnabled(False)
                self.nav_buttons["reports"]["button"].setVisible(False)
            if "dashboard" in self.nav_buttons:
                self.nav_buttons["dashboard"]["button"].setVisible(False)
            if "invoices" in self.nav_buttons:
                self.nav_buttons["invoices"]["button"].setVisible(True)
                self.nav_buttons["invoices"]["button"].setEnabled(True)
            if "users" in self.nav_buttons:
                self.nav_buttons["users"]["button"].setVisible(False)
                self.nav_buttons["users"]["button"].setEnabled(False)
            # Default landing page for Saler is POS
            try:
                self.switch_page("pos")
            except Exception:
                pass

        elif self.user_role in {"admin", "مدير"}:
            # Admin role: Full access except User Management
            if "users" in self.nav_buttons:
                self.nav_buttons["users"]["button"].setVisible(False)
                self.nav_buttons["users"]["button"].setEnabled(False)

        elif self.user_role in {"owner", "مالك"}:
            # Owner role: Full unrestricted access
            if "users" in self.nav_buttons:
                self.nav_buttons["users"]["button"].setVisible(True)
                self.nav_buttons["users"]["button"].setEnabled(True)

        # Landing page: cashiers start on the sale screen, managers on the dashboard.
        landing = "pos" if self.user_role in {"saler", "seller", "بائع"} else "dashboard"
        try:
            self.switch_page(landing)
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Logout Handler
    # ------------------------------------------------------------------
    def handle_logout(self):
        reply = QMessageBox.question(
            self,
            "تأكيد تسجيل الخروج",
            "هل أنت متأكد أنك تريد تسجيل الخروج؟",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            # record logout time if available
            if getattr(self, 'login_history_id', None):
                try:
                    self.db.log_logout(self.login_history_id)
                except Exception:
                    pass
        except Exception:
            pass

        # close current window and show login dialog
        try:
            from ui.login_dialog import LoginDialog
            self.hide()
            dlg = LoginDialog(self.db)
            if dlg.exec_() == QDialog.Accepted:
                # open a new main window for the new user
                new_user = dlg.user
                new_login_history_id = dlg.login_history_id
                mw = MainWindow(
                    self.db,
                    new_user,
                    new_login_history_id,
                    self.store_name,
                )
                mw.show()
                self.close()
            else:
                # user cancelled login -> exit app
                self.close()
        except Exception as e:
            QMessageBox.critical(self, "خطأ", str(e))

    # ------------------------------------------------------------------
    # POS PAGE
    # ------------------------------------------------------------------
    def _build_pos_tab(self):
        """Cashier screen, laid out like the FreshMart POS design.

        Products take the main area (search/scan bar, category chips, product grid) and
        the cart sits in a fixed side panel with the totals, discount, cash received and
        the Complete Sale button.
        """
        root = QWidget()
        root.setObjectName("clear")
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(16)

        # ================= Products area =================
        products_area = QWidget()
        products_area.setObjectName("clear")
        layout = QVBoxLayout(products_area)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)
        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        pos_title = QLabel("نقطة البيع")
        pos_title.setObjectName("posTitle")
        self.pos_clock_label = QLabel()
        self.pos_clock_label.setObjectName("posSubtitle")
        title_box.addWidget(pos_title)
        title_box.addWidget(self.pos_clock_label)
        self._update_pos_clock()
        self._pos_clock_timer = QTimer(self)
        self._pos_clock_timer.timeout.connect(self._update_pos_clock)
        self._pos_clock_timer.start(30 * 1000)

        self.fullscreen_btn = QPushButton("ملء الشاشة")
        self.fullscreen_btn.setObjectName("fullscreenToggleBtn")
        self.fullscreen_btn.setProperty("variant", "ghost")
        self._icon(self.fullscreen_btn, "maximize", "text", 18)
        self.fullscreen_btn.setToolTip("تفعيل وضع ملء الشاشة (F11)")
        self.fullscreen_btn.clicked.connect(self.toggle_full_screen)
        top_bar.addLayout(title_box)
        top_bar.addStretch()
        top_bar.addWidget(self.fullscreen_btn)
        layout.addLayout(top_bar)

        # ---- Search / scan card
        scan_box = QFrame()
        scan_box.setObjectName("posCard")
        scan_layout = QVBoxLayout(scan_box)
        scan_layout.setContentsMargins(16, 14, 16, 12)
        scan_layout.setSpacing(10)

        self.barcode_input = QLineEdit()
        self.barcode_input.setObjectName("barcodeInput")
        self.barcode_input.setPlaceholderText("ابحث عن منتج أو امسح الباركود…")
        scan_action = self.barcode_input.addAction(QIcon(), QLineEdit.LeadingPosition)
        self._icon(scan_action, "scan", "primary", 22, kind="action")
        self.barcode_input.returnPressed.connect(self.on_scan_barcode)
        self.barcode_input.textChanged.connect(self._schedule_barcode_scan)
        self.barcode_input.textChanged.connect(lambda _txt: self._filter_products_side())
        self.barcode_scan_timer.timeout.connect(self.on_scan_barcode)

        self.qty_input = QLineEdit("1")
        self.qty_input.setObjectName("qtyInput")
        self.qty_input.setAlignment(Qt.AlignCenter)
        self.qty_input.setPlaceholderText("الكمية")
        self.qty_input.setToolTip("الكمية")
        self.qty_input.setFixedWidth(90)
        self.qty_input.returnPressed.connect(self.add_item_to_cart)

        # The unit price comes from the stock page; it stays read-only and is shown
        # in the hint line under the search bar.
        self.price_input = QLineEdit()
        self.price_input.setObjectName("priceInput")
        self.price_input.setReadOnly(True)
        self.price_input.setVisible(False)

        self.add_btn = QPushButton("إضافة للسلة")
        self.add_btn.setObjectName("addToCartBtn")
        self.add_btn.setProperty("variant", "primary")
        self._icon(self.add_btn, "plus", "on_primary", 18)
        self.add_btn.clicked.connect(self.add_item_to_cart)

        scan_row = QHBoxLayout()
        scan_row.setSpacing(10)
        scan_row.addWidget(self.barcode_input, 1)
        scan_row.addWidget(self.qty_input)
        scan_row.addWidget(self.add_btn)
        scan_layout.addLayout(scan_row)

        self.product_label = QLabel("المنتج: -")
        self.product_label.setObjectName("scanHint")
        self.amount_input = QLineEdit()
        self.amount_input.setObjectName("amountInput")
        self.amount_input.setPlaceholderText("المبلغ")
        self.amount_input.setFixedWidth(100)
        self.amount_input.setToolTip("أدخل مبلغاً لحساب الوزن تلقائياً")
        self.amount_input.returnPressed.connect(self.add_weight_by_amount)
        self.amount_btn = QPushButton("حساب الوزن بالمبلغ")
        self.amount_btn.setObjectName("linkBtn")
        self.amount_btn.setCursor(Qt.PointingHandCursor)
        self.amount_btn.clicked.connect(self.add_weight_by_amount)
        hint_row = QHBoxLayout()
        hint_row.setSpacing(8)
        hint_row.addWidget(self.product_label, 1)
        hint_row.addWidget(self.amount_input)
        hint_row.addWidget(self.amount_btn)
        scan_layout.addLayout(hint_row)

        # ---- Category chips
        self.category_chips_layout = QHBoxLayout()
        self.category_chips_layout.setContentsMargins(0, 0, 0, 0)
        self.category_chips_layout.setSpacing(6)
        chips_host = QWidget()
        chips_host.setObjectName("clear")
        chips_host.setLayout(self.category_chips_layout)
        chips_scroll = QScrollArea()
        chips_scroll.setObjectName("chipScroll")
        chips_scroll.setWidgetResizable(True)
        chips_scroll.setFrameShape(QFrame.NoFrame)
        chips_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        chips_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        chips_scroll.setFixedHeight(40)
        chips_scroll.setWidget(chips_host)
        scan_layout.addWidget(chips_scroll)
        self.active_category = "الكل"
        self._category_chips = []

        # ---- Product grid (fixed price / by weight)
        self.product_menu_tabs = QTabWidget()
        self.product_menu_tabs.setObjectName("productTabs")
        self.products_scroll, self.products_container, self.products_layout = self._create_product_grid()
        self.weights_scroll, self.weights_container, self.weights_layout = self._create_product_grid()
        self.product_menu_tabs.addTab(self.products_scroll, "منتجات بسعر ثابت")
        self.product_menu_tabs.addTab(self.weights_scroll, "الكيلو والأوزان")
        for grid_scroll in (self.products_scroll, self.weights_scroll):
            grid_scroll.viewport().installEventFilter(self)

        layout.addWidget(scan_box)
        layout.addWidget(self.product_menu_tabs, 1)

        # ================= Cart panel =================
        cart_panel = QFrame()
        cart_panel.setObjectName("cartPanel")
        cart_panel.setFixedWidth(390)
        self._summary_panel = cart_panel
        panel_layout = QVBoxLayout(cart_panel)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        panel_layout.setSpacing(0)

        cart_header = QHBoxLayout()
        cart_header.setContentsMargins(16, 14, 16, 12)
        cart_header.setSpacing(8)
        cart_icon = QLabel()
        self._icon(cart_icon, "cart", "primary", 20, kind="pixmap")
        cart_title = QLabel("السلة")
        cart_title.setObjectName("cartTitle")
        self.cart_count_badge = QLabel("0 أصناف")
        self.cart_count_badge.setObjectName("pill")
        self.cart_count_badge.setProperty("tone", "green")
        self.clear_btn = QPushButton("تفريغ")
        self.clear_btn.setObjectName("cartClearBtn")
        self._icon(self.clear_btn, "trash", "muted", 15)
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_cart)
        cart_header.addWidget(cart_icon)
        cart_header.addWidget(cart_title)
        cart_header.addWidget(self.cart_count_badge)
        cart_header.addStretch()
        cart_header.addWidget(self.clear_btn)
        panel_layout.addLayout(cart_header)

        customer_row = QFrame()
        customer_row.setObjectName("cartSection")
        customer_layout = QHBoxLayout(customer_row)
        customer_layout.setContentsMargins(16, 8, 16, 8)
        customer_layout.setSpacing(8)
        customer_icon = QLabel()
        self._icon(customer_icon, "user", "muted", 16, kind="pixmap")
        self.customer_combo = QComboBox()
        self.customer_combo.setObjectName("customerCombo")
        self.customer_combo.setToolTip("العميل")
        customer_layout.addWidget(customer_icon)
        customer_layout.addWidget(self.customer_combo, 1)
        panel_layout.addWidget(customer_row)

        # Cart lines: name + unit price, quantity stepper, line total, remove.
        self.cart_table = QTableWidget(0, 7)
        self.cart_table.setObjectName("cartTable")
        self.cart_table.setHorizontalHeaderLabels([
            "معرف المنتج", "الباركود", "المنتج", "الكمية", "السعر", "الإجمالي", "",
        ])
        for hidden_col in (0, 1, 4):
            self.cart_table.setColumnHidden(hidden_col, True)
        self.cart_table.horizontalHeader().setVisible(False)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.verticalHeader().setDefaultSectionSize(58)
        self.cart_table.setShowGrid(False)
        self.cart_table.setFrameShape(QFrame.NoFrame)
        self.cart_table.setFocusPolicy(Qt.NoFocus)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.cart_table.setSelectionMode(QTableWidget.SingleSelection)
        self.cart_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.cart_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.cart_table.itemChanged.connect(self._on_cart_item_changed)
        cart_header_view = self.cart_table.horizontalHeader()
        cart_header_view.setSectionResizeMode(2, cart_header_view.Stretch)
        for col, width in ((3, 104), (5, 78), (6, 34)):
            cart_header_view.setSectionResizeMode(col, cart_header_view.Fixed)
            self.cart_table.setColumnWidth(col, width)

        self.cart_empty_label = QLabel("السلة فارغة\nامسح باركود أو اضغط على منتج لإضافته")
        self.cart_empty_label.setObjectName("cartEmpty")
        self.cart_empty_label.setAlignment(Qt.AlignCenter)
        self.cart_empty_label.setWordWrap(True)

        self._cart_stack = QStackedWidget()
        self._cart_stack.addWidget(self.cart_empty_label)
        self._cart_stack.addWidget(self.cart_table)
        panel_layout.addWidget(self._cart_stack, 1)

        # ---- Summary
        summary = QFrame()
        summary.setObjectName("cartSummary")
        s_layout = QVBoxLayout(summary)
        s_layout.setContentsMargins(16, 12, 16, 14)
        s_layout.setSpacing(8)

        discount_row = QHBoxLayout()
        discount_row.setSpacing(6)
        discount_icon = QLabel()
        self._icon(discount_icon, "tag", "muted", 15, kind="pixmap")
        discount_key = QLabel("الخصم")
        discount_key.setObjectName("summaryKey")
        discount_row.addWidget(discount_icon)
        discount_row.addWidget(discount_key)
        discount_row.addStretch()
        self._discount_pct = 0
        self._discount_chips = {}
        for pct in (0, 5, 10, 15):
            chip = QPushButton(f"{pct}%")
            chip.setObjectName("discountChip")
            chip.setCheckable(True)
            chip.setChecked(pct == 0)
            chip.setCursor(Qt.PointingHandCursor)
            chip.clicked.connect(lambda _, value=pct: self._apply_discount_pct(value))
            self._discount_chips[pct] = chip
            discount_row.addWidget(chip)
        s_layout.addLayout(discount_row)

        def summary_line(key_text, value_label):
            row = QHBoxLayout()
            key = QLabel(key_text)
            key.setObjectName("summaryKey")
            row.addWidget(key)
            row.addStretch()
            row.addWidget(value_label)
            s_layout.addLayout(row)
            return key

        self.items_count_label = QLabel("0")
        self.items_count_label.setObjectName("summaryValue")
        self.subtotal_label = QLabel("0.00")
        self.subtotal_label.setObjectName("summaryValue")
        self.total_label = self.subtotal_label  # alias for backward compatibility
        self.discount_label = QLabel("0.00")
        self.discount_label.setObjectName("summaryDiscount")
        summary_line("المجموع الفرعي", self.subtotal_label)
        summary_line("الخصم / التسوية", self.discount_label)

        divider = QFrame()
        divider.setObjectName("summaryDivider")
        s_layout.addWidget(divider)

        total_row = QHBoxLayout()
        total_key = QLabel("الإجمالي")
        total_key.setObjectName("grandTotalLabel")
        self.final_total_spin = QDoubleSpinBox()
        self.final_total_spin.setObjectName("grandTotalSpin")
        self.final_price_input = self.final_total_spin  # alias
        self.final_total_spin.setButtonSymbols(QDoubleSpinBox.NoButtons)
        self.final_total_spin.setAlignment(Qt.AlignTrailing | Qt.AlignVCenter)
        self.final_total_spin.setSuffix(" ج.س")
        self.final_total_spin.setDecimals(2)
        self.final_total_spin.setMaximum(9999999.99)
        self.final_total_spin.setValue(0.00)
        self.final_total_spin.setSingleStep(1.0)
        self.final_total_spin.setEnabled(False)
        self.final_total_spin.setToolTip("يمكن تعديل الصافي يدوياً، ويُسجَّل الفرق كخصم")
        self.final_total_spin.valueChanged.connect(self._on_final_total_changed)
        self._final_total_overridden = False
        total_row.addWidget(total_key)
        total_row.addStretch()
        total_row.addWidget(self.final_total_spin, 1)
        s_layout.addLayout(total_row)

        cash_row = QHBoxLayout()
        cash_row.setSpacing(8)
        self.cash_received_input = QLineEdit()
        self.cash_received_input.setObjectName("cashInput")
        self.cash_received_input.setPlaceholderText("المبلغ المستلم (اختياري)")
        cash_action = self.cash_received_input.addAction(QIcon(), QLineEdit.LeadingPosition)
        self._icon(cash_action, "wallet", "muted", 18, kind="action")
        self.cash_received_input.textChanged.connect(self._update_change_label)
        self.cash_received_input.returnPressed.connect(self.checkout)
        self.change_label = QLabel("")
        self.change_label.setObjectName("changeLabel")
        cash_row.addWidget(self.cash_received_input, 1)
        cash_row.addWidget(self.change_label)
        s_layout.addLayout(cash_row)

        self.checkout_btn = QPushButton("إتمام البيع  (F12)")
        self.checkout_btn.setObjectName("checkoutBtn")
        self.checkout_btn.setProperty("variant", "primary")
        self._icon(self.checkout_btn, "check_circle", "on_primary", 20)
        self.checkout_btn.setMinimumHeight(54)
        self.checkout_btn.setCursor(Qt.PointingHandCursor)
        self.checkout_btn.clicked.connect(self.checkout)
        s_layout.addWidget(self.checkout_btn)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(8)
        print_icon = QLabel()
        self._icon(print_icon, "printer", "muted", 16, kind="pixmap")
        self.receipt_toggle = QCheckBox("طباعة الإيصال تلقائياً")
        self.receipt_toggle.setChecked(True)
        self.receipt_toggle.setObjectName("receiptModeToggle")
        self.receipt_toggle.setLayoutDirection(Qt.LeftToRight)
        self.receipt_toggle.setCursor(Qt.PointingHandCursor)
        self.receipt_toggle.toggled.connect(self._on_receipt_toggle_changed)
        self.remove_cart_item_btn = QPushButton("حذف المحدد")
        self.remove_cart_item_btn.setProperty("variant", "danger-soft")
        self.remove_cart_item_btn.setToolTip("حذف عنصر واحد من السلة")
        self.remove_cart_item_btn.clicked.connect(self.remove_selected_cart_item)
        self.remove_cart_item_btn.setVisible(False)  # each cart line has its own remove button
        bottom_row.addWidget(print_icon)
        bottom_row.addWidget(self.receipt_toggle)
        bottom_row.addStretch()
        s_layout.addLayout(bottom_row)

        panel_layout.addWidget(summary)

        self.checkout_shortcut = QShortcut(QKeySequence(Qt.Key_F12), root)
        self.checkout_shortcut.setContext(Qt.WidgetWithChildrenShortcut)
        self.checkout_shortcut.activated.connect(self.checkout)

        root_layout.addWidget(products_area, 1)
        root_layout.addWidget(cart_panel)

        self._products_layout = self.products_layout
        self._products_container = self.products_container
        self._grid_cols = 0

        self.load_products_side_panel()
        self.refresh_cart()
        return root

    def eventFilter(self, obj, event):
        # Re-flow the product grid when its viewport is resized.
        if event.type() == event.Resize and obj in (
            getattr(self, "products_scroll", None) and self.products_scroll.viewport(),
            getattr(self, "weights_scroll", None) and self.weights_scroll.viewport(),
        ):
            if self._grid_columns() != getattr(self, "_grid_cols", 0):
                QTimer.singleShot(0, self._filter_products_side)
        return super().eventFilter(obj, event)

    def _grid_columns(self) -> int:
        width = self.product_menu_tabs.width() - 24 if hasattr(self, "product_menu_tabs") else 0
        return max(2, min(6, int(width / 172))) if width > 200 else 3

    def _update_pos_clock(self):
        days = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
        months = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
                  "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
        now = datetime.now()
        if i18n.is_en():
            self.pos_clock_label.setText(now.strftime("%A %d %B %Y  •  %I:%M %p"))
            return
        hour = now.hour % 12 or 12
        period = "ص" if now.hour < 12 else "م"
        self.pos_clock_label.setText(
            f"{days[now.weekday()]} {now.day} {months[now.month - 1]} {now.year}  •  {hour}:{now.minute:02d} {period}"
        )

    def _create_product_grid(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        grid = QGridLayout(container)
        grid.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        grid.setSpacing(12)
        grid.setContentsMargins(4, 4, 4, 4)
        scroll.setWidget(container)
        return scroll, container, grid

    def _hide_quick_products_panel(self):
        """Kept for older call sites; products are always visible on the cashier screen now."""
        return

    def _refresh_pos_category_dropdown(self):
        """Rebuild the category chips above the product grid."""
        try:
            with self.db._connect() as conn:
                rows = conn.execute(
                    "SELECT DISTINCT category FROM products "
                    "WHERE category IS NOT NULL AND category != '' "
                    "ORDER BY category COLLATE NOCASE"
                ).fetchall()
            categories = [str(row[0]).strip() for row in rows if row[0] and str(row[0]).strip()]
        except Exception:
            categories = []
        categories = ["الكل"] + [c for c in categories if c != "الكل"]
        if self.active_category not in categories:
            self.active_category = "الكل"

        while self.category_chips_layout.count():
            item = self.category_chips_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._category_chips = []
        for name in categories:
            chip = QPushButton(name)
            chip.setObjectName("categoryChip")
            chip.setCheckable(True)
            chip.setChecked(name == self.active_category)
            chip.setCursor(Qt.PointingHandCursor)
            chip.setProperty("category", name)
            chip.clicked.connect(lambda _, value=name: self._on_category_changed(value))
            self.category_chips_layout.addWidget(chip)
            self._category_chips.append(chip)
        self.category_chips_layout.addStretch()

    def _on_category_changed(self, category: str):
        self.active_category = category or "الكل"
        for chip in getattr(self, "_category_chips", []):
            chip.setChecked(chip.property("category") == self.active_category)
        self._filter_products_side()

    def load_products_side_panel(self):
        """Reload products from the database and refresh the chips and the grid."""
        try:
            products = self.db.list_products()
        except Exception:
            products = []
        self._all_products = products
        self._barcode_index = {
            str(p.get("barcode") or "").strip(): p for p in products if p.get("barcode")
        }
        self._refresh_pos_category_dropdown()
        self._filter_products_side()

    def _pos_search_text(self) -> str:
        if self.current_product is not None or not hasattr(self, "barcode_input"):
            return ""
        return self.barcode_input.text()

    def _is_weighted_product(self, product: dict) -> bool:
        return is_weighted_product(product)

    def _product_category(self, product: dict) -> str:
        """Extract product category string with fallback heuristics."""
        cat = (product.get("category") or "").strip()
        if cat:
            return cat

        name = (product.get("name") or "").lower()
        if any(k in name for k in ("عصير", "ماء", "مشروب", "كولا", "بيبسي", "حليب", "مياه", "شاي", "قهوة", "cola", "pepsi", "juice", "drink", "water", "milk", "tea", "coffee")):
            return "مشروبات"
        if any(k in name for k in ("خبز", "كيك", "فطائر", "معجنات", "توست", "كرواسون", "bread", "bakery", "bun", "cake", "toast")):
            return "مخبوزات"
        if any(k in name for k in ("شيبس", "بسكويت", "شوكولاتة", "سناك", "طعام", "أرز", "سكر", "زيت", "chips", "snack", "crisps", "cookie", "biscuit", "chocolate", "food", "rice", "oil")):
            return "أطعمة"
        if any(k in name for k in ("صابون", "مسحوق", "كلور", "منظف", "شامبو", "soap", "cleaner", "detergent", "shampoo")):
            return "منظفات"
        return "أخرى"

    def _get_product_pixmap(self, image_path: Optional[str] = None, category: str = "أخرى", size: int = 56) -> QPixmap:
        """Return product image pixmap or modern category fallback placeholder icon."""
        if image_path and os.path.isfile(image_path):
            pm = QPixmap(image_path)
            if not pm.isNull():
                return pm.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # Fallback placeholder pixmap with category icon
        pm = QPixmap(size, size)
        pm.fill(QColor("#f8fafc"))
        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing)

        # Card border
        painter.setPen(QColor("#e2e8f0"))
        painter.drawRoundedRect(1, 1, size - 2, size - 2, 6, 6)

        icons = {
            "مشروبات": "🥤",
            "Drinks": "🥤",
            "مخبوزات": "🥐",
            "Bakery": "🥐",
            "أطعمة": "🍟",
            "Food": "🍟",
            "Snacks": "🍟",
            "منظفات": "🧼",
            "Cleaning": "🧼",
            "ألبان": "🥛",
            "حلويات": "🍫",
        }
        emoji = icons.get(category, "📦")
        font = painter.font()
        font.setPointSize(int(size * 0.42))
        painter.setFont(font)
        painter.setPen(QColor("#475569"))
        painter.drawText(pm.rect(), Qt.AlignCenter, emoji)
        painter.end()
        return pm

    def _render_products(self, products: list):
        """Render fixed-price and weighted products into their grids."""
        cols = self._grid_columns()
        self._grid_cols = cols
        groups = (
            (self._products_layout, [p for p in products if not self._is_weighted_product(p)]),
            (self.weights_layout, [p for p in products if self._is_weighted_product(p)]),
        )
        for grid, group_products in groups:
            while grid.count():
                item = grid.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.setParent(None)
                    widget.deleteLater()
            for c in range(8):
                grid.setColumnStretch(c, 1 if c < cols else 0)

            if not group_products:
                empty = QLabel("لا توجد منتجات في هذه القائمة")
                empty.setObjectName("gridEmpty")
                empty.setAlignment(Qt.AlignCenter)
                grid.addWidget(empty, 0, 0, 1, cols)
                continue

            for idx, product in enumerate(group_products):
                grid.addWidget(
                    SquareProductCard(product, on_click_callback=self._select_product),
                    idx // cols,
                    idx % cols,
                )

    def _filter_products_side(self, text: Optional[str] = None, category: Optional[str] = None):
        """Filter the product grid by the active category chip and the search text."""
        if category is not None:
            self.active_category = category
        cat_filter = getattr(self, "active_category", "الكل")
        txt = (self._pos_search_text() if text is None else text or "").strip().lower()
        filtered = []
        for p in getattr(self, "_all_products", []):
            name = (p.get("name") or "").lower()
            barcode = (p.get("barcode") or "").lower()
            cat = self._product_category(p)
            if cat_filter != "الكل" and cat != cat_filter:
                continue
            if txt and txt not in name and txt not in barcode and txt not in cat.lower():
                continue
            filtered.append(p)
        self._filtered_products = filtered
        self._render_products(filtered)

    def _format_cart_quantity(self, item: dict, short: bool = False) -> str:
        qty = float(item.get("qty") or 0)
        if short and item.get("is_weighted"):
            return f"{qty:g} كجم"
        if not item.get("is_weighted"):
            return str(int(qty)) if qty.is_integer() else str(qty)
        labels = {0.25: "ربع كيلو", 0.5: "نصف كيلو", 0.75: "ثلاثة أرباع كيلو", 1.0: "كيلو", 2.0: "2 كيلو"}
        label = labels.get(round(qty, 2), "وزن")
        return f"{label} ({qty:g} كجم)"

    def _add_weighted_product(self, product: dict, weight: float):
        """Add a weighted product using its read-only per-kilogram stock price."""
        base_price = float(product.get("default_price") or 0)
        stock_qty = float(product.get("stock_qty") or 0)
        if base_price <= 0:
            QMessageBox.warning(self, "سعر غير صالح", "يجب تحديد سعر الكيلو من صفحة المخزون أولاً")
            return
        if weight <= 0 or weight > stock_qty:
            QMessageBox.warning(self, "مخزون غير كافٍ", "الوزن المطلوب أكبر من المخزون المتاح")
            return

        pid = product.get("id")
        for item in self.cart:
            if item.get("product_id") == pid:
                if float(item["qty"]) + weight > stock_qty:
                    QMessageBox.warning(self, "مخزون غير كافٍ", "الوزن المطلوب أكبر من المخزون المتاح")
                    return
                item["qty"] += weight
                item["is_weighted"] = True
                self.refresh_cart()
                self._hide_quick_products_panel()
                return

        self.cart.append({
            "product_id": pid,
            "barcode": product.get("barcode"),
            "name": product.get("name"),
            "qty": weight,
            "base_price": base_price,
            "manual_price": base_price,
            "is_weighted": True,
        })
        self.refresh_cart()
        self._hide_quick_products_panel()

    def add_weight_preset(self, weight: float):
        if not self.current_product:
            QMessageBox.warning(self, "اختيار المنتج", "امسح المنتج أولاً لاستخدام أزرار الأوزان")
            return
        self._add_weighted_product(self.current_product, weight)

    def add_weight_by_amount(self):
        if not self.current_product:
            QMessageBox.warning(self, "اختيار المنتج", "امسح المنتج أولاً لحساب الوزن")
            return
        try:
            amount = float(self.amount_input.text().strip().replace(",", "."))
        except ValueError:
            QMessageBox.warning(self, "قيمة غير صحيحة", "المبلغ يجب أن يكون رقماً")
            return
        unit_price = float(self.current_product.get("default_price") or 0)
        if amount <= 0 or unit_price <= 0:
            QMessageBox.warning(self, "قيمة غير صحيحة", "يجب أن يكون المبلغ وسعر الكيلو أكبر من صفر")
            return
        weight = amount / unit_price
        self.qty_input.setText(f"{weight:g}")
        self._add_weighted_product(self.current_product, weight)
        self.price_input.setText(f"{unit_price:.2f}")
        self.amount_input.clear()

    def _add_product_to_cart(self, product: dict):
        """Legacy helper preserved for compatibility."""
        if float(product.get("stock_qty", 0)) <= 0:
            QMessageBox.warning(self, "خارج المخزون", "المنتج غير متوفر حالياً")
            return

        pid = product.get("id")
        for item in self.cart:
            if item.get("product_id") == pid:
                if item["qty"] + 1 > float(product.get("stock_qty", 0)):
                    QMessageBox.warning(self, "مخزون غير كافٍ", "الكمية المطلوبة أكبر من المتاح")
                    return
                item["qty"] += 1
                self.refresh_cart()
                return

        base_price = float(product.get("default_price") or 0.0)
        self.cart.append({
            "product_id": pid,
            "barcode": product.get("barcode"),
            "name": product.get("name"),
            "qty": 1,
            "base_price": base_price,
            "manual_price": base_price,
            "is_weighted": False,
        })
        self.refresh_cart()
        self._hide_quick_products_panel()

    def _select_product(self, product: dict, preset_weight: Optional[float] = None):
        """Select a product or directly add a weighted preset from its card.

        The normal selection path opens a three-step dialog for product details,
        quantity, and read-only inventory pricing.
        """
        if preset_weight is not None:
            self._add_weighted_product(product, preset_weight)
            return
        if not self._is_weighted_product(product):
            self._add_product_to_cart(product)
            self.barcode_input.setFocus()
            return
        self.current_product = product
        self._hide_quick_products_panel()
        dlg = QDialog(self)
        dlg.setWindowTitle(f"إضافة منتج للسلة - {product.get('name', '')}")
        dlg.setModal(True)
        dlg.setMinimumWidth(460)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        # --- STEP 1: Product info, Barcode/QR, and Image Preview (Read-only) ---
        step1_box = QGroupBox("🏷️ الخطوة 1: بيانات المنتج والباركود (QR / Barcode)")
        step1_inner = QHBoxLayout(step1_box)
        step1_inner.setSpacing(12)

        # Image thumbnail preview in Step 1
        cat = self._product_category(product)
        img_path = product.get("image_path")
        pixmap = self._get_product_pixmap(img_path, category=cat, size=68)
        img_lbl = QLabel()
        img_lbl.setPixmap(pixmap)
        img_lbl.setFixedSize(70, 70)
        img_lbl.setAlignment(Qt.AlignCenter)
        img_lbl.setStyleSheet("border: 1px solid #e2e8f0; border-radius: 8px; background: #f8fafc;")
        step1_inner.addWidget(img_lbl)

        step1_layout = QFormLayout()
        step1_layout.setHorizontalSpacing(12)
        step1_layout.setVerticalSpacing(6)

        prod_name_lbl = QLabel(product.get("name") or "-")
        prod_name_lbl.setStyleSheet("font-weight: 800; font-size: 14px; color: #0f172a;")

        barcode_lbl = QLabel(product.get("barcode") or "-")
        barcode_lbl.setStyleSheet("font-family: monospace; font-size: 13px; color: #475569; background: #f1f5f9; padding: 3px 8px; border-radius: 4px;")

        stock_avail = float(product.get("stock_qty") or 0)
        stock_lbl = QLabel(f"{int(stock_avail)} وحدة متاحة")
        stock_lbl.setStyleSheet("color: #059669; font-weight: 700;")

        step1_layout.addRow("المنتج:", prod_name_lbl)
        step1_layout.addRow("الباركود / QR:", barcode_lbl)
        step1_layout.addRow("المخزون المتاح:", stock_lbl)

        step1_inner.addLayout(step1_layout, 1)
        layout.addWidget(step1_box)

        # --- STEP 2: Quantity with +/- Quick Adjustments ---
        step2_box = QGroupBox("🔢 الخطوة 2: تحديد الكمية (Quantity)")
        step2_layout = QVBoxLayout(step2_box)
        step2_layout.setSpacing(8)

        qty_control_layout = QHBoxLayout()
        minus_btn = QPushButton("➖")
        minus_btn.setFixedWidth(42)
        minus_btn.setProperty("variant", "outline")

        is_weighted = self._is_weighted_product(product)
        qty_spin = QDoubleSpinBox()
        qty_spin.setDecimals(3 if is_weighted else 0)
        qty_spin.setMinimum(0.001 if is_weighted else 1)
        qty_spin.setMaximum(max(0.001 if is_weighted else 1, stock_avail))
        qty_spin.setSingleStep(0.25 if is_weighted else 1)
        qty_spin.setValue(1)
        qty_spin.setStyleSheet("font-size: 15px; font-weight: bold; padding: 4px;")

        plus_btn = QPushButton("➕")
        plus_btn.setFixedWidth(42)
        plus_btn.setProperty("variant", "outline")

        qty_control_layout.addWidget(minus_btn)
        qty_control_layout.addWidget(qty_spin, 1)
        qty_control_layout.addWidget(plus_btn)
        step2_layout.addLayout(qty_control_layout)
        if is_weighted:
            preset_layout = QHBoxLayout()
            for preset_label, preset_weight in (
                ("ربع كيلو", 0.25), ("نصف كيلو", 0.5),
                ("ثلاثة أرباع", 0.75), ("كيلو", 1.0), ("2 كيلو", 2.0),
            ):
                preset = QPushButton(preset_label)
                preset.setProperty("variant", "outline")
                preset.clicked.connect(
                    lambda _, value=preset_weight: qty_spin.setValue(min(value, stock_avail))
                )
                preset_layout.addWidget(preset)
            step2_layout.addWidget(QLabel("أوزان جاهزة:"))
            step2_layout.addLayout(preset_layout)
        layout.addWidget(step2_box)

        # --- STEP 3: Unit Price Modification & Confirmation ---
        step3_box = QGroupBox("💰 الخطوة 3: سعر الوحدة والتأكيد (Unit Price)")
        step3_layout = QFormLayout(step3_box)
        step3_layout.setHorizontalSpacing(12)
        step3_layout.setVerticalSpacing(8)

        default_price = float(product.get("default_price") or 0.0)
        price_spin = QDoubleSpinBox()
        price_spin.setDecimals(2)
        price_spin.setMaximum(9999999.99)
        price_spin.setValue(default_price)
        price_spin.setReadOnly(True)
        price_spin.setButtonSymbols(QDoubleSpinBox.NoButtons)
        price_spin.setToolTip("السعر للقراءة فقط ويتم تعديله من صفحة المخزون")
        price_spin.setSuffix(" ج.س")
        price_spin.setStyleSheet("font-size: 15px; font-weight: bold; padding: 4px;")

        subtotal_lbl = QLabel(f"{default_price:.2f} ج.س")
        subtotal_lbl.setStyleSheet("font-size: 16px; font-weight: 900; color: #059669;")

        step3_layout.addRow("سعر الوحدة:", price_spin)
        step3_layout.addRow("الإجمالي الفرعي:", subtotal_lbl)
        layout.addWidget(step3_box)

        # Real-time subtotal calculation
        def _recalc():
            sub = price_spin.value() * qty_spin.value()
            subtotal_lbl.setText(f"{sub:.2f} ج.س")

        qty_spin.valueChanged.connect(lambda _: _recalc())
        price_spin.valueChanged.connect(lambda _: _recalc())

        step = 0.25 if is_weighted else 1
        minus_btn.clicked.connect(lambda: qty_spin.setValue(max(qty_spin.minimum(), qty_spin.value() - step)))
        plus_btn.clicked.connect(lambda: qty_spin.setValue(min(qty_spin.maximum(), qty_spin.value() + step)))

        # Sequential focus progression: Step 2 (Qty) -> Step 3 (Price) -> Add
        qty_spin.editingFinished.connect(lambda: price_spin.setFocus())

        # Action buttons
        actions = QHBoxLayout()
        add_btn = QPushButton("🛒 إضافة للسلة")
        add_btn.setProperty("variant", "success")
        add_btn.setDefault(True)
        add_btn.setStyleSheet("font-weight: 800; font-size: 14px; padding: 8px 16px;")

        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setProperty("variant", "outline")

        actions.addStretch()
        actions.addWidget(add_btn)
        actions.addWidget(cancel_btn)
        layout.addLayout(actions)

        def _on_add():
            qty = float(qty_spin.value())
            price = default_price
            if qty <= 0:
                QMessageBox.warning(dlg, "خطأ", "الكمية يجب أن تكون أكبر من صفر")
                return
            if qty > stock_avail:
                QMessageBox.warning(dlg, "مخزون غير كافٍ", "الكمية المطلوبة أكبر من المتاح")
                return

            # merge with existing item if present or append new
            pid = product.get("id")
            for item in self.cart:
                if item.get("product_id") == pid:
                    item["manual_price"] = default_price
                    item["qty"] += qty
                    item["is_weighted"] = is_weighted
                    self.refresh_cart()
                    dlg.accept()
                    return

            self.cart.append({
                "product_id": pid,
                "barcode": product.get("barcode"),
                "name": product.get("name"),
                "qty": qty,
                "base_price": default_price,
                "manual_price": default_price,
                "is_weighted": is_weighted,
            })
            self.refresh_cart()
            self._hide_quick_products_panel()
            dlg.accept()

        add_btn.clicked.connect(_on_add)
        cancel_btn.clicked.connect(dlg.reject)

        # Set initial focus directly to Step 2 (Quantity) for rapid entry
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(50, lambda: (qty_spin.setFocus(), qty_spin.selectAll()))

        dlg.exec_()

    def _build_customer_tab(self):
        # Tabbed container: Customers and Suppliers
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(12)
        layout.addLayout(kit.page_header("العملاء والموردين", "إدارة بيانات العملاء والموردين"))

        tabs = QTabWidget()

        # --- Customers Tab ---
        cust_tab = QWidget()
        cl = QVBoxLayout(cust_tab)
        cl.setSpacing(8)

        hdr_row = QHBoxLayout()
        title = QLabel("إدارة العملاء")
        title.setObjectName("sectionTitleLabel")
        hdr_row.addWidget(title)
        hdr_row.addStretch()
        self.btn_add_customer_new = QPushButton("+ إضافة عميل جديد")
        self.btn_add_customer_new.setProperty("variant", "primary")
        self.btn_add_customer_new.clicked.connect(lambda: self._clear_customer_form())
        hdr_row.addWidget(self.btn_add_customer_new)
        cl.addLayout(hdr_row)

        search_row = QHBoxLayout()
        self.customer_search_input = QLineEdit()
        self.customer_search_input.setPlaceholderText("بحث عن عميل (بالاسم أو رقم الهاتف)...")
        self.customer_search_input.textChanged.connect(self._filter_customers_table)
        search_row.addWidget(self.customer_search_input)
        cl.addLayout(search_row)

        # Customer form
        self.customer_form_box = QGroupBox("نموذج العميل")
        form = kit.FormGrid(self.customer_form_box, cols=2)
        self.customer_name_input = QLineEdit()
        self.customer_phone_input = QLineEdit()
        self.customer_email_input = QLineEdit()
        self.customer_notes_input = QLineEdit()
        form.addRow("اسم العميل:", self.customer_name_input)
        form.addRow("رقم الهاتف:", self.customer_phone_input)
        form.addRow("البريد الإلكتروني:", self.customer_email_input)
        form.addRow("ملاحظات / الرصيد:", self.customer_notes_input)

        btns = QHBoxLayout()
        self.customer_save_btn = QPushButton("حفظ العميل")
        self.customer_save_btn.setProperty("variant", "success")
        self.customer_save_btn.clicked.connect(self.save_customer)
        self.customer_edit_btn = QPushButton("تعديل")
        self.customer_edit_btn.setProperty("variant", "primary")
        self.customer_edit_btn.clicked.connect(self._populate_customer_for_edit)
        self.customer_clear_btn = QPushButton("مسح الحقول")
        self.customer_clear_btn.setProperty("variant", "outline")
        self.customer_clear_btn.clicked.connect(self._clear_customer_form)
        btns.addWidget(self.customer_save_btn)
        btns.addWidget(self.customer_edit_btn)
        btns.addWidget(self.customer_clear_btn)
        form.addRow(btns)

        cl.addWidget(self.customer_form_box)

        # Customers table
        self.customers_table = QTableWidget(0, 6)
        self.customers_table.setHorizontalHeaderLabels([
            "المعرف", "اسم العميل", "رقم الهاتف", "البريد الإلكتروني", "الملاحظات", "الإجراءات",
        ])
        self.customers_table.verticalHeader().setVisible(False)
        self.customers_table.horizontalHeader().setStretchLastSection(True)
        cl.addWidget(self.customers_table)

        tabs.addTab(cust_tab, "العملاء")
        # expose tabs for external switching
        self.customer_tabs = tabs

        # --- Suppliers Tab ---
        sup_tab = QWidget()
        sl = QVBoxLayout(sup_tab)
        sl.setSpacing(8)

        hdr_row2 = QHBoxLayout()
        title2 = QLabel("إدارة الموردين")
        title2.setObjectName("sectionTitleLabel")
        hdr_row2.addWidget(title2)
        hdr_row2.addStretch()
        self.btn_add_supplier_new = QPushButton("+ إضافة مورد جديد")
        self.btn_add_supplier_new.setProperty("variant", "primary")
        self.btn_add_supplier_new.clicked.connect(lambda: self._clear_supplier_form())
        hdr_row2.addWidget(self.btn_add_supplier_new)
        sl.addLayout(hdr_row2)

        search_row2 = QHBoxLayout()
        self.supplier_search_input = QLineEdit()
        self.supplier_search_input.setPlaceholderText("بحث عن مورد (بالاسم أو الشركة)...")
        self.supplier_search_input.textChanged.connect(self._filter_suppliers_table)
        search_row2.addWidget(self.supplier_search_input)
        sl.addLayout(search_row2)

        # Supplier form
        self.supplier_form_box = QGroupBox("نموذج المورد")
        sform = kit.FormGrid(self.supplier_form_box, cols=3)
        self.supplier_company_input = QLineEdit()
        self.supplier_contact_input = QLineEdit()
        self.supplier_phone_input = QLineEdit()
        self.supplier_address_input = QLineEdit()
        self.supplier_category_input = QLineEdit()
        sform.addRow("اسم المورد / الشركة:", self.supplier_company_input)
        sform.addRow("اسم الشخص المسؤول:", self.supplier_contact_input)
        sform.addRow("رقم الهاتف:", self.supplier_phone_input)
        sform.addRow("العنوان:", self.supplier_address_input)
        sform.addRow("نوع البضاعة / المنتجات:", self.supplier_category_input)

        sbtns = QHBoxLayout()
        self.supplier_save_btn = QPushButton("حفظ المورد")
        self.supplier_save_btn.setProperty("variant", "success")
        self.supplier_save_btn.clicked.connect(self.save_supplier)
        self.supplier_edit_btn = QPushButton("تعديل")
        self.supplier_edit_btn.setProperty("variant", "primary")
        self.supplier_edit_btn.clicked.connect(self._populate_supplier_for_edit)
        self.supplier_clear_btn = QPushButton("مسح الحقول")
        self.supplier_clear_btn.setProperty("variant", "outline")
        self.supplier_clear_btn.clicked.connect(self._clear_supplier_form)
        sbtns.addWidget(self.supplier_save_btn)
        sbtns.addWidget(self.supplier_edit_btn)
        sbtns.addWidget(self.supplier_clear_btn)
        sform.addRow(sbtns)

        sl.addWidget(self.supplier_form_box)

        # Suppliers table
        self.suppliers_table = QTableWidget(0, 7)
        self.suppliers_table.setHorizontalHeaderLabels([
            "المعرف", "اسم المورد / الشركة", "جهة الاتصال", "رقم الهاتف", "العنوان", "المنتجات الموردة", "الإجراءات",
        ])
        self.suppliers_table.verticalHeader().setVisible(False)
        self.suppliers_table.horizontalHeader().setStretchLastSection(True)
        sl.addWidget(self.suppliers_table)

        tabs.addTab(sup_tab, "الموردون")

        layout.addWidget(tabs)

        # initial state
        self._editing_customer_id = None
        self._editing_supplier_id = None

        # load data
        self.load_customers()
        self.load_suppliers()

        return root

    def _build_reports_tab(self):
        # Convert the long reports page into a 3-tab interface for clarity
        tabs = QTabWidget()

        # ----------------------- Tab 1: Expiry & Low Stock -----------------------
        tab1 = QWidget()
        t1_layout = QVBoxLayout(tab1)
        t1_layout.setContentsMargins(8, 8, 8, 8)
        t1_layout.setSpacing(8)

        stock_box = QGroupBox("تقرير المنتجات المنتهية وقليلة المخزون")
        stock_layout = QVBoxLayout(stock_box)
        stock_btn = QPushButton("تحديث البيانات")
        stock_btn.setProperty("variant", "ghost")
        self._icon(stock_btn, "refresh", "text", 16)
        stock_btn.clicked.connect(self.load_stock_report)
        stock_btn_row = QHBoxLayout()
        stock_btn_row.addStretch()
        stock_btn_row.addWidget(stock_btn)
        stock_layout.addLayout(stock_btn_row)

        self.expiry_table = QTableWidget(0, 5)
        # improve table row height for readability
        try:
            self.expiry_table.verticalHeader().setDefaultSectionSize(40)
        except Exception:
            pass
        self.expiry_table.setHorizontalHeaderLabels([
            "الباركود", "اسم المنتج", "الكمية المتبقية", "تاريخ الانتهاء", "حالة المنتج",
        ])
        self.expiry_table.verticalHeader().setVisible(False)
        self.expiry_table.horizontalHeader().setStretchLastSection(True)
        self.expiry_table.setMinimumHeight(220)
        stock_layout.addWidget(self.expiry_table, 1)

        t1_layout.addWidget(stock_box, 1)
        tabs.addTab(tab1, "المنتهية / منخفضة المخزون")

        # ----------------------- Tab 2: Login History ----------------------------
        tab2 = QWidget()
        t2_layout = QVBoxLayout(tab2)
        t2_layout.setContentsMargins(8, 8, 8, 8)
        t2_layout.setSpacing(8)

        login_box = QGroupBox("سجل دخول وخروج المستخدمين")
        login_layout = QVBoxLayout(login_box)
        login_btn = QPushButton("تحديث السجل")
        login_btn.setProperty("variant", "outline")
        login_btn.clicked.connect(self.load_login_logs)
        login_layout.addWidget(login_btn)
        login_layout.addSpacing(12)

        self.login_table = QTableWidget(0, 6)
        try:
            self.login_table.verticalHeader().setDefaultSectionSize(40)
        except Exception:
            pass
        self.login_table.setHorizontalHeaderLabels([
            "المعرف", "اسم المستخدم", "الدور / الصلاحية", "وقت الدخول", "وقت الخروج", "الحالة",
        ])
        self.login_table.verticalHeader().setVisible(False)
        self.login_table.horizontalHeader().setStretchLastSection(True)
        self.login_table.setMinimumHeight(220)
        login_layout.addWidget(self.login_table, 1)

        t2_layout.addWidget(login_box, 1)
        tabs.addTab(tab2, "سجل الدخول")

        # ----------------------- Tab 3: Sales & Analytics -----------------------
        tab3 = QWidget()
        t3_layout = QVBoxLayout(tab3)
        t3_layout.setContentsMargins(8, 8, 8, 8)
        t3_layout.setSpacing(8)

        sales_box = QGroupBox("تقرير المبيعات والتحليلات")
        sales_layout = QVBoxLayout(sales_box)

        date_row = QHBoxLayout()
        date_row.addWidget(QLabel("من تاريخ:"))
        self.sales_start_date = QDateEdit()
        self.sales_start_date.setCalendarPopup(True)
        self.sales_start_date.setDate(QDate.currentDate().addDays(-7))
        date_row.addWidget(self.sales_start_date)

        date_row.addWidget(QLabel("إلى تاريخ:"))
        self.sales_end_date = QDateEdit()
        self.sales_end_date.setCalendarPopup(True)
        self.sales_end_date.setDate(QDate.currentDate())
        date_row.addWidget(self.sales_end_date)

        load_sales_btn = QPushButton("تحميل تقرير المبيعات")
        load_sales_btn.setProperty("variant", "primary")
        load_sales_btn.clicked.connect(self.load_sales_analytics_report)
        date_row.addWidget(load_sales_btn)

        sales_layout.addLayout(date_row)
        sales_layout.addSpacing(12)

        self.sales_table = QTableWidget(0, 4)
        try:
            self.sales_table.verticalHeader().setDefaultSectionSize(40)
        except Exception:
            pass
        self.sales_table.setHorizontalHeaderLabels([
            "رقم الفاتورة", "التاريخ والوقت", "إجمالي الفاتورة", "اسم الكاشير",
        ])
        self.sales_table.verticalHeader().setVisible(False)
        self.sales_table.horizontalHeader().setStretchLastSection(True)
        self.sales_table.setMinimumHeight(220)
        sales_layout.addWidget(self.sales_table, 1)

        cards_row = QHBoxLayout()
        self.total_revenue_lbl = QLabel("إجمالي: 0.00 ج.س")
        self.total_revenue_lbl.setObjectName("statValueLabel")
        cards_row.addWidget(self._summary_card("إجمالي المبيعات بالفترة", self.total_revenue_lbl))
        self.most_sold_lbl = QLabel("-")
        cards_row.addWidget(self._summary_card("الأكثر مبيعاً", self.most_sold_lbl))
        self.least_sold_lbl = QLabel("-")
        cards_row.addWidget(self._summary_card("الأقل مبيعاً", self.least_sold_lbl))

        sales_layout.addLayout(cards_row)

        t3_layout.addWidget(sales_box, 1)
        tabs.addTab(tab3, "المبيعات والتحليلات")

        # container
        container = QWidget()
        outer = QVBoxLayout(container)
        outer.setContentsMargins(4, 4, 4, 4)
        outer.setSpacing(12)
        outer.addLayout(kit.page_header("التقارير والمؤشرات", "المخزون والمبيعات وسجل الدخول"))
        outer.addWidget(tabs)
        return container

    def _summary_card(self, title: str, widget: QWidget):
        """Create a small summary card with title and a content widget."""
        box = QGroupBox()
        layout = QVBoxLayout(box)
        t = QLabel(title)
        t.setObjectName("smallCardTitle")
        layout.addWidget(t)
        widget.setAlignment(Qt.AlignCenter)
        layout.addWidget(widget)
        box.setFixedWidth(220)
        return box

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _schedule_barcode_scan(self, text: str):
        """Submit scanner input after a short pause, without requiring Enter."""
        barcode = text.strip()
        self.barcode_scan_timer.stop()
        if (len(barcode) >= 6 and self.current_product is None
                and barcode in getattr(self, "_barcode_index", {})):
            self.barcode_scan_timer.start()

    def on_scan_barcode(self):
        barcode = self.barcode_input.text().strip()
        if not barcode:
            return

        product = self.db.find_product_by_barcode(barcode)
        if not product:
            # Not a barcode: treat it as a search. One match is added straight away.
            matches = getattr(self, "_filtered_products", [])
            if len(matches) == 1:
                self._select_product(matches[0])
                if not self._is_weighted_product(matches[0]):
                    self.barcode_input.clear()
                return
            if matches:
                return
            QMessageBox.warning(self, "غير موجود", "لم يتم العثور على المنتج بالباركود المدخل")
            self.barcode_input.selectAll()
            self.barcode_input.setFocus()
            return

        self.barcode_scan_timer.stop()
        self.current_product = product
        self.product_label.setText(
            f"المنتج: {product['name']}  •  متاح: {product['stock_qty']}  •  {product['default_price']:.2f} ج.س"
        )
        self.price_input.setText(f"{float(product['default_price']):.2f}")
        self.qty_input.setText("1")
        # Step 2: focus on Quantity input directly
        self.qty_input.setFocus()
        self.qty_input.selectAll()

    def add_item_to_cart(self):
        if not self.current_product:
            QMessageBox.warning(self, "تنبيه", "يرجى مسح الباركود أو تحديد المنتج أولاً")
            return

        try:
            qty = float(self.qty_input.text().strip())
            price = float(self.price_input.text().strip())
        except ValueError:
            QMessageBox.warning(self, "خطأ", "الكمية والسعر يجب أن يكونا رقمين صحيحين")
            return

        if qty <= 0 or price < 0:
            QMessageBox.warning(self, "خطأ", "الكمية يجب أن تكون أكبر من صفر")
            return

        already_in_cart = sum(
            item["qty"] for item in self.cart if item["product_id"] == self.current_product["id"]
        )
        if already_in_cart + qty > float(self.current_product["stock_qty"]):
            QMessageBox.warning(self, "مخزون غير كافٍ", "الكمية المطلوبة أكبر من المتاح في المخزن")
            return

        pid = self.current_product["id"]
        merged = False
        for item in self.cart:
            if item.get("product_id") == pid:
                item["qty"] += qty
                item["manual_price"] = price
                merged = True
                break

        if not merged:
            self.cart.append(
                {
                    "product_id": self.current_product["id"],
                    "barcode": self.current_product["barcode"],
                    "name": self.current_product["name"],
                    "qty": qty,
                    "base_price": float(self.current_product.get("default_price") or price),
                    "manual_price": price,
                }
            )

        self.refresh_cart()

        self.barcode_input.clear()
        self.qty_input.setText("1")
        self.price_input.clear()
        self.amount_input.clear()
        self.product_label.setText("المنتج: -")
        self.current_product = None
        self.barcode_input.setFocus()

    def refresh_cart(self):
        """Redraw the cart lines and the totals (unit prices are never changed here)."""
        self.cart_table.blockSignals(True)
        self.cart_table.setRowCount(len(self.cart))
        subtotal = 0.0

        for row, item in enumerate(self.cart):
            row_subtotal = item["qty"] * item["manual_price"]
            subtotal += row_subtotal

            self.cart_table.setItem(row, 0, QTableWidgetItem(str(item["product_id"])))
            self.cart_table.setItem(row, 1, QTableWidgetItem(item.get("barcode") or ""))
            self.cart_table.setItem(row, 4, QTableWidgetItem(f"{item['manual_price']:.2f}"))
            # Visible columns are drawn by cell widgets; their items only carry the value.
            for col, value in ((2, item["name"]), (3, self._format_cart_quantity(item)), (5, f"{row_subtotal:.2f}"), (6, "")):
                cell = QTableWidgetItem("")
                cell.setData(Qt.UserRole, value)
                cell.setToolTip(value)
                self.cart_table.setItem(row, col, cell)

            # Name with unit price underneath
            name_cell = QWidget()
            name_cell.setObjectName("clear")
            name_layout = QVBoxLayout(name_cell)
            name_layout.setContentsMargins(12, 6, 4, 6)
            name_layout.setSpacing(1)
            name_lbl = QLabel(item["name"])
            name_lbl.setObjectName("cartLineName")
            unit = " / كجم" if item.get("is_weighted") else ""
            price_lbl = QLabel(f"{item['manual_price']:.2f} ج.س{unit}")
            price_lbl.setObjectName("cartLineMeta")
            name_layout.addWidget(name_lbl)
            name_layout.addWidget(price_lbl)
            self.cart_table.setCellWidget(row, 2, name_cell)

            # Quantity stepper
            qty_cell = QWidget()
            qty_cell.setObjectName("clear")
            qty_layout = QHBoxLayout(qty_cell)
            qty_layout.setContentsMargins(0, 0, 0, 0)
            qty_layout.setSpacing(4)
            minus_btn = QPushButton("−")
            minus_btn.setObjectName("qtyStepBtn")
            plus_btn = QPushButton("+")
            plus_btn.setObjectName("qtyStepBtn")
            plus_btn.setProperty("tone", "primary")
            for b in (minus_btn, plus_btn):
                b.setFixedSize(26, 26)
                b.setCursor(Qt.PointingHandCursor)
                b.setFocusPolicy(Qt.NoFocus)
            minus_btn.clicked.connect(lambda _, r=row: self._step_cart_qty(r, -1))
            plus_btn.clicked.connect(lambda _, r=row: self._step_cart_qty(r, 1))
            qty_lbl = QLabel(self._format_cart_quantity(item, short=True))
            qty_lbl.setObjectName("cartLineQty")
            qty_lbl.setAlignment(Qt.AlignCenter)
            qty_lbl.setMinimumWidth(30)
            qty_layout.addWidget(minus_btn)
            qty_layout.addWidget(qty_lbl, 1)
            qty_layout.addWidget(plus_btn)
            self.cart_table.setCellWidget(row, 3, qty_cell)

            total_lbl = QLabel(f"{row_subtotal:.2f}")
            total_lbl.setObjectName("cartLineTotal")
            total_lbl.setAlignment(Qt.AlignCenter)
            self.cart_table.setCellWidget(row, 5, total_lbl)

            remove_btn = QPushButton("✕")
            remove_btn.setObjectName("cartRemoveBtn")
            remove_btn.setFixedSize(26, 26)
            remove_btn.setCursor(Qt.PointingHandCursor)
            remove_btn.setFocusPolicy(Qt.NoFocus)
            remove_btn.setToolTip("حذف من السلة")
            remove_btn.clicked.connect(lambda _, r=row: self._remove_cart_row(r))
            holder = QWidget()
            holder.setObjectName("clear")
            holder_layout = QHBoxLayout(holder)
            holder_layout.setContentsMargins(0, 0, 4, 0)
            holder_layout.addWidget(remove_btn)
            self.cart_table.setCellWidget(row, 6, holder)

        self.subtotal_label.setText(f"{subtotal:.2f} ج.س")
        units = len(self.cart)
        self.items_count_label.setText(str(units))
        self.cart_count_badge.setText(f"{units} أصناف")
        self.cart_count_badge.setVisible(units > 0)
        self.clear_btn.setVisible(units > 0)
        self._cart_stack.setCurrentIndex(1 if units else 0)

        has_items = units > 0
        self.final_total_spin.setEnabled(has_items)
        self.final_total_spin.blockSignals(True)
        if not has_items:
            self._final_total_overridden = False
            self._set_discount_chip(0)
            self.final_total_spin.setValue(0.00)
            self.discount_label.setText("0.00")
        elif self._discount_pct:
            final_val = round(subtotal * (1 - self._discount_pct / 100.0), 2)
            self._final_total_overridden = True
            self.final_total_spin.setValue(final_val)
            self.discount_label.setText(f"-{subtotal - final_val:.2f} ج.س")
        elif not self._final_total_overridden:
            self.final_total_spin.setValue(subtotal)
            self.discount_label.setText("0.00")
        else:
            adjustment = round(subtotal - float(self.final_total_spin.value()), 2)
            self.discount_label.setText(f"-{adjustment:.2f}" if adjustment > 0 else f"{-adjustment:.2f}")
        self.final_total_spin.blockSignals(False)

        self.cart_table.blockSignals(False)
        self._update_change_label()
        self._update_checkout_label()

    def _cart_stock_for(self, product_id) -> float:
        for p in getattr(self, "_all_products", []):
            if p.get("id") == product_id:
                return float(p.get("stock_qty") or 0)
        try:
            with self.db._connect() as conn:
                row = conn.execute("SELECT stock_qty FROM Products WHERE id = ?", (product_id,)).fetchone()
            return float(row[0] or 0) if row else 0.0
        except Exception:
            return float("inf")

    def _step_cart_qty(self, row: int, direction: int):
        if row < 0 or row >= len(self.cart):
            return
        item = self.cart[row]
        step = 0.25 if item.get("is_weighted") else 1
        new_qty = round(float(item["qty"]) + direction * step, 3)
        if new_qty <= 0:
            self._remove_cart_row(row)
            return
        if direction > 0 and new_qty > self._cart_stock_for(item["product_id"]) + 1e-9:
            QMessageBox.warning(self, "مخزون غير كافٍ", "الكمية المطلوبة أكبر من المتاح في المخزن")
            return
        item["qty"] = new_qty
        self.refresh_cart()

    def _remove_cart_row(self, row: int):
        if 0 <= row < len(self.cart):
            self.cart.pop(row)
            if not self.cart:
                self._final_total_overridden = False
            self.refresh_cart()

    def _set_discount_chip(self, pct: int):
        self._discount_pct = pct
        for value, chip in getattr(self, "_discount_chips", {}).items():
            chip.setChecked(value == pct)

    def _apply_discount_pct(self, pct: int):
        if not self.cart:
            self._set_discount_chip(0)
            return
        self._set_discount_chip(pct)
        self._final_total_overridden = pct > 0
        self.refresh_cart()

    def _update_checkout_label(self):
        if not hasattr(self, "checkout_btn"):
            return
        total = float(self.final_total_spin.value()) if self.cart else 0.0
        printing = self.receipt_toggle.isChecked() if hasattr(self, "receipt_toggle") else True
        base = "إتمام البيع" if printing else "إتمام البيع بدون إيصال"
        if self.cart:
            self.checkout_btn.setText(f"{base} — {total:.2f} ج.س")
        else:
            self.checkout_btn.setText(f"{base}  (F12)")
        self.checkout_btn.setEnabled(bool(self.cart))

    def _cash_received(self) -> Optional[float]:
        text = self.cash_received_input.text().strip().replace(",", ".") if hasattr(self, "cash_received_input") else ""
        if not text:
            return None
        try:
            return float(text)
        except ValueError:
            return None

    def _update_change_label(self, *_):
        if not hasattr(self, "change_label"):
            return
        cash = self._cash_received()
        total = float(self.final_total_spin.value()) if self.cart else 0.0
        if cash is None or not self.cart:
            self.change_label.setText("")
            self.change_label.setProperty("tone", "")
        elif cash + 1e-9 >= total:
            self.change_label.setText(f"الباقي: {cash - total:.2f} ج.س")
            self.change_label.setProperty("tone", "green")
        else:
            self.change_label.setText(f"ناقص: {total - cash:.2f} ج.س")
            self.change_label.setProperty("tone", "red")
        self.change_label.style().unpolish(self.change_label)
        self.change_label.style().polish(self.change_label)

    def clear_cart(self):
        self.cart = []
        self._final_total_overridden = False
        self._set_discount_chip(0)
        if hasattr(self, "cash_received_input"):
            self.cash_received_input.clear()
        self.refresh_cart()

    def remove_selected_cart_item(self):
        """Remove only the selected cart row and recalculate totals."""
        row = self.cart_table.currentRow()
        if row < 0 or row >= len(self.cart):
            QMessageBox.warning(self, "اختيار", "يرجى تحديد عنصر من السلة أولاً")
            return
        self._remove_cart_row(row)
        if self.cart:
            self.cart_table.selectRow(min(row, len(self.cart) - 1))

    def _on_receipt_toggle_changed(self, checked: bool):
        """Receipt mode switch: updates the tooltip and the checkout button label."""
        if checked:
            self.receipt_toggle.setText("طباعة الإيصال تلقائياً")
            self.receipt_toggle.setToolTip("سيتم حفظ العملية وإرسال إيصال الفاتورة للطباعة فوراً")
        else:
            self.receipt_toggle.setText("بدون إيصال (حفظ فقط)")
            self.receipt_toggle.setToolTip("سيتم حفظ العملية في المخزون وقاعدة البيانات بدون طباعة إيصال")
        self._update_checkout_label()

    def _build_receipt_html(self, invoice: dict) -> str:
        """Generate full-width 80mm thermal receipt HTML template with edge-to-edge page scaling."""
        items = invoice.get("items", [])
        rows_html = []
        for idx, it in enumerate(items, start=1):
            name = it.get("name", "-")
            qty = it.get("qty", 0)
            price = float(it.get("manual_price", 0.0) or 0.0)
            subtotal = float(it.get("subtotal", 0.0) or 0.0)
            rows_html.append(
                f"""
                <tr>
                    <td style="padding: 4px 2px; text-align: right; font-weight: bold;">{name}</td>
                    <td style="padding: 4px 2px; text-align: center;">{qty}</td>
                    <td style="padding: 4px 2px; text-align: center;">{price:.2f}</td>
                    <td style="padding: 4px 2px; text-align: left; font-weight: bold;">{subtotal:.2f}</td>
                </tr>
                """
            )
        rows_str = "".join(rows_html)

        subtotal_val = float(invoice.get("subtotal", 0.0) or 0.0)
        discount_val = float(invoice.get("discount", 0.0) or 0.0)
        total_val = float(invoice.get("total", 0.0) or 0.0)
        paid_val = float(invoice.get("paid", 0.0) or 0.0)
        change_val = float(invoice.get("change_amount", 0.0) or 0.0)
        cashier_name = invoice.get("username") or "-"
        customer_name = invoice.get("customer_name") or "عميل مباشر"
        inv_no = invoice.get("invoice_no", "-")
        created_at = invoice.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        html = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <style>
    @page {{
      margin: 0;
      size: auto;
    }}
    body {{
      width: 100%;
      margin: 0;
      padding: 4px;
      font-family: 'Segoe UI', Tahoma, 'Tajawal', Arial, sans-serif;
      font-size: 12px;
      color: #000000;
      line-height: 1.35;
      background: #ffffff;
    }}
    .receipt {{
      width: 100%;
      margin: 0;
      padding: 0;
      text-align: right;
      box-sizing: border-box;
    }}
    .header {{
      text-align: center;
      margin-bottom: 6px;
    }}
    .store-name {{
      font-size: 16px;
      font-weight: 900;
      margin: 0 0 2px 0;
    }}
    .store-sub {{
      font-size: 10px;
      color: #222;
      margin: 0 0 2px 0;
    }}
    .divider {{
      border-top: 1px dashed #000000;
      margin: 5px 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
    }}
    .meta-table td {{
      font-size: 11px;
      padding: 1px 0;
    }}
    table.items-table {{
      width: 100%;
      margin: 4px 0;
    }}
    table.items-table th {{
      border-bottom: 1px solid #000000;
      border-top: 1px solid #000000;
      padding: 4px 2px;
      font-size: 11px;
      font-weight: bold;
    }}
    table.items-table td {{
      padding: 4px 2px;
      font-size: 11px;
    }}
    .total-box {{
      margin-top: 4px;
    }}
    .total-box td {{
      padding: 2px 0;
      font-size: 12px;
    }}
    .footer {{
      text-align: center;
      font-size: 10px;
      margin-top: 8px;
    }}
  </style>
</head>
<body>
  <div class="receipt">
    <div class="header">
      <div class="store-name">🛒 سوبرماركت الفتح</div>
      <div class="store-sub">سجل تجاري: 1029384756 | هاتف: 01012345678</div>
      <div class="store-sub">إيصال مبيعات إلكتروني معتمد</div>
    </div>

    <div class="divider"></div>

    <table class="meta-table">
      <tr>
        <td><strong>رقم الفاتورة:</strong> {inv_no}</td>
      </tr>
      <tr>
        <td><strong>التاريخ:</strong> {created_at}</td>
      </tr>
      <tr>
        <td><strong>الكاشير:</strong> {cashier_name} | <strong>العميل:</strong> {customer_name}</td>
      </tr>
    </table>

    <div class="divider"></div>

    <table class="items-table">
      <thead>
        <tr>
          <th style="text-align: right; width: 45%;">الصنف</th>
          <th style="text-align: center; width: 15%;">الكمية</th>
          <th style="text-align: center; width: 20%;">السعر</th>
          <th style="text-align: left; width: 20%;">الإجمالي</th>
        </tr>
      </thead>
      <tbody>
        {rows_str}
      </tbody>
    </table>

    <div class="divider"></div>

    <div class="total-box">
      <table>
        <tr>
          <td>المجموع الفرعي:</td>
          <td style="text-align: left;">{subtotal_val:.2f} ج.س</td>
        </tr>
        {f'<tr><td>الخصم / التسوية:</td><td style="text-align: left; color: red;">- {discount_val:.2f} ج.س</td></tr>' if discount_val > 0 else ''}
        <tr style="font-weight: 900; font-size: 13px;">
          <td style="border-top: 1px dashed #000000; padding-top: 3px;">الصافي الإجمالي:</td>
          <td style="border-top: 1px dashed #000000; text-align: left; padding-top: 3px;">{total_val:.2f} ج.س</td>
        </tr>
        <tr>
          <td>المدفوع:</td>
          <td style="text-align: left;">{paid_val:.2f} ج.س</td>
        </tr>
        <tr>
          <td>المتبقي:</td>
          <td style="text-align: left;">{change_val:.2f} ج.س</td>
        </tr>
      </table>
    </div>

    <div class="divider"></div>

    <div class="footer">
      <div style="font-weight: bold; margin-bottom: 2px;">شكراً لتسوقكم معنا! نتمنى لكم يوماً سعيداً</div>
      <div style="color: #444; font-size: 9px;">البضاعة المباعة ترد وتستبدل خلال 14 يوماً بموجب الفاتورة</div>
      <div style="color: #666; font-size: 8px; margin-top: 3px;">*** إيصال معتمد لنقاط البيع ***</div>
    </div>
  </div>
</body>
</html>
"""
        return html

    def print_receipt_directly(self, invoice_or_html, receipt_html: str = None):
        """Direct silent printing to default system printer without opening QPrintDialog.
        Bypasses system print dialog, sets zero page margins and 80mm thermal receipt size,
        and scales document text width edge-to-edge across thermal paper.
        """
        try:
            if isinstance(invoice_or_html, dict):
                invoice = invoice_or_html
                html_content = receipt_html if receipt_html is not None else self._build_receipt_html(invoice)
                doc_name = f"Receipt-{invoice.get('invoice_no', 'INV')}"
            else:
                html_content = str(invoice_or_html)
                doc_name = "Thermal-Receipt"

            default_printer_info = QPrinterInfo.defaultPrinter()
            if not default_printer_info.isNull():
                printer = QPrinter(default_printer_info, QPrinter.HighResolution)
            else:
                available = QPrinterInfo.availablePrinters()
                if available:
                    printer = QPrinter(available[0], QPrinter.HighResolution)
                else:
                    printer = QPrinter(QPrinter.HighResolution)

            printer.setDocName(doc_name)
            printer.setFullPage(True)
            # Set the paper width first so the receipt can be measured at its
            # actual thermal-print width before choosing a custom page length.
            printer.setPaperSize(QSizeF(80, 100), QPrinter.Millimeter)
            printer.setPageMargins(0, 0, 0, 0, QPrinter.Millimeter)

            doc = QTextDocument()
            doc.setDocumentMargin(0)
            doc.setHtml(html_content)
            page_width = printer.pageRect(QPrinter.Point).width()
            if page_width > 0:
                doc.setTextWidth(page_width)
            content_height = doc.documentLayout().documentSize().height()
            paper_height_mm = max(25.0, content_height * 25.4 / 72.0 + 3.0)
            printer.setPaperSize(QSizeF(80, paper_height_mm), QPrinter.Millimeter)
            printer.setPageMargins(0, 0, 0, 0, QPrinter.Millimeter)
            doc.setPageSize(QSizeF(page_width, content_height))
            doc.print_(printer)
        except Exception as pe:
            print(f"Receipt printing notice: {pe}")

    def _print_receipt(self, invoice: dict, receipt_html: str = None):
        """Backward-compatible alias pointing to direct silent printing."""
        self.print_receipt_directly(invoice, receipt_html)

    def checkout(self):
        """Payment completion handler: saves invoice, triggers direct receipt printing, and resets session."""
        if not self.cart:
            QMessageBox.warning(self, "تنبيه", "السلة فارغة، يرجى إضافة منتجات أولاً")
            return

        computed_subtotal = sum(item['qty'] * item['manual_price'] for item in self.cart)
        final_total = float(self.final_total_spin.value()) if hasattr(self, 'final_total_spin') else computed_subtotal
        
        # Calculate discount/adjustment while keeping individual unit prices intact
        if getattr(self, '_final_total_overridden', False):
            discount = round(computed_subtotal - final_total, 2)
            total = final_total
        else:
            discount = 0.0
            total = computed_subtotal

        cash = self._cash_received()
        if cash is not None and cash + 1e-9 < total:
            QMessageBox.warning(self, "مبلغ غير كافٍ", "المبلغ المستلم أقل من الإجمالي")
            self.cash_received_input.setFocus()
            self.cash_received_input.selectAll()
            return
        paid = cash if cash is not None else total
        customer_id = self.customer_combo.currentData()
        if customer_id == -1:
            customer_id = None

        try:
            # 1. Process transaction and save invoice to database
            invoice_id, invoice_no, final_amt, change_amount = self.db.create_invoice(
                items=self.cart,
                paid=paid,
                user_id=self.current_user["id"],
                customer_id=customer_id,
                discount=discount,
                total=total,
            )
            invoice = self.db.get_invoice_details(invoice_id)
            
            # 2. Generate backup PDF in reports directory
            pdf_path = generate_invoice_pdf(invoice)

            # 3. Check Receipt Mode Toggle
            is_print_enabled = self.receipt_toggle.isChecked() if hasattr(self, 'receipt_toggle') else True
            receipt_html = self._build_receipt_html(invoice)

            if is_print_enabled:
                # Direct silent printing without dialog
                self.print_receipt_directly(invoice, receipt_html)

                QMessageBox.information(
                    self,
                    "تمت العملية بنجاح",
                    f"✅ تم تأكيد البيع وإصدار الفاتورة رقم: {invoice_no}\n\n"
                    f"🖨️ تم إرسال الإيصال إلى الطابعة مباشرة.\n\n"
                    f"• الصافي: {final_amt:.2f} ج.س\n"
                    f"• المدفوع: {paid:.2f} ج.س\n"
                    f"• المتبقي: {change_amount:.2f} ج.س\n"
                    f"• نسخة PDF: {pdf_path}",
                )
            else:
                QMessageBox.information(
                    self,
                    "تم الحفظ بنجاح",
                    f"✅ تم حفظ العملية بدون طباعة\n\n"
                    f"• رقم الفاتورة: {invoice_no}\n"
                    f"• الصافي: {final_amt:.2f} ج.س\n"
                    f"• المدفوع: {paid:.2f} ج.س\n"
                    f"• نسخة PDF: {pdf_path}",
                )

            # 5. Reset/Refresh POS screen session for next customer
            self.reset_pos_session()

            # 6. Refresh remaining dashboard, reports, stock, and invoice admin tabs
            try:
                self.dashboard_tab.refresh()
            except Exception:
                pass
            self.refresh_reports()
            try:
                self.stock_tab.refresh_table()
            except Exception:
                pass
            if self.invoices_admin_tab:
                self.invoices_admin_tab.refresh_invoices()

        except Exception as e:
            QMessageBox.critical(self, "خطأ أثناء إتمام الدفع", str(e))

    def _on_cart_item_changed(self, item):
        # Price cells are read-only; retain the database price if a delegate tries to edit one.
        if item.column() == 4:
            self.refresh_cart()

    def _on_final_total_changed(self, value: float):
        """Handler when cashier manually edits the final total amount.
        Keeps individual item prices strictly UNCHANGED and records difference as discount/adjustment."""
        try:
            computed_subtotal = sum(i['qty'] * i['manual_price'] for i in self.cart)
            final_total = float(value)
            if len(self.cart) == 0:
                return
            self._set_discount_chip(0)
            QTimer.singleShot(0, self._update_checkout_label)
            QTimer.singleShot(0, self._update_change_label)

            if abs(final_total - computed_subtotal) < 0.001:
                self._final_total_overridden = False
                if hasattr(self, 'discount_label'):
                    self.discount_label.setText("0.00")
            else:
                self._final_total_overridden = True
                adjustment = round(computed_subtotal - final_total, 2)
                if hasattr(self, 'discount_label'):
                    self.discount_label.setText(f"{adjustment:.2f}")
        except Exception:
            pass

    def reset_pos_session(self):
        """Clear cart, reset totals and final total override, reload products, and focus barcode input."""
        try:
            self.cart = []
            self._final_total_overridden = False
            self.refresh_cart()
        except Exception:
            pass

        try:
            if hasattr(self, 'final_total_spin'):
                self._final_total_overridden = False
                self.final_total_spin.blockSignals(True)
                self.final_total_spin.setValue(0.00)
                self.final_total_spin.setEnabled(False)
                self.final_total_spin.blockSignals(False)
            if hasattr(self, 'discount_label'):
                self.discount_label.setText("0.00")
            if hasattr(self, 'amount_input'):
                self.amount_input.clear()
            if hasattr(self, 'cash_received_input'):
                self.cash_received_input.clear()
            self._set_discount_chip(0)
            self.current_product = None
        except Exception:
            pass

        try:
            self.load_products_side_panel()
        except Exception:
            pass

        try:
            self.barcode_input.setFocus()
            self.barcode_input.selectAll()
        except Exception:
            pass

        # reload products side panel to reflect updated stock
        try:
            self.load_products_side_panel()
        except Exception:
            pass

        # reset focus to barcode input
        try:
            self.barcode_input.setFocus()
            self.barcode_input.selectAll()
        except Exception:
            pass

    def add_customer(self):
        # kept for compatibility: delegate to save_customer
        self.save_customer()


    def load_customers(self):
        try:
            rows = self.db.list_customers()
        except Exception:
            rows = []
        self._all_customers = rows
        # apply current search filter
        query = (getattr(self, 'customer_search_input', None).text().strip().lower()) if hasattr(self, 'customer_search_input') else ''
        filtered = [r for r in rows if not query or query in (r.get('name') or '').lower() or query in (r.get('phone') or '').lower()]
        self.customers_table.setRowCount(len(filtered))
        for i, r in enumerate(filtered):
            self.customers_table.setItem(i, 0, QTableWidgetItem(str(r.get('id'))))
            self.customers_table.setItem(i, 1, QTableWidgetItem(r.get('name') or '-'))
            self.customers_table.setItem(i, 2, QTableWidgetItem(r.get('phone') or '-'))
            self.customers_table.setItem(i, 3, QTableWidgetItem(r.get('email') or '-'))
            self.customers_table.setItem(i, 4, QTableWidgetItem(r.get('notes') or '-'))

            # actions
            btns = QWidget()
            hb = QHBoxLayout(btns)
            hb.setContentsMargins(0,0,0,0)
            edit = QPushButton('تعديل')
            edit.setProperty('variant','primary')
            edit.clicked.connect(lambda _, cid=r.get('id'): self._edit_customer(cid))
            delete = QPushButton('حذف')
            delete.setProperty('variant','danger')
            delete.clicked.connect(lambda _, cid=r.get('id'): self.delete_customer(cid))
            hb.addWidget(edit)
            hb.addWidget(delete)
            self.customers_table.setCellWidget(i, 5, btns)
        self.customers_table.resizeColumnsToContents()

    def _filter_customers_table(self, text: str = ''):
        # simple filter wrapper
        self.load_customers()

    def _clear_customer_form(self):
        self.customer_name_input.clear()
        self.customer_phone_input.clear()
        self.customer_email_input.clear()
        self.customer_notes_input.clear()
        self._editing_customer_id = None
        self.customer_save_btn.setText('حفظ العميل')

    def _edit_customer(self, customer_id: int):
        # populate form for edit
        cust = next((c for c in getattr(self, '_all_customers', []) if c.get('id') == customer_id), None)
        if not cust:
            QMessageBox.warning(self, 'خطأ', 'العميل غير موجود')
            return
        self._editing_customer_id = customer_id
        self.customer_name_input.setText(cust.get('name') or '')
        self.customer_phone_input.setText(cust.get('phone') or '')
        self.customer_email_input.setText(cust.get('email') or '')
        self.customer_notes_input.setText(cust.get('notes') or '')
        self.customer_save_btn.setText('تحديث')

    def _populate_customer_for_edit(self):
        # populate edit form based on currently selected table row
        sel = getattr(self, 'customers_table').selectedIndexes()
        if not sel:
            QMessageBox.warning(self, 'اختيار', 'يرجى تحديد صف للتعديل')
            return
        row = sel[0].row()
        try:
            cid = int(self.customers_table.item(row, 0).text())
        except Exception:
            QMessageBox.warning(self, 'خطأ', 'تعذر تحديد معرف العميل')
            return
        self._edit_customer(cid)

    def save_customer(self):
        name = self.customer_name_input.text().strip()
        phone = self.customer_phone_input.text().strip()
        email = self.customer_email_input.text().strip()
        notes = self.customer_notes_input.text().strip()
        if not name:
            QMessageBox.warning(self, 'تنبيه', 'اسم العميل مطلوب')
            return
        try:
            if self._editing_customer_id:
                self.db.update_customer(self._editing_customer_id, name, phone, email, notes)
                QMessageBox.information(self, 'نجاح', 'تم تحديث بيانات العميل')
            else:
                self.db.create_customer(name, phone, email, notes)
                QMessageBox.information(self, 'نجاح', 'تم إضافة العميل')
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', str(e))
            return
        self._clear_customer_form()
        self.load_customers()
        self.refresh_customer_combo()

    def delete_customer(self, customer_id: int = None):
        if not customer_id:
            # try selected row
            sel = self.customers_table.selectedIndexes()
            if not sel:
                QMessageBox.warning(self, 'اختيار', 'يرجى تحديد صف للحذف')
                return
            row = sel[0].row()
            customer_id = int(self.customers_table.item(row, 0).text())
        reply = QMessageBox.question(self, 'تأكيد الحذف', 'هل أنت متأكد من حذف هذا العميل؟', QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply != QMessageBox.Yes:
            return
        try:
            self.db.delete_customer(customer_id)
            QMessageBox.information(self, 'تم الحذف', 'تم حذف العميل بنجاح')
            self.load_customers()
            self.refresh_customer_combo()
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', str(e))

    def load_suppliers(self):
        try:
            rows = self.db.list_suppliers()
        except Exception:
            rows = []
        self._all_suppliers = rows
        query = (getattr(self, 'supplier_search_input', None).text().strip().lower()) if hasattr(self, 'supplier_search_input') else ''
        filtered = [r for r in rows if not query or query in (r.get('company_name') or '').lower() or query in (r.get('contact_person') or '').lower()]
        self.suppliers_table.setRowCount(len(filtered))
        for i, r in enumerate(filtered):
            self.suppliers_table.setItem(i, 0, QTableWidgetItem(str(r.get('id'))))
            self.suppliers_table.setItem(i, 1, QTableWidgetItem(r.get('company_name') or '-'))
            self.suppliers_table.setItem(i, 2, QTableWidgetItem(r.get('contact_person') or '-'))
            self.suppliers_table.setItem(i, 3, QTableWidgetItem(r.get('phone') or '-'))
            self.suppliers_table.setItem(i, 4, QTableWidgetItem(r.get('address') or '-'))
            self.suppliers_table.setItem(i, 5, QTableWidgetItem(r.get('category_supplied') or '-'))
            # actions
            btns = QWidget()
            hb = QHBoxLayout(btns)
            hb.setContentsMargins(0,0,0,0)
            edit = QPushButton('تعديل')
            edit.setProperty('variant','primary')
            edit.clicked.connect(lambda _, sid=r.get('id'): self._edit_supplier(sid))
            delete = QPushButton('حذف')
            delete.setProperty('variant','danger')
            delete.clicked.connect(lambda _, sid=r.get('id'): self.delete_supplier(sid))
            hb.addWidget(edit)
            hb.addWidget(delete)
            self.suppliers_table.setCellWidget(i, 6, btns)
        self.suppliers_table.resizeColumnsToContents()

    def _filter_suppliers_table(self, text: str = ''):
        self.load_suppliers()

    def _clear_supplier_form(self):
        self.supplier_company_input.clear()
        self.supplier_contact_input.clear()
        self.supplier_phone_input.clear()
        self.supplier_address_input.clear()
        self.supplier_category_input.clear()
        self._editing_supplier_id = None
        self.supplier_save_btn.setText('حفظ المورد')

    def _edit_supplier(self, supplier_id: int):
        sup = next((s for s in getattr(self, '_all_suppliers', []) if s.get('id') == supplier_id), None)
        if not sup:
            QMessageBox.warning(self, 'خطأ', 'المورد غير موجود')
            return
        self._editing_supplier_id = supplier_id
        self.supplier_company_input.setText(sup.get('company_name') or '')
        self.supplier_contact_input.setText(sup.get('contact_person') or '')
        self.supplier_phone_input.setText(sup.get('phone') or '')
        self.supplier_address_input.setText(sup.get('address') or '')
        self.supplier_category_input.setText(sup.get('category_supplied') or '')
        self.supplier_save_btn.setText('تحديث')

    def _populate_supplier_for_edit(self):
        sel = getattr(self, 'suppliers_table').selectedIndexes()
        if not sel:
            QMessageBox.warning(self, 'اختيار', 'يرجى تحديد صف للتعديل')
            return
        row = sel[0].row()
        try:
            sid = int(self.suppliers_table.item(row, 0).text())
        except Exception:
            QMessageBox.warning(self, 'خطأ', 'تعذر تحديد المعرف')
            return
        self._edit_supplier(sid)

    def save_supplier(self):
        name = self.supplier_company_input.text().strip()
        contact = self.supplier_contact_input.text().strip()
        phone = self.supplier_phone_input.text().strip()
        address = self.supplier_address_input.text().strip()
        category = self.supplier_category_input.text().strip()
        if not name:
            QMessageBox.warning(self, 'تنبيه', 'اسم المورد مطلوب')
            return
        try:
            if self._editing_supplier_id:
                self.db.update_supplier(self._editing_supplier_id, name, contact, phone, address, category)
                QMessageBox.information(self, 'نجاح', 'تم تحديث بيانات المورد')
            else:
                self.db.create_supplier(name, contact, phone, address, category)
                QMessageBox.information(self, 'نجاح', 'تم إضافة المورد')
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', str(e))
            return
        self._clear_supplier_form()
        self.load_suppliers()

    def delete_supplier(self, supplier_id: int = None):
        if not supplier_id:
            sel = self.suppliers_table.selectedIndexes()
            if not sel:
                QMessageBox.warning(self, 'اختيار', 'يرجى تحديد صف للحذف')
                return
            row = sel[0].row()
            supplier_id = int(self.suppliers_table.item(row, 0).text())
        reply = QMessageBox.question(self, 'تأكيد الحذف', 'هل أنت متأكد من حذف هذا المورد؟', QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply != QMessageBox.Yes:
            return
        try:
            self.db.delete_supplier(supplier_id)
            QMessageBox.information(self, 'تم الحذف', 'تم حذف المورد بنجاح')
            self.load_suppliers()
        except Exception as e:
            QMessageBox.critical(self, 'خطأ', str(e))

    def refresh_customer_combo(self):
        try:
            self.customer_combo.clear()
        except Exception:
            return
        # default cash/no-customer option
        self.customer_combo.addItem('نقدي', -1)
        try:
            rows = self.db.list_customers()
            for c in rows:
                display = f"{c.get('name')} ({c.get('phone') or '-'})"
                self.customer_combo.addItem(display, c.get('id'))
        except Exception:
            pass

    def load_sales_report(self):
        start_date = self.sales_start_date.date().toString("yyyy-MM-dd")
        end_date = self.sales_end_date.date().toString("yyyy-MM-dd")

        rows = self.db.get_sales_report(start_date, end_date)
        self.sales_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.sales_table.setItem(i, 0, QTableWidgetItem(r["invoice_no"]))
            self.sales_table.setItem(i, 1, QTableWidgetItem(r["created_at"]))
            self.sales_table.setItem(i, 2, QTableWidgetItem(f"{r['total']:.2f}"))
            self.sales_table.setItem(i, 3, QTableWidgetItem(f"{r['paid']:.2f}"))
            self.sales_table.setItem(i, 4, QTableWidgetItem(f"{r['change_amount']:.2f}"))
            self.sales_table.setItem(i, 5, QTableWidgetItem(r.get("username") or "-"))
        self.sales_table.resizeColumnsToContents()

    def load_expiry_report(self):
        rows = self.db.get_expiry_report(days=30)
        self.expiry_table.setRowCount(len(rows))

        for i, r in enumerate(rows):
            self.expiry_table.setItem(i, 0, QTableWidgetItem(r["barcode"]))
            self.expiry_table.setItem(i, 1, QTableWidgetItem(r["name"]))
            self.expiry_table.setItem(i, 2, QTableWidgetItem(str(r["stock_qty"])))
            self.expiry_table.setItem(i, 3, QTableWidgetItem(r["expiry_date"] or "-"))
            # Status cell: show colored badge
            status_text = r.get("expiry_status", "-")
            status_lbl = QLabel(status_text)
            if status_text == "NEAR_EXPIRY":
                status_lbl.setObjectName("statusBadgeYellow")
            elif status_text == "EXPIRED":
                status_lbl.setObjectName("statusBadgeRed")
            else:
                status_lbl.setObjectName("statusBadgeGreen")
            status_lbl.setAlignment(Qt.AlignCenter)
            self.expiry_table.setItem(i, 0, QTableWidgetItem(r["barcode"]))
            self.expiry_table.setItem(i, 1, QTableWidgetItem(r["name"]))
            self.expiry_table.setItem(i, 2, QTableWidgetItem(str(r["stock_qty"])))
            self.expiry_table.setItem(i, 3, QTableWidgetItem(r["expiry_date"] or "-"))
            self.expiry_table.setCellWidget(i, 4, status_lbl)

        self.expiry_table.resizeColumnsToContents()

    def load_stock_report(self):
        # Load all products and compute status based on stock and expiry
        try:
            products = self.db.list_products()
        except Exception:
            products = []

        self.expiry_table.setRowCount(len(products))
        today = date.today()
        for i, p in enumerate(products):
            barcode = p.get('barcode') or ''
            name = p.get('name') or ''
            stock_qty = float(p.get('stock_qty') or 0)
            expiry = p.get('expiry_date') or None

            # determine status
            status_text = 'سليم'
            bg_color = '#ffffff'
            status_badge = 'OK'
            try:
                if expiry:
                    exp_date = datetime.strptime(expiry, '%Y-%m-%d').date()
                    if exp_date < today or stock_qty <= 0:
                        status_text = 'نفد / منتهي'
                        bg_color = '#fef2f2'
                        status_badge = 'نفد / منتهي'
                    elif (exp_date - today).days <= 7 or stock_qty <= 5:
                        status_text = 'قريب الانتهاء / مخزون منخفض'
                        bg_color = '#fffbeb'
                        status_badge = 'قريب الانتهاء'
                    else:
                        status_text = 'سليم'
                        bg_color = '#ffffff'
                        status_badge = 'سليم'
                else:
                    if stock_qty <= 0:
                        status_text = 'نفد / منتهي'
                        bg_color = '#fef2f2'
                        status_badge = 'نفد / منتهي'
                    elif stock_qty <= 5:
                        status_text = 'قليل المخزون'
                        bg_color = '#fffbeb'
                        status_badge = 'قليل'
                    else:
                        status_text = 'سليم'
                        bg_color = '#ffffff'
                        status_badge = 'سليم'
            except Exception:
                status_text = 'سليم'
                bg_color = '#ffffff'
                status_badge = 'سليم'

            items = [
                QTableWidgetItem(barcode),
                QTableWidgetItem(name),
                QTableWidgetItem(str(int(stock_qty)) if stock_qty.is_integer() else str(stock_qty)),
                QTableWidgetItem(expiry or '-'),
                QTableWidgetItem(status_text),
            ]
            for col, it in enumerate(items):
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                self.expiry_table.setItem(i, col, it)
            tone = {"#fef2f2": "red", "#fffbeb": "yellow"}.get(bg_color, "success")
            items[4].setText("")
            pill = QLabel(i18n.tr(status_text))
            pill.setObjectName("pill")
            pill.setProperty("tone", tone)
            pill_holder = QWidget()
            pill_layout = QHBoxLayout(pill_holder)
            pill_layout.setContentsMargins(6, 0, 6, 0)
            pill.setFixedHeight(22)
            pill_layout.addWidget(pill, 0, Qt.AlignVCenter)
            pill_layout.addStretch()
            self.expiry_table.setCellWidget(i, 4, pill_holder)

        self.expiry_table.resizeColumnsToContents()

    def load_login_logs(self):
        rows = self.db.get_login_history(500)
        self.login_table.setRowCount(len(rows))

        role_map = {
            "Owner": "المالك",
            "Admin": "المدير",
            "Saler": "البائع",
            "UNKNOWN": "غير معروف",
        }

        for i, r in enumerate(rows):
            self.login_table.setItem(i, 0, QTableWidgetItem(str(r.get('id'))))
            self.login_table.setItem(i, 1, QTableWidgetItem(r.get('username') or '-'))
            self.login_table.setItem(i, 2, QTableWidgetItem(role_map.get(r.get('role'), r.get('role'))))
            self.login_table.setItem(i, 3, QTableWidgetItem(r.get('login_at') or '-'))
            self.login_table.setItem(i, 4, QTableWidgetItem(r.get('logout_at') or '-'))

            status = r.get('status') or ''
            status_text = 'ناجح' if status == 'SUCCESS' else 'فشل' if status == 'FAILED' else status
            status_lbl = QLabel(status_text)
            if status_text == 'ناجح':
                status_lbl.setStyleSheet('background:#dcfce7; color:#166534; padding:4px; border-radius:6px;')
            else:
                status_lbl.setStyleSheet('background:#fee2e2; color:#991b1b; padding:4px; border-radius:6px;')
            status_lbl.setAlignment(Qt.AlignCenter)
            self.login_table.setCellWidget(i, 5, status_lbl)

        self.login_table.resizeColumnsToContents()

    def load_sales_analytics_report(self):
        # Date range
        start = self.sales_start_date.date().toString('yyyy-MM-dd')
        end = self.sales_end_date.date().toString('yyyy-MM-dd')

        # Load sales rows
        rows = self.db.get_sales_report(start, end)
        self.sales_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.sales_table.setItem(i, 0, QTableWidgetItem(r.get('invoice_no')))
            self.sales_table.setItem(i, 1, QTableWidgetItem(r.get('created_at')))
            self.sales_table.setItem(i, 2, QTableWidgetItem(f"{r.get('total',0):.2f} ج.س"))
            self.sales_table.setItem(i, 3, QTableWidgetItem(r.get('username') or '-'))
        self.sales_table.resizeColumnsToContents()

        # Analytics: total revenue
        with self.db._connect() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT COALESCE(SUM(total),0) AS s FROM Invoices WHERE DATE(created_at) BETWEEN DATE(?) AND DATE(?)",
                (start, end),
            )
            total = cur.fetchone()[0] or 0.0

            # most/least sold items
            cur.execute(
                """
                SELECT p.name, SUM(ii.qty) as qty_sold
                FROM Invoice_Items ii
                JOIN Products p ON p.id = ii.product_id
                JOIN Invoices i ON i.id = ii.invoice_id
                WHERE DATE(i.created_at) BETWEEN DATE(?) AND DATE(?)
                GROUP BY p.id
                ORDER BY qty_sold DESC
                """,
                (start, end),
            )
            sold = cur.fetchall()

        self.total_revenue_lbl.setText(f"{total:.2f} ج.س")
        if sold:
            top = sold[0]
            self.most_sold_lbl.setText(f"{top[0]} — {int(top[1])}")
            bottom = sold[-1]
            self.least_sold_lbl.setText(f"{bottom[0]} — {int(bottom[1])}")
        else:
            self.most_sold_lbl.setText("-")
            self.least_sold_lbl.setText("-")

    def refresh_reports(self):
        # refresh all report sections
        self.load_stock_report()
        self.load_login_logs()
        # default sales analytics to last 7 days
        self.sales_start_date.setDate(QDate.currentDate().addDays(-7))
        self.sales_end_date.setDate(QDate.currentDate())
        self.load_sales_analytics_report()

    def closeEvent(self, event):
        if self.login_history_id:
            self.db.log_logout(self.login_history_id)
        super().closeEvent(event)
