"""Inventory management screen."""

from decimal import Decimal, InvalidOperation
from typing import Callable, Iterable, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class InventoryScreen(QWidget):
    """View and maintain products in the inventory."""

    def __init__(
        self,
        product_loader: Optional[Callable[[], Iterable[dict]]] = None,
        product_save: Optional[Callable[[dict], object]] = None,
        product_delete: Optional[Callable[[str], object]] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.product_loader = product_loader
        self.product_save = product_save
        self.product_delete = product_delete
        self.products: list[dict] = []

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        title = QLabel("Inventory")
        title.setObjectName("screenTitle")
        root.addWidget(title)

        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search name or barcode...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self.filter_products)

        self.new_button = QPushButton("Add product")
        self.new_button.setObjectName("primaryButton")
        self.new_button.clicked.connect(self.open_new_product)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh)

        toolbar.addWidget(self.search_input, 1)
        toolbar.addWidget(self.new_button)
        toolbar.addWidget(self.refresh_button)
        root.addLayout(toolbar)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Name", "Barcode", "Price", "Stock", "Status"]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        root.addWidget(self.table, 1)

        actions = QHBoxLayout()
        self.edit_button = QPushButton("Edit selected")
        self.edit_button.clicked.connect(self.edit_selected)
        self.delete_button = QPushButton("Delete selected")
        self.delete_button.clicked.connect(self.delete_selected)
        actions.addWidget(self.edit_button)
        actions.addWidget(self.delete_button)
        actions.addStretch()
        root.addLayout(actions)

    def refresh(self) -> None:
        if self.product_loader is not None:
            try:
                loaded = list(self.product_loader())
            except Exception as exc:
                QMessageBox.critical(self, "Inventory error", str(exc))
                return
        else:
            loaded = [
                {"name": "Coffee", "barcode": "1001", "price": "3.50", "stock": 50},
                {"name": "Sandwich", "barcode": "1002", "price": "5.25", "stock": 30},
                {"name": "Bottle Water", "barcode": "1003", "price": "1.25", "stock": 3},
            ]

        self.products = loaded
        self.filter_products()

    def filter_products(self) -> None:
        query = self.search_input.text().strip().lower()
        visible = [
            product
            for product in self.products
            if query in str(product.get("name", "")).lower()
            or query in str(product.get("barcode", "")).lower()
        ]
        self.populate_table(visible)

    def populate_table(self, products: Iterable[dict]) -> None:
        products = list(products)
        self.table.setRowCount(len(products))

        for row, product in enumerate(products):
            name = str(product.get("name", ""))
            barcode = str(product.get("barcode", ""))
            price = self._money(product.get("price", 0))
            stock = self._stock(product)
            status = "Low stock" if stock <= 5 else "In stock"

            values = [name, barcode, price, str(stock), status]
            for column, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if column in (2, 3):
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if column == 4 and status == "Low stock":
                    cell.setForeground(Qt.red)
                self.table.setItem(row, column, cell)

        self.table.resizeColumnsToContents()
        self.table.horizontalHeader().setStretchLastSection(True)

    def open_new_product(self) -> None:
        self._open_product_dialog()

    def edit_selected(self) -> None:
        product = self._selected_product()
        if product is not None:
            self._open_product_dialog(product)

    def _selected_product(self) -> Optional[dict]:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select a product", "Select a product in the table first.")
            return None

        barcode_item = self.table.item(row, 1)
        if barcode_item is None:
            return None
        barcode = barcode_item.text()
        for product in self.products:
            if str(product.get("barcode", "")) == barcode:
                return product
        return None

    def _open_product_dialog(self, product: Optional[dict] = None) -> None:
        from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit product" if product else "Add product")
        dialog.setMinimumWidth(420)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        name_input = QLineEdit(str(product.get("name", "")) if product else "")
        barcode_input = QLineEdit(str(product.get("barcode", "")) if product else "")
        price_input = QLineEdit(str(product.get("price", "0.00")) if product else "")
        stock_input = QSpinBox()
        stock_input.setRange(0, 999999)
        stock_input.setValue(self._stock(product) if product else 0)

        form.addRow("Name:", name_input)
        form.addRow("Barcode:", barcode_input)
        form.addRow("Price:", price_input)
        form.addRow("Stock:", stock_input)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QDialog.Accepted:
            return

        name = name_input.text().strip()
        barcode = barcode_input.text().strip()
        if not name or not barcode:
            QMessageBox.warning(self, "Missing information", "Name and barcode are required.")
            return

        try:
            price = Decimal(price_input.text().strip())
            if price < 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            QMessageBox.warning(self, "Invalid price", "Enter a valid non-negative price.")
            return

        updated = {
            "name": name,
            "barcode": barcode,
            "price": price.quantize(Decimal("0.01")),
            "stock": stock_input.value(),
        }

        if self.product_save is not None:
            try:
                self.product_save(updated)
            except Exception as exc:
                QMessageBox.critical(self, "Save failed", str(exc))
                return
        else:
            if product is not None:
                old_barcode = str(product.get("barcode", ""))
                self.products = [
                    item for item in self.products if str(item.get("barcode", "")) != old_barcode
                ]
            self.products.append(updated)

        self.refresh()

    def delete_selected(self) -> None:
        product = self._selected_product()
        if product is None:
            return

        name = str(product.get("name", "this product"))
        answer = QMessageBox.question(
            self,
            "Delete product",
            f"Delete '{name}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        barcode = str(product.get("barcode", ""))
        if self.product_delete is not None:
            try:
                self.product_delete(barcode)
            except Exception as exc:
                QMessageBox.critical(self, "Delete failed", str(exc))
                return
        else:
            self.products = [
                item for item in self.products
                if str(item.get("barcode", "")) != barcode
            ]

        self.refresh()

    @staticmethod
    def _stock(product: Optional[dict]) -> int:
        if product is None:
            return 0
        try:
            return max(0, int(product.get("stock", 0)))
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _money(value: object) -> str:
        try:
            amount = Decimal(str(value)).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            amount = Decimal("0.00")
        return f"${amount:,.2f}"
