#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت تم و استایل‌های رابط کاربری
"""

import tkinter as tk
from tkinter import ttk
# import ttkthemes  # موقتاً غیرفعال

class ThemeManager:
    """مدیر تم و استایل‌های رابط کاربری"""
    
    def __init__(self):
        self.current_theme = "modern"
        self.colors = {
            'primary': '#2196F3',      # آبی اصلی
            'secondary': '#607D8B',     # خاکستری آبی
            'success': '#4CAF50',       # سبز
            'warning': '#FF9800',       # نارنجی
            'danger': '#F44336',        # قرمز
            'info': '#00BCD4',          # آبی روشن
            'light': '#F5F5F5',         # خاکستری روشن
            'dark': '#212121',          # خاکستری تیره
            'white': '#FFFFFF',         # سفید
            'text_primary': '#212121',  # متن اصلی
            'text_secondary': '#757575', # متن فرعی
            'border': '#E0E0E0',        # حاشیه
        }
        
    def apply_modern_theme(self, root):
        """اعمال تم مدرن"""
        # تنظیم فونت پیش‌فرض
        default_font = ('Tahoma', 9)
        root.option_add('*Font', default_font)
        
        # تنظیم استایل‌های سفارشی
        style = ttk.Style()
        
        # تنظیم تم پایه
        style.theme_use('clam')
        
        # استایل دکمه‌های نوار کناری
        style.configure('Sidebar.TButton',
                       background=self.colors['primary'],
                       foreground=self.colors['white'],
                       borderwidth=0,
                       focuscolor='none',
                       font=('Tahoma', 10, 'bold'),
                       padding=(10, 8))
        
        style.map('Sidebar.TButton',
                 background=[('active', self.colors['secondary']),
                           ('pressed', self.colors['dark'])])
        
        # استایل دکمه‌های عملیات
        style.configure('Action.TButton',
                       background=self.colors['success'],
                       foreground=self.colors['white'],
                       borderwidth=1,
                       font=('Tahoma', 10, 'bold'),
                       padding=(15, 8))
        
        style.map('Action.TButton',
                 background=[('active', '#45a049'),
                           ('pressed', '#3d8b40')])
        
        # استایل دکمه‌های خطر
        style.configure('Danger.TButton',
                       background=self.colors['danger'],
                       foreground=self.colors['white'],
                       borderwidth=1,
                       font=('Tahoma', 10, 'bold'),
                       padding=(15, 8))
        
        style.map('Danger.TButton',
                 background=[('active', '#da190b'),
                           ('pressed', '#c62828')])
        
        # استایل دکمه‌های هشدار
        style.configure('Warning.TButton',
                       background=self.colors['warning'],
                       foreground=self.colors['white'],
                       borderwidth=1,
                       font=('Tahoma', 10, 'bold'),
                       padding=(15, 8))
        
        style.map('Warning.TButton',
                 background=[('active', '#f57c00'),
                           ('pressed', '#ef6c00')])
        
        # استایل فریم‌های کارت
        style.configure('Card.TFrame',
                       background=self.colors['white'],
                       relief='solid',
                       borderwidth=1)
        
        # استایل برچسب‌های عنوان
        style.configure('Title.TLabel',
                       background=self.colors['primary'],
                       foreground=self.colors['white'],
                       font=('Tahoma', 12, 'bold'),
                       padding=(10, 5))
        
        # استایل برچسب‌های آمار
        style.configure('Stats.TLabel',
                       background=self.colors['light'],
                       foreground=self.colors['text_primary'],
                       font=('Tahoma', 11, 'bold'),
                       padding=(15, 10),
                       relief='solid',
                       borderwidth=1)
        
        # استایل درخت
        style.configure('Treeview',
                       background=self.colors['white'],
                       foreground=self.colors['text_primary'],
                       fieldbackground=self.colors['white'],
                       font=('Tahoma', 9))
        
        style.configure('Treeview.Heading',
                       background=self.colors['primary'],
                       foreground=self.colors['white'],
                       font=('Tahoma', 9, 'bold'))
        
        # استایل نوار اسکرول
        style.configure('Vertical.TScrollbar',
                       background=self.colors['secondary'],
                       troughcolor=self.colors['light'],
                       width=12)
        
        # استایل ورودی‌ها
        style.configure('TEntry',
                       fieldbackground=self.colors['white'],
                       borderwidth=1,
                       relief='solid')
        
        # استایل کامبوباکس
        style.configure('TCombobox',
                       fieldbackground=self.colors['white'],
                       background=self.colors['white'],
                       borderwidth=1,
                       relief='solid')
        
        # استایل نوت‌بوک
        style.configure('TNotebook',
                       background=self.colors['light'],
                       borderwidth=0)
        
        style.configure('TNotebook.Tab',
                       background=self.colors['white'],
                       foreground=self.colors['text_primary'],
                       padding=(10, 5),
                       font=('Tahoma', 9))
        
        style.map('TNotebook.Tab',
                 background=[('selected', self.colors['primary']),
                           ('active', self.colors['secondary'])],
                 foreground=[('selected', self.colors['white'])])
        
        # تنظیم رنگ پس‌زمینه اصلی
        root.configure(bg=self.colors['light'])
        
    def create_card_frame(self, parent, title="", bg_color=None):
        """ایجاد فریم کارت"""
        if bg_color is None:
            bg_color = self.colors['white']
            
        card_frame = ttk.Frame(parent, style='Card.TFrame')
        
        if title:
            title_label = ttk.Label(card_frame, text=title, style='Title.TLabel')
            title_label.pack(fill=tk.X, pady=(0, 10))
            
        return card_frame
        
    def create_stats_card(self, parent, title, value, color=None):
        """ایجاد کارت آمار"""
        if color is None:
            color = self.colors['primary']
            
        card_frame = ttk.Frame(parent, style='Card.TFrame')
        card_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # عنوان
        title_label = ttk.Label(card_frame, text=title, 
                               font=('Tahoma', 10, 'bold'),
                               foreground=color)
        title_label.pack(pady=(10, 5))
        
        # مقدار
        value_label = ttk.Label(card_frame, text=str(value),
                               font=('Tahoma', 16, 'bold'),
                               foreground=color)
        value_label.pack(pady=(0, 10))
        
        return card_frame
        
    def create_progress_bar(self, parent, value, maximum=100, color=None):
        """ایجاد نوار پیشرفت"""
        if color is None:
            color = self.colors['primary']
            
        progress = ttk.Progressbar(parent, 
                                 value=value,
                                 maximum=maximum,
                                 length=200,
                                 mode='determinate')
        progress.pack(pady=5)
        
        return progress
        
    def create_status_indicator(self, parent, status, text):
        """ایجاد نشانگر وضعیت"""
        colors = {
            'فعال': self.colors['success'],
            'غیرفعال': self.colors['danger'],
            'نیاز به تعمیر': self.colors['warning'],
            'در حال سرویس': self.colors['info']
        }
        
        color = colors.get(status, self.colors['secondary'])
        
        indicator_frame = ttk.Frame(parent)
        indicator_frame.pack(side=tk.LEFT, padx=5)
        
        # دایره نشانگر
        canvas = tk.Canvas(indicator_frame, width=12, height=12, 
                         bg=self.colors['white'], highlightthickness=0)
        canvas.pack(side=tk.LEFT, padx=(0, 5))
        canvas.create_oval(2, 2, 10, 10, fill=color, outline=color)
        
        # متن
        text_label = ttk.Label(indicator_frame, text=text,
                              font=('Tahoma', 9))
        text_label.pack(side=tk.LEFT)
        
        return indicator_frame 