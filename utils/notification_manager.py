#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت اعلان‌ها و هشدارها - نسخه پیشرفته
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import threading
import time
import json
import os
import queue
from enum import Enum
import winsound
import sqlite3

class NotificationType(Enum):
    """انواع اعلان‌ها"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    REMINDER = "reminder"

class NotificationPriority(Enum):
    """اولویت اعلان‌ها"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4

class NotificationPosition(Enum):
    """موقعیت نمایش اعلان‌ها"""
    TOP_RIGHT = "top_right"
    TOP_LEFT = "top_left"
    BOTTOM_RIGHT = "bottom_right"
    BOTTOM_LEFT = "bottom_left"
    CENTER = "center"

class NotificationManager:
    """مدیر پیشرفته اعلان‌ها و هشدارها"""
    
    def __init__(self, root, db_manager=None):
        self.root = root
        self.db_manager = db_manager
        
        # صف اعلان‌ها
        self.notification_queue = queue.Queue()
        self.active_notifications = []
        self.notification_history = []
        
        # تنظیمات
        self.settings = self.load_settings()
        
        # متغیرهای کنترل
        self.is_processing = False
        self.do_not_disturb = False
        
        # ایجاد دیتابیس اعلان‌ها
        self.init_notifications_database()
        
        # شروع پردازش صف
        self.start_notification_processor()
        
        # شروع یادآوری‌های منظم
        self.start_recurring_reminders()
    
    def init_notifications_database(self):
        """ایجاد جدول اعلان‌ها"""
        if not self.db_manager:
            return
            
        try:
            query = """
                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    type TEXT NOT NULL,
                    priority INTEGER DEFAULT 2,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_read BOOLEAN DEFAULT 0,
                    category TEXT,
                    source_module TEXT,
                    action_taken TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            self.db_manager.execute_update(query)
        except Exception as e:
            print(f"خطا در ایجاد جدول اعلان‌ها: {e}")
    
    def load_settings(self):
        """بارگذاری تنظیمات"""
        default_settings = {
            'enabled': True,
            'position': NotificationPosition.TOP_RIGHT.value,
            'duration': 5000,
            'max_concurrent': 3,
            'sound_enabled': True,
            'sound_file': None,
            'do_not_disturb_hours': {'start': '22:00', 'end': '07:00'},
            'categories': {
                'service_reminder': True,
                'license_expiry': True,
                'insurance_expiry': True,
                'fuel_consumption': True,
                'repair_completion': True,
                'mission_completion': True,
                'backup_status': True,
                'export_status': True
            },
            'colors': {
                'info': {'bg': '#2196F3', 'fg': 'white'},
                'success': {'bg': '#4CAF50', 'fg': 'white'},
                'warning': {'bg': '#FF9800', 'fg': 'white'},
                'error': {'bg': '#F44336', 'fg': 'white'},
                'reminder': {'bg': '#9C27B0', 'fg': 'white'}
            },
            'animation': True,
            'fade_duration': 300
        }
        
        try:
            if os.path.exists('notification_settings.json'):
                with open('notification_settings.json', 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    # ترکیب تنظیمات پیش‌فرض با تنظیمات کاربر
                    for key in default_settings:
                        if key not in settings:
                            settings[key] = default_settings[key]
                    return settings
        except Exception as e:
            print(f"خطا در بارگذاری تنظیمات: {e}")
        
        return default_settings
    
    def save_settings(self):
        """ذخیره تنظیمات"""
        try:
            with open('notification_settings.json', 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"خطا در ذخیره تنظیمات: {e}")
    
    def start_notification_processor(self):
        """شروع پردازش صف اعلان‌ها"""
        def process_notifications():
            while True:
                try:
                    if not self.notification_queue.empty() and not self.do_not_disturb:
                        notification = self.notification_queue.get(timeout=1)
                        if len(self.active_notifications) < self.settings['max_concurrent']:
                            self.root.after(0, lambda n=notification: self.create_notification_popup(n))
                        else:
                            # اگر تعداد اعلان‌های فعال زیاد است، دوباره در صف قرار بده
                            self.notification_queue.put(notification)
                    time.sleep(0.5)
                except queue.Empty:
                    continue
                except Exception as e:
                    print(f"خطا در پردازش اعلان‌ها: {e}")
        
        thread = threading.Thread(target=process_notifications, daemon=True)
        thread.start()
    
    def start_recurring_reminders(self):
        """شروع یادآوری‌های منظم"""
        def check_reminders():
            while True:
                try:
                    current_time = datetime.now()
                    
                    # بررسی ساعت عدم مزاحمت
                    if self.is_do_not_disturb_time():
                        self.do_not_disturb = True
                    else:
                        self.do_not_disturb = False
                    
                    # بررسی یادآوری‌های مختلف هر ساعت
                    if current_time.minute == 0:
                        self.check_service_reminders()
                        self.check_license_expiry()
                        self.check_insurance_expiry()
                        self.check_fuel_consumption_alerts()
                    
                    time.sleep(3600)  # هر ساعت
                except Exception as e:
                    print(f"خطا در بررسی یادآوری‌ها: {e}")
                    time.sleep(3600)
        
        thread = threading.Thread(target=check_reminders, daemon=True)
        thread.start()
    
    def is_do_not_disturb_time(self):
        """بررسی زمان عدم مزاحمت"""
        if not self.settings.get('do_not_disturb_hours'):
            return False
        
        current_time = datetime.now().time()
        start_time = datetime.strptime(self.settings['do_not_disturb_hours']['start'], '%H:%M').time()
        end_time = datetime.strptime(self.settings['do_not_disturb_hours']['end'], '%H:%M').time()
        
        if start_time <= end_time:
            return start_time <= current_time <= end_time
        else:
            return current_time >= start_time or current_time <= end_time
    
    def show_notification(self, title, message, notification_type="info", 
                         priority=NotificationPriority.NORMAL, duration=None, 
                         category=None, source_module=None, action_callback=None):
        """نمایش اعلان با قابلیت‌های پیشرفته"""
        
        if not self.settings.get('enabled', True):
            return
        
        # بررسی فعال بودن دسته‌بندی
        if category and not self.settings.get('categories', {}).get(category, True):
            return
        
        notification = {
            'id': len(self.notification_history) + 1,
            'title': title,
            'message': message,
            'type': notification_type,
            'priority': priority.value if isinstance(priority, NotificationPriority) else priority,
            'timestamp': datetime.now(),
            'duration': duration or self.settings.get('duration', 5000),
            'category': category,
            'source_module': source_module,
            'action_callback': action_callback,
            'is_read': False
        }
        
        # ذخیره در دیتابیس
        self.save_notification_to_db(notification)
        
        # اضافه به تاریخچه
        self.notification_history.append(notification)
        
        # اضافه به صف بر اساس اولویت
        self.notification_queue.put(notification)
        
        # پخش صدا
        if self.settings.get('sound_enabled', True):
            self.play_notification_sound(notification_type)
    
    def save_notification_to_db(self, notification):
        """ذخیره اعلان در دیتابیس"""
        if not self.db_manager:
            return
        
        try:
            query = """
                INSERT INTO notifications 
                (title, message, type, priority, category, source_module)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            self.db_manager.execute_insert(query, (
                notification['title'],
                notification['message'],
                notification['type'],
                notification['priority'],
                notification.get('category'),
                notification.get('source_module')
            ))
        except Exception as e:
            print(f"خطا در ذخیره اعلان: {e}")
    
    def play_notification_sound(self, notification_type):
        """پخش صدای اعلان"""
        try:
            if self.settings.get('sound_file'):
                # پخش فایل صوتی سفارشی
                winsound.PlaySound(self.settings['sound_file'], winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                # پخش صداهای پیش‌فرض سیستم
                sounds = {
                    'info': winsound.MB_OK,
                    'success': winsound.MB_OK,
                    'warning': winsound.MB_ICONEXCLAMATION,
                    'error': winsound.MB_ICONHAND,
                    'reminder': winsound.MB_ICONQUESTION
                }
                sound = sounds.get(notification_type, winsound.MB_OK)
                winsound.MessageBeep(sound)
        except Exception as e:
            print(f"خطا در پخش صدا: {e}")
    
    def create_notification_popup(self, notification):
        """ایجاد پنجره اعلان با انیمیشن"""
        popup = tk.Toplevel(self.root)
        popup.title("اعلان")
        popup.geometry("350x130")
        popup.resizable(False, False)
        popup.overrideredirect(True)  # حذف نوار عنوان
        
        # تنظیم موقعیت
        x, y = self.calculate_notification_position(len(self.active_notifications))
        popup.geometry(f"+{x}+{y}")
        
        # اضافه به لیست اعلان‌های فعال
        self.active_notifications.append(popup)
        notification['popup'] = popup
        
        # تنظیم استایل
        colors = self.settings['colors'].get(notification['type'], 
                                           self.settings['colors']['info'])
        
        # فریم اصلی
        main_frame = tk.Frame(popup, bg=colors['bg'], relief='raised', bd=2)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # فریم بالا (عنوان و دکمه بستن)
        header_frame = tk.Frame(main_frame, bg=colors['bg'])
        header_frame.pack(fill=tk.X, padx=5, pady=(5, 0))
        
        # آیکون بر اساس نوع
        icon_text = self.get_notification_icon(notification['type'])
        icon_label = tk.Label(header_frame, text=icon_text, font=('Tahoma', 14),
                             bg=colors['bg'], fg=colors['fg'])
        icon_label.pack(side=tk.LEFT)
        
        # عنوان
        title_label = tk.Label(header_frame, text=notification['title'],
                              font=('Tahoma', 11, 'bold'),
                              bg=colors['bg'], fg=colors['fg'])
        title_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # دکمه بستن
        close_btn = tk.Button(header_frame, text="✕", font=('Tahoma', 10, 'bold'),
                             command=lambda: self.close_notification(notification),
                             bg=colors['fg'], fg=colors['bg'],
                             relief='flat', bd=0, width=2)
        close_btn.pack(side=tk.RIGHT)
        
        # پیام
        message_label = tk.Label(main_frame, text=notification['message'],
                                font=('Tahoma', 9), justify=tk.RIGHT,
                                bg=colors['bg'], fg=colors['fg'],
                                wraplength=320)
        message_label.pack(pady=(5, 10), padx=10)
        
        # فریم دکمه‌های عمل
        if notification.get('action_callback'):
            action_frame = tk.Frame(main_frame, bg=colors['bg'])
            action_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
            
            action_btn = tk.Button(action_frame, text="عمل", font=('Tahoma', 9),
                                  command=lambda: self.execute_notification_action(notification),
                                  bg=colors['fg'], fg=colors['bg'])
            action_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        # زمان‌سنج
        time_label = tk.Label(main_frame, text=notification['timestamp'].strftime('%H:%M'),
                             font=('Tahoma', 8), bg=colors['bg'], fg=colors['fg'])
        time_label.pack(side=tk.BOTTOM, anchor=tk.E, padx=5)
        
        # انیمیشن ورود
        if self.settings.get('animation', True):
            self.animate_notification_in(popup)
        
        # تنظیم بستن خودکار
        popup.after(notification['duration'], lambda: self.close_notification(notification))
        
        # رویدادها
        popup.bind('<Button-1>', lambda e: self.mark_notification_as_read(notification))
        popup.bind('<Double-Button-1>', lambda e: self.show_notification_details(notification))
    
    def get_notification_icon(self, notification_type):
        """دریافت آیکون اعلان"""
        icons = {
            'info': 'ℹ️',
            'success': '✅',
            'warning': '⚠️',
            'error': '❌',
            'reminder': '⏰'
        }
        return icons.get(notification_type, 'ℹ️')
    
    def calculate_notification_position(self, index):
        """محاسبه موقعیت اعلان"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        popup_width = 350
        popup_height = 130
        spacing = 10
        
        position = self.settings.get('position', NotificationPosition.TOP_RIGHT.value)
        
        if position == NotificationPosition.TOP_RIGHT.value:
            x = screen_width - popup_width - 20
            y = 20 + index * (popup_height + spacing)
        elif position == NotificationPosition.TOP_LEFT.value:
            x = 20
            y = 20 + index * (popup_height + spacing)
        elif position == NotificationPosition.BOTTOM_RIGHT.value:
            x = screen_width - popup_width - 20
            y = screen_height - (index + 1) * (popup_height + spacing) - 50
        elif position == NotificationPosition.BOTTOM_LEFT.value:
            x = 20
            y = screen_height - (index + 1) * (popup_height + spacing) - 50
        else:  # CENTER
            x = (screen_width - popup_width) // 2
            y = (screen_height - popup_height) // 2 + index * (popup_height + spacing)
        
        return x, y
    
    def animate_notification_in(self, popup):
        """انیمیشن ورود اعلان"""
        try:
            # شفافیت تدریجی
            popup.attributes('-alpha', 0.0)
            popup.update()
            
            def fade_in(alpha=0.0):
                if alpha <= 1.0:
                    popup.attributes('-alpha', alpha)
                    popup.after(10, lambda: fade_in(alpha + 0.05))
            
            fade_in()
        except Exception as e:
            print(f"خطا در انیمیشن: {e}")
    
    def animate_notification_out(self, popup, callback):
        """انیمیشن خروج اعلان"""
        try:
            def fade_out(alpha=1.0):
                if alpha >= 0.0:
                    popup.attributes('-alpha', alpha)
                    popup.after(10, lambda: fade_out(alpha - 0.05))
                else:
                    callback()
            
            fade_out()
        except Exception as e:
            print(f"خطا در انیمیشن خروج: {e}")
            callback()
    
    def close_notification(self, notification):
        """بستن اعلان"""
        popup = notification.get('popup')
        if popup and popup in self.active_notifications:
            def destroy_popup():
                try:
                    self.active_notifications.remove(popup)
                    popup.destroy()
                    # بازآرایی موقعیت اعلان‌های باقیمانده
                    self.rearrange_notifications()
                except Exception as e:
                    print(f"خطا در بستن اعلان: {e}")
            
            if self.settings.get('animation', True):
                self.animate_notification_out(popup, destroy_popup)
            else:
                destroy_popup()
    
    def rearrange_notifications(self):
        """بازآرایی موقعیت اعلان‌ها"""
        for i, popup in enumerate(self.active_notifications):
            x, y = self.calculate_notification_position(i)
            popup.geometry(f"+{x}+{y}")
    
    def execute_notification_action(self, notification):
        """اجرای عمل اعلان"""
        if notification.get('action_callback'):
            try:
                notification['action_callback']()
                self.close_notification(notification)
            except Exception as e:
                print(f"خطا در اجرای عمل اعلان: {e}")
    
    def mark_notification_as_read(self, notification):
        """علامت‌گذاری اعلان به‌عنوان خوانده شده"""
        notification['is_read'] = True
        
        if self.db_manager:
            try:
                query = "UPDATE notifications SET is_read = 1 WHERE id = ?"
                self.db_manager.execute_update(query, (notification['id'],))
            except Exception as e:
                print(f"خطا در به‌روزرسانی وضعیت اعلان: {e}")
    
    def show_notification_details(self, notification):
        """نمایش جزئیات اعلان"""
        details_window = tk.Toplevel(self.root)
        details_window.title("جزئیات اعلان")
        details_window.geometry("400x300")
        details_window.resizable(False, False)
        
        # فریم اصلی
        main_frame = ttk.Frame(details_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # اطلاعات اعلان
        info_text = f"""
عنوان: {notification['title']}
نوع: {notification['type']}
اولویت: {notification['priority']}
زمان: {notification['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}
دسته‌بندی: {notification.get('category', 'عمومی')}
ماژول منبع: {notification.get('source_module', 'نامشخص')}
وضعیت: {'خوانده شده' if notification.get('is_read') else 'خوانده نشده'}

پیام:
{notification['message']}
        """
        
        text_widget = tk.Text(main_frame, wrap=tk.WORD, font=('Tahoma', 10))
        text_widget.insert('1.0', info_text.strip())
        text_widget.config(state=tk.DISABLED)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        # دکمه بستن
        ttk.Button(main_frame, text="بستن", 
                  command=details_window.destroy).pack(pady=10)
    
    def show_notification_center(self):
        """نمایش مرکز اعلان‌ها"""
        center_window = tk.Toplevel(self.root)
        center_window.title("مرکز اعلان‌ها")
        center_window.geometry("600x500")
        
        # فریم اصلی
        main_frame = ttk.Frame(center_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مرکز اعلان‌ها",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 10))
        
        # فریم فیلتر
        filter_frame = ttk.Frame(main_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        # فیلتر نوع
        ttk.Label(filter_frame, text="نوع:").pack(side=tk.LEFT)
        type_var = tk.StringVar(value="همه")
        type_combo = ttk.Combobox(filter_frame, textvariable=type_var,
                                 values=["همه", "info", "success", "warning", "error", "reminder"],
                                 state="readonly", width=10)
        type_combo.pack(side=tk.LEFT, padx=5)
        
        # فیلتر وضعیت
        ttk.Label(filter_frame, text="وضعیت:").pack(side=tk.LEFT, padx=(20, 0))
        status_var = tk.StringVar(value="همه")
        status_combo = ttk.Combobox(filter_frame, textvariable=status_var,
                                   values=["همه", "خوانده نشده", "خوانده شده"],
                                   state="readonly", width=12)
        status_combo.pack(side=tk.LEFT, padx=5)
        
        # دکمه‌های عمل
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(action_frame, text="همه را خوانده شده علامت‌گذاری کن",
                  command=self.mark_all_as_read).pack(side=tk.LEFT)
        
        ttk.Button(action_frame, text="پاک کردن همه",
                  command=self.clear_all_notifications).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(action_frame, text="صدور گزارش",
                  command=self.export_notifications_report).pack(side=tk.RIGHT)
        
        # جدول اعلان‌ها
        columns = ('زمان', 'عنوان', 'نوع', 'اولویت', 'وضعیت')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor='center')
        
        # نوار اسکرول
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill=tk.BOTH, expand=True)
        
        # بارگذاری اعلان‌ها
        self.load_notifications_to_tree(tree)
        
        # رویدادها
        def on_filter_change(*args):
            self.filter_notifications(tree, type_var.get(), status_var.get())
        
        type_var.trace('w', on_filter_change)
        status_var.trace('w', on_filter_change)
        
        def on_double_click(event):
            item = tree.selection()[0]
            notification_id = tree.item(item, 'values')[0]
            notification = next((n for n in self.notification_history 
                               if str(n['id']) == notification_id), None)
            if notification:
                self.show_notification_details(notification)
        
        tree.bind('<Double-1>', on_double_click)
    
    def load_notifications_to_tree(self, tree):
        """بارگذاری اعلان‌ها به درخت"""
        for item in tree.get_children():
            tree.delete(item)
        
        for notification in reversed(self.notification_history[-100:]):  # آخرین 100 اعلان
            tree.insert('', 'end', values=(
                notification['timestamp'].strftime('%Y-%m-%d %H:%M'),
                notification['title'][:30],
                notification['type'],
                notification['priority'],
                'خوانده شده' if notification.get('is_read') else 'خوانده نشده'
            ))
    
    def filter_notifications(self, tree, type_filter, status_filter):
        """فیلتر کردن اعلان‌ها"""
        for item in tree.get_children():
            tree.delete(item)
        
        filtered_notifications = self.notification_history
        
        if type_filter != "همه":
            filtered_notifications = [n for n in filtered_notifications 
                                    if n['type'] == type_filter]
        
        if status_filter != "همه":
            is_read = status_filter == "خوانده شده"
            filtered_notifications = [n for n in filtered_notifications 
                                    if n.get('is_read', False) == is_read]
        
        for notification in reversed(filtered_notifications[-100:]):
            tree.insert('', 'end', values=(
                notification['timestamp'].strftime('%Y-%m-%d %H:%M'),
                notification['title'][:30],
                notification['type'],
                notification['priority'],
                'خوانده شده' if notification.get('is_read') else 'خوانده نشده'
            ))
    
    def mark_all_as_read(self):
        """علامت‌گذاری همه اعلان‌ها به‌عنوان خوانده شده"""
        for notification in self.notification_history:
            notification['is_read'] = True
        
        if self.db_manager:
            try:
                query = "UPDATE notifications SET is_read = 1"
                self.db_manager.execute_update(query)
            except Exception as e:
                print(f"خطا در به‌روزرسانی اعلان‌ها: {e}")
    
    def clear_all_notifications(self):
        """پاک کردن همه اعلان‌ها"""
        if messagebox.askyesno("تأیید", "آیا از پاک کردن همه اعلان‌ها اطمینان دارید؟"):
            self.notification_history.clear()
            
            if self.db_manager:
                try:
                    query = "DELETE FROM notifications"
                    self.db_manager.execute_update(query)
                except Exception as e:
                    print(f"خطا در پاک کردن اعلان‌ها: {e}")
    
    def export_notifications_report(self):
        """صدور گزارش اعلان‌ها"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="ذخیره گزارش اعلان‌ها"
        )
        
        if filename:
            try:
                import csv
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(['زمان', 'عنوان', 'پیام', 'نوع', 'اولویت', 'دسته‌بندی', 'وضعیت'])
                    
                    for notification in self.notification_history:
                        writer.writerow([
                            notification['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                            notification['title'],
                            notification['message'],
                            notification['type'],
                            notification['priority'],
                            notification.get('category', ''),
                            'خوانده شده' if notification.get('is_read') else 'خوانده نشده'
                        ])
                
                messagebox.showinfo("موفق", f"گزارش با موفقیت در {filename} ذخیره شد")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در صدور گزارش: {e}")
    
    def create_notification_settings_dialog(self):
        """پنجره تنظیمات پیشرفته"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("تنظیمات اعلان‌ها")
        settings_window.geometry("500x600")
        settings_window.resizable(False, False)
        
        # نوت‌بوک برای تب‌ها
        notebook = ttk.Notebook(settings_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # تب عمومی
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="عمومی")
        self.create_general_settings_tab(general_frame)
        
        # تب نمایش
        display_frame = ttk.Frame(notebook)
        notebook.add(display_frame, text="نمایش")
        self.create_display_settings_tab(display_frame)
        
        # تب صدا
        sound_frame = ttk.Frame(notebook)
        notebook.add(sound_frame, text="صدا")
        self.create_sound_settings_tab(sound_frame)
        
        # تب دسته‌بندی‌ها
        categories_frame = ttk.Frame(notebook)
        notebook.add(categories_frame, text="دسته‌بندی‌ها")
        self.create_categories_settings_tab(categories_frame)
        
        # دکمه‌های پایین
        button_frame = ttk.Frame(settings_window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="ذخیره",
                  command=lambda: self.save_notification_settings(settings_window)).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="انصراف",
                  command=settings_window.destroy).pack(side=tk.RIGHT)
        ttk.Button(button_frame, text="بازگردانی پیش‌فرض",
                  command=self.reset_to_defaults).pack(side=tk.LEFT)
    
    def create_general_settings_tab(self, parent):
        """تب تنظیمات عمومی"""
        # فعال/غیرفعال
        self.enabled_var = tk.BooleanVar(value=self.settings.get('enabled', True))
        ttk.Checkbutton(parent, text="فعال‌سازی اعلان‌ها", variable=self.enabled_var).pack(anchor=tk.W, pady=5)
        
        # حداکثر اعلان‌های همزمان
        ttk.Label(parent, text="حداکثر اعلان‌های همزمان:").pack(anchor=tk.W, pady=(10, 0))
        self.max_concurrent_var = tk.IntVar(value=self.settings.get('max_concurrent', 3))
        concurrent_scale = ttk.Scale(parent, from_=1, to=10, variable=self.max_concurrent_var, orient=tk.HORIZONTAL)
        concurrent_scale.pack(fill=tk.X, pady=5)
        
        # مدت زمان نمایش
        ttk.Label(parent, text="مدت زمان نمایش (میلی‌ثانیه):").pack(anchor=tk.W, pady=(10, 0))
        self.duration_var = tk.IntVar(value=self.settings.get('duration', 5000))
        duration_scale = ttk.Scale(parent, from_=1000, to=15000, variable=self.duration_var, orient=tk.HORIZONTAL)
        duration_scale.pack(fill=tk.X, pady=5)
        
        # ساعات عدم مزاحمت
        dnd_frame = ttk.LabelFrame(parent, text="ساعات عدم مزاحمت", padding="5")
        dnd_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(dnd_frame, text="از ساعت:").grid(row=0, column=0, sticky=tk.W)
        self.dnd_start_var = tk.StringVar(value=self.settings.get('do_not_disturb_hours', {}).get('start', '22:00'))
        ttk.Entry(dnd_frame, textvariable=self.dnd_start_var, width=10).grid(row=0, column=1, padx=5)
        
        ttk.Label(dnd_frame, text="تا ساعت:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.dnd_end_var = tk.StringVar(value=self.settings.get('do_not_disturb_hours', {}).get('end', '07:00'))
        ttk.Entry(dnd_frame, textvariable=self.dnd_end_var, width=10).grid(row=0, column=3, padx=5)
    
    def create_display_settings_tab(self, parent):
        """تب تنظیمات نمایش"""
        # موقعیت نمایش
        ttk.Label(parent, text="موقعیت نمایش:").pack(anchor=tk.W, pady=5)
        self.position_var = tk.StringVar(value=self.settings.get('position', NotificationPosition.TOP_RIGHT.value))
        
        positions = [
            (NotificationPosition.TOP_RIGHT.value, "بالا راست"),
            (NotificationPosition.TOP_LEFT.value, "بالا چپ"),
            (NotificationPosition.BOTTOM_RIGHT.value, "پایین راست"),
            (NotificationPosition.BOTTOM_LEFT.value, "پایین چپ"),
            (NotificationPosition.CENTER.value, "وسط")
        ]
        
        for value, text in positions:
            ttk.Radiobutton(parent, text=text, variable=self.position_var, value=value).pack(anchor=tk.W)
        
        # انیمیشن
        self.animation_var = tk.BooleanVar(value=self.settings.get('animation', True))
        ttk.Checkbutton(parent, text="فعال‌سازی انیمیشن", variable=self.animation_var).pack(anchor=tk.W, pady=10)
    
    def create_sound_settings_tab(self, parent):
        """تب تنظیمات صدا"""
        # فعال/غیرفعال صدا
        self.sound_enabled_var = tk.BooleanVar(value=self.settings.get('sound_enabled', True))
        ttk.Checkbutton(parent, text="فعال‌سازی صدا", variable=self.sound_enabled_var).pack(anchor=tk.W, pady=5)
        
        # فایل صوتی سفارشی
        sound_frame = ttk.LabelFrame(parent, text="فایل صوتی سفارشی", padding="5")
        sound_frame.pack(fill=tk.X, pady=10)
        
        self.sound_file_var = tk.StringVar(value=self.settings.get('sound_file', ''))
        ttk.Entry(sound_frame, textvariable=self.sound_file_var, width=40).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(sound_frame, text="انتخاب", command=self.select_sound_file).pack(side=tk.RIGHT, padx=(5, 0))
        
        # تست صدا
        ttk.Button(parent, text="تست صدا", command=self.test_sound).pack(pady=10)
    
    def create_categories_settings_tab(self, parent):
        """تب تنظیمات دسته‌بندی‌ها"""
        ttk.Label(parent, text="انتخاب دسته‌بندی‌های فعال:", font=('Tahoma', 10, 'bold')).pack(anchor=tk.W, pady=5)
        
        self.category_vars = {}
        categories = [
            ('service_reminder', 'یادآوری سرویس'),
            ('license_expiry', 'انقضای گواهینامه'),
            ('insurance_expiry', 'انقضای بیمه'),
            ('fuel_consumption', 'مصرف سوخت'),
            ('repair_completion', 'تکمیل تعمیرات'),
            ('mission_completion', 'تکمیل مأموریت‌ها'),
            ('backup_status', 'وضعیت پشتیبان‌گیری'),
            ('export_status', 'وضعیت صدور گزارش')
        ]
        
        for key, text in categories:
            var = tk.BooleanVar(value=self.settings.get('categories', {}).get(key, True))
            self.category_vars[key] = var
            ttk.Checkbutton(parent, text=text, variable=var).pack(anchor=tk.W, pady=2)
    
    def select_sound_file(self):
        """انتخاب فایل صوتی"""
        filename = filedialog.askopenfilename(
            title="انتخاب فایل صوتی",
            filetypes=[("WAV files", "*.wav"), ("All files", "*.*")]
        )
        if filename:
            self.sound_file_var.set(filename)
    
    def test_sound(self):
        """تست پخش صدا"""
        self.play_notification_sound('info')
    
    def reset_to_defaults(self):
        """بازگردانی تنظیمات پیش‌فرض"""
        if messagebox.askyesno("تأیید", "آیا از بازگردانی تنظیمات به حالت پیش‌فرض اطمینان دارید؟"):
            self.settings = self.load_settings()  # بارگذاری پیش‌فرض‌ها
            messagebox.showinfo("موفق", "تنظیمات به حالت پیش‌فرض بازگردانده شد.")
    
    def save_notification_settings(self, window):
        """ذخیره تنظیمات اعلان‌ها"""
        # به‌روزرسانی تنظیمات
        self.settings['enabled'] = self.enabled_var.get()
        self.settings['max_concurrent'] = int(self.max_concurrent_var.get())
        self.settings['duration'] = int(self.duration_var.get())
        self.settings['position'] = self.position_var.get()
        self.settings['animation'] = self.animation_var.get()
        self.settings['sound_enabled'] = self.sound_enabled_var.get()
        self.settings['sound_file'] = self.sound_file_var.get() if self.sound_file_var.get() else None
        
        self.settings['do_not_disturb_hours'] = {
            'start': self.dnd_start_var.get(),
            'end': self.dnd_end_var.get()
        }
        
        # تنظیمات دسته‌بندی‌ها
        for key, var in self.category_vars.items():
            self.settings['categories'][key] = var.get()
        
        # ذخیره در فایل
        self.save_settings()
        
        self.show_general_success("تنظیمات", "تنظیمات اعلان‌ها با موفقیت ذخیره شد.")
        window.destroy()
    
    # متدهای کمکی برای بررسی یادآوری‌ها
    def check_service_reminders(self):
        """بررسی یادآوری‌های سرویس"""
        if not self.db_manager or not self.settings['categories'].get('service_reminder', True):
            return
        
        try:
            # اینجا باید کد بررسی سرویس‌های سررسید اضافه شود
            pass
        except Exception as e:
            print(f"خطا در بررسی یادآوری‌های سرویس: {e}")
    
    def check_license_expiry(self):
        """بررسی انقضای گواهینامه"""
        if not self.db_manager or not self.settings['categories'].get('license_expiry', True):
            return
        
        try:
            # اینجا باید کد بررسی انقضای گواهینامه‌ها اضافه شود
            pass
        except Exception as e:
            print(f"خطا در بررسی انقضای گواهینامه: {e}")
    
    def check_insurance_expiry(self):
        """بررسی انقضای بیمه"""
        if not self.db_manager or not self.settings['categories'].get('insurance_expiry', True):
            return
        
        try:
            # اینجا باید کد بررسی انقضای بیمه‌ها اضافه شود
            pass
        except Exception as e:
            print(f"خطا در بررسی انقضای بیمه: {e}")
    
    def check_fuel_consumption_alerts(self):
        """بررسی هشدارهای مصرف سوخت"""
        if not self.db_manager or not self.settings['categories'].get('fuel_consumption', True):
            return
        
        try:
            # اینجا باید کد بررسی مصرف غیرعادی سوخت اضافه شود
            pass
        except Exception as e:
            print(f"خطا در بررسی مصرف سوخت: {e}")
    
    # متدهای نمایش اعلان‌های خاص (مطابق کد قبلی با بهبودها)
    def show_service_reminder(self, vehicle_info, action_callback=None):
        """نمایش یادآوری سرویس"""
        message = f"خودرو {vehicle_info['plate_number']} ({vehicle_info['brand']} {vehicle_info['model']}) نیاز به سرویس دارد."
        self.show_notification("یادآوری سرویس", message, "reminder", 
                             NotificationPriority.HIGH, 8000, 
                             'service_reminder', 'ServiceManager', action_callback)
    
    def show_license_expiry_warning(self, driver_info, action_callback=None):
        """نمایش هشدار انقضای گواهینامه"""
        days_left = (driver_info['license_expiry_date'] - datetime.now().date()).days
        message = f"گواهینامه {driver_info['first_name']} {driver_info['last_name']} در {days_left} روز آینده منقضی می‌شود."
        self.show_notification("انقضای گواهینامه", message, "error", 
                             NotificationPriority.CRITICAL, 8000,
                             'license_expiry', 'DriverManager', action_callback)
    
    def show_insurance_expiry_warning(self, insurance_info, action_callback=None):
        """نمایش هشدار انقضای بیمه"""
        days_left = (insurance_info['end_date'] - datetime.now().date()).days
        message = f"بیمه خودرو {insurance_info['plate_number']} در {days_left} روز آینده منقضی می‌شود."
        self.show_notification("انقضای بیمه", message, "error", 
                             NotificationPriority.CRITICAL, 8000,
                             'insurance_expiry', 'VehicleManager', action_callback)
    
    def show_repair_completion(self, repair_info, action_callback=None):
        """نمایش تکمیل تعمیر"""
        message = f"تعمیر خودرو {repair_info['plate_number']} تکمیل شد. هزینه کل: {repair_info['total_cost']:,} تومان"
        self.show_notification("تکمیل تعمیر", message, "success", 
                             NotificationPriority.NORMAL, 6000,
                             'repair_completion', 'RepairManager', action_callback)
    
    def show_fuel_consumption_alert(self, vehicle_info, consumption_rate, action_callback=None):
        """نمایش هشدار مصرف غیرعادی سوخت"""
        message = f"مصرف سوخت خودرو {vehicle_info['plate_number']} غیرعادی است: {consumption_rate:.1f} لیتر در 100 کیلومتر"
        self.show_notification("هشدار مصرف سوخت", message, "warning", 
                             NotificationPriority.HIGH, 7000,
                             'fuel_consumption', 'FuelManager', action_callback)
    
    def show_mission_completion(self, mission_info, action_callback=None):
        """نمایش تکمیل مأموریت"""
        distance = mission_info.get('end_kilometer', 0) - mission_info.get('start_kilometer', 0)
        message = f"مأموریت به {mission_info['destination']} تکمیل شد. مسافت طی شده: {distance} کیلومتر"
        self.show_notification("تکمیل مأموریت", message, "success", 
                             NotificationPriority.NORMAL, 6000,
                             'mission_completion', 'MissionManager', action_callback)
    
    def show_database_backup_success(self, backup_path):
        """نمایش موفقیت پشتیبان‌گیری"""
        message = f"پشتیبان‌گیری با موفقیت در مسیر {backup_path} ذخیره شد."
        self.show_notification("پشتیبان‌گیری", message, "success", 
                             NotificationPriority.LOW, 5000,
                             'backup_status', 'DatabaseManager')
    
    def show_database_backup_error(self, error_message):
        """نمایش خطای پشتیبان‌گیری"""
        message = f"خطا در پشتیبان‌گیری: {error_message}"
        self.show_notification("خطای پشتیبان‌گیری", message, "error", 
                             NotificationPriority.HIGH, 8000,
                             'backup_status', 'DatabaseManager')
    
    def show_export_success(self, report_type, file_path):
        """نمایش موفقیت صدور گزارش"""
        message = f"گزارش {report_type} با موفقیت در مسیر {file_path} صادر شد."
        self.show_notification("صدور گزارش", message, "success", 
                             NotificationPriority.LOW, 5000,
                             'export_status', 'ReportManager')
    
    def show_export_error(self, report_type, error_message):
        """نمایش خطای صدور گزارش"""
        message = f"خطا در صدور گزارش {report_type}: {error_message}"
        self.show_notification("خطای صدور گزارش", message, "error", 
                             NotificationPriority.NORMAL, 8000,
                             'export_status', 'ReportManager')
    
    def show_general_success(self, title, message, action_callback=None):
        """نمایش پیام موفقیت عمومی"""
        self.show_notification(title, message, "success", 
                             NotificationPriority.NORMAL, 5000,
                             action_callback=action_callback)
    
    def show_general_error(self, title, message, action_callback=None):
        """نمایش پیام خطای عمومی"""
        self.show_notification(title, message, "error", 
                             NotificationPriority.HIGH, 8000,
                             action_callback=action_callback)
    
    def show_general_warning(self, title, message, action_callback=None):
        """نمایش پیام هشدار عمومی"""
        self.show_notification(title, message, "warning", 
                             NotificationPriority.NORMAL, 7000,
                             action_callback=action_callback)
    
    def show_general_info(self, title, message, action_callback=None):
        """نمایش پیام اطلاعات عمومی"""
        self.show_notification(title, message, "info", 
                             NotificationPriority.LOW, 5000,
                             action_callback=action_callback)
