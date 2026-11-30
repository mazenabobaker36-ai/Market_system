from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from utils import icons
from utils.store_config import load_store_name


class LoginDialog(QDialog):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.user = None
        self.login_history_id = None
        self.setWindowTitle("تسجيل الدخول")
        self.setModal(True)
        self.setFixedWidth(480)
        self.setObjectName("loginDialog")
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(0)

        card = QFrame()
        card.setObjectName("loginCard")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(36, 36, 36, 32)
        cl.setSpacing(14)

        logo = QLabel()
        logo.setObjectName("loginLogo")
        logo.setFixedSize(56, 56)
        logo.setAlignment(Qt.AlignCenter)
        logo.setPixmap(icons.pixmap("cart", "#FFFFFF", 28))
        logo_row = QHBoxLayout()
        logo_row.addStretch()
        logo_row.addWidget(logo)
        logo_row.addStretch()

        brand = QLabel(load_store_name() or "نظام نقاط البيع")
        brand.setObjectName("loginTitle")
        brand.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("سجّل الدخول لبدء البيع")
        subtitle.setObjectName("loginSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("اسم المستخدم")

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("كلمة المرور")
        self.password_input.returnPressed.connect(self.handle_login)
        self.username_input.returnPressed.connect(self.password_input.setFocus)

        login_btn = QPushButton("تسجيل الدخول")
        login_btn.setProperty("variant", "primary")
        login_btn.setMinimumHeight(48)
        login_btn.setDefault(True)
        login_btn.clicked.connect(self.handle_login)

        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setProperty("variant", "ghost")
        cancel_btn.clicked.connect(self.reject)

        footnote = QLabel("يعمل بدون إنترنت — بياناتك محفوظة على هذا الجهاز")
        footnote.setObjectName("loginFootnote")
        footnote.setAlignment(Qt.AlignCenter)

        cl.addLayout(logo_row)
        cl.addWidget(brand)
        cl.addWidget(subtitle)
        cl.addSpacing(8)
        for label_text, field in (("اسم المستخدم", self.username_input), ("كلمة المرور", self.password_input)):
            lbl = QLabel(label_text)
            lbl.setObjectName("fieldLabel")
            cl.addWidget(lbl)
            cl.addWidget(field)
        cl.addSpacing(6)
        cl.addWidget(login_btn)
        cl.addWidget(cancel_btn)
        cl.addWidget(footnote)

        outer.addWidget(card)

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
