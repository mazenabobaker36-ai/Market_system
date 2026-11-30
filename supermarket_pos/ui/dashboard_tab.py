"""Admin dashboard, laid out like the FreshMart POS dashboard.

Header with date and quick buttons, a grid of metric cards, a weekly sales chart next
to the stock status, recent invoices next to the best sellers, then recent activity
next to quick actions. Attribute names used by MainWindow for navigation are kept.
"""
from datetime import datetime, timedelta

from PyQt5.QtCore import QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter, QPainterPath
from PyQt5.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ui import theme
from utils import i18n, icons

CURRENCY = "ج.م"

_DAYS_AR = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
_DAYS_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
              "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]

# Accent colours for the metric cards (FreshMart chart palette).
_ACCENT = {
    "green": (34, 197, 94),
    "blue": (59, 130, 246),
    "orange": (245, 158, 11),
    "purple": (139, 92, 246),
    "cyan": (6, 182, 212),
    "lime": (132, 204, 22),
    "red": (239, 68, 68),
}


def money(value) -> str:
    unit = "EGP" if i18n.is_en() else CURRENCY
    try:
        return f"{float(value):,.2f} {unit}"
    except (TypeError, ValueError):
        return f"0.00 {unit}"


class ClickableStatCard(QFrame):
    clicked = pyqtSignal()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class SalesBarChart(QWidget):
    """Seven-day sales bars, painted with the current theme's primary colour."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._data = []
        self.setMinimumHeight(220)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_data(self, rows):
        self._data = rows or []
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = self.rect().adjusted(8, 12, -8, -28)
        muted = QColor(theme.color("muted"))
        primary = QColor(theme.color("primary"))
        grid = QColor(muted)
        grid.setAlpha(45)

        values = [float(r.get("total") or 0) for r in self._data]
        top = max(values) if values and max(values) > 0 else 1.0

        # Horizontal guide lines
        p.setPen(grid)
        for i in range(4):
            y = rect.top() + rect.height() * i / 3
            p.drawLine(int(rect.left()), int(y), int(rect.right()), int(y))

        if not self._data:
            p.end()
            return

        n = len(self._data)
        slot = rect.width() / n
        bar_w = min(42.0, slot * 0.55)
        rtl = self.layoutDirection() == Qt.RightToLeft
        label_font = QFont(self.font())
        label_font.setPointSizeF(max(7.5, self.font().pointSizeF() - 1.5))
        value_font = QFont(label_font)
        value_font.setBold(True)

        for i, row in enumerate(self._data):
            idx = n - 1 - i if rtl else i
            cx = rect.left() + slot * idx + slot / 2
            h = (values[i] / top) * (rect.height() - 18) if top else 0
            bar = QRectF(cx - bar_w / 2, rect.bottom() - h, bar_w, max(h, 2))
            colour = QColor(primary)
            if i != n - 1:
                colour.setAlpha(150)
            path = QPainterPath()
            path.addRoundedRect(bar, 6, 6)
            p.fillPath(path, colour)

            if values[i] > 0:
                p.setFont(value_font)
                p.setPen(QColor(theme.color("text")))
                p.drawText(QRectF(cx - slot / 2, bar.top() - 18, slot, 16), Qt.AlignCenter, f"{values[i]:,.0f}")

            try:
                day = datetime.strptime(row.get("day", ""), "%Y-%m-%d")
                name = (_DAYS_EN if i18n.is_en() else _DAYS_AR)[day.weekday()]
            except ValueError:
                name = ""
            if i == n - 1:
                name = "Today" if i18n.is_en() else "اليوم"
            p.setFont(label_font)
            p.setPen(muted)
            p.drawText(QRectF(cx - slot / 2, rect.bottom() + 6, slot, 18), Qt.AlignCenter, name)
        p.end()


class DashboardTab(QWidget):
    def __init__(self, db, store_name="سوبرماركت الخير"):
        super().__init__()
        self.db = db
        self.store_name = store_name
        self._build_ui()
        self.refresh()

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------
    def _build_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        body = QWidget()
        body.setObjectName("dashboardBody")
        root = QVBoxLayout(body)
        root.setContentsMargins(4, 4, 4, 16)
        root.setSpacing(16)

        # ---- Header
        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        self.store_header_label = QLabel("لوحة التحكم")
        self.store_header_label.setObjectName("dashTitle")
        self.date_label = QLabel()
        self.date_label.setObjectName("dashSubtitle")
        title_col.addWidget(self.store_header_label)
        title_col.addWidget(self.date_label)
        header.addLayout(title_col)
        header.addStretch()

        refresh_btn = QPushButton("تحديث")
        refresh_btn.setProperty("variant", "ghost")
        refresh_btn.setIcon(icons.icon("refresh", "#64748b", 16))
        refresh_btn.clicked.connect(self.refresh)
        self.new_sale_btn = QPushButton("عملية بيع جديدة")
        self.new_sale_btn.setProperty("variant", "primary")
        self.new_sale_btn.setIcon(icons.icon("cart", "#ffffff", 16))
        header.addWidget(refresh_btn)
        header.addWidget(self.new_sale_btn)
        root.addLayout(header)

        # ---- Metric cards
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)
        c_sales, self.sales_value, self.sales_sub = self._metric("مبيعات اليوم", "trending_up", "green")
        c_orders, self.orders_value, self.orders_sub = self._metric("فواتير اليوم", "bag", "blue")
        c_month, self.month_value, self.month_sub = self._metric("مبيعات الشهر", "chart", "purple")
        c_inv, self.inventory_value, self.inventory_sub = self._metric("قيمة المخزون", "package", "cyan")
        c_products, self.products_value, self.products_sub = self._metric("إجمالي المنتجات", "grid", "lime")
        c_low, self.low_stock_value, self.low_sub = self._metric("نقص المخزون", "alert", "orange")
        c_out, self.invoices_value, self.out_sub = self._metric("نفد / منتهي الصلاحية", "x_circle", "red")
        c_customers, self.customers_value, self.customers_sub = self._metric("العملاء", "users", "blue")

        self.card_total_products = c_products
        self.card_low_stock = c_low
        self.card_out_of_stock = c_out
        for card in (c_products, c_low, c_out):
            card.setCursor(Qt.PointingHandCursor)
            card.setProperty("clickable", True)
        c_low.setToolTip("اضغط لعرض المنتجات التي تحتاج إلى إجراء")
        c_out.setToolTip("اضغط لعرض المنتجات التي تحتاج إلى إجراء")

        for i, card in enumerate((c_sales, c_orders, c_month, c_inv, c_products, c_low, c_out, c_customers)):
            grid.addWidget(card, i // 4, i % 4)
        for col in range(4):
            grid.setColumnStretch(col, 1)
        root.addLayout(grid)

        # ---- Weekly sales + stock status
        row2 = QHBoxLayout()
        row2.setSpacing(14)
        chart_card, chart_body = self._card("مبيعات الأسبوع", "إجمالي المبيعات لآخر 7 أيام")
        self.sales_chart = SalesBarChart()
        chart_body.addWidget(self.sales_chart)

        stock_card, stock_body = self._card("حالة المخزون", "عدد المنتجات حسب الحالة")
        self.inv_in_stock = QLabel("0")
        self.inv_low_stock = QLabel("0")
        self.inv_expired = QLabel("0")
        self._stock_bars = {}
        for key, label, value_label, tone in (
            ("ok", "متوفر", self.inv_in_stock, "green"),
            ("low", "منخفض", self.inv_low_stock, "orange"),
            ("out", "نفد / منتهي", self.inv_expired, "red"),
        ):
            line = QHBoxLayout()
            dot = QLabel()
            dot.setFixedSize(10, 10)
            r, g, b = _ACCENT[tone]
            dot.setStyleSheet(f"background: rgb({r},{g},{b}); border-radius: 3px;")
            name = QLabel(label)
            name.setObjectName("dashMuted")
            value_label.setObjectName("dashStrong")
            line.addWidget(dot)
            line.addWidget(name)
            line.addStretch()
            line.addWidget(value_label)
            stock_body.addLayout(line)
            bar = QProgressBar()
            bar.setObjectName("stockBar")
            bar.setProperty("tone", tone)
            bar.setTextVisible(False)
            bar.setFixedHeight(8)
            bar.setRange(0, 100)
            stock_body.addWidget(bar)
            stock_body.addSpacing(6)
            self._stock_bars[key] = bar
        stock_body.addStretch()
        self.inventory_hint = QLabel("")
        self.inventory_hint.setObjectName("dashMuted")
        stock_body.addWidget(self.inventory_hint)

        row2.addWidget(chart_card, 2)
        row2.addWidget(stock_card, 1)
        root.addLayout(row2)

        # ---- Recent invoices + best sellers
        row3 = QHBoxLayout()
        row3.setSpacing(14)
        sales_card, sales_body = self._card("أحدث المبيعات", None)
        self.view_sales_btn = QPushButton("عرض الكل")
        self.view_sales_btn.setObjectName("dashLinkBtn")
        self.view_sales_btn.setCursor(Qt.PointingHandCursor)
        sales_card.header.addWidget(self.view_sales_btn)

        self.recent_sales_table = QTableWidget(0, 4)
        self.recent_sales_table.setObjectName("dashTable")
        self.recent_sales_table.setHorizontalHeaderLabels(["رقم الفاتورة", "الكاشير", "الوقت", "الإجمالي"])
        self.recent_sales_table.verticalHeader().setVisible(False)
        self.recent_sales_table.verticalHeader().setDefaultSectionSize(40)
        self.recent_sales_table.setShowGrid(False)
        self.recent_sales_table.setFrameShape(QFrame.NoFrame)
        self.recent_sales_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.recent_sales_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.recent_sales_table.setFocusPolicy(Qt.NoFocus)
        self.recent_sales_table.setMinimumHeight(260)
        hh = self.recent_sales_table.horizontalHeader()
        hh.setHighlightSections(False)
        hh.setSectionResizeMode(QHeaderView.Stretch)
        sales_body.addWidget(self.recent_sales_table)

        top_card, top_body = self._card("الأكثر مبيعاً", "آخر 30 يوماً")
        self.top_products_layout = QVBoxLayout()
        self.top_products_layout.setSpacing(10)
        top_body.addLayout(self.top_products_layout)
        top_body.addStretch()

        row3.addWidget(sales_card, 2)
        row3.addWidget(top_card, 1)
        root.addLayout(row3)

        # ---- Activity + quick actions
        row4 = QHBoxLayout()
        row4.setSpacing(14)
        act_card, act_body = self._card("سجل النشاط الأخير", None)
        self.view_all_btn = QPushButton("عرض الكل")
        self.view_all_btn.setObjectName("dashLinkBtn")
        self.view_all_btn.setCursor(Qt.PointingHandCursor)
        act_card.header.addWidget(self.view_all_btn)
        self.activity_list_layout = QVBoxLayout()
        self.activity_list_layout.setSpacing(4)
        act_body.addLayout(self.activity_list_layout)
        act_body.addStretch()

        quick_card, quick_body = self._card("إجراءات سريعة", None)
        self.shortcut_labels = {}
        self.shortcut_cards = {}
        for key, label, icon_name, tone in (
            ("Stock IN Today", "المخزون والمنتجات", "package", "blue"),
            ("Categories", "الأقسام والفئات", "tag", "orange"),
            ("Customers", "العملاء", "users", "green"),
            ("Suppliers", "الموردون", "truck", "purple"),
        ):
            btn, count = self._quick_action(label, icon_name, tone)
            self.shortcut_cards[key] = btn
            self.shortcut_labels[key] = count
            quick_body.addWidget(btn)
        quick_body.addStretch()

        row4.addWidget(act_card, 2)
        row4.addWidget(quick_card, 1)
        root.addLayout(row4)
        root.addStretch()

        scroll.setWidget(body)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    # ------------------------------------------------------------------
    # Builders
    # ------------------------------------------------------------------
    def _metric(self, title, icon_name, tone):
        card = ClickableStatCard()
        card.setObjectName("metricCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(10)

        top = QHBoxLayout()
        text_col = QVBoxLayout()
        text_col.setSpacing(4)
        title_lbl = QLabel(title)
        title_lbl.setObjectName("metricTitle")
        value_lbl = QLabel("0")
        value_lbl.setObjectName("metricValue")
        text_col.addWidget(title_lbl)
        text_col.addWidget(value_lbl)
        top.addLayout(text_col, 1)

        r, g, b = _ACCENT[tone]
        icon_box = QLabel()
        icon_box.setFixedSize(44, 44)
        icon_box.setAlignment(Qt.AlignCenter)
        icon_box.setStyleSheet(f"background: rgba({r},{g},{b},0.12); border-radius: 12px;")
        icon_box.setPixmap(icons.pixmap(icon_name, f"#{r:02x}{g:02x}{b:02x}", 22))
        top.addWidget(icon_box, 0, Qt.AlignTop)
        lay.addLayout(top)

        sub_lbl = QLabel("")
        sub_lbl.setObjectName("metricSub")
        lay.addWidget(sub_lbl)
        return card, value_lbl, sub_lbl

    def _card(self, title, subtitle):
        card = QFrame()
        card.setObjectName("dashCard")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(10)
        header = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        t = QLabel(title)
        t.setObjectName("dashCardTitle")
        col.addWidget(t)
        if subtitle:
            s = QLabel(subtitle)
            s.setObjectName("dashMuted")
            col.addWidget(s)
        header.addLayout(col)
        header.addStretch()
        lay.addLayout(header)
        card.header = header
        return card, lay

    def _quick_action(self, label, icon_name, tone):
        btn = QPushButton()
        btn.setObjectName("quickAction")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumHeight(56)
        lay = QHBoxLayout(btn)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(10)
        r, g, b = _ACCENT[tone]
        icon_box = QLabel()
        icon_box.setFixedSize(34, 34)
        icon_box.setAlignment(Qt.AlignCenter)
        icon_box.setStyleSheet(f"background: rgba({r},{g},{b},0.12); border-radius: 9px;")
        icon_box.setPixmap(icons.pixmap(icon_name, f"#{r:02x}{g:02x}{b:02x}", 17))
        icon_box.setAttribute(Qt.WA_TransparentForMouseEvents)
        text = QLabel(label)
        text.setObjectName("quickActionText")
        text.setAttribute(Qt.WA_TransparentForMouseEvents)
        count = QLabel("0")
        count.setObjectName("pill")
        count.setAttribute(Qt.WA_TransparentForMouseEvents)
        lay.addWidget(icon_box)
        lay.addWidget(text)
        lay.addStretch()
        lay.addWidget(count)
        return btn, count

    def _activity_item(self, ok, text, time_txt):
        frame = QFrame()
        frame.setObjectName("activityItem")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(10)
        tone = "green" if ok else "red"
        r, g, b = _ACCENT[tone]
        icon_box = QLabel()
        icon_box.setFixedSize(30, 30)
        icon_box.setAlignment(Qt.AlignCenter)
        icon_box.setStyleSheet(f"background: rgba({r},{g},{b},0.12); border-radius: 15px;")
        icon_box.setPixmap(icons.pixmap("user" if ok else "shield", f"#{r:02x}{g:02x}{b:02x}", 15))
        txt = QLabel(text)
        txt.setObjectName("activityText")
        when = QLabel(time_txt)
        when.setObjectName("dashMuted")
        lay.addWidget(icon_box)
        lay.addWidget(txt, 1)
        lay.addWidget(when)
        return frame

    @staticmethod
    def _clear(layout):
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    @staticmethod
    def _trend_text(today, yesterday):
        if yesterday <= 0:
            return "" if today <= 0 else "▲ "
        change = (today - yesterday) / yesterday * 100
        arrow = "▲" if change >= 0 else "▼"
        return f"{arrow} {abs(change):.0f}% "

    # ------------------------------------------------------------------
    # Refresh / data
    # ------------------------------------------------------------------
    def refresh(self):
        now = datetime.now()
        if i18n.is_en():
            self.date_label.setText(f"{now.strftime('%A %d %B %Y')}  •  {self.store_name}")
        else:
            self.date_label.setText(
                f"{_DAYS_AR[now.weekday()]} {now.day} {_MONTHS_AR[now.month - 1]} {now.year}  •  {self.store_name}"
            )

        summary = self.db.get_dashboard_summary()
        week = self.db.get_daily_sales(7)
        today_sales = week[-1]["total"] if week else float(summary["sales_today"] or 0)
        yesterday_sales = week[-2]["total"] if len(week) > 1 else 0
        today_orders = int(summary.get("invoices_today") or 0)
        yesterday_orders = week[-2]["orders"] if len(week) > 1 else 0

        self.sales_value.setText(money(today_sales))
        self.sales_sub.setText(f"{self._trend_text(today_sales, yesterday_sales)}أمس: {money(yesterday_sales)}")
        self._tone(self.sales_sub, today_sales, yesterday_sales)
        self.orders_value.setText(str(today_orders))
        self.orders_sub.setText(f"{self._trend_text(today_orders, yesterday_orders)}أمس: {yesterday_orders}")
        self._tone(self.orders_sub, today_orders, yesterday_orders)

        month = self.db.get_sales_totals(now.strftime("%Y-%m-01"))
        self.month_value.setText(money(month["total"]))
        self.month_sub.setText(f"{month['orders']} {i18n.tr('فاتورة')}")
        self.sales_chart.set_data(week)

        all_products = self.db.list_products()
        try:
            available = self.db.get_available_products_count()
        except Exception:
            available = sum(1 for p in all_products if float(p.get("stock_qty") or 0) > 0)
        low = sum(1 for p in all_products if 0 < float(p.get("stock_qty") or 0) <= 5)
        out = sum(1 for p in all_products if float(p.get("stock_qty") or 0) <= 0)
        expiry_rows = self.db.get_expiry_report(days=60)
        expired = sum(1 for r in expiry_rows if r.get("expiry_status") == "EXPIRED")

        self.inventory_value.setText(money(self.db.get_inventory_value()))
        self.inventory_sub.setText(f"{available} {i18n.tr('منتج متوفر')}")
        self.products_value.setText(str(summary["products_count"]))
        self.products_sub.setText(f"{summary.get('categories_count', 0)} {i18n.tr('قسم')}")
        self.low_stock_value.setText(str(low))
        self.low_sub.setText("يحتاج إعادة طلب")
        self.invoices_value.setText(str(expired + out))
        self.out_sub.setText("مطلوب إجراء")
        self.customers_value.setText(str(summary.get("customers_count", 0)))
        self.customers_sub.setText("عميل مسجل")

        total_products = max(1, len(all_products))
        healthy = max(0, available - low)
        self.inv_in_stock.setText(str(healthy))
        self.inv_low_stock.setText(str(low))
        self.inv_expired.setText(str(expired + out))
        self._stock_bars["ok"].setValue(int(healthy * 100 / total_products))
        self._stock_bars["low"].setValue(int(low * 100 / total_products))
        self._stock_bars["out"].setValue(int(min(total_products, expired + out) * 100 / total_products))
        self.inventory_hint.setText(f"{len(all_products)} {i18n.tr('منتج في المخزون')}")

        # Recent invoices
        rows = self.db.get_sales_report("2000-01-01", "2999-12-31")[:7]
        self.recent_sales_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            inv = QTableWidgetItem(row.get("invoice_no", "-"))
            inv.setForeground(QColor(theme.color("primary")))
            f = inv.font()
            f.setBold(True)
            inv.setFont(f)
            self.recent_sales_table.setItem(i, 0, inv)
            self.recent_sales_table.setItem(i, 1, QTableWidgetItem(row.get("username") or "-"))
            created = str(row.get("created_at") or "")
            self.recent_sales_table.setItem(i, 2, QTableWidgetItem(created[5:16].replace("T", " ")))
            total = QTableWidgetItem(money(row.get("total", 0)))
            tf = total.font()
            tf.setBold(True)
            total.setFont(tf)
            self.recent_sales_table.setItem(i, 3, total)

        # Best sellers
        self._clear(self.top_products_layout)
        top = self.db.get_top_products(5, 30)
        if not top:
            empty = QLabel("لا توجد مبيعات بعد")
            empty.setObjectName("dashMuted")
            self.top_products_layout.addWidget(empty)
        for rank, item in enumerate(top, start=1):
            line = QHBoxLayout()
            line.setSpacing(10)
            badge = QLabel(str(rank))
            badge.setObjectName("rankBadge")
            badge.setFixedSize(28, 28)
            badge.setAlignment(Qt.AlignCenter)
            col = QVBoxLayout()
            col.setSpacing(0)
            name = QLabel(item.get("name") or "-")
            name.setObjectName("dashStrong")
            qty = float(item.get("qty") or 0)
            sold = QLabel(f"{qty:g} {i18n.tr('مباع')}")
            sold.setObjectName("dashMuted")
            col.addWidget(name)
            col.addWidget(sold)
            rev = QLabel(money(item.get("revenue") or 0))
            rev.setObjectName("dashStrong")
            line.addWidget(badge)
            line.addLayout(col, 1)
            line.addWidget(rev)
            holder = QWidget()
            holder.setLayout(line)
            self.top_products_layout.addWidget(holder)

        # Activity
        self._clear(self.activity_list_layout)
        for log in self.db.get_login_history(6):
            ok = log.get("status") == "SUCCESS"
            action = "سجل الدخول" if ok else "محاولة فاشلة"
            self.activity_list_layout.addWidget(
                self._activity_item(ok, f"{log.get('username', '-')} — {action}", str(log.get("login_at", "-"))[:16])
            )

        # Quick action counts
        try:
            self.shortcut_labels["Suppliers"].setText(str(len(self.db.list_suppliers())))
        except Exception:
            pass
        self.shortcut_labels["Customers"].setText(str(summary.get("customers_count", 0)))
        self.shortcut_labels["Categories"].setText(str(summary.get("categories_count", 0)))
        self.shortcut_labels["Stock IN Today"].setText(str(summary["products_count"]))

    @staticmethod
    def _tone(label, today, yesterday):
        tone = "" if yesterday <= 0 and today <= 0 else ("up" if today >= yesterday else "down")
        label.setProperty("trend", tone)
        label.style().unpolish(label)
        label.style().polish(label)
