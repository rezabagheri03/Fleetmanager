#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
سیستم مدیریت ناوگان خودرو - نسخه اصلاح شده با تاریخ شمسی و آیکون
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import traceback
from datetime import datetime
import threading
import time

# کتابخانه تاریخ شمسی
try:
    from utils.jalali_date import JalaliDate
except ImportError:
    try:
        import jdatetime
        JalaliDate = None
        print("⚠️ استفاده از jdatetime")
    except ImportError:
        try:
            from persiantools.jdatetime import JalaliDate as PersianJalaliDate
            JalaliDate = PersianJalaliDate
            print("⚠️ استفاده از persiantools")
        except ImportError:
            print("❌ هیچ کتابخانه تاریخ شمسی یافت نشد")
            JalaliDate = None

# تنظیم matplotlib برای جلوگیری از مشکل
import matplotlib
matplotlib.use('TkAgg')


class FleetManagementSystem:
    """سیستم مدیریت ناوگان خودرو"""
    
    def __init__(self):
        self.root = None
        self.db_manager = None
        self.theme_manager = None
        self.notification_manager = None
        
        # مسیر آیکون
        self.icon_path = self.get_icon_path()
        
        # ماژول‌های اصلی
        self.dashboard = None
        self.vehicle_manager = None
        self.service_manager = None
        self.repair_manager = None
        self.driver_manager = None
        self.fuel_manager = None
        self.insurance_manager = None
        self.mission_manager = None
        
        # متغیرهای UI
        self.sidebar = None
        self.content_area = None
        self.status_bar = None
    
    def get_icon_path(self):
        """دریافت مسیر آیکون"""
        # مسیرهای مختلف برای یافتن آیکون
        possible_paths = [
            "assets/icon.ico",
            "assets/icon.png", 
            os.path.join(os.path.dirname(__file__), "assets", "icon.ico"),
            os.path.join(os.path.dirname(__file__), "assets", "icon.png"),
            os.path.join(os.getcwd(), "assets", "icon.ico"),
            os.path.join(os.getcwd(), "assets", "icon.png")
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                print(f"✅ آیکون یافت شد: {path}")
                return path
        
        print("⚠️ آیکون یافت نشد")
        return None
    
    def set_window_icon(self, window):
        """تنظیم آیکون برای هر پنجره"""
        if not self.icon_path:
            return
            
        try:
            # روش اول: iconbitmap برای فایل‌های .ico
            if self.icon_path.endswith('.ico'):
                window.iconbitmap(self.icon_path)
                print(f"✅ آیکون تنظیم شد (iconbitmap): {self.icon_path}")
            
            # روش دوم: iconphoto برای فایل‌های تصویری
            elif self.icon_path.endswith(('.png', '.gif')):
                icon_image = tk.PhotoImage(file=self.icon_path)
                window.iconphoto(True, icon_image)
                print(f"✅ آیکون تنظیم شد (iconphoto): {self.icon_path}")
                
        except Exception as e:
            print(f"⚠️ خطا در تنظیم آیکون: {e}")
            
            # سعی در استفاده از روش جایگزین
            try:
                if self.icon_path.endswith('.ico'):
                    window.wm_iconbitmap(self.icon_path)
                    print(f"✅ آیکون تنظیم شد (wm_iconbitmap): {self.icon_path}")
            except:
                print("❌ تنظیم آیکون ناموفق")
    
    def create_toplevel_with_icon(self, title="", geometry=""):
        """ایجاد پنجره فرعی با آیکون"""
        window = tk.Toplevel(self.root)
        if title:
            window.title(title)
        if geometry:
            window.geometry(geometry)
        
        # تنظیم آیکون
        self.set_window_icon(window)
        
        # تنظیم موقعیت نسبت به پنجره اصلی
        window.transient(self.root)
        
        return window

    def get_persian_date_time(self):
        """دریافت تاریخ و زمان شمسی"""
        try:
            if JalaliDate:
                # استفاده از کلاس JalaliDate سفارشی یا persiantools
                if hasattr(JalaliDate, 'now'):
                    # persiantools
                    now = JalaliDate.now()
                    return f"{now.year:04d}/{now.month:02d}/{now.day:02d} {now.hour:02d}:{now.minute:02d}:{now.second:02d}"
                else:
                    # کلاس سفارشی
                    now_gregorian = datetime.now()
                    jalali_str = JalaliDate.datetime_to_jalali(now_gregorian.strftime('%Y-%m-%d'))
                    time_str = now_gregorian.strftime('%H:%M:%S')
                    return f"{jalali_str} {time_str}"
            else:
                # استفاده از jdatetime
                import jdatetime
                now = jdatetime.datetime.now()
                return f"{now.year:04d}/{now.month:02d}/{now.day:02d} {now.hour:02d}:{now.minute:02d}:{now.second:02d}"
        except Exception as e:
            print(f"خطا در تبدیل تاریخ شمسی: {e}")
            # بازگشت به تاریخ میلادی در صورت خطا
            return datetime.now().strftime("%Y/%m/%d %H:%M:%S")
    
    def get_persian_weekday_name(self):
        """دریافت نام روز هفته به فارسی"""
        weekdays = {
            0: "دوشنبه",
            1: "سه‌شنبه", 
            2: "چهارشنبه",
            3: "پنج‌شنبه",
            4: "جمعه",
            5: "شنبه",
            6: "یکشنبه"
        }
        return weekdays.get(datetime.now().weekday(), "")
    
    def get_persian_month_name(self, month_num):
        """دریافت نام ماه شمسی"""
        months = {
            1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر",
            5: "مرداد", 6: "شهریور", 7: "مهر", 8: "آبان",
            9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
        }
        return months.get(month_num, "")
    
    def get_detailed_persian_date(self):
        """دریافت تاریخ شمسی با جزئیات"""
        try:
            if JalaliDate:
                if hasattr(JalaliDate, 'now'):
                    # persiantools
                    now = JalaliDate.now()
                    weekday = self.get_persian_weekday_name()
                    month_name = self.get_persian_month_name(now.month)
                    return f"{weekday}، {now.day} {month_name} {now.year}"
                else:
                    # کلاس سفارشی
                    now_gregorian = datetime.now()
                    jalali_str = JalaliDate.datetime_to_jalali(now_gregorian.strftime('%Y-%m-%d'))
                    if '/' in jalali_str:
                        parts = jalali_str.split('/')
                        year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                        weekday = self.get_persian_weekday_name()
                        month_name = self.get_persian_month_name(month)
                        return f"{weekday}، {day} {month_name} {year}"
            else:
                # استفاده از jdatetime
                import jdatetime
                now = jdatetime.datetime.now()
                weekday = self.get_persian_weekday_name()
                month_name = self.get_persian_month_name(now.month)
                return f"{weekday}، {now.day} {month_name} {now.year}"
        except Exception as e:
            print(f"خطا در دریافت تاریخ تفصیلی: {e}")
            return self.get_persian_date_time()
        
    def setup_main_window(self):
        """تنظیم پنجره اصلی"""
        try:
            self.root = tk.Tk()
            self.root.title("سیستم مدیریت خودرو ها (وزارت صمت)")
            self.root.geometry("1400x900")
            self.root.minsize(1200, 800)
            
            # تنظیم آیکون پنجره اصلی
            self.set_window_icon(self.root)
                
            print("✅ پنجره اصلی ایجاد شد")
            
        except Exception as e:
            print(f"❌ خطا در ایجاد پنجره اصلی: {e}")
            raise
    
    def setup_database(self):
        """تنظیم پایگاه داده"""
        try:
            from modules.database import DatabaseManager
            self.db_manager = DatabaseManager()
            self.db_manager.initialize_database()
            print("✅ پایگاه داده تنظیم شد")
            
        except Exception as e:
            print(f"❌ خطا در تنظیم پایگاه داده: {e}")
            raise
    
    def setup_managers(self):
        """تنظیم مدیران"""
        try:
            from utils.theme_manager import ThemeManager
            from utils.notification_manager import NotificationManager
            
            self.theme_manager = ThemeManager()
            self.notification_manager = NotificationManager(self.root)
            
            print("✅ مدیران تنظیم شدند")
            
        except Exception as e:
            print(f"❌ خطا در تنظیم مدیران: {e}")
            raise
    
    def setup_modules(self):
        """تنظیم ماژول‌های اصلی"""
        try:
            from modules.dashboard import Dashboard
            from modules.vehicle_manager import VehicleManager
            from modules.service_manager import ServiceManager
            from modules.repair_manager import RepairManager
            from modules.driver_manager import DriverManager
            from modules.fuel_manager import FuelManager
            from modules.insurance_manager import InsuranceManager
            from modules.mission_manager import MissionManager
            
            self.dashboard = Dashboard(self.db_manager)
            self.vehicle_manager = VehicleManager(self.db_manager)
            self.service_manager = ServiceManager(self.db_manager)
            self.repair_manager = RepairManager(self.db_manager)
            self.driver_manager = DriverManager(self.db_manager)
            self.fuel_manager = FuelManager(self.db_manager)
            self.insurance_manager = InsuranceManager(self.db_manager)
            self.mission_manager = MissionManager(self.db_manager)
            
            print("✅ ماژول‌های اصلی تنظیم شدند")
            
        except Exception as e:
            print(f"❌ خطا در تنظیم ماژول‌ها: {e}")
            raise
    
    def setup_ui(self):
        """تنظیم رابط کاربری"""
        try:
            # اعمال تم
            self.theme_manager.apply_modern_theme(self.root)
            
            # ایجاد منو
            self.create_menu_bar()
            
            # ایجاد فریم اصلی
            self.create_main_frame()
            
            # ایجاد نوار کناری
            self.create_sidebar()
            
            # ایجاد ناحیه محتوا
            self.create_content_area()
            
            # ایجاد نوار وضعیت
            self.create_status_bar()
            
            # نمایش داشبورد پیش‌فرض
            self.show_dashboard()
            
            print("✅ رابط کاربری تنظیم شد")
            
        except Exception as e:
            print(f"❌ خطا در تنظیم UI: {e}")
            raise
    
    def create_menu_bar(self):
        """ایجاد نوار منو بدون بکگراند تیره"""
        # ایجاد نوار منو اصلی با تنظیمات رنگی
        menubar = tk.Menu(self.root, 
                         background='#f0f0f0',        # بکگراند روشن
                         foreground='#333333',        # متن تیره
                         activebackground='#e0e0e0',  # بکگراند هنگام hover
                         activeforeground='#000000',  # متن هنگام hover
                         relief='flat',               # بدون بوردر
                         bd=0)                        # بدون ضخامت بوردر
        
        self.root.config(menu=menubar)
        
        # منوی فایل
        file_menu = tk.Menu(menubar, tearoff=0,
                           background='#ffffff',        # بکگراند سفید برای منوهای فرعی
                           foreground='#333333',        # متن تیره
                           activebackground='#e6f3ff',  # بکگراند آبی روشن هنگام hover
                           activeforeground='#0066cc',  # متن آبی هنگام hover
                           selectcolor='#0066cc',       # رنگ انتخاب
                           relief='flat',
                           bd=1)
        
        menubar.add_cascade(label="فایل", menu=file_menu)
        file_menu.add_command(label="پشتیبان‌گیری", command=self.backup_database)
        file_menu.add_command(label="بازیابی", command=self.restore_database)
        file_menu.add_separator()
        file_menu.add_command(label="خروج", command=self.root.quit)
        
        # منوی گزارش‌ها
        reports_menu = tk.Menu(menubar, tearoff=0,
                              background='#ffffff',
                              foreground='#333333',
                              activebackground='#e6f3ff',
                              activeforeground='#0066cc',
                              selectcolor='#0066cc',
                              relief='flat',
                              bd=1)
        
        menubar.add_cascade(label="گزارش‌ها", menu=reports_menu)
        reports_menu.add_command(label="گزارش مالی", command=self.export_financial_report)
        reports_menu.add_command(label="گزارش عملکرد", command=self.export_performance_report)
        
        # منوی راهنما
        help_menu = tk.Menu(menubar, tearoff=0,
                           background='#ffffff',
                           foreground='#333333',
                           activebackground='#e6f3ff',
                           activeforeground='#0066cc',
                           selectcolor='#0066cc',
                           relief='flat',
                           bd=1)
        
        menubar.add_cascade(label="راهنما", menu=help_menu)
        help_menu.add_command(label="درباره", command=self.show_about)
    
    def create_main_frame(self):
        """ایجاد فریم اصلی"""
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
    
    def create_sidebar(self):
        """ایجاد نوار کناری بدون بکگراند تیره"""
        # فریم sidebar با بکگراند روشن
        self.sidebar = tk.Frame(self.main_frame, width=200, bg='#f8f9fa', 
                               relief='solid', bd=1)
        self.sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)
        self.sidebar.pack_propagate(False)
        
        # عنوان بدون بکگراند تیره
        title_label = tk.Label(self.sidebar, text="منوی اصلی",
                              font=('Tahoma', 12, 'bold'),
                              bg='#f8f9fa', fg='#333333')
        title_label.pack(pady=(15, 25))
        
        # دکمه‌های منو
        buttons = [
            ("🏠 داشبورد", self.show_dashboard),
            ("🚗  خودروها", self.show_vehicle_management),
            ("🔧  سرویس‌ها", self.show_service_management),
            ("🔨  تعمیرات", self.show_repair_management),
            ("👤  رانندگان", self.show_driver_management),
            ("⛽  سوخت", self.show_fuel_management),
            ("📋  بیمه", self.show_insurance_management),
            ("🚀  مأموریت‌ها", self.show_mission_management),
        ]
        
        for text, command in buttons:
            btn = tk.Button(self.sidebar, text=text, command=command,
                           bg='#ffffff',            # بکگراند سفید
                           fg='#333333',            # متن تیره
                           activebackground='#f0f8ff',  # hover آبی روشن
                           activeforeground='#0066cc',  # متن آبی
                           relief='solid',
                           bd=1,
                           font=('Tahoma', 10),
                           width=18,
                           pady=8,
                           cursor='hand2')
            btn.pack(pady=3, padx=12, fill=tk.X)
            
            # افکت hover دستی
            def on_enter(e, button=btn):
                button.config(bg='#f0f8ff', fg='#0066cc')
                
            def on_leave(e, button=btn):
                button.config(bg='#ffffff', fg='#333333')
                
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
    
    def create_content_area(self):
        """ایجاد ناحیه محتوا"""
        self.content_area = ttk.Frame(self.main_frame)
        self.content_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def create_status_bar(self):
        """ایجاد نوار وضعیت با تاریخ شمسی"""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # فریم اطلاعات تاریخ
        date_info_frame = ttk.Frame(self.status_bar)
        date_info_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # تاریخ کامل (بالا)
        self.full_date_label = ttk.Label(date_info_frame, text="", font=('Tahoma', 9, 'bold'))
        self.full_date_label.pack()
        
        # زمان (پایین)
        self.time_label = ttk.Label(date_info_frame, text="", font=('Tahoma', 8))
        self.time_label.pack()
        
        # وضعیت
        self.status_label = ttk.Label(self.status_bar, text="آماده")
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # به‌روزرسانی زمان
        self.update_time()
    
    def update_time(self):
        """به‌روزرسانی زمان با تاریخ شمسی"""
        try:
            if not hasattr(self, 'root') or not self.root.winfo_exists():
                return
            
            # تاریخ و زمان شمسی
            current_datetime = self.get_persian_date_time()
            detailed_date = self.get_detailed_persian_date()
            
            # تنظیم برچسب‌ها
            if hasattr(self, 'time_label') and self.time_label.winfo_exists():
                # نمایش فقط زمان
                time_part = current_datetime.split(' ')[-1] if ' ' in current_datetime else datetime.now().strftime('%H:%M:%S')
                self.time_label.config(text=f"🕐 {time_part}")
            
            if hasattr(self, 'full_date_label') and self.full_date_label.winfo_exists():
                # نمایش تاریخ کامل
                self.full_date_label.config(text=f"📅 {detailed_date}")
            
            # برنامه‌ریزی به‌روزرسانی بعدی
            self.root.after(1000, self.update_time)
            
        except Exception as e:
            print(f"خطا در به‌روزرسانی زمان: {e}")
            # در صورت خطا، بازگشت به نمایش میلادی
            try:
                current_time = datetime.now().strftime("%Y/%m/%d %H:%M:%S")
                if hasattr(self, 'time_label') and self.time_label.winfo_exists():
                    self.time_label.config(text=current_time)
                self.root.after(1000, self.update_time)
            except:
                pass
    
    def clear_content(self):
        """پاک کردن محتوای ناحیه محتوا"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """نمایش داشبورد"""
        self.clear_content()
        self.dashboard.create_dashboard(self.content_area)
        self.status_label.config(text="داشبورد")
    
    def show_vehicle_management(self):
        """نمایش مدیریت خودروها"""
        self.clear_content()
        self.vehicle_manager.create_vehicle_management(self.content_area)
        self.status_label.config(text="مدیریت خودروها")
    
    def show_service_management(self):
        """نمایش مدیریت سرویس‌ها"""
        self.clear_content()
        self.service_manager.create_service_management(self.content_area)
        self.status_label.config(text="مدیریت سرویس‌ها")
    
    def show_repair_management(self):
        """نمایش مدیریت تعمیرات"""
        self.clear_content()
        self.repair_manager.create_repair_management(self.content_area)
        self.status_label.config(text="مدیریت تعمیرات")
    
    def show_driver_management(self):
        """نمایش مدیریت رانندگان"""
        self.clear_content()
        self.driver_manager.create_driver_management(self.content_area)
        self.status_label.config(text="مدیریت رانندگان")
    
    def show_fuel_management(self):
        """نمایش مدیریت سوخت"""
        self.clear_content()
        self.fuel_manager.create_fuel_management(self.content_area)
        self.status_label.config(text="مدیریت سوخت")
    
    def show_insurance_management(self):
        """نمایش مدیریت بیمه"""
        self.clear_content()
        self.insurance_manager.create_insurance_management(self.content_area)
        self.status_label.config(text="مدیریت بیمه")
    
    def show_mission_management(self):
        """نمایش مدیریت مأموریت‌ها"""
        self.clear_content()
        self.mission_manager.create_mission_management(self.content_area)
        self.status_label.config(text="مدیریت مأموریت‌ها")
    
    def backup_database(self):
        """پشتیبان‌گیری از پایگاه داده"""
        try:
            from tkinter import filedialog
            # ایجاد پنجره فایل انتخاب با آیکون
            filename = filedialog.asksaveasfilename(
                defaultextension=".db",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")],
                parent=self.root
            )
            if filename:
                self.db_manager.backup_database(filename)
                # نمایش پیغام موفقیت با آیکون
                self.show_info_message("موفق", "پشتیبان‌گیری با موفقیت انجام شد")
        except Exception as e:
            self.show_error_message("خطا", f"خطا در پشتیبان‌گیری: {e}")
    
    def restore_database(self):
        """بازیابی پایگاه داده"""
        try:
            from tkinter import filedialog
            filename = filedialog.askopenfilename(
                filetypes=[("Database files", "*.db"), ("All files", "*.*")],
                parent=self.root
            )
            if filename:
                self.db_manager.restore_database(filename)
                self.show_info_message("موفق", "بازیابی با موفقیت انجام شد")
        except Exception as e:
            self.show_error_message("خطا", f"خطا در بازیابی: {e}")
    
    def export_financial_report(self):
        """صدور گزارش مالی"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                parent=self.root
            )
            if filename:
                self.dashboard.export_financial_report(filename)
                self.show_info_message("موفق", "گزارش مالی با موفقیت صادر شد")
        except Exception as e:
            self.show_error_message("خطا", f"خطا در صدور گزارش: {e}")
    
    def export_performance_report(self):
        """صدور گزارش عملکرد"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                parent=self.root
            )
            if filename:
                self.dashboard.export_performance_report(filename)
                self.show_info_message("موفق", "گزارش عملکرد با موفقیت صادر شد")
        except Exception as e:
            self.show_error_message("خطا", f"خطا در صدور گزارش: {e}")
    
    def show_info_message(self, title, message):
        """نمایش پیام اطلاعاتی با آیکون"""
        dialog = self.create_toplevel_with_icon(title, "400x150")
        
        # محتوای پیام
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=message, font=('Tahoma', 10)).pack(pady=10)
        ttk.Button(frame, text="تایید", command=dialog.destroy).pack()
        
        # مرکزی کردن
        dialog.grab_set()
        dialog.focus_set()
    
    def show_error_message(self, title, message):
        """نمایش پیام خطا با آیکون"""
        messagebox.showerror(title, message, parent=self.root)
    
    def show_about(self):
        """نمایش اطلاعات برنامه با آیکون"""
        about_text = f"""
سیستم مدیریت خودرو ها
نسخه 1.0

📅 {self.get_detailed_persian_date()}
🕐 {datetime.now().strftime('%H:%M:%S')}

این سیستم برای مدیریت کامل خودرو هاي وزارت صنعت، معدن و تجارت طراحی شده است و تمامي حقوق اين برنامه محفوظ ميباشد.

توسعه‌دهنده: رضا باقري

ايميل: RezaBagheri.rb03@gmail.com
        """
        
        # ایجاد پنجره درباره با آیکون
        about_window = self.create_toplevel_with_icon("درباره", "500x400")
        about_window.resizable(False, False)
        
        # محتوای پنجره
        frame = ttk.Frame(about_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = tk.Text(frame, wrap=tk.WORD, font=('Tahoma', 10), 
                             height=15, width=50, bg='#f8f9fa', relief='flat')
        text_widget.insert('1.0', about_text)
        text_widget.config(state='disabled')
        text_widget.pack(pady=10)
        
        ttk.Button(frame, text="بستن", command=about_window.destroy).pack()
        
        # مرکزی کردن
        about_window.grab_set()
        about_window.focus_set()
    
    def run(self):
        """اجرای برنامه"""
        try:
            print("🚀 شروع سیستم مدیریت ناوگان...")
            
            # تنظیمات اولیه
            self.setup_main_window()
            self.setup_database()
            self.setup_managers()
            self.setup_modules()
            self.setup_ui()
            
            print(f"✅ برنامه آماده اجرا - {self.get_detailed_persian_date()}")
            
            # اجرای حلقه اصلی
            self.root.mainloop()
            
        except Exception as e:
            print(f"❌ خطای کلی: {e}")
            traceback.print_exc()
            messagebox.showerror("خطای بحرانی", f"خطا در اجرای برنامه:\n{e}")


def main():
    """تابع اصلی"""
    try:
        app = FleetManagementSystem()
        app.run()
    except Exception as e:
        print(f"❌ خطا در تابع اصلی: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    main()
