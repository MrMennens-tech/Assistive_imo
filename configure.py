import sys
import json
import os
import shutil
import psutil
import subprocess
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QListWidget, QPushButton, QLineEdit, QInputDialog, 
                             QMessageBox, QScrollArea, QGridLayout, QDialog, QFrame, QComboBox, 
                             QSpinBox, QFileDialog, QListWidgetItem, QCheckBox, QStackedWidget, QSizePolicy)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon, QColor

CONFIG_FILE = "config.json"
ASSETS_DIR = "assets"

if not os.path.exists(ASSETS_DIR):
    os.makedirs(ASSETS_DIR)

# IOS THEME
IOS_BG = "#F2F2F7"
IOS_SURFACE = "#FFFFFF"
IOS_TEXT = "#000000"
IOS_BLUE = "#007AFF"
IOS_RED = "#FF3B30"
IOS_GRAY = "#8E8E93"
IOS_BORDER = "#C6C6C8"

STYLESHEET = f"""
QMainWindow, QDialog {{
    background-color: {IOS_BG};
}}
QLabel {{
    color: {IOS_TEXT};
    font-family: "Segoe UI";
}}
QListWidget {{
    background-color: {IOS_SURFACE};
    color: {IOS_TEXT};
    border: 1px solid {IOS_BORDER};
    border-radius: 10px;
    font-size: 16px;
    padding: 5px;
}}
QListWidget::item {{
    height: 50px;
    padding: 5px;
}}
QListWidget::item:selected {{
    background-color: {IOS_BG};
    color: {IOS_BLUE};
    border-radius: 5px;
}}
QPushButton {{
    background-color: {IOS_SURFACE};
    color: {IOS_BLUE};
    border: none;
    border-radius: 10px;
    padding: 10px;
    font-size: 16px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: #E5E5EA;
}}
QPushButton#danger {{
    color: {IOS_RED};
}}
QPushButton#primary {{
    background-color: {IOS_BLUE};
    color: white;
}}
QPushButton#primary:hover {{
    background-color: #0062CC;
}}
QLineEdit, QComboBox, QSpinBox {{
    background-color: {IOS_SURFACE};
    border: 1px solid {IOS_BORDER};
    border-radius: 8px;
    padding: 8px;
    font-size: 16px;
    color: {IOS_TEXT};
}}
QFrame#Sidebar {{
    background-color: {IOS_SURFACE};
    border-right: 1px solid {IOS_BORDER};
}}
QFrame#Content {{
    background-color: {IOS_BG};
}}
QFrame#ItemList {{
    background-color: {IOS_SURFACE};
    border: 1px solid {IOS_BORDER};
    border-radius: 10px;
    padding: 10px;
}}
QPushButton#EmojiButton {{
    background-color: transparent;
    border: 1px solid transparent;
    padding: 0;
    font-size: 32px;
    font-weight: normal;
    color: {IOS_TEXT};
}}
QPushButton#EmojiButton:hover {{
    background-color: #E5E5EA;
    border-color: {IOS_BORDER};
}}
QPushButton#AddButton {{
    background-color: {IOS_BLUE};
    color: white;
    border-radius: 8px;
    padding: 8px 15px;
    font-size: 16px;
    font-weight: bold;
}}
QPushButton#AddButton:hover {{
    background-color: #0062CC;
}}
"""

COMMON_EMOJIS = [
    "😀", "😃", "😄", "😁", "😆", "😅", "😂", "🤣", "😊", "😇",
    "🙂", "🙃", "😉", "😌", "😍", "🥰", "😘", "😗", "😙", "😚",
    "😋", "😛", "😝", "😜", "🤪", "🤨", "🧐", "🤓", "😎", "🤩",
    "🥳", "😏", "😒", "😞", "😔", "😟", "😕", "🙁", "☹️", "😣",
    "😖", "😫", "😩", "🥺", "😢", "😭", "😤", "😠", "😡", "🤬",
    "🤯", "😳", "🥵", "🥶", "😱", "😨", "😰", "😥", "😓", "🤗",
    "🤔", "🤭", "🤫", "🤥", "😶", "😐", "😑", "😬", "🙄", "😯",
    "😦", "😧", "😮", "😲", "🥱", "😴", "🤤", "😪", "😵", "🤐",
    "🥴", "🤢", "🤮", "🤧", "😷", "🤒", "🤕", "🤑", "🤠",
    "😈", "👿", "👹", "👺", "🤡", "💩", "👻", "💀", "👽", "🤖",
    "👋", "🤚", "🖐", "✋", "🖖", "👌", "🤏", "✌️", "🤞", "🤟",
    "🤘", "🤙", "👈", "👉", "👆", "🖕", "👇", "☝️", "👍", "👎",
    "✊", "👊", "🤛", "🤜", "👏", "🙌", "👐", "🤲", "🤝", "🙏",
    "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "💔",
    "❣️", "💕", "💞", "💓", "💗", "💖", "💘", "💝", "💟", "☮️"
]

class EmojiPicker(QDialog):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.setWindowTitle("Kies Emoji")
        self.resize(600, 500)
        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        grid = QGridLayout(content)
        row, col = 0, 0
        for emo in COMMON_EMOJIS:
            btn = QPushButton(emo)
            btn.setFont(QFont("Segoe UI Emoji", 24))
            btn.setFixedSize(60, 60)
            btn.clicked.connect(lambda checked, e=emo: self.select_emoji(e))
            grid.addWidget(btn, row, col)
            col += 1
            if col > 7:
                col = 0
                row += 1
        scroll.setWidget(content)
        layout.addWidget(scroll)

    def select_emoji(self, emoji):
        self.callback(emoji)
        self.close()

class ConfigApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Instellingen")
        self.resize(1000, 700)
        self.config = self.load_config()
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(250)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)
        
        lbl_title = QLabel("Instellingen")
        lbl_title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        sidebar_layout.addWidget(lbl_title)
        
        self.nav_list = QListWidget()
        self.nav_list.setStyleSheet("border: none; background: transparent;")
        self.nav_list.addItems(["Algemeen", "Favorieten", "Berichten", "Emoji's"])
        self.nav_list.currentRowChanged.connect(self.change_page)
        sidebar_layout.addWidget(self.nav_list)
        
        save_btn = QPushButton("Opslaan & Sluiten")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self.save_config)
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(save_btn)
        
        main_layout.addWidget(sidebar)
        
        # Content Area
        content_frame = QFrame()
        content_frame.setObjectName("Content")
        self.content_layout = QVBoxLayout(content_frame)
        self.content_layout.setContentsMargins(40, 40, 40, 40)
        
        self.content_stack = QStackedWidget() # Use QStackedWidget for pages
        self.content_layout.addWidget(self.content_stack)
        
        main_layout.addWidget(content_frame)
        
        self.pages = [
            self.create_general_page(),
            self.create_favorites_page(),
            self.create_messages_page(),
            self.create_emojis_page()
        ]
        
        for page in self.pages:
            self.content_stack.addWidget(page)
        
        self.nav_list.setCurrentRow(0)

    def change_page(self, index):
        self.content_stack.setCurrentIndex(index)

    def create_general_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(20)
        
        lbl = QLabel("Algemeen")
        lbl.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        layout.addWidget(lbl)
        
        # Group 1: Appearance
        group = QFrame()
        group.setStyleSheet(f"background-color: {IOS_SURFACE}; border-radius: 10px;")
        g_layout = QGridLayout(group)
        g_layout.setContentsMargins(20, 20, 20, 20)
        
        g_layout.addWidget(QLabel("Dwell Tijd (sec):"), 0, 0)
        self.dwell_input = QLineEdit(str(self.config.get("dwell_time", 1.5)))
        g_layout.addWidget(self.dwell_input, 0, 1)
        
        g_layout.addWidget(QLabel("Breedte (%):"), 1, 0)
        self.width_input = QSpinBox()
        self.width_input.setRange(10, 50)
        self.width_input.setValue(self.config.get("width_percentage", 15))
        g_layout.addWidget(self.width_input, 1, 1)

        g_layout.addWidget(QLabel("Emoji Kolommen:"), 2, 0)
        self.emoji_cols_input = QSpinBox()
        self.emoji_cols_input.setRange(1, 6)
        self.emoji_cols_input.setValue(self.config.get("emoji_columns", 3))
        g_layout.addWidget(self.emoji_cols_input, 2, 1)

        g_layout.addWidget(QLabel("Weergave Favorieten:"), 3, 0)
        self.display_mode_input = QComboBox()
        self.display_mode_input.addItems(["Alleen Naam", "Alleen Foto", "Foto + Naam"])
        current_mode = self.config.get("display_mode", "Alleen Naam")
        idx = self.display_mode_input.findText(current_mode)
        if idx >= 0: self.display_mode_input.setCurrentIndex(idx)
        g_layout.addWidget(self.display_mode_input, 3, 1)

        g_layout.addWidget(QLabel("Thema:"), 4, 0)
        self.theme_input = QComboBox()
        self.theme_input.addItems(["Light", "High Contrast"])
        current_theme = self.config.get("theme", "Light")
        idx = self.theme_input.findText(current_theme)
        if idx >= 0: self.theme_input.setCurrentIndex(idx)
        g_layout.addWidget(self.theme_input, 4, 1)
        
        layout.addWidget(group)
        layout.addStretch()
        return page

    def create_favorites_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        
        lbl = QLabel("Favorieten")
        lbl.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        layout.addWidget(lbl)
        
        self.fav_list_widget = QListWidget()
        self.fav_list_widget.setIconSize(QSize(40, 40))
        
        for item in self.config.get("favorites", []):
            if isinstance(item, dict):
                self.add_favorite_item(item.get("name"), item.get("image"))
            else:
                self.add_favorite_item(item, None)
                
        layout.addWidget(self.fav_list_widget)
        
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Toevoegen")
        add_btn.clicked.connect(self.add_favorite)
        edit_btn = QPushButton("Bewerken")
        edit_btn.clicked.connect(self.edit_favorite)
        del_btn = QPushButton("Verwijderen")
        del_btn.setObjectName("danger")
        del_btn.clicked.connect(lambda: self.remove_item(self.fav_list_widget))
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(del_btn)
        layout.addLayout(btn_layout)
        return page

    def add_favorite_item(self, name, image_path):
        item = QListWidgetItem(name)
        item.setData(Qt.ItemDataRole.UserRole, image_path)
        if image_path and os.path.exists(image_path):
            item.setIcon(QIcon(image_path))
        self.fav_list_widget.addItem(item)

    def add_favorite(self):
        name, ok = QInputDialog.getText(self, "Nieuw", "Naam:")
        if ok and name:
            reply = QMessageBox.question(self, "Foto", "Foto toevoegen?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            path = None
            if reply == QMessageBox.StandardButton.Yes:
                path = self.pick_image()
            self.add_favorite_item(name, path)

    def edit_favorite(self):
        row = self.fav_list_widget.currentRow()
        if row < 0: return
        item = self.fav_list_widget.item(row)
        name, ok = QInputDialog.getText(self, "Bewerk", "Naam:", text=item.text())
        if ok:
            item.setText(name)
            reply = QMessageBox.question(self, "Foto", "Foto wijzigen?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                path = self.pick_image()
                if path:
                    item.setData(Qt.ItemDataRole.UserRole, path)
                    item.setIcon(QIcon(path))

    def pick_image(self):
        fname, _ = QFileDialog.getOpenFileName(self, "Kies Foto", "", "Images (*.png *.jpg *.jpeg)")
        if fname:
            dest = os.path.join(ASSETS_DIR, os.path.basename(fname))
            shutil.copy(fname, dest)
            return dest
        return None

    def create_messages_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        lbl = QLabel("Berichten")
        lbl.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        layout.addWidget(lbl)
        
        self.msg_list = QListWidget()
        self.msg_list.addItems(self.config.get("messages", []))
        layout.addWidget(self.msg_list)
        
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Toevoegen")
        add_btn.clicked.connect(lambda: self.add_simple_item(self.msg_list))
        del_btn = QPushButton("Verwijderen")
        del_btn.setObjectName("danger")
        del_btn.clicked.connect(lambda: self.remove_item(self.msg_list))
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(del_btn)
        layout.addLayout(btn_layout)
        return page

    def create_emojis_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Emoji's")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Grid for emoji display
        grid_container = QFrame()
        grid_container.setObjectName("ItemList")
        grid_layout = QGridLayout(grid_container)
        grid_layout.setSpacing(10)
        
        self.emoji_buttons = []
        emojis = self.config.get("emojis", [])
        
        row, col = 0, 0
        for i, emoji in enumerate(emojis):
            btn = QPushButton(emoji)
            btn.setObjectName("EmojiButton")
            btn.setFont(QFont("Segoe UI Emoji", 32))
            btn.setFixedSize(80, 80)
            btn.setProperty("emoji_index", i)
            btn.clicked.connect(self.remove_emoji)
            btn.setToolTip("Klik om te verwijderen")
            grid_layout.addWidget(btn, row, col)
            self.emoji_buttons.append(btn)
            
            col += 1
            if col > 4:  # 5 columns
                col = 0
                row += 1
        
        layout.addWidget(grid_container)
        
        # Add emoji section
        add_frame = QFrame()
        add_layout = QHBoxLayout(add_frame)
        add_layout.setContentsMargins(0, 10, 0, 0)
        
        add_btn = QPushButton("+ Emoji Toevoegen")
        add_btn.setObjectName("AddButton")
        add_btn.clicked.connect(self.open_emoji_picker)
        add_layout.addWidget(add_btn)
        add_layout.addStretch()
        
        layout.addWidget(add_frame)
        layout.addStretch()
        
        return page

    def open_emoji_picker(self):
        """Open emoji picker and add selected emoji to the grid."""
        def add_selected_emoji(emoji):
            self.config.setdefault("emojis", []).append(emoji)
            # Recreate the emoji page
            self.pages[3] = self.create_emojis_page()
            self.content_stack.removeWidget(self.content_stack.widget(3))
            self.content_stack.insertWidget(3, self.pages[3])
            self.content_stack.setCurrentIndex(3)
        
        EmojiPicker(self, add_selected_emoji).exec()

    def remove_emoji(self):
        sender = self.sender()
        idx = sender.property("emoji_index")
        if idx is not None and 0 <= idx < len(self.config.get("emojis", [])):
            del self.config["emojis"][idx]
            # Recreate the emoji page
            self.pages[3] = self.create_emojis_page()
            self.content_stack.removeWidget(self.content_stack.widget(3))
            self.content_stack.insertWidget(3, self.pages[3])
            self.content_stack.setCurrentIndex(3)

    def add_simple_item(self, list_widget):
        text, ok = QInputDialog.getText(self, "Toevoegen", "Tekst:")
        if ok and text: list_widget.addItem(text)

    def remove_item(self, list_widget):
        row = list_widget.currentRow()
        if row >= 0: list_widget.takeItem(row)

    def load_config(self):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def save_config(self):
        favs = []
        for i in range(self.fav_list_widget.count()):
            item = self.fav_list_widget.item(i)
            favs.append({"name": item.text(), "image": item.data(Qt.ItemDataRole.UserRole)})
        
        self.config["favorites"] = favs
        self.config["messages"] = [self.msg_list.item(i).text() for i in range(self.msg_list.count())]
        self.config["emojis"] = [self.emoji_buttons[i].text() for i in range(len(self.emoji_buttons))]
        self.config["dwell_time"] = float(self.dwell_input.text())
        self.config["width_percentage"] = self.width_input.value()
        self.config["emoji_columns"] = self.emoji_cols_input.value()
        self.config["display_mode"] = self.display_mode_input.currentText()
        self.config["theme"] = self.theme_input.currentText()
        
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=4)
        
        QMessageBox.information(self, "Opgeslagen", "Instellingen zijn opgeslagen!")
        
        # Auto-restart main.py
        self.restart_main_app()
        self.close()

    def restart_main_app(self):
        """Terminate running main.py and restart it."""
        try:
            # Find and terminate main.py processes
            current_pid = os.getpid()
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = proc.info.get('cmdline', [])
                    if cmdline and 'main.py' in ' '.join(cmdline) and proc.info['pid'] != current_pid:
                        proc.terminate()
                        proc.wait(timeout=3)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Start new instance
            subprocess.Popen([sys.executable, "main.py"], 
                           creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0)
        except Exception as e:
            print(f"Could not restart main.py: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = ConfigApp()
    window.show()
    sys.exit(app.exec())
