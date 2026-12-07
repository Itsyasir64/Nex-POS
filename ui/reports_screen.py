"""Receipts and daily closing reports screen."""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Callable, Iterable, Optional

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDateEdit,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ReportsScreen(QWidget):
    """Daily sales summary and sales transaction report."""

    def __init__(
        self,
        report_loader: Optional[
            Callable[[date, date], tuple[dict, Iterable[dict], Iterable[dict]]]
        ] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.report_loader = report_loader
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        title = QLabel("Reports")
        title.setObjectName("screenTitle")
        root.addWidget(title)

        toolbar = QHBoxLayout()
        toolbar.addWidget(QLabel("From"))
        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDisplayFormat("dd/MM/yyyy")
        self.from_date.setDate(QDate.currentDate())

        toolbar.addWidget(self.from_date)
        toolbar.addWidget(QLabel("To"))
        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDisplayFormat("dd/MM/yyyy")
        self.to_date.setDate(QDate.currentDate())
        toolbar.addWidget(self.to_date)

        self.refresh_button = QPushButton("Generate")
        self.refresh_button.setObjectName("primaryButton")
        self.refresh_button.clicked.connect(self.refresh)
        toolbar.addWidget(self.refresh_button)
        toolbar.addStretch()
        root.addLayout(toolbar)

        summary_row = QHBoxLayout()
        self.sales_card = self._summary_card(summary_row, "Total Sales")
        self.orders_card = self._summary_card(summary_row, "Transactions")
        self.items_card = self._summary_card(summary_row, "Items Sold")
        self.average_card = self._summary_card(summary_row, "Average Sale")
        root.addLayout(summary_row)

        section = QLabel("Transactions")
        section.setObjectName("cardTitle")
        root.addWidget(section)

        self.transaction_table = QTableWidget(0, 5)
        self.transaction_table.setHorizontalHeaderLabels(
            ["Receipt", "Date", "Items", "Payment", "Total"]
        )
        self.transaction_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.transaction_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.transaction_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.transaction_table.setAlternatingRowColors(True)
        self.transaction_table.verticalHeader().setVisible(False)
        self.transaction_table.horizontalHeader().setStretchLastSection(True)
        root.addWidget(self.transaction_table, 1)

        item_section = QLabel("Item Sales")
        item_section.setObjectName("cardTitle")
        root.addWidget(item_section)

        self.item_table = QTableWidget(0, 3)
        self.item_table.setHorizontalHeaderLabels(["Item", "Quantity", "Revenue"])
        self.item_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.item_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.item_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.item_table.setAlternatingRowColors(True)
        self.item_table.verticalHeader().setVisible(False)
        self.item_table.horizontalHeader().setStretchLastSection(True)
        root.addWidget(self.item_table)

    def _summary_card(self, layout: QHBoxLayout, title: str) -> QLabel:
        card = QWidget()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 12)

        title_label = QLabel(title)
        value_label = QLabel("0")
        value_label.setObjectName("totalValue")
        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        layout.addWidget(card)
        return value_label

    def refresh(self) -> None:
        start = self.from_date.date().toPython()
        end = self.to_date.date().toPython()
        if end < start:
            QMessageBox.warning(
                self,
                "Invalid date range",
                "The 'To' date cannot be earlier than the 'From' date.",
            )
            return

        if self.report_loader is not None:
            try:
                summary, transactions, item_sales = self.report_loader(start, end)
            except Exception as exc:
                QMessageBox.critical(self, "Report error", str(exc))
                return
        else:
            summary = {
                "total_sales": Decimal("0.00"),
                "transactions": 0,
                "items_sold": 0,
            }
            transactions = []
            item_sales = []

        total_sales = self._decimal(summary.get("total_sales", 0))
        transactions_count = int(summary.get("transactions", 0))
        items_sold = int(summary.get("items_sold", 0))
        average = total_sales / transactions_count if transactions_count else Decimal("0")

        self.sales_card.setText(self._money(total_sales))
        self.orders_card.setText(str(transactions_count))
        self.items_card.setText(str(items_sold))
        self.average_card.setText(self._money(average))
        self.populate_transactions(transactions)
        self.populate_item_sales(item_sales)

    def populate_transactions(self, transactions: Iterable[dict]) -> None:
        rows = list(transactions)
        self.transaction_table.setRowCount(len(rows))

        for row, transaction in enumerate(rows):
            receipt = str(transaction.get("receipt", transaction.get("id", "")))
            created = transaction.get("date", transaction.get("created_at", ""))
            date_text = self._format_date(created)
            items = str(transaction.get("items", transaction.get("item_count", 0)))
            payment = str(transaction.get("payment", transaction.get("payment_method", "Cash")))
            total = self._money(transaction.get("total", 0))
            values = [receipt, date_text, items, payment, total]

            for column, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if column in (2, 4):
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.transaction_table.setItem(row, column, cell)

        self.transaction_table.resizeColumnsToContents()
        self.transaction_table.horizontalHeader().setStretchLastSection(True)

    def populate_item_sales(self, item_sales: Iterable[dict]) -> None:
        rows = list(item_sales)
        self.item_table.setRowCount(len(rows))

        for row, item in enumerate(rows):
            name = str(item.get("name", ""))
            quantity = str(item.get("quantity", 0))
            revenue = self._money(item.get("revenue", item.get("total", 0)))
            values = [name, quantity, revenue]

            for column, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if column in (1, 2):
                    cell.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.item_table.setItem(row, column, cell)

        self.item_table.resizeColumnsToContents()
        self.item_table.horizontalHeader().setStretchLastSection(True)

    @staticmethod
    def _format_date(value: object) -> str:
        if isinstance(value, datetime):
            return value.strftime("%d/%m/%Y %H:%M")
        if isinstance(value, date):
            return value.strftime("%d/%m/%Y")
        if value:
            text = str(value)
            try:
                parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
                return parsed.strftime("%d/%m/%Y %H:%M")
            except ValueError:
                return text
        return ""

    @staticmethod
    def _decimal(value: object) -> Decimal:
        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError):
            return Decimal("0.00")

    @classmethod
    def _money(cls, value: object) -> str:
        amount = cls._decimal(value).quantize(Decimal("0.01"))
        return f"${amount:,.2f}"
