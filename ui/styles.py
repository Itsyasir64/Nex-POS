"""Global application stylesheet."""


APP_STYLESHEET = """
* {
    font-family: "Segoe UI";
    font-size: 13px;
}

QMainWindow,
QWidget {
    background: #f4f6f8;
    color: #20242a;
}

QLabel#screenTitle {
    font-size: 26px;
    font-weight: 700;
    color: #172033;
    padding-bottom: 4px;
}

QLabel#fieldLabel {
    font-weight: 600;
    color: #4b5563;
}

QLabel#brand {
    color: white;
    font-size: 22px;
    font-weight: 700;
    padding: 4px 8px 18px 8px;
}

QLabel#statusLabel {
    color: #b9c3d1;
    font-size: 12px;
    padding: 8px;
}

QLabel#cardTitle {
    color: #374151;
    font-size: 16px;
    font-weight: 700;
}

QLabel#totalValue {
    color: #172033;
    font-size: 18px;
    font-weight: 700;
}

QWidget#sidebar {
    min-width: 210px;
    max-width: 210px;
    background: #172033;
}

QPushButton#navButton {
    text-align: left;
    border: none;
    border-radius: 7px;
    padding: 10px 12px;
    background: transparent;
    color: #d7deea;
}

QPushButton#navButton:hover {
    background: #26334a;
    color: white;
}

QPushButton#navButton:checked {
    background: #3973e6;
    color: white;
    font-weight: 700;
}

QPushButton {
    border: 1px solid #d5dae1;
    border-radius: 6px;
    background: white;
    color: #344054;
    padding: 8px 14px;
}

QPushButton:hover {
    background: #eef2f7;
}

QPushButton:pressed {
    background: #e2e7ee;
}

QPushButton:disabled {
    color: #98a2b3;
    background: #edf0f4;
}

QPushButton#primaryButton {
    border: none;
    background: #3973e6;
    color: white;
    font-weight: 700;
}

QPushButton#primaryButton:hover {
    background: #2f64cc;
}

QPushButton#checkoutButton {
    border: none;
    border-radius: 8px;
    background: #1f9d69;
    color: white;
    font-size: 16px;
    font-weight: 700;
}

QPushButton#checkoutButton:hover {
    background: #188557;
}

QLineEdit,
QSpinBox,
QDateEdit {
    border: 1px solid #ccd3dc;
    border-radius: 6px;
    background: white;
    color: #20242a;
    padding: 7px 10px;
    selection-background-color: #3973e6;
}

QLineEdit:focus,
QSpinBox:focus,
QDateEdit:focus {
    border: 2px solid #3973e6;
}

QWidget#card {
    border: 1px solid #dde2e8;
    border-radius: 10px;
    background: white;
}

QLabel#divider {
    background: #dde2e8;
}

QTableWidget {
    border: 1px solid #dde2e8;
    border-radius: 8px;
    background: white;
    alternate-background-color: #f8fafc;
    gridline-color: #e8ecf1;
    selection-background-color: #dce8ff;
    selection-color: #172033;
}

QTableWidget::item {
    padding: 6px;
}

QHeaderView::section {
    border: none;
    border-bottom: 1px solid #dde2e8;
    border-right: 1px solid #eef1f5;
    background: #f1f4f8;
    color: #4b5563;
    font-weight: 700;
    padding: 8px;
}

QScrollBar:vertical {
    border: none;
    background: #f4f6f8;
    width: 10px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #c6ccd5;
    border-radius: 5px;
    min-height: 24px;
}

QScrollBar:horizontal {
    border: none;
    background: #f4f6f8;
    height: 10px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background: #c6ccd5;
    border-radius: 5px;
    min-width: 24px;
}

QMenu {
    border: 1px solid #dde2e8;
    background: white;
    padding: 4px;
}

QMenu::item {
    border-radius: 4px;
    padding: 6px 18px;
}

QMenu::item:selected {
    background: #e8effd;
}

QMessageBox,
QDialog {
    background: white;
}
"""
