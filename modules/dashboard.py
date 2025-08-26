#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
داشبورد مدیریت ناوگان - نسخه خام
"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle
import matplotlib.dates as mdates
import matplotlib.font_manager as fm
from datetime import datetime, timedelta, date
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from utils.jalali_date import JalaliDate
import threading
import time
import os

# کتابخانه‌های مورد نیاز برای نمایش صحیح متن فارسی
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    PERSIAN_SUPPORT = True
except ImportError:
    PERSIAN_SUPPORT = False
    print("برای نمایش صحیح متون فارسی، کتابخانه‌های arabic_reshaper و python-bidi را نصب کنید:")
    print("pip install arabic_reshaper python-bidi")

# تنظیم فونت matplotlib
def setup_matplotlib_font():
    """تنظیم فونت matplotlib برای پشتیبانی از فارسی"""
    font_paths = [
        r'C:\Windows\Fonts\Vazirmatn-Regular.ttf',
        r'C:\Windows\Fonts\IRANSans.ttf',
        r'C:\Windows\Fonts\arial.ttf',
        r'C:\Windows\Fonts\tahoma.ttf'
    ]
    
    font_found = False
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                prop = fm.FontProperties(fname=font_path)
                plt.rcParams['font.family'] = prop.get_name()
                font_found = True
                break
            except:
                continue
    
    if not font_found:
        plt.rcParams['font.family'] = ['Arial Unicode MS', 'DejaVu Sans', 'Arial']

setup_matplotlib_font()

# تنظیمات matplotlib
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.size'] = 10
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['axes.titlelocation'] = 'right'

def fix_persian_text(text):
    """تابع بهبود یافته برای درست کردن نمایش متن فارسی"""
    if not PERSIAN_SUPPORT:
        return str(text)
    
    if isinstance(text, (int, float)):
        return str(text)
    
    try:
        text = str(text)
        
        replacements = {
            '⛽': '[سوخت]',
            '🔧': '[سرویس]',
            '📊': '[نمودار]',
            '📈': '[روند]',
            '🚗': '[خودرو]',
            '🚨': '[هشدار]',
            '📋': '[فعالیت]',
            '💰': '[هزینه]',
            '👤': '[راننده]',
            '🚀': '[مأموریت]',
            '✅': '[موفق]',
            '⚠️': '[هشدار]'
        }
        
        for unicode_char, replacement in replacements.items():
            if unicode_char in text:
                try:
                    test_text = unicode_char
                    reshaped = arabic_reshaper.reshape(test_text)
                    bidi_test = get_display(reshaped)
                except:
                    text = text.replace(unicode_char, replacement)
        
        reshaped_text = arabic_reshaper.reshape(text)
        bidi_text = get_display(reshaped_text)
        return bidi_text
    except Exception as e:
        return str(text)

class ModernDashboard:
    """داشبورد مدرن و پیشرفته مدیریت ناوگان"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.main_canvas = None
        self.scrollable_frame = None
        self.performance_tree = None
        self.efficiency_filter = None
        
        # متغیرهای زمان
        self.time_label = None
        self.date_label = None
        self.time_thread_running = True
        
        # رنگ‌های مدرن
        self.colors = {
            'primary': '#2563eb',
            'success': '#10b981',
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'info': '#06b6d4',
            'secondary': '#6b7280',
            'light': '#f8fafc',
            'dark': '#1f2937'
        }
    
    def create_dashboard(self, parent):
        """ایجاد داشبورد اصلی"""
        try:
            self.setup_scrollable_canvas(parent)
            self.create_header()
            self.create_overview_cards()
            self.create_alerts_section()
            self.create_analytics_section()
            self.create_vehicle_performance_section()
            self.create_recent_activities_section()
            self.create_footer()
            self.start_time_update()
            
        except Exception as e:
            print(f"❌ خطا در ایجاد داشبورد: {e}")
            error_label = tk.Label(parent, 
                                  text=f"خطا در بارگذاری داشبورد: {e}",
                                  font=('Tahoma', 14),
                                  fg='red')
            error_label.pack(expand=True)
    
    def setup_scrollable_canvas(self, parent):
        """تنظیم Canvas قابل اسکرول"""
        main_container = ttk.Frame(parent)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.main_canvas = tk.Canvas(main_container, highlightthickness=0, bg='#f8fafc')
        v_scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=self.main_canvas.yview)
        
        self.scrollable_frame = ttk.Frame(self.main_canvas)
        
        def configure_scroll_region(event):
            self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
        
        def configure_canvas_window(event):
            canvas_width = event.width
            self.main_canvas.itemconfig(self.canvas_window, width=canvas_width)
        
        self.scrollable_frame.bind('<Configure>', configure_scroll_region)
        self.main_canvas.bind('<Configure>', configure_canvas_window)
        
        self.canvas_window = self.main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.main_canvas.configure(yscrollcommand=v_scrollbar.set)
        
        self.main_canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        
        self.bind_mousewheel()
    
    def bind_mousewheel(self):
        """تنظیم اسکرول با ماوس"""
        def _on_mousewheel(event):
            self.main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def _bind_to_mousewheel(event):
            self.main_canvas.bind_all("<MouseWheel>", _on_mousewheel)
            
        def _unbind_from_mousewheel(event):
            self.main_canvas.unbind_all("<MouseWheel>")
            
        self.main_canvas.bind('<Enter>', _bind_to_mousewheel)
        self.main_canvas.bind('<Leave>', _unbind_from_mousewheel)
    
    def create_header(self):
        """ایجاد Header داشبورد"""
        header_frame = ttk.Frame(self.scrollable_frame)
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_frame = ttk.Frame(header_frame)
        title_frame.pack(fill=tk.X)
        
        main_title = tk.Label(title_frame, 
                             text=fix_persian_text("داشبورد مدیریت ناوگان"),
                             font=('Tahoma', 24, 'bold'),
                             fg=self.colors['dark'],
                             bg='#f8fafc')
        main_title.pack(side=tk.RIGHT)
        
        datetime_frame = tk.Frame(title_frame, bg='#f8fafc')
        datetime_frame.pack(side=tk.LEFT)
        
        self.date_label = tk.Label(datetime_frame,
                                  text="",
                                  font=('Tahoma', 11, 'bold'),
                                  fg=self.colors['primary'],
                                  bg='#f8fafc')
        self.date_label.pack()
        
        self.time_label = tk.Label(datetime_frame,
                                  text="",
                                  font=('Tahoma', 10),
                                  fg=self.colors['secondary'],
                                  bg='#f8fafc')
        self.time_label.pack()
        
        separator = ttk.Separator(header_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(15, 0))
    
    def start_time_update(self):
        """شروع به‌روزرسانی زمان به صورت زنده"""
        def update_time():
            while self.time_thread_running:
                try:
                    current_time = datetime.now()
                    
                    try:
                        persian_date = JalaliDate.datetime_to_jalali(current_time.strftime('%Y-%m-%d'))
                        weekday = fix_persian_text(self.get_persian_weekday_name())
                        date_text = f"📅 {weekday}، {persian_date}"
                    except:
                        date_text = f"📅 {current_time.strftime('%Y/%m/%d')}"
                    
                    time_text = f"🕐 {current_time.strftime('%H:%M:%S')}"
                    
                    def update_labels():
                        try:
                            if self.date_label and self.date_label.winfo_exists():
                                self.date_label.config(text=fix_persian_text(date_text))
                            
                            if self.time_label and self.time_label.winfo_exists():
                                self.time_label.config(text=time_text)
                        except:
                            pass
                    
                    if hasattr(self, 'main_canvas') and self.main_canvas:
                        self.main_canvas.after(0, update_labels)
                        
                    time.sleep(1)
                    
                except Exception as e:
                    time.sleep(1)
        
        time_thread = threading.Thread(target=update_time, daemon=True)
        time_thread.start()
    
    def get_persian_weekday_name(self):
        """دریافت نام روز هفته به فارسی"""
        weekdays = {
            0: "دوشنبه", 1: "سه‌شنبه", 2: "چهارشنبه", 3: "پنج‌شنبه",
            4: "جمعه", 5: "شنبه", 6: "یکشنبه"
        }
        return weekdays.get(datetime.now().weekday(), "")
    
    def create_overview_cards(self):
        """ایجاد کارت‌های آمار کلیدی"""
        cards_frame = ttk.Frame(self.scrollable_frame)
        cards_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        section_title = tk.Label(cards_frame,
                                text=fix_persian_text("آمار کلی ناوگان"),
                                font=('Tahoma', 16, 'bold'),
                                fg=self.colors['dark'],
                                bg='#f8fafc')
        section_title.pack(anchor=tk.E, pady=(0, 15))
        
        cards_container = ttk.Frame(cards_frame)
        cards_container.pack(fill=tk.X)
        
        stats = self.get_comprehensive_stats()
        
        cards_config = [
            ("خودروهای فعال", stats.get('active_vehicles', 0), "🚗", self.colors['success']),
            ("در حال تعمیر", stats.get('repair_vehicles', 0), "🔧", self.colors['danger']),
            ("نیاز به سرویس", stats.get('service_needed', 0), "⚠️", self.colors['warning']),
            ("رانندگان فعال", stats.get('active_drivers', 0), "👤", self.colors['info']),
            ("مأموریت‌های امروز", stats.get('today_missions', 0), "🚀", self.colors['primary']),
            ("هزینه ماهانه", f"{stats.get('monthly_cost', 0):,.0f} تومان", "💰", self.colors['secondary'])
        ]
        
        for i, (title, value, icon, color) in enumerate(cards_config):
            self.create_stat_card(cards_container, title, value, icon, color, i)
    
    def create_stat_card(self, parent, title, value, icon, color, position):
        """ایجاد کارت آماری مدرن"""
        card_frame = tk.Frame(parent, bg='white', relief='solid', bd=1)
        card_frame.grid(row=position//3, column=position%3, padx=10, pady=10, sticky='ew')
        
        parent.grid_columnconfigure(position%3, weight=1)
        
        icon_label = tk.Label(card_frame,
                             text=icon,
                             font=('Tahoma', 24),
                             bg='white',
                             fg=color)
        icon_label.pack(pady=(15, 5))
        
        title_label = tk.Label(card_frame,
                              text=fix_persian_text(title),
                              font=('Tahoma', 11, 'bold'),
                              bg='white',
                              fg=self.colors['dark'])
        title_label.pack(pady=(0, 5))
        
        value_label = tk.Label(card_frame,
                              text=fix_persian_text(str(value)),
                              font=('Tahoma', 18, 'bold'),
                              bg='white',
                              fg=color)
        value_label.pack(pady=(0, 15))
        
        def on_enter(e):
            card_frame.config(bg='#f1f5f9', relief='raised')
            icon_label.config(bg='#f1f5f9')
            title_label.config(bg='#f1f5f9')
            value_label.config(bg='#f1f5f9')
        
        def on_leave(e):
            card_frame.config(bg='white', relief='solid')
            icon_label.config(bg='white')
            title_label.config(bg='white')
            value_label.config(bg='white')
        
        for widget in [card_frame, icon_label, title_label, value_label]:
            widget.bind('<Enter>', on_enter)
            widget.bind('<Leave>', on_leave)
    
    def create_alerts_section(self):
        """ایجاد بخش هشدارها و اعلان‌ها"""
        alerts_frame = ttk.Frame(self.scrollable_frame)
        alerts_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        section_title = tk.Label(alerts_frame,
                                text=fix_persian_text("هشدارها و اعلان‌ها"),
                                font=('Tahoma', 16, 'bold'),
                                fg=self.colors['dark'],
                                bg='#f8fafc')
        section_title.pack(anchor=tk.E, pady=(0, 15))
        
        alerts_container = tk.Frame(alerts_frame, bg='white', relief='solid', bd=1)
        alerts_container.pack(fill=tk.X, ipady=10)
        
        alerts = self.get_system_alerts()
        
        if not alerts:
            no_alerts = tk.Label(alerts_container,
                                text=fix_persian_text("هیچ هشداری وجود ندارد"),
                                font=('Tahoma', 12),
                                fg=self.colors['secondary'],
                                bg='white')
            no_alerts.pack(pady=20)
        else:
            for i, alert in enumerate(alerts[:5]):
                self.create_alert_item(alerts_container, alert, i)
    
    def create_alert_item(self, parent, alert, index):
        """ایجاد آیتم هشدار"""
        alert_frame = tk.Frame(parent, bg='white')
        alert_frame.pack(fill=tk.X, padx=15, pady=5)
        
        icons = {
            'service': '🔧',
            'repair': '⚠️',
            'fuel': '⛽',
            'insurance': '📋',
            'license': '📄'
        }
        
        colors = {
            'service': self.colors['warning'],
            'repair': self.colors['danger'],
            'fuel': self.colors['info'],
            'insurance': self.colors['primary'],
            'license': self.colors['danger']
        }
        
        icon = icons.get(alert['type'], '⚠️')
        color = colors.get(alert['type'], self.colors['warning'])
        
        time_label = tk.Label(alert_frame,
                             text=fix_persian_text(alert['time']),
                             font=('Tahoma', 9),
                             bg='white',
                             fg=self.colors['secondary'])
        time_label.pack(side=tk.RIGHT)
        
        icon_label = tk.Label(alert_frame,
                             text=icon,
                             font=('Tahoma', 14),
                             bg='white',
                             fg=color)
        icon_label.pack(side=tk.RIGHT, padx=(0, 10))
        
        alert_text = tk.Label(alert_frame,
                             text=fix_persian_text(alert['message']),
                             font=('Tahoma', 11),
                             bg='white',
                             fg=self.colors['dark'],
                             justify=tk.RIGHT)
        alert_text.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        if index < 4:
            separator = ttk.Separator(parent, orient='horizontal')
            separator.pack(fill=tk.X, padx=15)
    
    def create_analytics_section(self):
        """ایجاد بخش نمودارهای تحلیلی"""
        analytics_frame = ttk.Frame(self.scrollable_frame)
        analytics_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        section_title = tk.Label(analytics_frame,
                                text=fix_persian_text("تحلیل‌ها و نمودارها"),
                                font=('Tahoma', 16, 'bold'),
                                fg=self.colors['dark'],
                                bg='#f8fafc')
        section_title.pack(anchor=tk.E, pady=(0, 15))
        
        charts_container = ttk.Frame(analytics_frame)
        charts_container.pack(fill=tk.BOTH, expand=True)
        
        charts_container.grid_rowconfigure(0, weight=1)
        charts_container.grid_rowconfigure(1, weight=1)
        charts_container.grid_columnconfigure(0, weight=1)
        charts_container.grid_columnconfigure(1, weight=1)
        
        self.create_fuel_efficiency_chart(charts_container).grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 10))
        self.create_maintenance_schedule_chart(charts_container).grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=(0, 10))
        self.create_vehicle_utilization_chart(charts_container).grid(row=1, column=0, sticky="nsew", padx=(0, 10), pady=(10, 0))
        self.create_monthly_trends_chart(charts_container).grid(row=1, column=1, sticky="nsew", padx=(10, 0), pady=(10, 0))
    
    def create_fuel_efficiency_chart(self, parent):
        """نمودار بازدهی سوخت خودروها"""
        chart_frame = tk.Frame(parent, bg='white', relief='solid', bd=1)
        
        fuel_data = self.get_fuel_efficiency_data()
        
        if not fuel_data:
            no_data_label = tk.Label(chart_frame,
                                    text=fix_persian_text("هنوز داده‌ای ثبت نشده است"),
                                    font=('Tahoma', 11),
                                    bg='white',
                                    fg=self.colors['secondary'])
            no_data_label.pack(expand=True)
            return chart_frame
        
        # اگر داده وجود دارد، نمودار ایجاد شود
        fig, ax = plt.subplots(figsize=(5.5, 4))
        fig.patch.set_facecolor('white')
        
        vehicles = list(fuel_data.keys())
        efficiency = list(fuel_data.values())
        
        colors_list = []
        for eff in efficiency:
            if eff <= 7:
                colors_list.append(self.colors['success'])
            elif eff <= 10:
                colors_list.append(self.colors['warning'])
            else:
                colors_list.append(self.colors['danger'])
        
        bars = ax.bar(vehicles, efficiency, color=colors_list, alpha=0.8)
        
        ax.set_title(fix_persian_text('مصرف سوخت (لیتر/100کیلومتر)'), 
                    fontsize=12, fontweight='bold', loc='right')
        
        ax.set_ylabel(fix_persian_text('لیتر در 100 کیلومتر'), fontsize=10)
        
        if efficiency:
            avg_efficiency = np.mean(efficiency)
            ax.axhline(y=avg_efficiency, color='red', linestyle='--', alpha=0.7, 
                      label=fix_persian_text(f'میانگین: {avg_efficiency:.1f}'))
            ax.legend(loc='upper left')
        
        ax.set_xticks(range(len(vehicles)))
        ax.set_xticklabels([fix_persian_text(v) for v in vehicles], 
                          rotation=0, ha='center', fontsize=9)
        
        for bar, eff in zip(bars, efficiency):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{eff:.1f}', ha='center', va='bottom', fontsize=9)
        
        ax.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        return chart_frame
    
    def create_maintenance_schedule_chart(self, parent):
        """نمودار برنامه نگهداری"""
        chart_frame = tk.Frame(parent, bg='white', relief='solid', bd=1)
        
        maintenance_data = self.get_maintenance_schedule_data()
        
        if not maintenance_data:
            no_data_label = tk.Label(chart_frame,
                                    text=fix_persian_text("هنوز داده‌ای ثبت نشده است"),
                                    font=('Tahoma', 11),
                                    bg='white',
                                    fg=self.colors['secondary'])
            no_data_label.pack(expand=True)
            return chart_frame
        
        fig, ax = plt.subplots(figsize=(5.5, 4))
        fig.patch.set_facecolor('white')
        
        vehicles = list(maintenance_data.keys())
        days_remaining = list(maintenance_data.values())
        
        colors_list = []
        for days in days_remaining:
            if days <= 7:
                colors_list.append(self.colors['danger'])
            elif days <= 30:
                colors_list.append(self.colors['warning'])
            else:
                colors_list.append(self.colors['success'])
        
        bars = ax.barh(vehicles, days_remaining, color=colors_list, alpha=0.8)
        
        ax.set_title(fix_persian_text('برنامه نگهداری (روز باقیمانده)'), 
                    fontsize=12, fontweight='bold', loc='right')
        
        ax.set_xlabel(fix_persian_text('روز تا سرویس بعدی'), fontsize=10)
        
        ax.set_yticks(range(len(vehicles)))
        ax.set_yticklabels([fix_persian_text(v) for v in vehicles], fontsize=9)
        
        for bar, days in zip(bars, days_remaining):
            width = bar.get_width()
            ax.text(width + 1, bar.get_y() + bar.get_height()/2.,
                   fix_persian_text(f'{days} روز'), ha='left', va='center', fontsize=9)
        
        ax.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        return chart_frame
    
    def create_vehicle_utilization_chart(self, parent):
        """نمودار میزان استفاده از خودروها"""
        chart_frame = tk.Frame(parent, bg='white', relief='solid', bd=1)
        
        utilization_data = self.get_vehicle_utilization_data()
        
        if not utilization_data:
            no_data_label = tk.Label(chart_frame,
                                    text=fix_persian_text("هنوز داده‌ای ثبت نشده است"),
                                    font=('Tahoma', 11),
                                    bg='white',
                                    fg=self.colors['secondary'])
            no_data_label.pack(expand=True)
            return chart_frame
        
        fig, ax = plt.subplots(figsize=(5.5, 4))
        fig.patch.set_facecolor('white')
        
        vehicles = list(utilization_data.keys())
        utilization = list(utilization_data.values())
        
        colors_list = []
        for util in utilization:
            if util >= 80:
                colors_list.append(self.colors['success'])
            elif util >= 60:
                colors_list.append(self.colors['warning'])
            else:
                colors_list.append(self.colors['danger'])
        
        bars = ax.barh(vehicles, utilization, color=colors_list, alpha=0.8)
        
        ax.set_title(fix_persian_text('درصد استفاده از خودروها'), 
                    fontsize=12, fontweight='bold', loc='right')
        
        ax.set_xlabel(fix_persian_text('درصد استفاده'), fontsize=10)
        
        ax.set_yticks(range(len(vehicles)))
        ax.set_yticklabels([fix_persian_text(v) for v in vehicles], fontsize=9)
        
        for bar, util in zip(bars, utilization):
            width = bar.get_width()
            ax.text(width + 1, bar.get_y() + bar.get_height()/2.,
                   f'{util:.1f}%', ha='left', va='center', fontsize=9)
        
        ax.set_xlim(0, 100)
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        return chart_frame
    
    def create_monthly_trends_chart(self, parent):
        """نمودار روندهای ماهانه"""
        chart_frame = tk.Frame(parent, bg='white', relief='solid', bd=1)
        
        trends_data = self.get_monthly_trends_data()
        
        if not trends_data or not any(trends_data.get('fuel', {}).values()):
            no_data_label = tk.Label(chart_frame,
                                    text=fix_persian_text("هنوز داده‌ای ثبت نشده است"),
                                    font=('Tahoma', 11),
                                    bg='white',
                                    fg=self.colors['secondary'])
            no_data_label.pack(expand=True)
            return chart_frame
        
        fig, ax = plt.subplots(figsize=(5.5, 4))
        fig.patch.set_facecolor('white')
        
        months = list(trends_data['fuel'].keys())
        fuel_costs = list(trends_data['fuel'].values())
        repair_costs = list(trends_data['repair'].values())
        service_costs = list(trends_data['service'].values())
        
        ax.plot(months, fuel_costs, marker='o', 
               label=fix_persian_text('سوخت'), color=self.colors['info'], linewidth=2)
        ax.plot(months, repair_costs, marker='s', 
               label=fix_persian_text('تعمیرات'), color=self.colors['danger'], linewidth=2)
        ax.plot(months, service_costs, marker='^', 
               label=fix_persian_text('سرویس'), color=self.colors['warning'], linewidth=2)
        
        ax.set_title(fix_persian_text('روند هزینه‌ها (میلیون تومان)'), 
                    fontsize=12, fontweight='bold', loc='right')
        
        ax.set_ylabel(fix_persian_text('میلیون تومان'), fontsize=10)
        ax.legend(loc='upper left')
        
        month_names = [fix_persian_text(self.get_persian_month_name(m)) for m in months]
        ax.set_xticks(range(len(months)))
        ax.set_xticklabels(month_names, rotation=0, ha='center', fontsize=9)
        
        ax.grid(alpha=0.3)
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        return chart_frame
    
    def create_vehicle_performance_section(self):
        """بخش عملکرد خودروها"""
        performance_frame = ttk.Frame(self.scrollable_frame)
        performance_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        section_title = tk.Label(performance_frame,
                                text=fix_persian_text("گزارش عملکرد و کارایی خودروها"),
                                font=('Tahoma', 16, 'bold'),
                                fg=self.colors['dark'],
                                bg='#f8fafc')
        section_title.pack(anchor=tk.E, pady=(0, 15))
        
        table_frame = tk.Frame(performance_frame, bg='white', relief='solid', bd=1)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        filter_frame = tk.Frame(table_frame, bg='white')
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        export_btn = tk.Button(filter_frame, text=fix_persian_text("صدور گزارش Excel"),
                              command=self.export_performance_report,
                              bg=self.colors['primary'], fg='white',
                              font=('Tahoma', 9, 'bold'),
                              relief='flat', padx=15)
        export_btn.pack(side=tk.RIGHT)
        
        self.efficiency_filter_var = tk.StringVar(value="همه")
        filter_combo = ttk.Combobox(filter_frame, textvariable=self.efficiency_filter_var,
                                   values=["همه", "کارایی بالا", "متوسط", "نیاز به بررسی", "ناکارآمد"],
                                   state="readonly", width=15)
        filter_combo.pack(side=tk.RIGHT, padx=(0, 10))
        filter_combo.bind('<<ComboboxSelected>>', self.filter_vehicle_performance)
        
        tk.Label(filter_frame, text=fix_persian_text("فیلتر بر اساس کارایی:"), 
                font=('Tahoma', 10, 'bold'), bg='white').pack(side=tk.RIGHT, padx=(0, 10))
        
        table_container = tk.Frame(table_frame, bg='white')
        table_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ('خودرو', 'وضعیت کارایی', 'مصرف سوخت', 'هزینه کل', 'تعداد تعمیرات', 'آخرین سرویس', 'امتیاز کلی')
        self.performance_tree = ttk.Treeview(table_container, columns=columns, show='headings', height=10)
        
        column_widths = {
            'خودرو': 150,
            'وضعیت کارایی': 120,
            'مصرف سوخت': 120,
            'هزینه کل': 120,
            'تعداد تعمیرات': 120,
            'آخرین سرویس': 120,
            'امتیاز کلی': 100
        }
        
        for col in columns:
            self.performance_tree.heading(col, text=fix_persian_text(col))
            self.performance_tree.column(col, width=column_widths[col], anchor='center')
        
        v_scroll = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=self.performance_tree.yview)
        h_scroll = ttk.Scrollbar(table_container, orient=tk.HORIZONTAL, command=self.performance_tree.xview)
        self.performance_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.performance_tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)
        
        self.load_vehicle_performance_data()
        
        legend_frame = tk.Frame(table_frame, bg='white')
        legend_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Label(legend_frame, text=fix_persian_text("راهنمای رنگ‌ها:"), 
                font=('Tahoma', 9, 'bold'), bg='white').pack(side=tk.RIGHT)
        
        legends = [
            ("کارایی بالا", self.colors['success']),
            ("متوسط", self.colors['warning']),
            ("نیاز به بررسی", self.colors['danger'])
        ]
        
        for text, color in legends:
            tk.Label(legend_frame, text=fix_persian_text(text), fg=color, bg='white', 
                    font=('Tahoma', 8)).pack(side=tk.RIGHT, padx=10)
    
    def load_vehicle_performance_data(self):
        """بارگذاری داده‌های عملکرد خودروها"""
        try:
            for item in self.performance_tree.get_children():
                self.performance_tree.delete(item)
            
            performance_data = self.get_comprehensive_vehicle_performance()
            
            if not performance_data:
                self.performance_tree.insert('', 'end', values=(
                    fix_persian_text("هنوز خودرویی ثبت نشده است"), "", "", "", "", "", ""
                ))
                return
            
            for vehicle_data in performance_data:
                if not vehicle_data:
                    continue
                
                score = self.calculate_performance_score(vehicle_data)
                
                if score >= 80:
                    efficiency_status = "کارایی بالا"
                    tag = "high_efficiency"
                elif score >= 60:
                    efficiency_status = "متوسط"
                    tag = "medium_efficiency"
                elif score >= 40:
                    efficiency_status = "نیاز به بررسی"
                    tag = "needs_review"
                else:
                    efficiency_status = "ناکارآمد"
                    tag = "inefficient"
                
                last_service = vehicle_data.get('last_service_date', '')
                if last_service:
                    try:
                        last_service = JalaliDate.datetime_to_jalali(last_service)
                    except:
                        pass
                
                item = self.performance_tree.insert('', 'end', values=(
                    fix_persian_text(f"{vehicle_data.get('plate_number', 'نامشخص')} ({vehicle_data.get('brand', 'نامشخص')})"),
                    fix_persian_text(efficiency_status),
                    fix_persian_text(f"{vehicle_data.get('fuel_consumption', 0):.1f} لیتر/100کم"),
                    fix_persian_text(f"{vehicle_data.get('total_cost', 0):,.0f} تومان"),
                    vehicle_data.get('repair_count', 0),
                    fix_persian_text(last_service or "ندارد"),
                    f"{score:.1f}"
                ), tags=(tag,))
            
            self.performance_tree.tag_configure("high_efficiency", foreground=self.colors['success'])
            self.performance_tree.tag_configure("medium_efficiency", foreground=self.colors['warning'])
            self.performance_tree.tag_configure("needs_review", foreground=self.colors['danger'])
            self.performance_tree.tag_configure("inefficient", foreground='#dc2626')
            
        except Exception as e:
            print(f"❌ خطا در بارگذاری داده‌های عملکرد: {e}")
            try:
                self.performance_tree.insert('', 'end', values=(
                    "خطا در بارگذاری داده‌ها", "", "", "", "", "", ""
                ))
            except:
                pass
    
    def calculate_performance_score(self, vehicle_data):
        """محاسبه امتیاز عملکرد خودرو"""
        score = 100
        
        fuel_consumption = vehicle_data.get('fuel_consumption', 8)
        if fuel_consumption > 10:
            score -= 20
        elif fuel_consumption > 8:
            score -= 10
        
        repair_count = vehicle_data.get('repair_count', 0)
        score -= min(repair_count * 5, 25)
        
        total_cost = vehicle_data.get('total_cost', 0)
        if total_cost > 50000000:
            score -= 15
        elif total_cost > 30000000:
            score -= 10
        
        days_since_service = vehicle_data.get('days_since_last_service', 0)
        if days_since_service > 180:
            score -= 20
        elif days_since_service > 90:
            score -= 10
        
        return max(0, score)
    
    def filter_vehicle_performance(self, event=None):
        """فیلتر کردن عملکرد خودروها"""
        filter_value = self.efficiency_filter_var.get()
        
        for item in self.performance_tree.get_children():
            self.performance_tree.delete(item)
        
        performance_data = self.get_comprehensive_vehicle_performance()
        
        for vehicle_data in performance_data:
            if not vehicle_data:
                continue
                
            score = self.calculate_performance_score(vehicle_data)
            
            if score >= 80:
                efficiency_status = "کارایی بالا"
            elif score >= 60:
                efficiency_status = "متوسط"
            elif score >= 40:
                efficiency_status = "نیاز به بررسی"
            else:
                efficiency_status = "ناکارآمد"
            
            if filter_value != "همه" and efficiency_status != filter_value:
                continue
            
            tag = "high_efficiency" if score >= 80 else "medium_efficiency" if score >= 60 else "needs_review" if score >= 40 else "inefficient"
            
            last_service = vehicle_data.get('last_service_date', '')
            if last_service:
                try:
                    last_service = JalaliDate.datetime_to_jalali(last_service)
                except:
                    pass
            
            self.performance_tree.insert('', 'end', values=(
                fix_persian_text(f"{vehicle_data.get('plate_number', 'نامشخص')} ({vehicle_data.get('brand', 'نامشخص')})"),
                fix_persian_text(efficiency_status),
                fix_persian_text(f"{vehicle_data.get('fuel_consumption', 0):.1f} لیتر/100کم"),
                fix_persian_text(f"{vehicle_data.get('total_cost', 0):,.0f} تومان"),
                vehicle_data.get('repair_count', 0),
                fix_persian_text(last_service or "ندارد"),
                f"{score:.1f}"
            ), tags=(tag,))
    
    def create_recent_activities_section(self):
        """بخش فعالیت‌های اخیر"""
        activities_frame = ttk.Frame(self.scrollable_frame)
        activities_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        section_title = tk.Label(activities_frame,
                                text=fix_persian_text("آخرین فعالیت‌ها"),
                                font=('Tahoma', 16, 'bold'),
                                fg=self.colors['dark'],
                                bg='#f8fafc')
        section_title.pack(anchor=tk.E, pady=(0, 15))
        
        activities_container = tk.Frame(activities_frame, bg='white', relief='solid', bd=1)
        activities_container.pack(fill=tk.X)
        
        recent_activities = self.get_recent_activities()
        
        if not recent_activities:
            no_activities = tk.Label(activities_container,
                                    text=fix_persian_text("هنوز فعالیتی ثبت نشده است"),
                                    font=('Tahoma', 12),
                                    fg=self.colors['secondary'],
                                    bg='white')
            no_activities.pack(pady=20)
        else:
            for i, activity in enumerate(recent_activities[:8]):
                self.create_activity_item(activities_container, activity, i)
    
    def create_activity_item(self, parent, activity, index):
        """ایجاد آیتم فعالیت"""
        activity_frame = tk.Frame(parent, bg='white')
        activity_frame.pack(fill=tk.X, padx=15, pady=8)
        
        icons = {
            'سرویس': '🔧',
            'تعمیر': '⚠️',
            'مأموریت': '🚀',
            'سوخت': '⛽'
        }
        
        icon = icons.get(activity.get('type', ''), '📌')
        
        date_label = tk.Label(activity_frame,
                             text=fix_persian_text(activity.get('date', '')),
                             font=('Tahoma', 9),
                             bg='white',
                             fg=self.colors['secondary'])
        date_label.pack(side=tk.RIGHT)
        
        activity_text = tk.Label(activity_frame,
                                text=fix_persian_text(activity.get('description', '')),
                                font=('Tahoma', 11),
                                bg='white',
                                fg=self.colors['dark'],
                                justify=tk.RIGHT)
        activity_text.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        icon_label = tk.Label(activity_frame,
                             text=icon,
                             font=('Tahoma', 14),
                             bg='white')
        icon_label.pack(side=tk.RIGHT, padx=(0, 15))
        
        if index < 7:
            separator = ttk.Separator(parent, orient='horizontal')
            separator.pack(fill=tk.X, padx=15, pady=5)
    
    def create_footer(self):
        """ایجاد فوتر داشبورد"""
        footer_frame = ttk.Frame(self.scrollable_frame)
        footer_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        separator = ttk.Separator(footer_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 10))
        
        footer_text = f"آخرین به‌روزرسانی: {datetime.now().strftime('%H:%M')} | سیستم مدیریت ناوگان نسخه 2.0"
        footer_label = tk.Label(footer_frame,
                               text=fix_persian_text(footer_text),
                               font=('Tahoma', 9),
                               fg=self.colors['secondary'],
                               bg='#f8fafc')
        footer_label.pack()
    
    # متدهای دریافت داده - کاملاً خام
    def get_comprehensive_stats(self):
        """دریافت آمار جامع - فقط از دیتابیس"""
        stats = {
            'active_vehicles': 0,
            'repair_vehicles': 0, 
            'service_needed': 0,
            'active_drivers': 0,
            'today_missions': 0,
            'monthly_cost': 0
        }
        
        try:
            # خودروهای فعال
            query = "SELECT COUNT(*) as count FROM vehicles WHERE status = 'فعال'"
            result = self.db_manager.execute_query(query)
            if result and result[0]:
                stats['active_vehicles'] = result[0]['count']
            
            # خودروهای در تعمیر
            query = "SELECT COUNT(*) as count FROM vehicles WHERE status LIKE '%تعمیر%'"
            result = self.db_manager.execute_query(query)
            if result and result[0]:
                stats['repair_vehicles'] = result[0]['count']
            
            # نیاز به سرویس
            today = datetime.now().date()
            query = """
                SELECT COUNT(DISTINCT v.id) as count 
                FROM vehicles v 
                LEFT JOIN services s ON v.id = s.vehicle_id 
                WHERE s.next_service_date <= ? OR s.id IS NULL
            """
            result = self.db_manager.execute_query(query, (today,))
            if result and result[0]:
                stats['service_needed'] = result[0]['count']
            
            # رانندگان فعال
            query = "SELECT COUNT(*) as count FROM drivers WHERE status = 'فعال'"
            result = self.db_manager.execute_query(query)
            if result and result[0]:
                stats['active_drivers'] = result[0]['count']
            
            # مأموریت‌های امروز
            query = "SELECT COUNT(*) as count FROM missions WHERE mission_date = ?"
            result = self.db_manager.execute_query(query, (today,))
            if result and result[0]:
                stats['today_missions'] = result[0]['count']
            
            # هزینه ماهانه
            current_month = datetime.now().month
            current_year = datetime.now().year
            query = """
                SELECT COALESCE(SUM(total_cost), 0) as total FROM (
                    SELECT total_cost, created_at FROM repairs 
                    WHERE strftime('%m', created_at) = ? AND strftime('%Y', created_at) = ?
                    UNION ALL
                    SELECT cost as total_cost, created_at FROM services 
                    WHERE strftime('%m', created_at) = ? AND strftime('%Y', created_at) = ? AND cost IS NOT NULL
                    UNION ALL
                    SELECT total_cost, created_at FROM fuel_transactions 
                    WHERE strftime('%m', created_at) = ? AND strftime('%Y', created_at) = ?
                )
            """
            result = self.db_manager.execute_query(query, (
                f"{current_month:02d}", str(current_year),
                f"{current_month:02d}", str(current_year),
                f"{current_month:02d}", str(current_year)
            ))
            if result and result[0]:
                stats['monthly_cost'] = result[0]['total']
        
        except Exception as e:
            print(f"خطا در دریافت آمار: {e}")
        
        return stats
    
    def get_system_alerts(self):
        """دریافت هشدارهای سیستم - فقط از دیتابیس"""
        alerts = []
        try:
            today = datetime.now().date()
            
            # هشدار سرویس
            query = """
                SELECT v.plate_number, s.next_service_date 
                FROM vehicles v 
                JOIN services s ON v.id = s.vehicle_id 
                WHERE s.next_service_date <= ? AND s.next_service_date >= ?
                LIMIT 3
            """
            result = self.db_manager.execute_query(query, (today + timedelta(days=7), today))
            if result:
                for row in result:
                    alerts.append({
                        'type': 'service',
                        'message': f"خودرو {row['plate_number']} نیاز به سرویس دارد",
                        'time': row['next_service_date']
                    })
            
            # هشدار تعمیرات
            query = """
                SELECT v.plate_number, r.created_at 
                FROM vehicles v 
                JOIN repairs r ON v.id = r.vehicle_id 
                WHERE r.status = 'در حال تعمیر'
                LIMIT 2
            """
            result = self.db_manager.execute_query(query)
            if result:
                for row in result:
                    alerts.append({
                        'type': 'repair',
                        'message': f"خودرو {row['plate_number']} در حال تعمیر است",
                        'time': row['created_at']
                    })
        
        except Exception as e:
            print(f"خطا در دریافت هشدارها: {e}")
        
        return alerts
    
    def get_fuel_efficiency_data(self):
        """دریافت داده‌های بازدهی سوخت - فقط از دیتابیس"""
        try:
            query = """
                SELECT v.plate_number,
                       AVG(ft.liters * 100.0 / NULLIF(m.end_kilometer - m.start_kilometer, 0)) as consumption
                FROM vehicles v
                JOIN fuel_transactions ft ON v.id = ft.vehicle_id
                LEFT JOIN missions m ON v.id = m.vehicle_id 
                    AND date(ft.transaction_date) BETWEEN date(m.mission_date) AND date(m.mission_date, '+1 day')
                WHERE ft.transaction_date >= date('now', '-30 days')
                    AND m.end_kilometer > m.start_kilometer
                GROUP BY v.id, v.plate_number
                HAVING consumption IS NOT NULL AND consumption > 0 AND consumption < 50
                ORDER BY consumption
                LIMIT 8
            """
            result = self.db_manager.execute_query(query)
            
            fuel_data = {}
            if result:
                for row in result:
                    fuel_data[row['plate_number']] = row['consumption']
            
            return fuel_data
            
        except Exception as e:
            print(f"خطا در دریافت داده‌های سوخت: {e}")
            return {}
    
    def get_maintenance_schedule_data(self):
        """دریافت داده‌های برنامه نگهداری - فقط از دیتابیس"""
        try:
            today = datetime.now().date()
            query = """
                SELECT v.plate_number,
                       (julianday(s.next_service_date) - julianday('now')) as days_remaining
                FROM vehicles v
                JOIN services s ON v.id = s.vehicle_id
                WHERE s.next_service_date >= ?
                ORDER BY days_remaining
                LIMIT 6
            """
            result = self.db_manager.execute_query(query, (today,))
            
            maintenance_data = {}
            if result:
                for row in result:
                    maintenance_data[row['plate_number']] = max(0, int(row['days_remaining']))
            
            return maintenance_data
            
        except Exception as e:
            print(f"خطا در دریافت برنامه نگهداری: {e}")
            return {}
    
    def get_vehicle_utilization_data(self):
        """دریافت میزان استفاده از خودروها - فقط از دیتابیس"""
        try:
            query = """
                SELECT v.plate_number,
                       COUNT(m.id) * 10 as utilization_score
                FROM vehicles v
                LEFT JOIN missions m ON v.id = m.vehicle_id 
                    AND m.mission_date >= date('now', '-30 days')
                GROUP BY v.id, v.plate_number
                ORDER BY utilization_score DESC
                LIMIT 6
            """
            result = self.db_manager.execute_query(query)
            
            utilization_data = {}
            if result:
                for row in result:
                    score = min(row['utilization_score'], 100)
                    utilization_data[row['plate_number']] = score
            
            return utilization_data
            
        except Exception as e:
            print(f"خطا در دریافت میزان استفاده: {e}")
            return {}
    
    def get_monthly_trends_data(self):
        """دریافت روندهای ماهانه - فقط از دیتابیس"""
        try:
            trends_data = {'fuel': {}, 'repair': {}, 'service': {}}
            
            for i in range(6):
                month_start = (datetime.now().replace(day=1) - timedelta(days=i*30)).replace(day=1)
                month_str = month_start.strftime('%m')
                
                # هزینه سوخت
                query = """
                    SELECT COALESCE(SUM(total_cost), 0) as total 
                    FROM fuel_transactions 
                    WHERE strftime('%m', created_at) = ?
                """
                result = self.db_manager.execute_query(query, (month_str,))
                trends_data['fuel'][month_str] = (result[0]['total'] / 1000000) if result and result[0] else 0
                
                # هزینه تعمیرات
                query = """
                    SELECT COALESCE(SUM(total_cost), 0) as total 
                    FROM repairs 
                    WHERE strftime('%m', created_at) = ?
                """
                result = self.db_manager.execute_query(query, (month_str,))
                trends_data['repair'][month_str] = (result[0]['total'] / 1000000) if result and result[0] else 0
                
                # هزینه سرویس
                query = """
                    SELECT COALESCE(SUM(cost), 0) as total 
                    FROM services 
                    WHERE strftime('%m', created_at) = ?
                """
                result = self.db_manager.execute_query(query, (month_str,))
                trends_data['service'][month_str] = (result[0]['total'] / 1000000) if result and result[0] else 0
            
            return trends_data
            
        except Exception as e:
            print(f"خطا در دریافت روندهای ماهانه: {e}")
            return {'fuel': {}, 'repair': {}, 'service': {}}
    
    def get_persian_month_name(self, month_str: str) -> str:
        """تبدیل نام ماه به فارسی"""
        month_names = {
            '01': 'فروردین', '02': 'اردیبهشت', '03': 'خرداد',
            '04': 'تیر', '05': 'مرداد', '06': 'شهریور',
            '07': 'مهر', '08': 'آبان', '09': 'آذر',
            '10': 'دی', '11': 'بهمن', '12': 'اسفند'
        }
        
        return month_names.get(month_str, month_str)
    
    def get_comprehensive_vehicle_performance(self):
        """دریافت عملکرد جامع خودروها - فقط از دیتابیس"""
        try:
            query = """
                SELECT 
                    v.id,
                    v.plate_number,
                    v.brand,
                    v.model,
                    v.status,
                    
                    COALESCE(
                        (SELECT AVG(ft.liters * 100.0 / NULLIF(m2.end_kilometer - m2.start_kilometer, 0))
                         FROM fuel_transactions ft
                         LEFT JOIN missions m2 ON ft.vehicle_id = m2.vehicle_id 
                             AND date(ft.transaction_date) BETWEEN date(m2.mission_date) AND date(m2.mission_date, '+1 day')
                         WHERE ft.vehicle_id = v.id 
                             AND ft.transaction_date >= date('now', '-90 days')
                             AND m2.end_kilometer > m2.start_kilometer), 8.5
                    ) as fuel_consumption,
                    
                    COALESCE(
                        (SELECT SUM(r.total_cost) FROM repairs r WHERE r.vehicle_id = v.id AND r.created_at >= date('now', '-12 months')), 0
                    ) +
                    COALESCE(
                        (SELECT SUM(s.cost) FROM services s WHERE s.vehicle_id = v.id AND s.created_at >= date('now', '-12 months')), 0
                    ) +
                    COALESCE(
                        (SELECT SUM(ft.total_cost) FROM fuel_transactions ft WHERE ft.vehicle_id = v.id AND ft.created_at >= date('now', '-12 months')), 0
                    ) as total_cost,
                    
                    COALESCE(
                        (SELECT COUNT(*) FROM repairs r WHERE r.vehicle_id = v.id AND r.created_at >= date('now', '-12 months')), 0
                    ) as repair_count,
                    
                    (SELECT MAX(s.service_date) FROM services s WHERE s.vehicle_id = v.id) as last_service_date,
                    
                    COALESCE(
                        julianday('now') - julianday((SELECT MAX(s.service_date) FROM services s WHERE s.vehicle_id = v.id)), 365
                    ) as days_since_last_service
                    
                FROM vehicles v
                ORDER BY v.plate_number
            """
            
            result = self.db_manager.execute_query(query)
            return result if result else []
            
        except Exception as e:
            print(f"خطا در دریافت عملکرد خودروها: {e}")
            return []
    
    def get_recent_activities(self):
        """دریافت فعالیت‌های اخیر - فقط از دیتابیس"""
        activities = []
        try:
            # سرویس‌های اخیر
            query = """
                SELECT s.service_date as date, 'سرویس' as type,
                       v.plate_number || ' - ' || s.service_type as description
                FROM services s
                JOIN vehicles v ON s.vehicle_id = v.id
                ORDER BY s.service_date DESC
                LIMIT 3
            """
            result = self.db_manager.execute_query(query)
            if result:
                activities.extend(result)
            
            # تعمیرات اخیر
            query = """
                SELECT r.breakdown_date as date, 'تعمیر' as type,
                       v.plate_number || ' - ' || r.problem_type as description
                FROM repairs r
                JOIN vehicles v ON r.vehicle_id = v.id
                ORDER BY r.breakdown_date DESC
                LIMIT 3
            """
            result = self.db_manager.execute_query(query)
            if result:
                activities.extend(result)
            
            # مأموریت‌های اخیر
            query = """
                SELECT m.mission_date as date, 'مأموریت' as type,
                       v.plate_number || ' به ' || m.destination as description
                FROM missions m
                JOIN vehicles v ON m.vehicle_id = v.id
                ORDER BY m.mission_date DESC
                LIMIT 2
            """
            result = self.db_manager.execute_query(query)
            if result:
                activities.extend(result)
            
            # مرتب‌سازی بر اساس تاریخ
            activities.sort(key=lambda x: x['date'] if x['date'] else '1900-01-01', reverse=True)
            
            # تبدیل تاریخ‌ها
            for activity in activities:
                if activity['date']:
                    try:
                        activity['date'] = JalaliDate.datetime_to_jalali(activity['date'])
                    except:
                        pass
            
            return activities[:8]
            
        except Exception as e:
            print(f"خطا در دریافت فعالیت‌های اخیر: {e}")
            return []
    
    def export_performance_report(self):
        """صدور گزارش عملکرد به Excel"""
        try:
            from tkinter import filedialog
            import pandas as pd
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="ذخیره گزارش عملکرد خودروها"
            )
            
            if filename:
                performance_data = self.get_comprehensive_vehicle_performance()
                
                if not performance_data:
                    messagebox.showwarning("هشدار", "هیچ داده‌ای برای صدور گزارش وجود ندارد")
                    return
                
                df_data = []
                for vehicle in performance_data:
                    score = self.calculate_performance_score(vehicle)
                    
                    if score >= 80:
                        efficiency_status = "کارایی بالا"
                    elif score >= 60:
                        efficiency_status = "متوسط"
                    elif score >= 40:
                        efficiency_status = "نیاز به بررسی"
                    else:
                        efficiency_status = "ناکارآمد"
                    
                    df_data.append({
                        'شماره پلاک': vehicle['plate_number'],
                        'برند و مدل': f"{vehicle['brand']} {vehicle['model']}",
                        'وضعیت کارایی': efficiency_status,
                        'مصرف سوخت (لیتر/100کم)': f"{vehicle.get('fuel_consumption', 0):.1f}",
                        'هزینه کل (تومان)': vehicle.get('total_cost', 0),
                        'تعداد تعمیرات': vehicle.get('repair_count', 0),
                        'آخرین سرویس': vehicle.get('last_service_date', 'ندارد'),
                        'امتیاز کلی': f"{score:.1f}",
                        'روزهای از آخرین سرویس': vehicle.get('days_since_last_service', 0)
                    })
                
                df = pd.DataFrame(df_data)
                
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='گزارش عملکرد', index=False)
                    
                    stats_data = [
                        ['تعداد کل خودروها', len(performance_data)],
                        ['میانگین امتیاز', f"{np.mean([self.calculate_performance_score(v) for v in performance_data]):.1f}"],
                        ['خودروهای با کارایی بالا', len([v for v in performance_data if self.calculate_performance_score(v) >= 80])],
                        ['خودروهای نیازمند بررسی', len([v for v in performance_data if self.calculate_performance_score(v) < 60])]
                    ]
                    
                    stats_df = pd.DataFrame(stats_data, columns=['شرح', 'مقدار'])
                    stats_df.to_excel(writer, sheet_name='آمار کلی', index=False)
                
                messagebox.showinfo("موفق", f"گزارش عملکرد با موفقیت در {filename} ذخیره شد")
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در صدور گزارش: {e}")
    
    def __del__(self):
        """پاکسازی منابع"""
        self.time_thread_running = False


# کلاس اصلی Dashboard که از ModernDashboard استفاده می‌کند
class Dashboard:
    """کلاس اصلی داشبورد برای سازگاری با سیستم موجود"""
    
    def __init__(self, db_manager):
        self.modern_dashboard = ModernDashboard(db_manager)
        self.db_manager = db_manager
    
    def create_dashboard(self, parent):
        """ایجاد داشبورد (wrapper برای سازگاری)"""
        self.modern_dashboard.create_dashboard(parent)
    
    def export_financial_report(self, filename):
        """صدور گزارش مالی"""
        try:
            import pandas as pd
            
            query = """
                SELECT 
                    'تعمیرات' as category,
                    COALESCE(SUM(total_cost), 0) as total,
                    COUNT(*) as count
                FROM repairs 
                WHERE created_at >= date('now', '-12 months')
                UNION ALL
                SELECT 
                    'سرویس' as category,
                    COALESCE(SUM(cost), 0) as total,
                    COUNT(*) as count
                FROM services 
                WHERE created_at >= date('now', '-12 months') AND cost IS NOT NULL
                UNION ALL
                SELECT 
                    'سوخت' as category,
                    COALESCE(SUM(total_cost), 0) as total,
                    COUNT(*) as count
                FROM fuel_transactions 
                WHERE created_at >= date('now', '-12 months')
            """
            result = self.db_manager.execute_query(query)
            
            if not result:
                raise Exception("هیچ داده‌ای برای صدور گزارش وجود ندارد")
            
            df = pd.DataFrame(result)
            
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='گزارش مالی', index=False)
                
                summary_data = [
                    ['مجموع هزینه‌ها', sum([r['total'] for r in result])],
                    ['تعداد کل تراکنش‌ها', sum([r['count'] for r in result])],
                    ['میانگین هزینه ماهانه', sum([r['total'] for r in result]) / 12]
                ]
                
                summary_df = pd.DataFrame(summary_data, columns=['شرح', 'مقدار'])
                summary_df.to_excel(writer, sheet_name='خلاصه مالی', index=False)
                
        except Exception as e:
            raise Exception(f"خطا در صدور گزارش مالی: {e}")
    
    def export_performance_report(self, filename):
        """صدور گزارش عملکرد"""
        self.modern_dashboard.export_performance_report()
    
    def get_dashboard_stats(self):
        """دریافت آمار داشبورد"""
        return self.modern_dashboard.get_comprehensive_stats()
    
    def get_vehicle_status_data(self):
        """دریافت داده‌های وضعیت خودروها"""
        try:
            query = "SELECT status, COUNT(*) as count FROM vehicles GROUP BY status"
            result = self.db_manager.execute_query(query)
            
            status_data = {}
            if result:
                for row in result:
                    status_data[row['status']] = row['count']
                
            return status_data
        except Exception as e:
            print(f"خطا در دریافت وضعیت خودروها: {e}")
            return {}
    
    def get_monthly_costs_data(self):
        """دریافت داده‌های هزینه‌های ماهانه"""
        return self.modern_dashboard.get_monthly_trends_data()
    
    def get_fuel_consumption_data(self):
        """دریافت داده‌های مصرف سوخت"""
        return self.modern_dashboard.get_fuel_efficiency_data()
    
    def get_repairs_data(self):
        """دریافت داده‌های تعمیرات"""
        try:
            query = """
                SELECT problem_type, COUNT(*) as count 
                FROM repairs 
                WHERE created_at >= date('now', '-6 months')
                GROUP BY problem_type
                ORDER BY count DESC
            """
            result = self.db_manager.execute_query(query)
            
            repair_data = {}
            if result:
                for row in result:
                    repair_data[row['problem_type']] = row['count']
                
            return repair_data
        except Exception as e:
            print(f"خطا در دریافت تعمیرات: {e}")
            return {}
    
    def get_recent_activities(self):
        """دریافت آخرین فعالیت‌ها"""
        return self.modern_dashboard.get_recent_activities()
    
    def get_persian_month_name(self, month_str: str) -> str:
        """تبدیل نام ماه به فارسی"""
        return self.modern_dashboard.get_persian_month_name(month_str)
