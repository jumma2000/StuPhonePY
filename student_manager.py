import customtkinter as ctk
import sqlite3

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class StudentApp(ctk.CTk):
    def __init__(self):
        try:
            super().__init__()

            self.title("تسجيل الطلاب")
            self.geometry("1000x700")
            self.default_font = ctk.CTkFont(family="Tahoma", size=20, weight="bold")
            self.selected_index = None
            self.students = []

            # إعداد قاعدة البيانات
            self.conn = sqlite3.connect("students.db")
            self.cursor = self.conn.cursor()
            self.create_table()
            self.load_students_from_db()

            # واجهة الإدخال
            self.name_entry = ctk.CTkEntry(self, placeholder_text="اسم الطالب", justify="right")
            self.name_entry.pack(pady=10, fill="x", padx=40)
            self.name_entry.configure(font=self.default_font)

            self.phone_entry = ctk.CTkEntry(self, placeholder_text="رقم الهاتف (اختياري)", justify="right")
            self.phone_entry.pack(pady=10, fill="x", padx=40)
            self.phone_entry.configure(font=self.default_font)

            # أزرار العمليات
            btn_frame = ctk.CTkFrame(self, fg_color="transparent")
            btn_frame.pack(pady=10)

            self.add_btn = ctk.CTkButton(btn_frame, text="إضافة طالب جديد", fg_color="#14a44d",
                                         command=self.safe_add_student)
            self.add_btn.grid(row=0, column=0, padx=10)
            self.add_btn.configure(font=self.default_font)

            self.cancel_btn = ctk.CTkButton(btn_frame, text="إلغاء التعديل", fg_color="#ffa534",
                                            command=self.safe_cancel_edit)
            self.cancel_btn.grid(row=0, column=1, padx=10)
            self.cancel_btn.configure(font=self.default_font)

            self.update_btn = ctk.CTkButton(btn_frame, text="تحديث", fg_color="#0d6efd",
                                            command=self.safe_update_student)
            self.update_btn.grid(row=0, column=2, padx=10)
            self.update_btn.configure(font=self.default_font)

            # البحث
            self.search_entry = ctk.CTkEntry(self, placeholder_text="بحث...", justify="right")
            self.search_entry.pack(fill="x", padx=40, pady=10)
            self.search_entry.bind("<KeyRelease>", lambda e: self.safe_display_students())
            self.search_entry.configure(font=self.default_font)

            # قائمة الطلاب
            self.list_frame = ctk.CTkScrollableFrame(self, label_text="قائمة الطلاب")
            self.list_frame.pack(fill="both", expand=True, padx=20, pady=20)
            self.list_frame._label.configure(font=self.default_font)

            self.safe_display_students()

        except Exception as e:
            self.show_error(f"حدث خطأ أثناء تشغيل البرنامج:\n{e}")

    # ------------------- إعداد قاعدة البيانات -------------------
    def create_table(self):
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT
                )
            """)
            self.conn.commit()
        except Exception as e:
            print(f"DB create_table error: {e}")

    def load_students_from_db(self):
        try:
            self.cursor.execute("SELECT * FROM students")
            rows = self.cursor.fetchall()
            self.students = [{"id": row[0], "name": row[1], "phone": row[2]} for row in rows]
        except Exception as e:
            print(f"DB load_students_from_db error: {e}")
            self.students = []

    # ------------------- وظائف البرنامج مع حماية كاملة -------------------
    def safe_add_student(self):
        try:
            self.add_student()
        except Exception as e:
            self.show_error(f"حدث خطأ أثناء الإضافة:\n{e}")

    def add_student(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        if not name:
            self.show_error("يجب كتابة اسم الطالب!")
            return
        try:
            self.cursor.execute("INSERT INTO students (name, phone) VALUES (?, ?)", (name, phone))
            self.conn.commit()
            self.load_students_from_db()
            self.clear_inputs()
            self.display_students()
        except Exception as e:
            print(f"DB add_student error: {e}")

    def safe_update_student(self):
        try:
            self.update_student()
        except Exception as e:
            self.show_error(f"حدث خطأ أثناء التحديث:\n{e}")

    def update_student(self):
        if self.selected_index is None:
            self.show_error("لم يتم اختيار أي طالب!")
            return
        st = self.students[self.selected_index]
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        if not name:
            self.show_error("اسم الطالب مطلوب!")
            return
        try:
            self.cursor.execute("UPDATE students SET name=?, phone=? WHERE id=?", (name, phone, st["id"]))
            self.conn.commit()
            self.selected_index = None
            self.clear_inputs()
            self.load_students_from_db()
            self.display_students()
        except Exception as e:
            print(f"DB update_student error: {e}")

    def safe_cancel_edit(self):
        try:
            self.cancel_edit()
        except Exception as e:
            print(f"cancel_edit error: {e}")

    def cancel_edit(self):
        self.selected_index = None
        self.clear_inputs()

    def safe_delete_student(self, index):
        try:
            self.delete_student(index)
        except Exception as e:
            self.show_error(f"حدث خطأ أثناء الحذف:\n{e}")

    def delete_student(self, index):
        try:
            st = self.students[index]
            self.cursor.execute("DELETE FROM students WHERE id=?", (st["id"],))
            self.conn.commit()
            self.load_students_from_db()
            self.display_students()
        except Exception as e:
            print(f"DB delete_student error: {e}")

    def safe_display_students(self):
        try:
            self.display_students()
        except Exception as e:
            print(f"display_students error: {e}")

    def display_students(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        search_txt = self.search_entry.get().strip()
        for index, st in enumerate(self.students):
            if search_txt and search_txt not in st["name"]:
                continue
            frame = ctk.CTkFrame(self.list_frame, fg_color="#1e1e1e", corner_radius=10)
            frame.pack(fill="x", pady=5, padx=10)

            info = f" الاسم: {st['name']}   |   الهاتف: {st['phone']}"
            lbl = ctk.CTkLabel(frame, text=info, anchor="w", font=self.default_font)
            lbl.pack(side="right", padx=10)

            edit_btn = ctk.CTkButton(frame, text="تعديل", fg_color="#14a44d", width=90,
                                     command=lambda i=index: self.load_for_edit(i))
            edit_btn.pack(side="left", padx=5)
            edit_btn.configure(font=self.default_font)

            del_btn = ctk.CTkButton(frame, text="حذف", fg_color="#dc3545", width=90,
                                    command=lambda i=index: self.safe_delete_student(i))
            del_btn.pack(side="left", padx=5)
            del_btn.configure(font=self.default_font)

    def load_for_edit(self, index):
        try:
            self.selected_index = index
            st = self.students[index]
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, st["name"])
            self.phone_entry.delete(0, "end")
            self.phone_entry.insert(0, st["phone"])
        except Exception as e:
            print(f"load_for_edit error: {e}")

    def clear_inputs(self):
        try:
            self.name_entry.delete(0, "end")
            self.phone_entry.delete(0, "end")
        except Exception as e:
            print(f"clear_inputs error: {e}")

    def show_error(self, msg):
        try:
            dlg = ctk.CTkToplevel(self)
            dlg.geometry("400x200")
            dlg.title("خطأ")
            ctk.CTkLabel(dlg, text=msg, text_color="red",
                         font=ctk.CTkFont("Tahoma", 22, "bold")).pack(pady=40)
            ctk.CTkButton(dlg, text="إغلاق", command=dlg.destroy).pack()
        except:
            pass

    def on_close(self):
        try:
            self.conn.close()
        except:
            pass
        self.destroy()


if __name__ == "__main__":
    app = StudentApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
