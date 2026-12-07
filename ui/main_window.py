"""Main window shell and sidebar navigation."""

from typing import Optional

from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ui.pos_screen import POSScreen


class MainWindow(QMainWindow):
    """Application shell for POS, inventory, and reports screens."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("NexPOS")
        self.resize(1280, 800)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.pos_screen = POSScreen()
        self.inventory_screen = self._create_inventory_screen()
        self.reports_screen = self._create_reports_screen()

        self.pos_index = self.stack.addWidget(self.pos_screen)
        self.inventory_index = self.stack.addWidget(self.inventory_screen)
        self.reports_index = self.stack.addWidget(self.reports_screen)

        self._build_sidebar()
        self._create_actions()

    def _build_sidebar(self) -> None:
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 18, 12, 18)
        sidebar_layout.setSpacing(8)

        brand = QLabel("NexPOS")
        brand.setObjectName("brand")
        sidebar_layout.addWidget(brand)

        self.pos_button = QPushButton("  Point of Sale")
        self.inventory_button = QPushButton("  Inventory")
        self.reports_button = QPushButton("  Reports")

        for button in (
            self.pos_button,
            self.inventory_button,
            self.reports_button,
        ):
            button.setCheckable(True)
            button.setObjectName("navButton")
            button.setMinimumHeight(46)
            sidebar_layout.addWidget(button)

        self.pos_button.setChecked(True)
        self.pos_button.clicked.connect(lambda: self.show_screen(self.pos_index))
        self.inventory_button.clicked.connect(lambda: self.show_screen(self.inventory_index))
        self.reports_button.clicked.connect(lambda: self.show_screen(self.reports_index))
        sidebar_layout.addStretch()

        status = QLabel("Offline")
        status.setObjectName("statusLabel")
        sidebar_layout.addWidget(status)

        # Put sidebar and the stacked widget side by side.
        container = QWidget()
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        container_layout.addWidget(sidebar)
        container_layout.addWidget(self.stack, 1)
        self.setCentralWidget(container)

    def _create_actions(self) -> None:
        pos_action = QAction("Point of Sale", self)
        pos_action.setShortcut("Ctrl+1")
        pos_action.triggered.connect(lambda: self.show_screen(self.pos_index))
        self.addAction(pos_action)

        inventory_action = QAction("Inventory", self)
        inventory_action.setShortcut("Ctrl+2")
        inventory_action.triggered.connect(lambda: self.show_screen(self.inventory_index))
        self.addAction(inventory_action)

        reports_action = QAction("Reports", self)
        reports_action.setShortcut("Ctrl+3")
        reports_action.triggered.connect(lambda: self.show_screen(self.reports_index))
        self.addAction(reports_action)

    def show_screen(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        self.pos_button.setChecked(index == self.pos_index)
        self.inventory_button.setChecked(index == self.inventory_index)
        self.reports_button.setChecked(index == self.reports_index)

    @staticmethod
    def _create_inventory_screen() -> QWidget:
        try:
            from ui.inventory_screen import InventoryScreen

            if isinstance(InventoryScreen, type):
                return InventoryScreen()
        except (ImportError, AttributeError, TypeError):
            pass

        placeholder = QWidget()
        layout = QVBoxLayout(placeholder)
        label = QLabel("Inventory")
        label.setObjectName("screenTitle")
        layout.addWidget(label)
        layout.addWidget(QLabel("Inventory management is ready to be implemented."))
        layout.addStretch()
        return placeholder

    @staticmethod
    def _create_reports_screen() -> QWidget:
        try:
            from ui.reports_screen import ReportsScreen

            if isinstance(ReportsScreen, type):
                return ReportsScreen()
        except (ImportError, AttributeError, TypeError):
            pass

        placeholder = QWidget()
        layout = QVBoxLayout(placeholder)
        label = QLabel("Reports")
        label.setObjectName("screenTitle")
        layout.addWidget(label)
        layout.addWidget(QLabel("Sales reports are ready to be implemented."))
        layout.addStretch()
        return placeholder
