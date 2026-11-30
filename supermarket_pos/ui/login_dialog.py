from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath
from PyQt5.QtWidgets import (
    QCheckBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from ui import theme
from utils import icons
from utils.store_config import load_store_name


class BrandPanel(QFrame):
    """Dark brand panel of the sign-in screen (FreshMart style), tinted with the theme colour."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("loginBrand")
        self.setMinimumWidth(400)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        accent = QColor(theme.color("primary"))
        grad = QLinearGradient(0, 0, self.width(), self.height())
        grad.setColorAt(0.0, QColor("#0f172a"))
        grad.setColorAt(0.55, QColor("#0f172a").lighter(115))
        grad.setColorAt(1.0, accent.darker(260))
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 18, 18)
        p.fillPath(path, grad)
        ring = QColor(accent)
        ring.setAlpha(28)
        p.setPen(ring)
        p.setClipPath(path)
        cx, cy = self.width() / 2, self.height() / 2
        for i in range(6):
            r = 110 + i * 46
            p.drawEllipse(QRectF(cx - r, cy - r, 2 * r, 2 * r))
        p.end()
        super().paintEvent(event)


class LoginDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.user = None
        self.login_history_id = None
        self.setWindowTitle("تسجيل الدخول")
        self.setModal(True)
        self.setMinimumSize(920, 600)
        self.setObjectName("loginDialog")
        self._build_ui()

    def _build_ui(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(0)

        # ---- Brand side
        brand_panel = BrandPanel()
        bl = QVBoxLayout(brand_panel)
        bl.setContentsMargins(48, 48, 48, 48)
        bl.setSpacing(12)
        bl.addStretch()
        accent = QColor(theme.color("primary"))
        logo = QLabel()
        logo.setObjectName("loginBrandLogo")
        logo.setFixedSize(72, 72)
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet(
            f"background: rgba({accent.red()},{accent.green()},{accent.blue()},0.18);"
            f"border: 2px solid rgba({accent.red()},{accent.green()},{accent.blue()},0.35); border-radius: 20px;"
        )
        logo.setPixmap(icons.pixmap("cart", accent.lighter(140).name(), 36))
        logo_row = QHBoxLayout()
        logo_row.addStretch()
        logo_row.addWidget(logo)
        logo_row.addStretch()
        bl.addLayout(logo_row)
        bl.addSpacing(8)

        store = QLabel(load_store_name() or "نظام نقاط البيع")
        store.setObjectName("loginBrandTitle")
        store.setAlignment(Qt.AlignCenter)
        store.setWordWrap(True)
        bl.addWidget(store)
        tagline = QLabel("إدارة متجرك في مكان واحد: البيع والمخزون والفواتير والتقارير")
        tagline.setObjectName("loginBrandText")
        tagline.setAlignment(Qt.AlignCenter)
        tagline.setWordWrap(True)
        bl.addWidget(tagline)
        bl.addSpacing(18)

        features = QVBoxLayout()
        features.setSpacing(12)
        for text in (
            "بيع سريع بالباركود أو بلمسة واحدة",
            "متابعة المخزون والتنبيهات لحظياً",
            "فواتير وإيصالات مطبوعة",
            "تقارير مبيعات يومية وشهرية",
        ):
            row = QHBoxLayout()
            row.setSpacing(10)
            dot = QLabel()
            dot.setFixedSize(20, 20)
            dot.setAlignment(Qt.AlignCenter)
            dot.setStyleSheet(
                f"background: rgba({accent.red()},{accent.green()},{accent.blue()},0.22); border-radius: 10px;"
            )
            dot.setPixmap(icons.pixmap("check", accent.lighter(150).name(), 12))
            lbl = QLabel(text)
            lbl.setObjectName("loginBrandFeature")
            row.addWidget(dot)
            row.addWidget(lbl)
            row.addStretch()
            features.addLayout(row)
        feat_wrap = QHBoxLayout()
        feat_wrap.addStretch()
        feat_wrap.addLayout(features)
        feat_wrap.addStretch()
        bl.addLayout(feat_wrap)
        bl.addStretch()

        # ---- Form side
        form_side = QFrame()
        form_side.setObjectName("loginFormSide")
        form_side.setFixedWidth(440)
        fl = QVBoxLayout(form_side)
        fl.setContentsMargins(44, 40, 44, 32)
        fl.setSpacing(12)
        fl.addStretch()

        title = QLabel("مرحباً بعودتك")
        title.setObjectName("loginTitle")
        subtitle = QLabel("سجّل الدخول لبدء البيع")
        subtitle.setObjectName("loginSubtitle")
        fl.addWidget(title)
        fl.addWidget(subtitle)
        fl.addSpacing(14)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("اسم المستخدم")
        user_action = self.username_input.addAction(QIcon(), QLineEdit.LeadingPosition)
        user_action.setIcon(icons.icon("user", theme.color("muted"), 18))

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("كلمة المرور")
        lock_action = self.password_input.addAction(QIcon(), QLineEdit.LeadingPosition)
        lock_action.setIcon(icons.icon("shield", theme.color("muted"), 18))
        self.password_input.returnPressed.connect(self.handle_login)
        self.username_input.returnPressed.connect(self.password_input.setFocus)

        for label_text, field in (("اسم المستخدم", self.username_input), ("كلمة المرور", self.password_input)):
            lbl = QLabel(label_text)
            lbl.setObjectName("fieldLabel")
            fl.addWidget(lbl)
            fl.addWidget(field)
            fl.addSpacing(4)

        self.show_password = QCheckBox("إظهار كلمة المرور")
        self.show_password.setObjectName("loginShowPassword")
        self.show_password.toggled.connect(
            lambda on: self.password_input.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password)
        )
        fl.addWidget(self.show_password)
        fl.addSpacing(6)

        login_btn = QPushButton("تسجيل الدخول")
        login_btn.setProperty("variant", "primary")
        login_btn.setObjectName("loginButton")
        login_btn.setMinimumHeight(50)
        login_btn.setDefault(True)
        login_btn.clicked.connect(self.handle_login)

        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setProperty("variant", "ghost")
        cancel_btn.clicked.connect(self.reject)

        hint = QLabel("الكاشير يبدأ على شاشة البيع، والمدير على لوحة التحكم")
        hint.setObjectName("loginFootnote")
        hint.setWordWrap(True)
        footnote = QLabel("يعمل بدون إنترنت — بياناتك محفوظة على هذا الجهاز")
        footnote.setObjectName("loginFootnote")
        footnote.setWordWrap(True)

        fl.addWidget(login_btn)
        fl.addWidget(cancel_btn)
        fl.addSpacing(8)
        fl.addWidget(hint)
        fl.addStretch()
        fl.addWidget(footnote)

        outer.addWidget(brand_panel, 1)
        outer.addWidget(form_side)
        self.username_input.setFocus()

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم المستخدم وكلمة المرور")
            return

        user = self.db.validate_user(username, password)
        if not user:
            self.db.log_failed_login(username)
            QMessageBox.critical(self, "فشل", "بيانات الدخول غير صحيحة")
            return

        self.user = user
        self.login_history_id = self.db.log_login(user)
        self.accept()
