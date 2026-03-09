import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog, colorchooser, ttk, simpledialog  # Добавлен simpledialog
import datetime
import os
import sys
import random
import math
import json
from psutil import *
import platform
import threading
import time
from PIL import Image, ImageTk, ImageDraw

class SystemProcess:
    """Класс для системных процессов"""
    def __init__(self, pid, name, process_type):
        self.pid = pid
        self.name = name
        self.type = process_type
        self.start_time = datetime.datetime.now()
        self.memory_usage = random.randint(10, 100)
        self.cpu_usage = random.randint(1, 30)
        
class WindowManager:
    """Менеджер окон для управления всеми окнами"""
    def __init__(self, desktop):
        self.desktop = desktop
        self.windows = []
        self.active_window = None
        self.window_counter = 0
        self.minimized_windows = []
        
    def add_window(self, window):
        """Добавление окна в менеджер"""
        window.window_id = self.window_counter
        self.windows.append(window)
        self.window_counter += 1
        self.desktop.taskbar.add_window_button(window)
        self.set_active_window(window)
        
    def remove_window(self, window):
        """Удаление окна"""
        if window in self.windows:
            self.windows.remove(window)
            if window in self.minimized_windows:
                self.minimized_windows.remove(window)
            self.desktop.taskbar.remove_window_button(window)
            
    def set_active_window(self, window):
        """Установка активного окна"""
        if self.active_window:
            self.active_window.set_active(False)
        self.active_window = window
        window.set_active(True)
        window.window.lift()
        
    def minimize_window(self, window):
        """Свернуть окно"""
        if window not in self.minimized_windows:
            window.window.withdraw()
            self.minimized_windows.append(window)
            self.desktop.taskbar.update_window_button(window, minimized=True)
            
    def restore_window(self, window):
        """Восстановить окно"""
        if window in self.minimized_windows:
            window.window.deiconify()
            self.minimized_windows.remove(window)
            self.desktop.taskbar.update_window_button(window, minimized=False)
            self.set_active_window(window)
            
    def close_all_windows(self):
        """Закрыть все окна"""
        for window in self.windows[:]:
            window.close()
            
    def tile_windows(self):
        """Разместить окна плиткой"""
        if not self.windows:
            return
            
        n = len(self.windows)
        cols = math.ceil(math.sqrt(n))
        rows = math.ceil(n / cols)
        
        screen_width = self.desktop.root.winfo_width()
        screen_height = self.desktop.root.winfo_height()
        
        win_width = screen_width // cols
        win_height = screen_height // rows
        
        for i, window in enumerate(self.windows):
            if window in self.minimized_windows:
                self.restore_window(window)
                
            row = i // cols
            col = i % cols
            
            x = col * win_width
            y = row * win_height + 40
            
            window.window.geometry(f"{win_width}x{win_height}+{x}+{y}")
            
    def cascade_windows(self):
        """Разместить окна каскадом"""
        offset = 30
        for i, window in enumerate(self.windows):
            if window in self.minimized_windows:
                self.restore_window(window)
            window.window.geometry(f"+{50 + i*offset}+{50 + i*offset}")

class SystemMonitor:
    """Мониторинг системных ресурсов"""
    def __init__(self):
        self.processes = []
        self.cpu_history = [0] * 60
        self.memory_history = [0] * 60
        self.cpu_percent = 0
        self.memory_percent = 0
        self.disk_usage = 0
        
    def update_stats(self):
        """Обновление статистики"""
        try:
            self.cpu_percent = psutil.cpu_percent(interval=0.1)
            self.memory_percent = psutil.virtual_memory().percent
            self.disk_usage = psutil.disk_usage('/').percent
            
            self.cpu_history.pop(0)
            self.cpu_history.append(self.cpu_percent)
            self.memory_history.pop(0)
            self.memory_history.append(self.memory_percent)
            
        except:
            self.cpu_percent = random.randint(10, 60)
            self.memory_percent = random.randint(30, 70)
            self.disk_usage = random.randint(20, 80)
            
    def get_system_info(self):
        """Получение информации о системе"""
        info = {
            'os': platform.system(),
            'os_version': platform.version(),
            'processor': platform.processor(),
            'python_version': sys.version,
            'hostname': platform.node(),
            'uptime': self.get_uptime()
        }
        return info
        
    def get_uptime(self):
        """Время работы системы"""
        try:
            boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.datetime.now() - boot_time
            return str(uptime).split('.')[0]
        except:
            return "00:00:00"

class Taskbar(tk.Frame):
    """Улучшенная панель задач"""
    def __init__(self, parent, desktop):
        super().__init__(parent, bg='#1e1e1e', height=48)
        self.desktop = desktop
        self.pack(side=tk.BOTTOM, fill=tk.X)
        self.pack_propagate(False)
        
        self.left_frame = tk.Frame(self, bg='#1e1e1e')
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        self.start_button = tk.Button(self.left_frame, text="Пуск", 
                                     bg='#2d2d2d', fg='white',
                                     font=('Segoe UI', 10, 'bold'),
                                     padx=20, relief=tk.FLAT,
                                     command=self.desktop.show_start_menu)
        self.start_button.pack(side=tk.LEFT, padx=2, pady=4)
        
        self.search_entry = tk.Entry(self.left_frame, bg='#3d3d3d', fg='white',
                                     font=('Segoe UI', 10), width=20,
                                     insertbackground='white')
        self.search_entry.pack(side=tk.LEFT, padx=10, pady=8)
        self.search_entry.insert(0, "Поиск...")
        self.search_entry.bind('<FocusIn>', self.on_search_focus_in)
        self.search_entry.bind('<FocusOut>', self.on_search_focus_out)
        
        self.center_frame = tk.Frame(self, bg='#1e1e1e')
        self.center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.window_buttons_frame = tk.Frame(self.center_frame, bg='#1e1e1e')
        self.window_buttons_frame.pack(fill=tk.BOTH, expand=True)
        
        self.right_frame = tk.Frame(self, bg='#1e1e1e')
        self.right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.create_system_tray()
        
        self.window_buttons = {}
        
    def create_system_tray(self):
        """Создание системного трея"""
        self.volume_label = tk.Label(self.right_frame, text="🔊", 
                                     bg='#1e1e1e', fg='white',
                                     font=('Segoe UI', 12))
        self.volume_label.pack(side=tk.LEFT, padx=5)
        
        self.network_label = tk.Label(self.right_frame, text="📶", 
                                      bg='#1e1e1e', fg='white',
                                      font=('Segoe UI', 12))
        self.network_label.pack(side=tk.LEFT, padx=5)
        
        self.battery_label = tk.Label(self.right_frame, text="🔋", 
                                      bg='#1e1e1e', fg='white',
                                      font=('Segoe UI', 12))
        self.battery_label.pack(side=tk.LEFT, padx=5)
        
        self.time_frame = tk.Frame(self.right_frame, bg='#2d2d2d')
        self.time_frame.pack(side=tk.LEFT, padx=5, pady=4)
        
        self.time_label = tk.Label(self.time_frame, bg='#2d2d2d', fg='white',
                                   font=('Segoe UI', 10, 'bold'))
        self.time_label.pack(padx=10, pady=2)
        
        self.date_label = tk.Label(self.time_frame, bg='#2d2d2d', fg='#aaaaaa',
                                   font=('Segoe UI', 8))
        self.date_label.pack(padx=10)
        
        self.show_desktop_btn = tk.Button(self.right_frame, text="⬇️", 
                                         bg='#2d2d2d', fg='white',
                                         font=('Segoe UI', 10), relief=tk.FLAT,
                                         command=self.desktop.show_desktop)
        self.show_desktop_btn.pack(side=tk.LEFT, padx=2, pady=4)
        
    def add_window_button(self, window):
        """Добавление кнопки окна на панель задач"""
        btn_frame = tk.Frame(self.window_buttons_frame, bg='#1e1e1e')
        btn_frame.pack(side=tk.LEFT, padx=1)
        
        btn = tk.Button(btn_frame, text=f"  {window.icon_text} {window.title}  ",
                       bg='#2d2d2d', fg='white', font=('Segoe UI', 9),
                       relief=tk.FLAT, command=lambda: self.desktop.toggle_window(window))
        btn.pack(pady=2)
        
        self.window_buttons[window] = {'frame': btn_frame, 'button': btn, 'minimized': False}
        
    def remove_window_button(self, window):
        """Удаление кнопки окна"""
        if window in self.window_buttons:
            self.window_buttons[window]['frame'].destroy()
            del self.window_buttons[window]
            
    def update_window_button(self, window, minimized=False):
        """Обновление состояния кнопки окна"""
        if window in self.window_buttons:
            self.window_buttons[window]['minimized'] = minimized
            btn = self.window_buttons[window]['button']
            if minimized:
                btn.config(bg='#3d3d3d', relief=tk.SUNKEN)
            else:
                btn.config(bg='#2d2d2d', relief=tk.FLAT)
                
    def on_search_focus_in(self, event):
        """При фокусе на поиске"""
        if self.search_entry.get() == "Поиск...":
            self.search_entry.delete(0, tk.END)
            
    def on_search_focus_out(self, event):
        """При потере фокуса"""
        if not self.search_entry.get():
            self.search_entry.insert(0, "Поиск...")
            
    def update_time(self):
        """Обновление времени"""
        now = datetime.datetime.now()
        self.time_label.config(text=now.strftime("%H:%M"))
        self.date_label.config(text=now.strftime("%d.%m.%Y"))
        self.after(1000, self.update_time)

class NotificationCenter:
    """Центр уведомлений"""
    def __init__(self, desktop):
        self.desktop = desktop
        self.notifications = []
        self.frame = None
        self.visible = False
        
    def show(self):
        """Показать центр уведомлений"""
        if not self.visible:
            self.frame = tk.Frame(self.desktop.root, bg='#2d2d2d', width=300)
            self.frame.place(relx=1.0, x=-10, y=50, anchor='ne')
            
            header = tk.Frame(self.frame, bg='#1e1e1e')
            header.pack(fill=tk.X)
            
            tk.Label(header, text="Уведомления", bg='#1e1e1e', fg='white',
                    font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=10, pady=10)
            
            tk.Button(header, text="✕", bg='#1e1e1e', fg='white',
                     bd=0, command=self.hide).pack(side=tk.RIGHT, padx=10)
            
            if self.notifications:
                for notif in self.notifications[-5:]:
                    self.create_notification_item(notif)
            else:
                tk.Label(self.frame, text="Нет уведомлений", bg='#2d2d2d',
                        fg='#888888', pady=20).pack()
                        
            self.visible = True
            
    def hide(self):
        """Скрыть центр уведомлений"""
        if self.visible:
            self.frame.destroy()
            self.visible = False
            
    def add_notification(self, title, message, icon="🔔"):
        """Добавить уведомление"""
        notif = {
            'title': title,
            'message': message,
            'icon': icon,
            'time': datetime.datetime.now()
        }
        self.notifications.append(notif)
        
        self.show_popup(notif)
        
    def show_popup(self, notif):
        """Показать всплывающее уведомление"""
        popup = tk.Toplevel(self.desktop.root, bg='#2d2d2d')
        popup.overrideredirect(True)
        popup.geometry(f"+{self.desktop.root.winfo_screenwidth()-320}+50")
        
        tk.Label(popup, text=f"{notif['icon']} {notif['title']}", 
                bg='#1e1e1e', fg='white', font=('Segoe UI', 10, 'bold')).pack(fill=tk.X, padx=10, pady=5)
        tk.Label(popup, text=notif['message'], bg='#2d2d2d', fg='white',
                wraplength=250).pack(padx=10, pady=5)
        
        popup.after(3000, popup.destroy)
        
    def create_notification_item(self, notif):
        """Создание элемента уведомления"""
        item = tk.Frame(self.frame, bg='#2d2d2d')
        item.pack(fill=tk.X, padx=5, pady=2)
        
        time_str = notif['time'].strftime("%H:%M")
        
        tk.Label(item, text=f"{notif['icon']} {notif['title']} - {time_str}",
                bg='#2d2d2d', fg='white', anchor='w').pack(fill=tk.X, padx=5, pady=2)
        tk.Label(item, text=notif['message'], bg='#2d2d2d', fg='#aaaaaa',
                anchor='w', wraplength=280).pack(fill=tk.X, padx=5, pady=2)

class StartMenu(tk.Frame):
    """Улучшенное меню Пуск"""
    def __init__(self, desktop):
        super().__init__(desktop.root, bg='#2d2d2d', width=400, height=500)
        self.desktop = desktop
        self.visible = False
        
        profile_frame = tk.Frame(self, bg='#1e1e1e', height=80)
        profile_frame.pack(fill=tk.X)
        profile_frame.pack_propagate(False)
        
        avatar_canvas = tk.Canvas(profile_frame, bg='#3d3d3d', width=50, height=50,
                                 highlightthickness=0)
        avatar_canvas.pack(side=tk.LEFT, padx=15, pady=15)
        avatar_canvas.create_oval(10, 10, 40, 40, fill='#4d4d4d')
        avatar_canvas.create_text(25, 25, text="👤", fill='white', font=('Segoe UI', 16))
        
        user_text = tk.Label(profile_frame, text=os.getlogin(), bg='#1e1e1e', 
                            fg='white', font=('Segoe UI', 12, 'bold'))
        user_text.pack(side=tk.LEFT, padx=10)
        
        search_frame = tk.Frame(self, bg='#2d2d2d')
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.search_entry = tk.Entry(search_frame, bg='#3d3d3d', fg='white',
                                     font=('Segoe UI', 10), insertbackground='white')
        self.search_entry.pack(fill=tk.X, ipady=5)
        self.search_entry.insert(0, "Найти программы...")
        self.search_entry.bind('<FocusIn>', self.on_search_focus_in)
        self.search_entry.bind('<FocusOut>', self.on_search_focus_out)
        
        self.apps_frame = tk.Frame(self, bg='#2d2d2d')
        self.apps_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_apps_list()
        
        actions_frame = tk.Frame(self, bg='#1e1e1e', height=50)
        actions_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        tk.Button(actions_frame, text="⏻ Завершение работы", bg='#1e1e1e', fg='white',
                 bd=0, padx=10, command=self.show_power_options).pack(side=tk.LEFT, padx=5)
        
    def on_search_focus_in(self, event):
        """При фокусе на поиске"""
        if self.search_entry.get() == "Найти программы...":
            self.search_entry.delete(0, tk.END)
            
    def on_search_focus_out(self, event):
        """При потере фокуса"""
        if not self.search_entry.get():
            self.search_entry.insert(0, "Найти программы...")
        
    def create_apps_list(self):
        """Создание списка приложений"""
        apps = [
            ("📝", "Текстовый редактор", self.desktop.open_text_editor),
            ("🧮", "Калькулятор", self.desktop.open_calculator),
            ("📊", "Системный монитор", self.desktop.open_system_monitor),
            ("🎨", "Paint", self.desktop.open_paint),
            ("⚙️", "Настройки", self.desktop.open_settings),
            ("🌐", "Браузер", self.desktop.open_browser),
            ("📁", "Файловый менеджер", self.desktop.open_file_manager),
            ("🎵", "Медиаплеер", self.desktop.open_media_player),
        ]
        
        for icon, name, command in apps:
            app_btn = tk.Button(self.apps_frame, text=f"{icon} {name}",
                               bg='#2d2d2d', fg='white', font=('Segoe UI', 10),
                               anchor='w', padx=10, bd=0, command=command)
            app_btn.pack(fill=tk.X, pady=1)
            
    def show_power_options(self):
        """Показать опции завершения работы"""
        power_menu = tk.Menu(self, tearoff=0, bg='#2d2d2d', fg='white')
        power_menu.add_command(label="🔄 Перезагрузка", command=self.desktop.restart)
        power_menu.add_command(label="⏻ Выключение", command=self.desktop.shutdown)
        power_menu.add_command(label="😴 Сон", command=self.desktop.sleep)
        
        try:
            power_menu.tk_popup(self.winfo_rootx() + 200, self.winfo_rooty() + 400)
        finally:
            power_menu.grab_release()

class ReplOS:
    """Главный класс операционной системы"""
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ReplOS - Полноэкранная ОС")
        self.root.state('zoomed')
        self.root.configure(bg='#1a1a1a')
        
        self.window_manager = WindowManager(self)
        self.system_monitor = SystemMonitor()
        self.notification_center = NotificationCenter(self)
        self.start_menu = StartMenu(self)
        
        self.create_desktop()
        self.create_taskbar()
        
        self.bind_shortcuts()
        
        self.start_system_services()
        
        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)
        
    def create_desktop(self):
        """Создание рабочего стола"""
        self.desktop_area = tk.Frame(self.root, bg='#1a1a1a')
        self.desktop_area.pack(fill=tk.BOTH, expand=True)
        
        self.create_wallpaper()
        
        self.create_desktop_icons()
        
        self.desktop_area.bind('<Button-3>', self.show_desktop_context_menu)
        
    def create_wallpaper(self):
        """Создание обоев рабочего стола"""
        try:
            width = self.root.winfo_screenwidth()
            height = self.root.winfo_screenheight()
            
            canvas = tk.Canvas(self.desktop_area, width=width, height=height,
                              highlightthickness=0)
            canvas.place(x=0, y=0)
            
            for i in range(height):
                color = f'#{int(20 + i/height * 10):02x}{int(20 + i/height * 10):02x}{int(30 + i/height * 15):02x}'
                canvas.create_line(0, i, width, i, fill=color)
        except:
            self.desktop_area.configure(bg='#1a1a1a')
            
    def create_desktop_icons(self):
        """Создание иконок на рабочем столе"""
        icons = [
            ("📁", "Мой компьютер", self.open_file_manager),
            ("🗑️", "Корзина", self.open_trash),
            ("📝", "Документы", self.open_documents),
            ("📊", "Этот ПК", self.open_system_monitor),
        ]
        
        for i, (icon, text, command) in enumerate(icons):
            x = 20
            y = 20 + i * 100
            
            icon_frame = tk.Frame(self.desktop_area, bg='#1a1a1a')
            icon_frame.place(x=x, y=y)
            
            icon_label = tk.Label(icon_frame, text=icon, bg='#1a1a1a', fg='white',
                                 font=('Segoe UI', 32))
            icon_label.pack()
            
            text_label = tk.Label(icon_frame, text=text, bg='#1a1a1a', fg='white',
                                 font=('Segoe UI', 9))
            text_label.pack()
            
            for widget in [icon_frame, icon_label, text_label]:
                widget.bind('<Button-1>', lambda e, cmd=command: cmd())
                widget.bind('<Double-Button-1>', lambda e, cmd=command: cmd())
                
    def create_taskbar(self):
        """Создание панели задач"""
        self.taskbar = Taskbar(self.root, self)
        self.taskbar.update_time()
        
    def bind_shortcuts(self):
        """Привязка горячих клавиш"""
        self.root.bind('<Alt-F4>', lambda e: self.shutdown())
        self.root.bind('<Control-Alt-D>', lambda e: self.show_desktop())
        self.root.bind('<Win>', lambda e: self.toggle_start_menu())
        self.root.bind('<Escape>', lambda e: self.hide_start_menu())
        
    def start_system_services(self):
        """Запуск системных служб"""
        self.update_system_stats()
        
        self.notification_center.add_notification(
            "Добро пожаловать в ReplOS",
            "Полноэкранная операционная система на Python",
            "🎉"
        )
        
    def update_system_stats(self):
        """Обновление системной статистики"""
        self.system_monitor.update_stats()
        self.root.after(1000, self.update_system_stats)
        
    def show_start_menu(self):
        """Показать меню Пуск"""
        if not hasattr(self, 'start_menu') or not self.start_menu.visible:
            self.start_menu.place(x=0, y=self.root.winfo_height() - 500 - 48)
            self.start_menu.visible = True
        else:
            self.hide_start_menu()
            
    def hide_start_menu(self):
        """Скрыть меню Пуск"""
        if hasattr(self, 'start_menu') and self.start_menu.visible:
            self.start_menu.place_forget()
            self.start_menu.visible = False
            
    def toggle_start_menu(self):
        """Переключение меню Пуск"""
        if hasattr(self, 'start_menu'):
            if self.start_menu.visible:
                self.hide_start_menu()
            else:
                self.show_start_menu()
                
    def show_desktop(self):
        """Показать рабочий стол (свернуть все окна)"""
        for window in self.window_manager.windows:
            self.window_manager.minimize_window(window)
            
    def show_desktop_context_menu(self, event):
        """Показать контекстное меню рабочего стола"""
        menu = tk.Menu(self.root, tearoff=0, bg='#2d2d2d', fg='white')
        
        menu.add_command(label="Обновить", command=lambda: None)
        menu.add_separator()
        menu.add_command(label="Создать папку", command=self.create_new_folder)
        menu.add_command(label="Создать ярлык", command=self.create_shortcut)
        menu.add_separator()
        menu.add_command(label="Вид", command=self.open_display_settings)
        menu.add_command(label="Персонализация", command=self.open_personalization)
        menu.add_separator()
        menu.add_command(label="Обновить рабочий стол", command=self.refresh_desktop)
        
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
            
    def toggle_window(self, window):
        """Переключение состояния окна"""
        if window in self.window_manager.minimized_windows:
            self.window_manager.restore_window(window)
        else:
            self.window_manager.minimize_window(window)
            
    def restart(self):
        """Перезагрузка системы"""
        if messagebox.askyesno("Перезагрузка", "Перезагрузить систему?", parent=self.root):
            self.notification_center.add_notification(
                "Система перезагружается",
                "Сохранение данных перед перезагрузкой...",
                "🔄"
            )
            self.root.after(2000, self._do_restart)
            
    def _do_restart(self):
        """Фактическая перезагрузка"""
        self.window_manager.close_all_windows()
        self.root.after(1000, lambda: messagebox.showinfo("ReplOS", "Система перезагружена!"))
        
    def shutdown(self):
        """Выключение системы"""
        if messagebox.askyesno("Выключение", "Завершить работу ReplOS?", parent=self.root):
            self.notification_center.add_notification(
                "Завершение работы",
                "Сохранение состояния системы...",
                "⏻"
            )
            self.root.after(2000, self._do_shutdown)
            
    def _do_shutdown(self):
        """Фактическое выключение"""
        self.root.quit()
        self.root.destroy()
        
    def sleep(self):
        """Режим сна"""
        self.notification_center.add_notification(
            "Режим сна",
            "Система переходит в режим пониженного энергопотребления",
            "😴"
        )
        
    def open_text_editor(self):
        """Открыть текстовый редактор"""
        window = TextEditor(self.root, self)
        self.window_manager.add_window(window)
        
    def open_calculator(self):
        """Открыть калькулятор"""
        window = Calculator(self.root, self)
        self.window_manager.add_window(window)
        
    def open_system_monitor(self):
        """Открыть системный монитор"""
        window = SystemMonitorWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def open_paint(self):
        """Открыть Paint"""
        window = PaintWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def open_settings(self):
        """Открыть настройки"""
        window = SettingsWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def open_browser(self):
        """Открыть браузер"""
        window = BrowserWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def open_file_manager(self):
        """Открыть файловый менеджер"""
        window = FileManagerWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def open_media_player(self):
        """Открыть медиаплеер"""
        window = MediaPlayerWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def open_trash(self):
        """Открыть корзину"""
        messagebox.showinfo("Корзина", "Корзина пуста", parent=self.root)
        
    def open_documents(self):
        """Открыть документы"""
        self.open_file_manager()
        
    def open_display_settings(self):
        """Открыть настройки экрана"""
        window = DisplaySettingsWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def open_personalization(self):
        """Открыть персонализацию"""
        window = PersonalizationWindow(self.root, self)
        self.window_manager.add_window(window)
        
    def create_new_folder(self):
        """Создать новую папку"""
        name = simpledialog.askstring("Новая папка", "Введите имя папки:", parent=self.root)
        if name:
            messagebox.showinfo("Успешно", f"Папка '{name}' создана", parent=self.root)
            
    def create_shortcut(self):
        """Создать ярлык"""
        messagebox.showinfo("Ярлык", "Функция создания ярлыков", parent=self.root)
        
    def refresh_desktop(self):
        """Обновить рабочий стол"""
        self.desktop_area.update()
        
    def run(self):
        """Запуск системы"""
        self.root.mainloop()

class ApplicationWindow:
    """Базовый класс для окон приложений"""
    def __init__(self, parent, title, icon_text, os_instance):
        self.os = os_instance
        self.title = title
        self.icon_text = icon_text
        
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("800x600")
        self.window.configure(bg='#2d2d2d')
        
        self.create_title_bar()
        self.create_menu_bar()
        self.create_status_bar()
        
        self.content = tk.Frame(self.window, bg='#2d2d2d')
        self.content.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        self.active = False
        self.window_id = None
        
    def create_title_bar(self):
        """Создание кастомной строки заголовка"""
        self.title_bar = tk.Frame(self.window, bg='#1a1a1a', height=32)
        self.title_bar.pack(fill=tk.X)
        self.title_bar.pack_propagate(False)
        
        title_label = tk.Label(self.title_bar, text=f"  {self.icon_text} {self.title}  ", 
                               bg='#1a1a1a', fg='white', font=('Segoe UI', 10))
        title_label.pack(side=tk.LEFT)
        
        buttons_frame = tk.Frame(self.title_bar, bg='#1a1a1a')
        buttons_frame.pack(side=tk.RIGHT)
        
        self.minimize_btn = tk.Button(buttons_frame, text="─", bg='#1a1a1a', fg='white',
                                      bd=0, padx=10, font=('Segoe UI', 12),
                                      command=self.minimize)
        self.minimize_btn.pack(side=tk.LEFT)
        
        self.maximize_btn = tk.Button(buttons_frame, text="□", bg='#1a1a1a', fg='white',
                                      bd=0, padx=10, font=('Segoe UI', 12),
                                      command=self.toggle_maximize)
        self.maximize_btn.pack(side=tk.LEFT)
        
        self.close_btn = tk.Button(buttons_frame, text="✕", bg='#cc0000', fg='white',
                                    bd=0, padx=10, font=('Segoe UI', 12),
                                    command=self.close)
        self.close_btn.pack(side=tk.LEFT)
        
        self.title_bar.bind('<Button-1>', self.start_move)
        self.title_bar.bind('<B1-Motion>', self.on_move)
        
    def create_menu_bar(self):
        """Создание строки меню"""
        self.menu_bar = tk.Frame(self.window, bg='#2d2d2d', height=25)
        self.menu_bar.pack(fill=tk.X)
        
    def create_status_bar(self):
        """Создание строки состояния"""
        self.status_bar = tk.Frame(self.window, bg='#1a1a1a', height=25)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.status_label = tk.Label(self.status_bar, bg='#1a1a1a', fg='#aaaaaa',
                                     anchor='w', padx=5)
        self.status_label.pack(side=tk.LEFT)
        
    def start_move(self, event):
        """Начало перетаскивания окна"""
        self.x = event.x
        self.y = event.y
        
    def on_move(self, event):
        """Перетаскивание окна"""
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.window.winfo_x() + deltax
        y = self.window.winfo_y() + deltay
        self.window.geometry(f"+{x}+{y}")
        
    def minimize(self):
        """Свернуть окно"""
        self.os.window_manager.minimize_window(self)
        
    def toggle_maximize(self):
        """Развернуть/восстановить окно"""
        if hasattr(self, '_zoomed') and self._zoomed:
            self.window.geometry(self._normal_geometry)
            self._zoomed = False
            self.maximize_btn.config(text="□")
        else:
            self._normal_geometry = self.window.geometry()
            screen_width = self.window.winfo_screenwidth()
            screen_height = self.window.winfo_screenheight() - 48
            self.window.geometry(f"{screen_width}x{screen_height}+0+0")
            self._zoomed = True
            self.maximize_btn.config(text="❐")
            
    def set_active(self, active):
        """Установка активного состояния"""
        self.active = active
        if active:
            self.title_bar.config(bg='#2d2d2d')
        else:
            self.title_bar.config(bg='#1a1a1a')
            
    def close(self):
        """Закрытие окна"""
        self.os.window_manager.remove_window(self)
        self.window.destroy()
        
    def set_status(self, text):
        """Установка текста в строке состояния"""
        self.status_label.config(text=text)

class TextEditor(ApplicationWindow):
    """Улучшенный текстовый редактор"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Текстовый редактор", "📝", os_instance)
        
        self.create_editor_menu()
        self.create_toolbar()
        self.create_text_area()
        
        self.current_file = None
        self.set_status("Готов")
        
    def create_editor_menu(self):
        """Создание меню редактора"""
        menubar = tk.Menu(self.menu_bar, bg='#2d2d2d', fg='white')
        
        file_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white')
        file_menu.add_command(label="Новый", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Открыть...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Сохранить", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Сохранить как...", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.close)
        menubar.add_cascade(label="Файл", menu=file_menu)
        
        edit_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white')
        edit_menu.add_command(label="Отменить", command=lambda: self.text_area.edit_undo(), accelerator="Ctrl+Z")
        edit_menu.add_command(label="Повторить", command=lambda: self.text_area.edit_redo(), accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Вырезать", command=lambda: self.text_area.event_generate('<<Cut>>'), accelerator="Ctrl+X")
        edit_menu.add_command(label="Копировать", command=lambda: self.text_area.event_generate('<<Copy>>'), accelerator="Ctrl+C")
        edit_menu.add_command(label="Вставить", command=lambda: self.text_area.event_generate('<<Paste>>'), accelerator="Ctrl+V")
        menubar.add_cascade(label="Правка", menu=edit_menu)
        
        view_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white')
        view_menu.add_command(label="Увеличить", command=self.zoom_in, accelerator="Ctrl++")
        view_menu.add_command(label="Уменьшить", command=self.zoom_out, accelerator="Ctrl+-")
        view_menu.add_command(label="Сбросить масштаб", command=self.zoom_reset)
        menubar.add_cascade(label="Вид", menu=view_menu)
        
        self.window.config(menu=menubar)
        
    def create_toolbar(self):
        """Создание панели инструментов"""
        toolbar = tk.Frame(self.content, bg='#2d2d2d', height=40)
        toolbar.pack(fill=tk.X, padx=2, pady=2)
        
        buttons = [
            ("📄", "Новый", self.new_file),
            ("📂", "Открыть", self.open_file),
            ("💾", "Сохранить", self.save_file),
            ("✂️", "Вырезать", lambda: self.text_area.event_generate('<<Cut>>')),
            ("📋", "Копировать", lambda: self.text_area.event_generate('<<Copy>>')),
            ("📌", "Вставить", lambda: self.text_area.event_generate('<<Paste>>')),
        ]
        
        for icon, tooltip, command in buttons:
            btn = tk.Button(toolbar, text=icon, bg='#404040', fg='white',
                           font=('Segoe UI', 12), command=command)
            btn.pack(side=tk.LEFT, padx=1)
            
    def create_text_area(self):
        """Создание текстовой области с нумерацией строк"""
        text_frame = tk.Frame(self.content, bg='#2d2d2d')
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.line_numbers = tk.Canvas(text_frame, width=40, bg='#1a1a1a',
                                      highlightthickness=0)
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        self.text_area = scrolledtext.ScrolledText(text_frame, bg='#1a1a1a', 
                                                   fg='white', insertbackground='white',
                                                   font=('Consolas', 11), wrap=tk.WORD,
                                                   undo=True)
        self.text_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.text_area.bind('<Key>', self.update_line_numbers)
        self.text_area.bind('<MouseWheel>', self.update_line_numbers)
        self.update_line_numbers()
        
        self.window.bind('<Control-n>', lambda e: self.new_file())
        self.window.bind('<Control-o>', lambda e: self.open_file())
        self.window.bind('<Control-s>', lambda e: self.save_file())
        self.window.bind('<Control-plus>', lambda e: self.zoom_in())
        self.window.bind('<Control-minus>', lambda e: self.zoom_out())
        
    def update_line_numbers(self, event=None):
        """Обновление номеров строк"""
        self.line_numbers.delete('all')
        
        if not self.text_area.get(1.0, tk.END).strip():
            return
            
        i = self.text_area.index('@0,0')
        while True:
            dline = self.text_area.dlineinfo(i)
            if dline is None:
                break
            y = dline[1]
            line_num = str(i).split('.')[0]
            self.line_numbers.create_text(20, y, anchor='ne', text=line_num,
                                         fill='#888888', font=('Consolas', 10))
            i = self.text_area.index(f'{i}+1line')
            
    def new_file(self):
        self.text_area.delete(1.0, tk.END)
        self.current_file = None
        self.window.title("Текстовый редактор - Новый файл")
        self.set_status("Новый файл")
        
    def open_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            parent=self.window)
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    self.text_area.delete(1.0, tk.END)
                    self.text_area.insert(1.0, file.read())
                self.current_file = filename
                self.window.title(f"Текстовый редактор - {os.path.basename(filename)}")
                self.set_status(f"Открыт файл: {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось открыть файл: {e}")
                
    def save_file(self):
        if self.current_file:
            try:
                with open(self.current_file, 'w', encoding='utf-8') as file:
                    file.write(self.text_area.get(1.0, tk.END))
                self.set_status(f"Файл сохранен: {self.current_file}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")
        else:
            self.save_as_file()
            
    def save_as_file(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            parent=self.window)
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write(self.text_area.get(1.0, tk.END))
                self.current_file = filename
                self.window.title(f"Текстовый редактор - {os.path.basename(filename)}")
                self.set_status(f"Файл сохранен как: {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")
                
    def zoom_in(self):
        """Увеличить масштаб"""
        font = self.text_area.cget('font')
        size = int(font.split()[1]) if ' ' in font else 11
        self.text_area.config(font=('Consolas', size + 1))
        
    def zoom_out(self):
        """Уменьшить масштаб"""
        font = self.text_area.cget('font')
        size = int(font.split()[1]) if ' ' in font else 11
        if size > 8:
            self.text_area.config(font=('Consolas', size - 1))
            
    def zoom_reset(self):
        """Сбросить масштаб"""
        self.text_area.config(font=('Consolas', 11))

class SystemMonitorWindow(ApplicationWindow):
    """Окно системного монитора"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Системный монитор", "📊", os_instance)
        self.window.geometry("600x400")
        
        self.notebook = ttk.Notebook(self.content)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self.performance_tab = tk.Frame(self.notebook, bg='#2d2d2d')
        self.notebook.add(self.performance_tab, text='Производительность')
        self.create_performance_tab()
        
        self.processes_tab = tk.Frame(self.notebook, bg='#2d2d2d')
        self.notebook.add(self.processes_tab, text='Процессы')
        self.create_processes_tab()
        
        self.system_tab = tk.Frame(self.notebook, bg='#2d2d2d')
        self.notebook.add(self.system_tab, text='Система')
        self.create_system_tab()
        
        self.update_stats()
        
    def create_performance_tab(self):
        """Создание вкладки производительности"""
        cpu_frame = tk.LabelFrame(self.performance_tab, text="Центральный процессор",
                                  bg='#2d2d2d', fg='white', font=('Segoe UI', 10))
        cpu_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.cpu_label = tk.Label(cpu_frame, text="Загрузка CPU: 0%",
                                  bg='#2d2d2d', fg='white', font=('Segoe UI', 9))
        self.cpu_label.pack(anchor='w', padx=5, pady=2)
        
        self.cpu_progress = ttk.Progressbar(cpu_frame, length=300, mode='determinate')
        self.cpu_progress.pack(padx=5, pady=5)
        
        memory_frame = tk.LabelFrame(self.performance_tab, text="Память",
                                     bg='#2d2d2d', fg='white', font=('Segoe UI', 10))
        memory_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.memory_label = tk.Label(memory_frame, text="Использование памяти: 0%",
                                     bg='#2d2d2d', fg='white', font=('Segoe UI', 9))
        self.memory_label.pack(anchor='w', padx=5, pady=2)
        
        self.memory_progress = ttk.Progressbar(memory_frame, length=300, mode='determinate')
        self.memory_progress.pack(padx=5, pady=5)
        
        disk_frame = tk.LabelFrame(self.performance_tab, text="Диск",
                                   bg='#2d2d2d', fg='white', font=('Segoe UI', 10))
        disk_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.disk_label = tk.Label(disk_frame, text="Использование диска: 0%",
                                   bg='#2d2d2d', fg='white', font=('Segoe UI', 9))
        self.disk_label.pack(anchor='w', padx=5, pady=2)
        
        self.disk_progress = ttk.Progressbar(disk_frame, length=300, mode='determinate')
        self.disk_progress.pack(padx=5, pady=5)
        
    def create_processes_tab(self):
        """Создание вкладки процессов"""
        columns = ('PID', 'Имя', 'Тип', 'CPU %', 'Память (МБ)', 'Время запуска')
        self.process_tree = ttk.Treeview(self.processes_tab, columns=columns, show='headings')
        
        for col in columns:
            self.process_tree.heading(col, text=col)
            self.process_tree.column(col, width=100)
            
        self.process_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        refresh_btn = tk.Button(self.processes_tab, text="Обновить",
                               command=self.refresh_processes,
                               bg='#404040', fg='white')
        refresh_btn.pack(pady=5)
        
    def create_system_tab(self):
        """Создание вкладки системы"""
        self.system_text = tk.Text(self.system_tab, bg='#1a1a1a', fg='white',
                                   font=('Consolas', 10), wrap=tk.WORD)
        self.system_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
    def update_stats(self):
        """Обновление статистики"""
        stats = self.os.system_monitor
        
        self.cpu_label.config(text=f"Загрузка CPU: {stats.cpu_percent}%")
        self.cpu_progress['value'] = stats.cpu_percent
        
        self.memory_label.config(text=f"Использование памяти: {stats.memory_percent}%")
        self.memory_progress['value'] = stats.memory_percent
        
        self.disk_label.config(text=f"Использование диска: {stats.disk_usage}%")
        self.disk_progress['value'] = stats.disk_usage
        
        self.update_system_info()
        
        self.window.after(2000, self.update_stats)
        
    def update_system_info(self):
        """Обновление системной информации"""
        info = self.os.system_monitor.get_system_info()
        
        text = f"""
╔══════════════════════════════════════════════╗
║           ИНФОРМАЦИЯ О СИСТЕМЕ               ║
╚══════════════════════════════════════════════╝

Операционная система: {info['os']}
Версия: {info['os_version']}
Имя компьютера: {info['hostname']}

Процессор: {info['processor']}

Python: {info['python_version'].split()[0]}

Время работы: {info['uptime']}

Открытых окон: {len(self.os.window_manager.windows)}
Активных процессов: {len(self.os.window_manager.windows) + 2}
        """
        
        self.system_text.delete(1.0, tk.END)
        self.system_text.insert(1.0, text)
        
    def refresh_processes(self):
        """Обновление списка процессов"""
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
            
        processes = [
            (1, "System", "Ядро", 2, 150, "00:00"),
            (2, "ReplOS Desktop", "Графическая оболочка", 5, 200, "00:00"),
        ]
        
        for i, window in enumerate(self.os.window_manager.windows):
            pid = 100 + i
            name = window.title
            proc_type = "Приложение"
            cpu = random.randint(1, 10)
            memory = random.randint(20, 100)
            start_time = "00:00"
            
            processes.append((pid, name, proc_type, cpu, memory, start_time))
            
        for proc in processes:
            self.process_tree.insert('', tk.END, values=proc)

class Calculator(ApplicationWindow):
    """Калькулятор"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Калькулятор", "🧮", os_instance)
        self.window.geometry("300x400")
        self.create_calculator_ui()
        
    def create_calculator_ui(self):
        """Создание интерфейса калькулятора"""
        self.expression = ""
        self.result_var = tk.StringVar()
        
        entry_frame = tk.Frame(self.content, bg='#2d2d2d')
        entry_frame.pack(fill=tk.X, padx=10, pady=10)
        
        entry = tk.Entry(entry_frame, textvariable=self.result_var, font=('Segoe UI', 16),
                        bg='#1a1a1a', fg='white', justify=tk.RIGHT, bd=0)
        entry.pack(fill=tk.X, ipady=10)
        
        buttons_frame = tk.Frame(self.content, bg='#2d2d2d')
        buttons_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        buttons = [
            ['7', '8', '9', '/'],
            ['4', '5', '6', '*'],
            ['1', '2', '3', '-'],
            ['0', '.', '=', '+']
        ]
        
        for row in buttons:
            row_frame = tk.Frame(buttons_frame, bg='#2d2d2d')
            row_frame.pack(fill=tk.X, pady=2)
            
            for btn_text in row:
                btn = tk.Button(row_frame, text=btn_text, font=('Segoe UI', 14),
                              bg='#404040', fg='white', bd=0,
                              command=lambda x=btn_text: self.button_click(x))
                btn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2, pady=2)
                
        clear_btn = tk.Button(buttons_frame, text="C", font=('Segoe UI', 14),
                             bg='#cc0000', fg='white', bd=0,
                             command=self.clear)
        clear_btn.pack(fill=tk.X, pady=5)
        
    def button_click(self, value):
        """Обработка нажатия кнопок"""
        if value == '=':
            try:
                result = eval(self.expression)
                self.result_var.set(result)
                self.expression = str(result)
            except:
                self.result_var.set("Ошибка")
                self.expression = ""
        else:
            self.expression += str(value)
            self.result_var.set(self.expression)
            
    def clear(self):
        """Очистка"""
        self.expression = ""
        self.result_var.set("")

class PaintWindow(ApplicationWindow):
    """Улучшенный графический редактор"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Paint", "🎨", os_instance)
        self.window.geometry("800x600")
        
        self.color = 'white'
        self.brush_size = 5
        self.drawing = False
        self.last_x = None
        self.last_y = None
        self.tool = 'brush'
        
        self.create_toolbar()
        self.create_canvas()
        self.create_color_palette()
        
    def create_toolbar(self):
        """Создание панели инструментов"""
        toolbar = tk.Frame(self.content, bg='#2d2d2d', height=60)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        tools_frame = tk.Frame(toolbar, bg='#2d2d2d')
        tools_frame.pack(side=tk.LEFT)
        
        tools = [
            ("🖌️", "Кисть", 'brush'),
            ("📏", "Линия", 'line'),
            ("⬜", "Прямоугольник", 'rect'),
            ("⚪", "Овал", 'oval'),
            ("🧽", "Ластик", 'eraser'),
        ]
        
        for icon, tooltip, tool_name in tools:
            btn = tk.Button(tools_frame, text=icon, bg='#404040', fg='white',
                           font=('Segoe UI', 14), width=3,
                           command=lambda t=tool_name: self.set_tool(t))
            btn.pack(side=tk.LEFT, padx=2)
            
        size_frame = tk.Frame(toolbar, bg='#2d2d2d')
        size_frame.pack(side=tk.LEFT, padx=20)
        
        tk.Label(size_frame, text="Размер:", bg='#2d2d2d', fg='white').pack(side=tk.LEFT)
        
        self.size_scale = tk.Scale(size_frame, from_=1, to=50, orient=tk.HORIZONTAL,
                                   bg='#2d2d2d', fg='white', highlightbackground='#404040',
                                   length=100)
        self.size_scale.set(5)
        self.size_scale.pack(side=tk.LEFT, padx=5)
        
        actions_frame = tk.Frame(toolbar, bg='#2d2d2d')
        actions_frame.pack(side=tk.RIGHT)
        
        tk.Button(actions_frame, text="Очистить", command=self.clear_canvas,
                 bg='#404040', fg='white').pack(side=tk.LEFT, padx=2)
        tk.Button(actions_frame, text="Сохранить", command=self.save_image,
                 bg='#404040', fg='white').pack(side=tk.LEFT, padx=2)
        
    def create_canvas(self):
        """Создание холста для рисования"""
        canvas_frame = tk.Frame(self.content, bg='#2d2d2d')
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.canvas = tk.Canvas(canvas_frame, bg='#1a1a1a', highlightbackground='#404040',
                                width=700, height=400)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.canvas.bind('<Button-1>', self.start_draw)
        self.canvas.bind('<B1-Motion>', self.draw)
        self.canvas.bind('<ButtonRelease-1>', self.stop_draw)
        
    def create_color_palette(self):
        """Создание палитры цветов"""
        colors_frame = tk.Frame(self.content, bg='#2d2d2d', height=40)
        colors_frame.pack(fill=tk.X, padx=5, pady=5)
        
        colors = ['white', 'red', 'green', 'blue', 'yellow', 'cyan', 'magenta',
                  'orange', 'purple', 'brown', 'pink', 'gray', 'black']
        
        for color in colors:
            btn = tk.Button(colors_frame, bg=color, width=3, height=1,
                          command=lambda c=color: self.set_color(c))
            btn.pack(side=tk.LEFT, padx=1)
            
    def set_tool(self, tool):
        """Установка инструмента"""
        self.tool = tool
        if tool == 'eraser':
            self.color = '#1a1a1a'
        self.set_status(f"Инструмент: {tool}")
        
    def set_color(self, color):
        """Установка цвета"""
        self.color = color
        if self.tool == 'eraser':
            self.tool = 'brush'
        self.set_status(f"Цвет: {color}")
        
    def start_draw(self, event):
        """Начало рисования"""
        self.drawing = True
        self.last_x = event.x
        self.last_y = event.y
        
        if self.tool in ['rect', 'oval']:
            self.start_x = event.x
            self.start_y = event.y
            
    def draw(self, event):
        """Процесс рисования"""
        if not self.drawing:
            return
            
        x, y = event.x, event.y
        size = self.size_scale.get()
        
        if self.tool == 'brush':
            if self.last_x and self.last_y:
                self.canvas.create_line(self.last_x, self.last_y, x, y,
                                       fill=self.color, width=size,
                                       capstyle=tk.ROUND, smooth=True)
            self.canvas.create_oval(x - size/2, y - size/2,
                                   x + size/2, y + size/2,
                                   fill=self.color, outline=self.color)
                                   
        elif self.tool == 'eraser':
            if self.last_x and self.last_y:
                self.canvas.create_line(self.last_x, self.last_y, x, y,
                                       fill='#1a1a1a', width=size,
                                       capstyle=tk.ROUND, smooth=True)
            self.canvas.create_oval(x - size/2, y - size/2,
                                   x + size/2, y + size/2,
                                   fill='#1a1a1a', outline='#1a1a1a')
                                   
        elif self.tool == 'line':
            self.canvas.delete('temp_line')
            self.canvas.create_line(self.start_x, self.start_y, x, y,
                                   fill=self.color, width=size,
                                   tags='temp_line')
                                   
        elif self.tool == 'rect':
            self.canvas.delete('temp_rect')
            self.canvas.create_rectangle(self.start_x, self.start_y, x, y,
                                        outline=self.color, width=size,
                                        tags='temp_rect')
                                        
        elif self.tool == 'oval':
            self.canvas.delete('temp_oval')
            self.canvas.create_oval(self.start_x, self.start_y, x, y,
                                   outline=self.color, width=size,
                                   tags='temp_oval')
                                   
        self.last_x = x
        self.last_y = y
        
    def stop_draw(self, event):
        """Окончание рисования"""
        if self.tool in ['line', 'rect', 'oval']:
            x, y = event.x, event.y
            size = self.size_scale.get()
            
            if self.tool == 'line':
                self.canvas.create_line(self.start_x, self.start_y, x, y,
                                       fill=self.color, width=size)
            elif self.tool == 'rect':
                self.canvas.create_rectangle(self.start_x, self.start_y, x, y,
                                           outline=self.color, width=size)
            elif self.tool == 'oval':
                self.canvas.create_oval(self.start_x, self.start_y, x, y,
                                       outline=self.color, width=size)
                                       
            self.canvas.delete('temp_line', 'temp_rect', 'temp_oval')
            
        self.drawing = False
        self.last_x = None
        self.last_y = None
        
    def clear_canvas(self):
        """Очистка холста"""
        self.canvas.delete('all')
        
    def save_image(self):
        """Сохранение изображения"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            parent=self.window)
        if filename:
            messagebox.showinfo("Сохранение", f"Изображение сохранено как {filename}")

class SettingsWindow(ApplicationWindow):
    """Окно настроек"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Настройки", "⚙️", os_instance)
        self.window.geometry("600x500")
        
        self.create_settings_tree()
        
    def create_settings_tree(self):
        """Создание дерева настроек"""
        left_frame = tk.Frame(self.content, bg='#2d2d2d', width=150)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        left_frame.pack_propagate(False)
        
        categories = [
            ("Система", self.show_system_settings),
            ("Экран", self.show_display_settings),
            ("Персонализация", self.show_personalization),
            ("Приложения", self.show_apps_settings),
            ("Сеть", self.show_network_settings),
            ("Обновления", self.show_update_settings),
        ]
        
        for cat, command in categories:
            btn = tk.Button(left_frame, text=cat, bg='#404040', fg='white',
                           font=('Segoe UI', 10), anchor='w', padx=10,
                           command=command)
            btn.pack(fill=tk.X, pady=1)
            
        self.right_frame = tk.Frame(self.content, bg='#2d2d2d')
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.show_system_settings()
        
    def show_system_settings(self):
        """Показать настройки системы"""
        self.clear_right_frame()
        
        tk.Label(self.right_frame, text="Система", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=10)
                
        settings = [
            ("Имя компьютера", "ReplOS-PC"),
            ("Версия ОС", "ReplOS 1.0"),
            ("Разрядность", "64-bit"),
            ("Процессор", platform.processor()),
            ("Оперативная память", "8 GB"),
        ]
        
        for label, value in settings:
            frame = tk.Frame(self.right_frame, bg='#2d2d2d')
            frame.pack(fill=tk.X, pady=2)
            
            tk.Label(frame, text=label + ":", bg='#2d2d2d', fg='#aaaaaa',
                    width=15, anchor='w').pack(side=tk.LEFT)
            tk.Label(frame, text=value, bg='#2d2d2d', fg='white',
                    anchor='w').pack(side=tk.LEFT, padx=10)
                    
    def show_display_settings(self):
        """Показать настройки экрана"""
        self.clear_right_frame()
        
        tk.Label(self.right_frame, text="Экран", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=10)
                
        brightness_frame = tk.Frame(self.right_frame, bg='#2d2d2d')
        brightness_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(brightness_frame, text="Яркость:", bg='#2d2d2d', fg='white').pack(side=tk.LEFT)
        brightness_scale = tk.Scale(brightness_frame, from_=0, to=100, orient=tk.HORIZONTAL,
                                   bg='#2d2d2d', fg='white', highlightbackground='#404040')
        brightness_scale.set(80)
        brightness_scale.pack(side=tk.LEFT, padx=10)
        
        res_frame = tk.Frame(self.right_frame, bg='#2d2d2d')
        res_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(res_frame, text="Разрешение:", bg='#2d2d2d', fg='white').pack(side=tk.LEFT)
        resolutions = ['1920x1080', '1366x768', '1280x720', '1024x768']
        res_var = tk.StringVar(value='1920x1080')
        res_menu = tk.OptionMenu(res_frame, res_var, *resolutions)
        res_menu.config(bg='#404040', fg='white')
        res_menu.pack(side=tk.LEFT, padx=10)
        
    def show_personalization(self):
        """Показать персонализацию"""
        self.clear_right_frame()
        
        tk.Label(self.right_frame, text="Персонализация", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=10)
                
        theme_frame = tk.Frame(self.right_frame, bg='#2d2d2d')
        theme_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(theme_frame, text="Тема:", bg='#2d2d2d', fg='white').pack(side=tk.LEFT)
        themes = ['Темная', 'Светлая', 'Синяя', 'Контрастная']
        theme_var = tk.StringVar(value='Темная')
        theme_menu = tk.OptionMenu(theme_frame, theme_var, *themes)
        theme_menu.config(bg='#404040', fg='white')
        theme_menu.pack(side=tk.LEFT, padx=10)
        
        color_frame = tk.Frame(self.right_frame, bg='#2d2d2d')
        color_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(color_frame, text="Цвет акцента:", bg='#2d2d2d', fg='white').pack(side=tk.LEFT)
        color_btn = tk.Button(color_frame, bg='#0078d7', width=5,
                             command=self.choose_color)
        color_btn.pack(side=tk.LEFT, padx=10)
        
    def show_apps_settings(self):
        """Показать настройки приложений"""
        self.clear_right_frame()
        
        tk.Label(self.right_frame, text="Приложения", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=10)
        
        apps = [
            ("Текстовый редактор", "Установлено", "1.0"),
            ("Калькулятор", "Установлено", "1.0"),
            ("Paint", "Установлено", "1.0"),
            ("Браузер", "Не установлено", "-"),
            ("Медиаплеер", "Не установлено", "-"),
        ]
        
        for app, status, version in apps:
            frame = tk.Frame(self.right_frame, bg='#2d2d2d')
            frame.pack(fill=tk.X, pady=2)
            
            tk.Label(frame, text=app, bg='#2d2d2d', fg='white',
                    width=20, anchor='w').pack(side=tk.LEFT)
            tk.Label(frame, text=status, bg='#2d2d2d',
                    fg='#00ff00' if status == "Установлено" else '#ff0000',
                    width=15).pack(side=tk.LEFT)
            tk.Label(frame, text=version, bg='#2d2d2d', fg='#aaaaaa',
                    width=10).pack(side=tk.LEFT)
                    
    def show_network_settings(self):
        """Показать сетевые настройки"""
        self.clear_right_frame()
        
        tk.Label(self.right_frame, text="Сеть", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=10)
                
        network_info = [
            ("Состояние", "Подключено"),
            ("Тип подключения", "Ethernet"),
            ("IP-адрес", "192.168.1.100"),
            ("DNS-сервер", "8.8.8.8"),
            ("Скорость", "100 Mbps"),
        ]
        
        for label, value in network_info:
            frame = tk.Frame(self.right_frame, bg='#2d2d2d')
            frame.pack(fill=tk.X, pady=2)
            
            tk.Label(frame, text=label + ":", bg='#2d2d2d', fg='#aaaaaa',
                    width=15, anchor='w').pack(side=tk.LEFT)
            tk.Label(frame, text=value, bg='#2d2d2d', fg='white').pack(side=tk.LEFT, padx=10)
            
    def show_update_settings(self):
        """Показать настройки обновлений"""
        self.clear_right_frame()
        
        tk.Label(self.right_frame, text="Обновления", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=10)
                
        tk.Label(self.right_frame, text="Текущая версия: ReplOS 1.0", 
                bg='#2d2d2d', fg='white').pack(anchor='w', pady=5)
        tk.Label(self.right_frame, text="Доступных обновлений нет", 
                bg='#2d2d2d', fg='#00ff00').pack(anchor='w', pady=5)
                
        tk.Button(self.right_frame, text="Проверить обновления",
                 bg='#404040', fg='white', padx=20, pady=5).pack(pady=10)
                 
    def choose_color(self):
        """Выбор цвета"""
        color = colorchooser.askcolor(parent=self.window, title="Выберите цвет акцента")
        if color[1]:
            pass
            
    def clear_right_frame(self):
        """Очистка правой панели"""
        for widget in self.right_frame.winfo_children():
            widget.destroy()

class BrowserWindow(ApplicationWindow):
    """Простой браузер"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Браузер", "🌐", os_instance)
        self.window.geometry("900x600")
        
        self.create_browser_ui()
        
    def create_browser_ui(self):
        """Создание интерфейса браузера"""
        nav_frame = tk.Frame(self.content, bg='#2d2d2d')
        nav_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(nav_frame, text="←", bg='#404040', fg='white',
                 font=('Segoe UI', 12), width=3).pack(side=tk.LEFT, padx=1)
        tk.Button(nav_frame, text="→", bg='#404040', fg='white',
                 font=('Segoe UI', 12), width=3).pack(side=tk.LEFT, padx=1)
        tk.Button(nav_frame, text="↻", bg='#404040', fg='white',
                 font=('Segoe UI', 12), width=3).pack(side=tk.LEFT, padx=1)
                 
        self.url_entry = tk.Entry(nav_frame, bg='#1a1a1a', fg='white',
                                  font=('Segoe UI', 10), insertbackground='white')
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.url_entry.insert(0, "https://www.google.com")
        self.url_entry.bind('<Return>', self.navigate)
        
        tk.Button(nav_frame, text="Перейти", bg='#404040', fg='white',
                 command=self.navigate).pack(side=tk.LEFT, padx=1)
                 
        tabs_frame = tk.Frame(self.content, bg='#2d2d2d')
        tabs_frame.pack(fill=tk.X, pady=5)
        
        tab1 = tk.Button(tabs_frame, text="Новая вкладка", bg='#404040', fg='white')
        tab1.pack(side=tk.LEFT, padx=1)
        
        self.view_frame = tk.Frame(self.content, bg='#1a1a1a')
        self.view_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(self.view_frame, text="🌐 Браузер\n\nЗдесь будет отображаться веб-страница", 
                bg='#1a1a1a', fg='#aaaaaa', font=('Segoe UI', 16)).pack(expand=True)
                
    def navigate(self, event=None):
        """Навигация по URL"""
        url = self.url_entry.get()
        if url:
            self.set_status(f"Загрузка: {url}")

class FileManagerWindow(ApplicationWindow):
    """Файловый менеджер"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Файловый менеджер", "📁", os_instance)
        self.window.geometry("800x500")
        self.current_path = os.path.expanduser("~")
        
        self.create_file_manager_ui()
        self.load_files()
        
    def create_file_manager_ui(self):
        """Создание интерфейса файлового менеджера"""
        toolbar = tk.Frame(self.content, bg='#2d2d2d', height=40)
        toolbar.pack(fill=tk.X)
        
        tk.Button(toolbar, text="←", bg='#404040', fg='white',
                 width=3).pack(side=tk.LEFT, padx=1)
        tk.Button(toolbar, text="↑", bg='#404040', fg='white',
                 width=3, command=self.go_up).pack(side=tk.LEFT, padx=1)
        tk.Button(toolbar, text="↻", bg='#404040', fg='white',
                 width=3, command=self.load_files).pack(side=tk.LEFT, padx=1)
                 
        self.path_label = tk.Label(toolbar, text=self.current_path, bg='#2d2d2d',
                                   fg='white', font=('Segoe UI', 9))
        self.path_label.pack(side=tk.LEFT, padx=10)
        
        list_frame = tk.Frame(self.content, bg='#2d2d2d')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ('Имя', 'Тип', 'Размер', 'Дата изменения')
        self.file_tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        
        for col in columns:
            self.file_tree.heading(col, text=col)
            self.file_tree.column(col, width=150)
            
        self.file_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL,
                                  command=self.file_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_tree.configure(yscrollcommand=scrollbar.set)
        
        self.file_tree.bind('<Double-Button-1>', self.open_item)
        
    def load_files(self):
        """Загрузка списка файлов"""
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
            
        try:
            files = os.listdir(self.current_path)
            
            for file in sorted(files):
                full_path = os.path.join(self.current_path, file)
                
                if os.path.isdir(full_path):
                    file_type = "Папка"
                    size = "-"
                else:
                    file_type = "Файл"
                    try:
                        size = os.path.getsize(full_path)
                        size = self.format_size(size)
                    except:
                        size = "?"
                        
                try:
                    mod_time = datetime.datetime.fromtimestamp(
                        os.path.getmtime(full_path)).strftime("%Y-%m-%d %H:%M")
                except:
                    mod_time = "?"
                    
                self.file_tree.insert('', tk.END, values=(file, file_type, size, mod_time),
                                    tags=(full_path,))
                                    
            self.path_label.config(text=self.current_path)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файлы: {e}")
            
    def go_up(self):
        """Переход на уровень выше"""
        parent = os.path.dirname(self.current_path)
        if parent and parent != self.current_path:
            self.current_path = parent
            self.load_files()
            
    def open_item(self, event):
        """Открытие файла или папки"""
        selection = self.file_tree.selection()
        if selection:
            item = selection[0]
            path = self.file_tree.item(item)['tags'][0]
            
            if os.path.isdir(path):
                self.current_path = path
                self.load_files()
            else:
                if path.endswith('.txt'):
                    editor = TextEditor(self.window, self.os)
                    try:
                        with open(path, 'r', encoding='utf-8') as f:
                            editor.text_area.insert(1.0, f.read())
                        editor.current_file = path
                        editor.window.title(f"Текстовый редактор - {os.path.basename(path)}")
                    except:
                        pass
                        
    def format_size(self, size):
        """Форматирование размера файла"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

class MediaPlayerWindow(ApplicationWindow):
    """Медиаплеер"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Медиаплеер", "🎵", os_instance)
        self.window.geometry("500x400")
        self.playing = False
        self.current_track = None
        
        self.create_player_ui()
        
    def create_player_ui(self):
        """Создание интерфейса плеера"""
        self.visualization = tk.Canvas(self.content, bg='#1a1a1a', height=200)
        self.visualization.pack(fill=tk.X, padx=5, pady=5)
        
        info_frame = tk.Frame(self.content, bg='#2d2d2d')
        info_frame.pack(fill=tk.X, pady=5)
        
        self.track_label = tk.Label(info_frame, text="Нет трека", bg='#2d2d2d',
                                   fg='white', font=('Segoe UI', 12, 'bold'))
        self.track_label.pack()
        
        self.artist_label = tk.Label(info_frame, text="", bg='#2d2d2d',
                                     fg='#aaaaaa', font=('Segoe UI', 10))
        self.artist_label.pack()
        
        progress_frame = tk.Frame(self.content, bg='#2d2d2d')
        progress_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.time_label = tk.Label(progress_frame, text="00:00 / 00:00",
                                   bg='#2d2d2d', fg='#aaaaaa')
        self.time_label.pack()
        
        self.progress_bar = ttk.Progressbar(progress_frame, length=400, mode='determinate')
        self.progress_bar.pack(pady=5)
        
        controls_frame = tk.Frame(self.content, bg='#2d2d2d')
        controls_frame.pack(pady=10)
        
        tk.Button(controls_frame, text="⏮", bg='#404040', fg='white',
                 font=('Segoe UI', 14), width=3).pack(side=tk.LEFT, padx=2)
                 
        self.play_button = tk.Button(controls_frame, text="▶", bg='#404040', fg='white',
                                     font=('Segoe UI', 14), width=3,
                                     command=self.toggle_play)
        self.play_button.pack(side=tk.LEFT, padx=2)
        
        tk.Button(controls_frame, text="⏭", bg='#404040', fg='white',
                 font=('Segoe UI', 14), width=3).pack(side=tk.LEFT, padx=2)
                 
        playlist_frame = tk.LabelFrame(self.content, text="Плейлист",
                                       bg='#2d2d2d', fg='white')
        playlist_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.playlist = tk.Listbox(playlist_frame, bg='#1a1a1a', fg='white',
                                   selectbackground='#404040')
        self.playlist.pack(fill=tk.BOTH, expand=True)
        
        test_tracks = [
            "01 - Трек 1.mp3",
            "02 - Трек 2.mp3", 
            "03 - Трек 3.mp3",
            "04 - Трек 4.mp3",
        ]
        
        for track in test_tracks:
            self.playlist.insert(tk.END, track)
            
    def toggle_play(self):
        """Переключение воспроизведения"""
        self.playing = not self.playing
        if self.playing:
            self.play_button.config(text="⏸")
            self.track_label.config(text="Трек 1")
            self.artist_label.config(text="Исполнитель")
            self.update_progress()
        else:
            self.play_button.config(text="▶")
            
    def update_progress(self):
        """Обновление прогресса"""
        if self.playing:
            current = self.progress_bar['value']
            if current < 100:
                self.progress_bar['value'] = current + 1
                mins = int(current / 100 * 3)
                secs = int((current / 100 * 180) % 60)
                total_mins = 3
                total_secs = 0
                self.time_label.config(text=f"{mins:02d}:{secs:02d} / {total_mins:02d}:{total_secs:02d}")
            else:
                self.progress_bar['value'] = 0
                self.playing = False
                self.play_button.config(text="▶")
                
            self.window.after(1000, self.update_progress)

class DisplaySettingsWindow(ApplicationWindow):
    """Настройки экрана"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Настройки экрана", "🖥️", os_instance)
        self.window.geometry("500x400")
        
        main_frame = tk.Frame(self.content, bg='#2d2d2d')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        res_frame = tk.Frame(main_frame, bg='#2d2d2d')
        res_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(res_frame, text="Разрешение экрана:", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 10)).pack(anchor='w')
                
        resolutions = ['1920x1080', '1600x900', '1366x768', '1280x720']
        self.res_var = tk.StringVar(value='1920x1080')
        res_menu = tk.OptionMenu(res_frame, self.res_var, *resolutions)
        res_menu.config(bg='#404040', fg='white')
        res_menu.pack(fill=tk.X, pady=5)
        
        scale_frame = tk.Frame(main_frame, bg='#2d2d2d')
        scale_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(scale_frame, text="Масштаб:", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 10)).pack(anchor='w')
                
        scales = ['100%', '125%', '150%', '175%', '200%']
        self.scale_var = tk.StringVar(value='100%')
        scale_menu = tk.OptionMenu(scale_frame, self.scale_var, *scales)
        scale_menu.config(bg='#404040', fg='white')
        scale_menu.pack(fill=tk.X, pady=5)
        
        orient_frame = tk.Frame(main_frame, bg='#2d2d2d')
        orient_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(orient_frame, text="Ориентация:", bg='#2d2d2d', fg='white',
                font=('Segoe UI', 10)).pack(anchor='w')
                
        orientations = ['Альбомная', 'Портретная', 'Альбомная (перевернутая)', 'Портретная (перевернутая)']
        self.orient_var = tk.StringVar(value='Альбомная')
        orient_menu = tk.OptionMenu(orient_frame, self.orient_var, *orientations)
        orient_menu.config(bg='#404040', fg='white')
        orient_menu.pack(fill=tk.X, pady=5)
        
        apply_btn = tk.Button(main_frame, text="Применить", bg='#404040', fg='white',
                              font=('Segoe UI', 10), padx=20, pady=5,
                              command=self.apply_settings)
        apply_btn.pack(pady=20)
        
    def apply_settings(self):
        """Применение настроек"""
        messagebox.showinfo("Настройки экрана", 
                           f"Применены настройки:\n"
                           f"Разрешение: {self.res_var.get()}\n"
                           f"Масштаб: {self.scale_var.get()}\n"
                           f"Ориентация: {self.orient_var.get()}")

class PersonalizationWindow(ApplicationWindow):
    """Персонализация"""
    def __init__(self, parent, os_instance):
        super().__init__(parent, "Персонализация", "🎨", os_instance)
        self.window.geometry("500x400")
        
        main_frame = tk.Frame(self.content, bg='#2d2d2d')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        theme_frame = tk.LabelFrame(main_frame, text="Темы", bg='#2d2d2d', fg='white')
        theme_frame.pack(fill=tk.X, pady=10)
        
        themes = ['Темная (по умолчанию)', 'Светлая', 'Синяя', 'Высококонтрастная']
        self.theme_var = tk.StringVar(value='Темная (по умолчанию)')
        
        for theme in themes:
            rb = tk.Radiobutton(theme_frame, text=theme, variable=self.theme_var,
                               value=theme, bg='#2d2d2d', fg='white',
                               selectcolor='#2d2d2d')
            rb.pack(anchor='w', padx=10, pady=2)
            
        color_frame = tk.LabelFrame(main_frame, text="Цвета", bg='#2d2d2d', fg='white')
        color_frame.pack(fill=tk.X, pady=10)
        
        color_btn = tk.Button(color_frame, text="Выбрать цвет акцента",
                             bg='#404040', fg='white', command=self.choose_color)
        color_btn.pack(pady=5)
        
        bg_frame = tk.LabelFrame(main_frame, text="Фон рабочего стола", bg='#2d2d2d', fg='white')
        bg_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(bg_frame, text="Выбрать изображение", bg='#404040', fg='white').pack(pady=5)
        
    def choose_color(self):
        """Выбор цвета"""
        color = colorchooser.askcolor(parent=self.window, title="Выберите цвет акцента")
        if color[1]:
            messagebox.showinfo("Персонализация", f"Выбран цвет: {color[1]}")

if __name__ == "__main__":
    try:
        import psutil
    except ImportError:
        print("Для полной функциональности установите psutil: pip install psutil")
        
    try:
        from PIL import Image, ImageTk
    except ImportError:
        print("Для полной функциональности установите Pillow: pip install Pillow")
        
    os_system = ReplOS()
    os_system.run()
