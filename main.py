import sys
import ctypes
import warnings
import os
import json
import time
import subprocess
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QFrame, QStackedWidget, QGridLayout, QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRunnable, QThreadPool, QObject, pyqtSlot, QSize, QPropertyAnimation, QEasingCurve, QRect
from PyQt6.QtGui import QFont, QColor, QIcon, QPainter, QPainterPath, QPixmap

# CRITICAL: Set DPI Awareness and COM concurrency model IMMEDIATELY
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2) 
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

sys.coinit_flags = 2 
warnings.filterwarnings("ignore", category=UserWarning, module="pywinauto")

# Try to import automation libraries
try:
    from pywinauto.application import Application
    from pywinauto import Desktop
    import pyperclip
    import keyboard
    import win32gui
    import win32api
    import win32con
    import pythoncom
except ImportError:
    pass

CONFIG_FILE = "config.json"

# --- IOS THEME CONSTANTS ---
IOS_BG = "#F2F2F7"  # System Gray 6
IOS_SURFACE = "#FFFFFF"
IOS_TEXT = "#000000"
IOS_BLUE = "#007AFF"
IOS_GREEN = "#34C759"
IOS_RED = "#FF3B30"
IOS_ORANGE = "#FF9500"
IOS_GRAY = "#8E8E93"

# High Contrast Theme
IOS_HC_BG = "#000000"
IOS_HC_SURFACE = "#1C1C1E"
IOS_HC_TEXT = "#FFFFFF"
IOS_HC_BLUE = "#0A84FF"
IOS_HC_GREEN = "#30D158"
IOS_HC_RED = "#FF453A"
IOS_HC_ORANGE = "#FF9F0A"
IOS_HC_GRAY = "#98989D"

class IOSButton(QPushButton):
    def __init__(self, text, dwell_time=1.5, parent=None, icon_path=None, color=IOS_SURFACE, text_color=IOS_TEXT, is_app_icon=False, icon_size=30):
        super().__init__(parent)
        self.dwell_time = dwell_time
        self.default_color = color
        self.text_color = text_color
        self.is_app_icon = is_app_icon
        self.icon_path = icon_path
        
        self.setText(text)
        if icon_path and os.path.exists(icon_path):
            self.setIcon(QIcon(icon_path))
            if is_app_icon:
                self.setIconSize(QSize(80, 80))
                self.setText("") 
            else:
                self.setIconSize(QSize(icon_size, icon_size))
        
        self.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        
        # Shadow Effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)
        
        self.update_style()
        
        if is_app_icon:
            self.setFixedSize(140, 140)
        else:
            self.setFixedHeight(80)

        self.timer = QTimer()
        self.timer.setInterval(50) 
        self.timer.timeout.connect(self.update_progress)
        self.start_time = 0
        self.is_hovering = False

    def update_style(self, progress=0.0):
        border_radius = "25px" if self.is_app_icon else "15px"
        
        if progress > 0:
            stop_val = progress
            stop_val_2 = min(progress + 0.01, 1.0)
            bg_style = f"""
                qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                stop: {stop_val} {IOS_BLUE}, 
                                stop: {stop_val_2} {self.default_color})
            """
            txt_col = "white" if progress > 0.5 else self.text_color
        else:
            bg_style = self.default_color
            txt_col = self.text_color

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg_style};
                color: {txt_col};
                border: none;
                border-radius: {border_radius};
                padding: 10px;
                text-align: center;
            }}
        """)

    def enterEvent(self, event):
        self.is_hovering = True
        self.start_time = time.time()
        self.timer.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.is_hovering = False
        self.timer.stop()
        self.update_style(0.0)
        super().leaveEvent(event)

    def update_progress(self):
        if not self.is_hovering:
            return
            
        elapsed = time.time() - self.start_time
        progress = min(elapsed / self.dwell_time, 1.0)
        
        self.update_style(progress)
        
        if progress >= 1.0:
            self.timer.stop()
            self.click()
            self.update_style(0.0)

class WorkerSignals(QObject):
    finished = pyqtSignal()

class Worker(QRunnable):
    def __init__(self, func, *args):
        super().__init__()
        self.func = func
        self.args = args
        self.signals = WorkerSignals()

    @pyqtSlot()
    def run(self):
        try:
            pythoncom.CoInitialize()
        except:
            pass
        try:
            self.func(*self.args)
        except Exception as e:
            print(f"Worker error: {e}")
        finally:
            try:
                pythoncom.CoUninitialize()
            except:
                pass
            self.signals.finished.emit()

class ImoController:
    def __init__(self):
        self.window_handle = None

    def connect(self):
        try:
            windows = Desktop(backend="uia").windows()
            target_window = None
            for w in windows:
                if "imo messenger" in w.window_text().lower():
                    target_window = w
                    break
            if target_window:
                self.window_handle = target_window.handle
                return True
            return False
        except:
            return False

    def focus_imo(self):
        if not self.window_handle:
            if not self.connect():
                return False
        try:
            win32gui.ShowWindow(self.window_handle, 1) 
            win32gui.SetForegroundWindow(self.window_handle)
            time.sleep(0.5)
            return True
        except:
            if self.connect():
                try:
                    win32gui.SetForegroundWindow(self.window_handle)
                    return True
                except:
                    pass
            return False

    def wake_up_imo(self):
        """Sends Tab keys to wake up navigation as per user request."""
        if self.focus_imo():
            try:
                print("Waking up IMO with Tabs...")
                time.sleep(0.5)
                keyboard.send('tab')
                time.sleep(0.2)
                keyboard.send('tab')
                time.sleep(0.2)
            except:
                pass

    def resize_imo(self, screen_width, screen_height, overlay_width):
        if self.focus_imo():
            try:
                x = int(overlay_width)
                y = 0
                w = int(screen_width - overlay_width)
                h = int(screen_height)
                win32gui.SetWindowPos(self.window_handle, 0, x, y, w, h, win32con.SWP_NOZORDER | win32con.SWP_SHOWWINDOW)
            except:
                pass

    def reset_interface(self):
        if not self.focus_imo():
            return
        try:
            keyboard.send('esc')
            time.sleep(0.1)
            keyboard.send('esc')
            time.sleep(0.1)
            keyboard.send('ctrl+a')
            time.sleep(0.1)
            keyboard.send('backspace')
        except:
            pass

    def select_contact(self, name):
        if not self.focus_imo():
            return
        try:
            keyboard.send('ctrl+s')
            time.sleep(0.4)  # Reduced from 0.8s to 0.4s
            keyboard.send('ctrl+a')
            time.sleep(0.1)
            keyboard.send('backspace')
            time.sleep(0.1)
            keyboard.write(name, delay=0.05)
            time.sleep(1.5) 
            keyboard.send('enter')
        except:
            pass

    def send_message(self, text):
        if not self.focus_imo():
            return
        try:
            pyperclip.copy(text)
            keyboard.send('ctrl+v')
            time.sleep(0.2)
            keyboard.send('enter')
        except:
            pass

    def click_at_coordinate(self, offset_x_from_right, offset_y_from_top):
        try:
            rect = win32gui.GetWindowRect(self.window_handle)
            win_x, win_y, win_right, win_bottom = rect
            click_x = win_right - offset_x_from_right
            click_y = win_y + offset_y_from_top
            win32api.SetCursorPos((click_x, click_y))
            time.sleep(0.1)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, click_x, click_y, 0, 0)
            time.sleep(0.1)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, click_x, click_y, 0, 0)
        except:
            pass

    def start_video_call(self):
        if not self.focus_imo():
            return
        self.click_at_coordinate(45, 85)

    def start_audio_call(self):
        if not self.focus_imo():
            return
        self.click_at_coordinate(95, 85)

class OverlayApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.controller = ImoController()
        self.dwell_time = self.config.get("dwell_time", 1.5)
        self.threadpool = QThreadPool()
        
        # Apply theme
        theme = self.config.get("theme", "Light")
        self.apply_theme(theme)
        
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet(f"background-color: {self.theme_bg};")
        
        screen = QApplication.primaryScreen()
        available_geometry = screen.availableGeometry()
        
        self.screen_width = available_geometry.width()
        self.screen_height = available_geometry.height()
        self.screen_x = available_geometry.x()
        self.screen_y = available_geometry.y()
        
        width_pct = self.config.get("width_percentage", 20) / 100.0
        self.overlay_width = max(int(self.screen_width * width_pct), 320)
        
        self.setGeometry(self.screen_x, self.screen_y, self.overlay_width, self.screen_height)
        
        full_screen_width = screen.geometry().width()
        full_screen_height = screen.geometry().height()
        
        # Initial Resize and Wake Up
        self.run_worker(self.controller.resize_imo, full_screen_width, full_screen_height, self.overlay_width)
        self.run_worker(self.controller.wake_up_imo)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setContentsMargins(15, 30, 15, 15)
        self.main_layout.setSpacing(15)
        
        # Header
        self.header_lbl = QLabel("Home")
        self.header_lbl.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        self.header_lbl.setStyleSheet(f"color: {self.theme_text}; margin-bottom: 10px;")
        self.header_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.main_layout.addWidget(self.header_lbl)
        
        # Content Stack
        self.stack = QStackedWidget()
        self.main_layout.addWidget(self.stack)
        
        self.setup_home_page()
        self.setup_chat_page()
        self.setup_messages_page()
        self.setup_emojis_page()
        
        self.stack.setCurrentIndex(0)
        
        # Dock (Bottom Navigation)
        dock_frame = QFrame()
        dock_frame.setStyleSheet(f"background-color: {self.theme_surface}; border-radius: 20px;")
        dock_frame.setFixedHeight(100) # Increased height for larger buttons
        
        dock_shadow = QGraphicsDropShadowEffect(dock_frame)
        dock_shadow.setBlurRadius(20)
        dock_shadow.setColor(QColor(0, 0, 0, 30))
        dock_frame.setGraphicsEffect(dock_shadow)
        
        dock_layout = QHBoxLayout(dock_frame)
        dock_layout.setContentsMargins(10, 10, 10, 10)
        dock_layout.setSpacing(15)
        
        # Dock Buttons - Now with visible background/frame
        home_btn = IOSButton("🏠", self.dwell_time, color=self.theme_bg, text_color=self.theme_blue)
        home_btn.setFont(QFont("Segoe UI Emoji", 24)) # Larger Icon
        home_btn.clicked.connect(self.go_home)
        dock_layout.addWidget(home_btn)
        
        back_btn = IOSButton("⬅️", self.dwell_time, color=self.theme_bg, text_color=self.theme_gray)
        back_btn.setFont(QFont("Segoe UI Emoji", 24))
        back_btn.clicked.connect(self.go_back)
        dock_layout.addWidget(back_btn)
        
        quit_btn = IOSButton("❌", 3.0, color=self.theme_bg, text_color=self.theme_red)
        quit_btn.setFont(QFont("Segoe UI Emoji", 24))
        quit_btn.clicked.connect(self.close)
        dock_layout.addWidget(quit_btn)
        
        self.main_layout.addWidget(dock_frame)

    def run_worker(self, func, *args):
        worker = Worker(func, *args)
        self.threadpool.start(worker)

    def load_config(self):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def apply_theme(self, theme):
        if theme == "High Contrast":
            self.theme_bg = IOS_HC_BG
            self.theme_surface = IOS_HC_SURFACE
            self.theme_text = IOS_HC_TEXT
            self.theme_blue = IOS_HC_BLUE
            self.theme_green = IOS_HC_GREEN
            self.theme_red = IOS_HC_RED
            self.theme_orange = IOS_HC_ORANGE
            self.theme_gray = IOS_HC_GRAY
        else:
            self.theme_bg = IOS_BG
            self.theme_surface = IOS_SURFACE
            self.theme_text = IOS_TEXT
            self.theme_blue = IOS_BLUE
            self.theme_green = IOS_GREEN
            self.theme_red = IOS_RED
            self.theme_orange = IOS_ORANGE
            self.theme_gray = IOS_GRAY

    def create_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        return page, layout

    def setup_home_page(self):
        page, layout = self.create_page()
        
        favorites = self.config.get("favorites", [])
        display_mode = self.config.get("display_mode", "Alleen Naam")
        
        if display_mode == "Alleen Naam":
            # List Layout
            for item in favorites:
                name = item.get("name", "") if isinstance(item, dict) else item
                btn = IOSButton(name, self.dwell_time, color=self.theme_surface, text_color=self.theme_text)
                btn.clicked.connect(lambda checked, c=name: self.on_contact_selected(c))
                layout.addWidget(btn)
        else:
            # Grid Layout
            grid_widget = QWidget()
            grid_layout = QGridLayout(grid_widget)
            grid_layout.setSpacing(15)
            grid_layout.setContentsMargins(5, 5, 5, 5)
            
            row, col = 0, 0
            for item in favorites:
                if isinstance(item, dict):
                    name = item.get("name", "")
                    img = item.get("image", None)
                else:
                    name = item
                    img = None
                    
                btn = IOSButton(name, self.dwell_time, icon_path=img, is_app_icon=True, color=self.theme_surface)
                btn.clicked.connect(lambda checked, c=name: self.on_contact_selected(c))
                
                container = QWidget()
                v_layout = QVBoxLayout(container)
                v_layout.setContentsMargins(0, 0, 0, 0)
                v_layout.setSpacing(5)
                v_layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)
                
                if display_mode == "Foto + Naam":
                    lbl = QLabel(name)
                    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
                    lbl.setStyleSheet(f"color: {self.theme_text};")
                    v_layout.addWidget(lbl)
                
                grid_layout.addWidget(container, row, col)
                
                col += 1
                if col > 1:
                    col = 0
                    row += 1
            layout.addWidget(grid_widget)

        layout.addStretch()
        
        # Settings Button at Bottom
        settings_btn = IOSButton("⚙️ Instellingen", self.dwell_time, color=self.theme_surface, text_color=self.theme_gray)
        settings_btn.setFixedHeight(60)
        settings_btn.clicked.connect(self.open_settings)
        layout.addWidget(settings_btn)
        
        self.stack.addWidget(page)

    def setup_chat_page(self):
        page, layout = self.create_page()
        
        # Top: Messages and Emojis - WITH LARGER EMOJI ICONS
        msg_btn = IOSButton("💬 Berichten", self.dwell_time, color=self.theme_orange, text_color="white", icon_size=40)
        msg_btn.setFont(QFont("Segoe UI Emoji", 18))
        msg_btn.clicked.connect(lambda: self.show_page(2, "Berichten"))
        layout.addWidget(msg_btn)
        
        emo_btn = IOSButton("😊 Emoji's", self.dwell_time, color=self.theme_orange, text_color="white", icon_size=40)
        emo_btn.setFont(QFont("Segoe UI Emoji", 18))
        emo_btn.clicked.connect(lambda: self.show_page(3, "Emoji's"))
        layout.addWidget(emo_btn)
        
        layout.addStretch()
        
        # Bottom: Calls and Reset - WITH LARGER EMOJI ICONS
        vid_btn = IOSButton("📹 Video Bellen", self.dwell_time, color=self.theme_green, text_color="white", icon_size=40)
        vid_btn.setFont(QFont("Segoe UI Emoji", 18))
        vid_btn.clicked.connect(lambda: self.run_worker(self.controller.start_video_call))
        layout.addWidget(vid_btn)

        audio_btn = IOSButton("📞 Audio Bellen", self.dwell_time, color=self.theme_blue, text_color="white", icon_size=40)
        audio_btn.setFont(QFont("Segoe UI Emoji", 18))
        audio_btn.clicked.connect(lambda: self.run_worker(self.controller.start_audio_call))
        layout.addWidget(audio_btn)
        
        reset_btn = IOSButton("❌ Reset Interface", self.dwell_time, color=self.theme_red, text_color="white", icon_size=40)
        reset_btn.setFont(QFont("Segoe UI Emoji", 18))
        reset_btn.clicked.connect(self.on_reset_clicked)
        layout.addWidget(reset_btn)
        
        self.stack.addWidget(page)

    def setup_messages_page(self):
        page, layout = self.create_page()
        
        for msg in self.config.get("messages", []):
            btn = IOSButton(msg, self.dwell_time, color=self.theme_surface, text_color=self.theme_text)
            btn.clicked.connect(lambda checked, m=msg: self.run_worker(self.controller.send_message, m))
            layout.addWidget(btn)
            
        layout.addStretch()
        self.stack.addWidget(page)

    def setup_emojis_page(self):
        page, layout = self.create_page()
        
        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(10)
        
        cols = self.config.get("emoji_columns", 3)
        
        row, col = 0, 0
        for emo in self.config.get("emojis", []):
            btn = IOSButton(emo, self.dwell_time, color=self.theme_surface)
            btn.setFont(QFont("Segoe UI Emoji", 32))
            btn.setFixedSize(100, 100)
            btn.clicked.connect(lambda checked, e=emo: self.run_worker(self.controller.send_message, e))
            grid_layout.addWidget(btn, row, col)
            col += 1
            if col >= cols:
                col = 0
                row += 1
                
        layout.addWidget(grid_widget)
        layout.addStretch()
        self.stack.addWidget(page)

    def go_home(self):
        self.stack.setCurrentIndex(0)
        self.header_lbl.setText("Home")

    def go_back(self):
        current = self.stack.currentIndex()
        if current > 0:
            if current == 1: # Chat
                self.go_home()
            elif current in [2, 3]: # Messages/Emoji
                self.stack.setCurrentIndex(1)
                self.header_lbl.setText(self.current_contact)

    def open_settings(self):
        try:
            subprocess.Popen([sys.executable, "configure.py"])
        except Exception as e:
            print(f"Could not open settings: {e}")

    def on_contact_selected(self, contact):
        self.current_contact = contact
        self.show_page(1, contact)
        self.run_worker(self.controller.select_contact, contact)

    def show_page(self, index, title):
        self.stack.setCurrentIndex(index)
        self.header_lbl.setText(title)

    def on_reset_clicked(self):
        self.run_worker(self.controller.reset_interface)
        self.go_home()

    def closeEvent(self, event):
        # Terminate IMO Messenger
        try:
            import psutil
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name'] and 'ImoDesktopApp.exe' in proc.info['name']:
                    proc.terminate()
        except Exception as e:
            print(f"Could not close IMO: {e}")
        
        # Force clean exit
        QApplication.quit()
        sys.exit(0)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = OverlayApp()
    window.show()
    sys.exit(app.exec())
