"""Point-of-sale screen with barcode input and checkout."""

from decimal import Decimal, ROUND_HALF_UP
from typing import Callable, Iterable, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class POSScreen(QWidget):
    """Sales screen containing the barcode entry, cart, and totals."""

    def __init__(
        self,
        product_lookup: Optional[Callable[[str], Optional[dict]]] = None,
        checkout_handler: Optional[Callable[[list[dict], Decimal], object]] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.product_lookup = product_lookup
        self.checkout_handler = checkout_handler
        self.cart: dict[str, dict] = {}

        self._build_ui()

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(18)

        left = QVBoxLayout()
        left.setSpacing(10)

        title = QLabel("Point of Sale")
        title.setObjectName("screenTitle")
        left.addWidget(title)

        barcode_row = QHBoxLayout()
        barcode_label = QLabel("Barcode")
        barcode_label.setObjectName("fieldLabel")
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Scan or enter barcode...")
        self.barcode_input.setClearButtonEnabled(True)
        self.barcode_input.returnPressed.connect(self.add_scanned_item)

        self.add_button = QPushButton("Add")
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(self.add_scanned_item)

        barcode_row.addWidget(barcode_label)
        barcode_row.addWidget(self.barcode_input, 1)
        barcode_row.addWidget(self.add_button)
        left.addLayout(barcode_row)

        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(
            ["Item", "Barcode", "Quantity", "Price", "Total"]
        )
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.cart_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.cart_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.horizontalHeader().setStretchLastSection(True)
        left.addWidget(self.cart_table, 1)

        cart_actions = QHBoxLayout()
        self.remove_button = QPushButton("Remove selected")
        self.remove_button.clicked.connect(self.remove_selected_item)
        self.clear_button = QPushButton("Clear cart")
        self.clear_button.clicked.connect(self.clear_cart)
        cart_actions.addWidget(self.remove_button)
        cart_actions.addWidget(self.clear_button)
        cart_actions.addStretch()
        left.addLayout(cart_actions)

        right = QVBoxLayout()
        right.setSpacing(10)

        totals_panel = QWidget()
        totals_panel.setObjectName("card")
        totals_layout = QVBoxLayout(totals_panel)
        totals_layout.setContentsMargins(20, 20, 20, 20)
        totals_layout.setSpacing(14)

        totals_title = QLabel("Order Summary")
        totals_title.setObjectName("cardTitle")
        totals_layout.addWidget(totals_title)

        self.subtotal_label = self._total_row(totals_layout, "Subtotal")
        self.discount_label = self._total_row(totals_layout, "Discount")
        self.tax_label = self._total_row(totals_layout, "Tax")

        line = QLabel()
        line.setFixedHeight(1)
        line.setObjectName("divider")
        totals_layout.addWidget(line)

        self.total_label = self._total_row(totals_layout, "Total")
        totals_layout.addStretch()

        self.checkout_button = QPushButton("Complete Sale")
        self.checkout_button.setObjectName("checkoutButton")
        self.checkout_button.setMinimumHeight(52)
        self.checkout_button.clicked.connect(self.checkout)
        totals_layout.addWidget(self.checkout_button)

        right.addWidget(totals_panel)

        root.addLayout(left, 3)
        root.addLayout(right, 1)
        self.refresh_totals()

    def _total_row(self, layout: QVBoxLayout, name: str) -> QLabel:
        row = QHBoxLayout()
        name_label = QLabel(name)
        value_label = QLabel("$0.00")
        value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        value_label.setObjectName("totalValue")
        row.addWidget(name_label)
        row.addWidget(value_label)
        layout.addLayout(row)
        return value_label

    def add_scanned_item(self) -> None:
        barcode = self.barcode_input.text().strip()
        if not barcode:
            return

        product = self._find_product(barcode)
        if product is None:
            QMessageBox.warning(
                self,
                "Product not found",
                f"No product was found for barcode '{barcode}'.",
            )
            self.barcode_input.selectAll()
            return

        key = str(product.get("barcode") or barcode)
        name = str(product.get("name") or "Unnamed product")
        price = self._to_decimal(product.get("price", 0))
        stock = product.get("stock")

        if key in self.cart:
            self.cart[key]["quantity"] += 1
        else:
            self.cart[key] = {
                "barcode": key,
                "name": name,
                "price": price,
                "quantity": 1,
                "stock": stock,
            }

        if stock is not None and self.cart[key]["quantity"] > int(stock):
            self.cart[key]["quantity"] = int(stock)
            QMessageBox.warning(self, "Stock limit", "No more units are available.")

        self.barcode_input.clear()
        self.barcode_input.setFocus()
        self.refresh_cart()

    def _find_product(self, barcode: str) -> Optional[dict]:
        if self.product_lookup is not None:
            product = self.product_lookup(barcode)
            return product if isinstance(product, dict) else None

        demo_products = {
            "1001": {"barcode": "1001", "name": "Coffee", "price": 3.50, "stock": 50},
            "1002": {"barcode": "1002", "name": "Sandwich", "price": 5.25, "stock": 30},
            "1003": {"barcode": "1003", "name": "Bottle Water", "price": 1.25, "stock": 100},
        }
        return demo_products.get(barcode)

    def load_products(self, products: Iterable[dict]) -> None:
        product_map = {
            str(product.get("barcode")): product
            for product in products
            if product.get("barcode") is not None
        }
        self.product_lookup = lambda barcode: product_map.get(str(barcode))

    def remove_selected_item(self) -> None:
        row = self.cart_table.currentRow()
        if row < 0:
            return
        barcode_item = self.cart_table.item(row, 1)
        if barcode_item is not None:
            self.cart.pop(barcode_item.text(), None)
        self.refresh_cart()

    def clear_cart(self) -> None:
        if not self.cart:
            return
        answer = QMessageBox.question(
            self,
            "Clear cart",
            "Remove all items from the cart?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            self.cart.clear()
            self.refresh_cart()

    def refresh_cart(self) -> None:
        self.cart_table.setRowCount(len(self.cart))
        for row, item in enumerate(self.cart.values()):
            quantity = int(item["quantity"])
            price = self._to_decimal(item["price"])
            line_total = price * quantity
            values = [
                str(item["name"]),
                str(item["barcode"]),
                str(quantity),
                self._money(price),
                self._money(line_total),
            ]
            for column, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if column in (2, 3, 4):
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.cart_table.setItem(row, column, cell)

        self.cart_table.resizeColumnsToContents()
        self.cart_table.horizontalHeader().setStretchLastSection(True)
        self.refresh_totals()

    def refresh_totals(self) -> None:
        subtotal = sum(
            (self._to_decimal(item["price"]) * int(item["quantity"]) for item in self.cart.values()),
            Decimal("0"),
        )
        discount = Decimal("0")
        tax = Decimal("0")
        total = subtotal - discount + tax

        self.subtotal_label.setText(self._money(subtotal))
        self.discount_label.setText(self._money(discount))
        self.tax_label.setText(self._money(tax))
        self.total_label.setText(self._money(total))

    def checkout(self) -> None:
        if not self.cart:
            QMessageBox.information(self, "Empty cart", "Add at least one item before checkout.")
            return

        subtotal = sum(
            (self._to_decimal(item["price"]) * int(item["quantity"]) for item in self.cart.values()),
            Decimal("0"),
        )
        items = [
            {
                "barcode": item["barcode"],
                "name": item["name"],
                "price": self._to_decimal(item["price"]),
                "quantity": int(item["quantity"]),
            }
            for item in self.cart.values()
        ]

        if self.checkout_handler is not None:
            try:
                self.checkout_handler(items, subtotal)
            except Exception as exc:
                QMessageBox.critical(self, "Checkout failed", str(exc))
                return

        self.cart.clear()
        self.refresh_cart()
        QMessageBox.information(self, "Sale complete", f"Total: {self._money(subtotal)}")

    @staticmethod
    def _to_decimal(value: object) -> Decimal:
        try:
            return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except Exception:
            return Decimal("0.00")

    @staticmethod
    def _money(value: Decimal) -> str:
        return f"${value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"

