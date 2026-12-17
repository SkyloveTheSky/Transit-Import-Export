"""Habillage commun : fond clair, un seul accent, aucun décor superflu."""

APP_STYLE = """
QWidget {
    background-color: #f4f5f7;
    color: #1f2933;
    font-family: "Segoe UI", "Noto Sans", sans-serif;
    font-size: 18px;
}
QFrame#Header {
    background: #ffffff;
    border-bottom: 1px solid #e5e7eb;
}
QFrame#Sidebar {
    background: #ffffff;
    border-right: 1px solid #e5e7eb;
}
QFrame#Card, QWidget#Card {
    background: #ffffff;
    border: 1px solid #e6e8eb;
    border-radius: 6px;
}
QLabel#Title {
    font-size: 28px;
    font-weight: 600;
    background: transparent;
}
QLabel#Section {
    font-size: 20px;
    font-weight: 600;
    background: transparent;
}
QLabel#Muted {
    color: #6b7280;
    background: transparent;
}
QLineEdit, QComboBox, QTextEdit, QDateEdit, QSpinBox, QDoubleSpinBox {
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 4px;
    padding: 10px 12px;
    min-height: 36px;
    font-size: 18px;
    selection-background-color: #1f3a4d;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #1f3a4d;
}
QPushButton {
    background: #ffffff;
    color: #1f2933;
    border: 1px solid #d1d5db;
    border-radius: 4px;
    padding: 12px 18px;
    font-size: 18px;
}
QPushButton:hover {
    background: #f3f4f6;
}
QPushButton:disabled {
    color: #9ca3af;
}
QPushButton#Primary {
    background: #1f3a4d;
    color: #ffffff;
    border: 1px solid #1f3a4d;
}
QPushButton#Primary:hover {
    background: #163042;
}
QPushButton#MenuButton {
    background: transparent;
    border: none;
    border-radius: 4px;
    padding: 8px;
}
QPushButton#MenuButton:hover {
    background: #f3f4f6;
}
QPushButton#Nav {
    background: transparent;
    border: none;
    border-left: 3px solid transparent;
    text-align: left;
    padding: 14px 16px;
    font-size: 18px;
    border-radius: 0;
}
QPushButton#Nav:hover {
    background: #f3f4f6;
}
QPushButton#Nav:checked {
    background: #eef2f5;
    border-left: 3px solid #1f3a4d;
    font-weight: 600;
}
QPushButton#ChoiceButton {
    background: #ffffff;
    min-height: 72px;
    font-size: 18px;
}
QPushButton#ChoiceButton:hover {
    border-color: #1f3a4d;
}
QTabWidget::pane {
    border: 1px solid #e5e7eb;
    background: #ffffff;
    top: -1px;
}
QTabBar::tab {
    background: #eef0f2;
    color: #4b5563;
    padding: 12px 18px;
    font-size: 17px;
    margin-right: 2px;
    border: 1px solid #e5e7eb;
    border-bottom: none;
}
QTabBar::tab:selected {
    background: #ffffff;
    color: #1f2933;
}
QTableWidget, QTableView {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    gridline-color: #eef0f2;
    selection-background-color: #e8eef2;
    selection-color: #1f2933;
    font-size: 17px;
}
QTableWidget::item, QTableView::item {
    padding: 8px;
}
QHeaderView::section {
    background: #f8f9fa;
    color: #374151;
    border: none;
    border-bottom: 1px solid #e5e7eb;
    padding: 10px 12px;
    font-size: 16px;
    font-weight: 600;
}
QGroupBox {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 4px;
    margin-top: 12px;
    padding-top: 8px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QScrollArea {
    border: none;
    background: transparent;
}
QCheckBox {
    background: transparent;
    spacing: 8px;
}
QMessageBox {
    background: #ffffff;
}
"""
