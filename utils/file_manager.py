#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت فایل‌ها و اسناد
"""

import os
import shutil
import sqlite3
from datetime import datetime
from tkinter import filedialog, messagebox
import tkinter as tk
from tkinter import ttk
import subprocess
import platform

ALLOWED_DOCUMENT_TYPES = [
    "بیمه‌نامه",
    "کارت خودرو", 
    "سند مالکیت",
    "تصویر خودرو",
    "گواهي نامه",
    "فاکتور تعمیر",
    "سایر"
]

class FileManager:
    """کلاس مدیریت فایل‌ها و اسناد"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.documents_dir = os.path.abspath("documents")
        self.create_documents_directory()
    
    def create_documents_directory(self):
        """ایجاد پوشه اسناد"""
        try:
            if not os.path.exists(self.documents_dir):
                os.makedirs(self.documents_dir)
            
            subdirs = ['vehicles', 'drivers', 'services', 'repairs', 'insurance', 'vehicle', 'driver', 'service', 'repair']
            for subdir in subdirs:
                subdir_path = os.path.join(self.documents_dir, subdir)
                if not os.path.exists(subdir_path):
                    os.makedirs(subdir_path)
        except Exception as e:
            print(f"خطا در ایجاد پوشه اسناد: {e}")
            self.documents_dir = os.path.abspath("documents")
    
    def upload_file(self, parent, entity_type, entity_id, document_type):
        """آپلود فایل"""
        file_path = filedialog.askopenfilename(
            title="انتخاب فایل",
            filetypes=[
                ("تصاویر", "*.jpg *.jpeg *.png *.gif *.bmp"),
                ("PDF", "*.pdf"),
                ("اسناد", "*.doc *.docx *.txt"),
                ("همه فایل‌ها", "*.*")
            ]
        )
        
        if not file_path:
            return None
        
        if document_type not in ALLOWED_DOCUMENT_TYPES:
            messagebox.showerror("خطا", f"نوع سند نامعتبر است. فقط این موارد مجاز هستند:\n{', '.join(ALLOWED_DOCUMENT_TYPES)}")
            return None
        
        try:
            original_filename = os.path.basename(file_path)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = os.path.splitext(original_filename)[1]
            new_filename = f"{entity_type}_{entity_id}_{document_type}_{timestamp}{file_extension}"
            
            dest_dir = os.path.join(self.documents_dir, entity_type)
            dest_path = os.path.join(dest_dir, new_filename)
            
            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)
            
            shutil.copy2(file_path, dest_path)
            file_size = os.path.getsize(dest_path)
            
            current_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            vehicle_id = None
            driver_id = None
            
            # رفع مشکل تطبیق entity_type
            if entity_type in ['vehicles', 'vehicle']:
                vehicle_id = entity_id
            elif entity_type in ['drivers', 'driver']:
                driver_id = entity_id
            elif entity_type in ['services', 'service']:
                service_query = "SELECT vehicle_id FROM services WHERE id = ?"
                result = self.db_manager.execute_query(service_query, (entity_id,))
                if result:
                    vehicle_id = result[0]['vehicle_id']
            elif entity_type in ['repairs', 'repair']:
                repair_query = "SELECT vehicle_id FROM repairs WHERE id = ?"
                result = self.db_manager.execute_query(repair_query, (entity_id,))
                if result:
                    vehicle_id = result[0]['vehicle_id']
            elif entity_type == 'insurance':
                insurance_query = "SELECT vehicle_id FROM insurance WHERE id = ?"
                result = self.db_manager.execute_query(insurance_query, (entity_id,))
                if result:
                    vehicle_id = result[0]['vehicle_id']
            
            print(f"Debug - Fixed: vehicle_id={vehicle_id}, driver_id={driver_id}, type={document_type}")
            
            # درج مستقیم با sqlite3 برای اطمینان از commit
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            query = """
                INSERT INTO documents (vehicle_id, driver_id, document_type, file_path, file_name, file_size, description, upload_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            cursor.execute(query, (
                vehicle_id, driver_id, document_type, dest_path, 
                original_filename, file_size, f"سند {document_type}", current_datetime
            ))
            
            conn.commit()
            conn.close()
            
            # تایید درج
            verify_query = "SELECT COUNT(*) as count FROM documents WHERE file_path = ?"
            verify_result = self.db_manager.execute_query(verify_query, (dest_path,))
            
            if verify_result and verify_result[0]['count'] > 0:
                print(f"Debug - File successfully inserted with vehicle_id={vehicle_id}")
                messagebox.showinfo("موفق", f"فایل {original_filename} با موفقیت آپلود و ثبت شد")
                return dest_path
            else:
                messagebox.showerror("خطا", "فایل کپی شد اما در دیتابیس ثبت نشد")
                return None
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در آپلود فایل: {str(e)}")
            print(f"Debug - خطا در آپلود: {str(e)}")
            return None
    
    def get_documents(self, entity_type, entity_id):
        """دریافت لیست اسناد"""
        print(f"Debug - جستجو برای entity_type: {entity_type}, entity_id: {entity_id}")
        
        conn = sqlite3.connect(self.db_manager.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # رفع مشکل تطبیق entity_type
        if entity_type in ['vehicles', 'vehicle']:
            query = "SELECT * FROM documents WHERE vehicle_id = ? ORDER BY upload_date DESC"
            params = (entity_id,)
        elif entity_type in ['drivers', 'driver']:
            query = "SELECT * FROM documents WHERE driver_id = ? ORDER BY upload_date DESC"  
            params = (entity_id,)
        else:
            vehicle_id = None
            if entity_type in ['services', 'service']:
                cursor.execute("SELECT vehicle_id FROM services WHERE id = ?", (entity_id,))
                result = cursor.fetchone()
                if result:
                    vehicle_id = result['vehicle_id']
            elif entity_type in ['repairs', 'repair']:
                cursor.execute("SELECT vehicle_id FROM repairs WHERE id = ?", (entity_id,))
                result = cursor.fetchone()
                if result:
                    vehicle_id = result['vehicle_id']
            elif entity_type == 'insurance':
                cursor.execute("SELECT vehicle_id FROM insurance WHERE id = ?", (entity_id,))
                result = cursor.fetchone()
                if result:
                    vehicle_id = result['vehicle_id']
            
            if vehicle_id:
                query = "SELECT * FROM documents WHERE vehicle_id = ? ORDER BY upload_date DESC"
                params = (vehicle_id,)
            else:
                conn.close()
                return []
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        documents = [dict(row) for row in rows]
        conn.close()
        
        print(f"Debug - تعداد اسناد یافت شده: {len(documents)}")
        for doc in documents:
            print(f"Debug - سند: {doc['file_name']} - vehicle_id={doc.get('vehicle_id')} - driver_id={doc.get('driver_id')}")
        
        return documents
    
    def open_file(self, file_path):
        """باز کردن فایل"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"فایل یافت نشد: {file_path}")
            
            if platform.system() == 'Windows':
                os.startfile(file_path)
            elif platform.system() == 'Darwin':
                subprocess.run(['open', file_path])
            else:
                subprocess.run(['xdg-open', file_path])
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در باز کردن فایل: {str(e)}")
    
    def delete_document(self, document_id):
        """حذف سند"""
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT file_path FROM documents WHERE id = ?", (document_id,))
            result = cursor.fetchone()
            
            if result:
                file_path = result[0]
                if os.path.exists(file_path):
                    os.remove(file_path)
                
                cursor.execute("DELETE FROM documents WHERE id = ?", (document_id,))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("موفق", "سند با موفقیت حذف شد")
                return True
            else:
                conn.close()
                messagebox.showerror("خطا", "سند یافت نشد")
                return False
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف سند: {str(e)}")
            return False


class DocumentViewer:
    """کلاس نمایش اسناد"""
    
    def __init__(self, file_manager):
        self.file_manager = file_manager
        self.tree = None
        self.current_entity_type = None
        self.current_entity_id = None
    
    def show_documents_window(self, parent, entity_type, entity_id, entity_name):
        """نمایش پنجره اسناد"""
        self.current_entity_type = entity_type
        self.current_entity_id = entity_id
        
        window = tk.Toplevel(parent)
        window.title(f"اسناد {entity_name}")
        window.geometry("800x600")
        window.resizable(True, True)
        
        main_frame = ttk.Frame(window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        title_label = ttk.Label(main_frame, text=f"اسناد {entity_name}", font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        upload_frame = ttk.Frame(main_frame)
        upload_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(upload_frame, text="نوع سند:").pack(side=tk.LEFT, padx=(0, 5))
        
        doc_type_var = tk.StringVar(value=ALLOWED_DOCUMENT_TYPES[0])
        doc_type_combo = ttk.Combobox(upload_frame, textvariable=doc_type_var, values=ALLOWED_DOCUMENT_TYPES, width=20, state="readonly")
        doc_type_combo.pack(side=tk.LEFT, padx=(0, 10))
        
        upload_btn = ttk.Button(upload_frame, text="آپلود فایل جدید",
                               command=lambda: self.upload_new_document(window, entity_type, entity_id, doc_type_var.get()))
        upload_btn.pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(upload_frame, text="تازه‌سازی",
                                command=lambda: self.refresh_documents())
        refresh_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        self.tree = self.create_documents_table(main_frame, entity_type, entity_id)
    
    def create_documents_table(self, parent, entity_type, entity_id):
        """ایجاد جدول اسناد"""
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('نام فایل', 'نوع سند', 'حجم', 'تاریخ آپلود', 'عملیات')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        tree.heading('نام فایل', text='نام فایل')
        tree.heading('نوع سند', text='نوع سند')
        tree.heading('حجم', text='حجم (KB)')
        tree.heading('تاریخ آپلود', text='تاریخ آپلود')
        tree.heading('عملیات', text='عملیات')
        
        tree.column('نام فایل', width=200)
        tree.column('نوع سند', width=120)
        tree.column('حجم', width=80)
        tree.column('تاریخ آپلود', width=120)
        tree.column('عملیات', width=150)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill=tk.BOTH, expand=True)
        
        self.load_documents(tree, entity_type, entity_id)
        
        tree.bind('<Double-1>', lambda e: self.open_document(tree))
        
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame, text="باز کردن", command=lambda: self.open_document(tree)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="حذف", command=lambda: self.delete_document(tree, entity_type, entity_id)).pack(side=tk.LEFT)
        
        return tree
    
    def load_documents(self, tree, entity_type, entity_id):
        """بارگذاری اسناد در جدول"""
        print(f"Debug - شروع بارگذاری اسناد برای {entity_type}:{entity_id}")
        
        for item in tree.get_children():
            tree.delete(item)
        
        documents = self.file_manager.get_documents(entity_type, entity_id)
        print(f"Debug - تعداد اسناد دریافتی: {len(documents)}")
        
        for doc in documents:
            size_kb = doc['file_size'] // 1024 if doc['file_size'] else 0
            
            upload_date = doc.get('upload_date', '')
            if upload_date:
                try:
                    dt = datetime.strptime(upload_date, '%Y-%m-%d %H:%M:%S')
                    try:
                        from utils.jalali_date import JalaliDate
                        jalali_date = JalaliDate.datetime_to_jalali(dt)
                    except ImportError:
                        jalali_date = upload_date
                except:
                    jalali_date = upload_date
            else:
                jalali_date = ""
            
            tree.insert('', 'end', values=(
                doc['file_name'],
                doc['document_type'],
                f"{size_kb} KB",
                jalali_date,
                "باز کردن | حذف"
            ), tags=(doc['id'], doc['file_path']))
        
        print(f"Debug - {len(documents)} سند در جدول اضافه شد")
    
    def upload_new_document(self, window, entity_type, entity_id, document_type):
        """آپلود سند جدید"""
        result = self.file_manager.upload_file(window, entity_type, entity_id, document_type)
        if result:
            self.refresh_documents()
    
    def refresh_documents(self):
        """تازه‌سازی لیست اسناد"""
        if self.tree and self.current_entity_type and self.current_entity_id:
            print(f"Debug - Refreshing documents for {self.current_entity_type}:{self.current_entity_id}")
            self.load_documents(self.tree, self.current_entity_type, self.current_entity_id)
    
    def open_document(self, tree):
        """باز کردن سند انتخاب شده"""
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            file_path = item['tags'][1]
            self.file_manager.open_file(file_path)
    
    def delete_document(self, tree, entity_type, entity_id):
        """حذف سند انتخاب شده"""
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            document_id = item['tags'][0]
            
            if messagebox.askyesno("تأیید", "آیا از حذف این سند اطمینان دارید؟"):
                if self.file_manager.delete_document(document_id):
                    self.load_documents(tree, entity_type, entity_id)
