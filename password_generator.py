import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
import json
import os
from datetime import datetime

class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        # Файл истории
        self.history_file = "password_history.json"
        self.history = self.load_history()

        # Переменные
        self.password_length = tk.IntVar(value=12)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_letters = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)

        # Интерфейс
        self.create_widgets()
        self.update_table()

    def create_widgets(self):
        # Рамка настроек
        settings_frame = tk.LabelFrame(self.root, text="Настройки пароля", padx=10, pady=10)
        settings_frame.pack(fill="x", padx=10, pady=5)

        # Ползунок длины
        tk.Label(settings_frame, text="Длина пароля:").grid(row=0, column=0, sticky="w")
        self.length_scale = tk.Scale(settings_frame, from_=4, to=32, orient="horizontal",
                                     variable=self.password_length, length=300)
        self.length_scale.grid(row=0, column=1, padx=5)
        self.length_label = tk.Label(settings_frame, text="12")
        self.length_label.grid(row=0, column=2)
        self.length_scale.config(command=lambda x: self.length_label.config(text=str(int(float(x)))))

        # Чекбоксы
        tk.Checkbutton(settings_frame, text="Цифры (0-9)", variable=self.use_digits).grid(row=1, column=0, sticky="w")
        tk.Checkbutton(settings_frame, text="Буквы (A-Z, a-z)", variable=self.use_letters).grid(row=1, column=1, sticky="w")
        tk.Checkbutton(settings_frame, text="Спецсимволы (!@#$%^&*)", variable=self.use_symbols).grid(row=1, column=2, sticky="w")

        # Кнопка генерации
        self.generate_btn = tk.Button(self.root, text="Сгенерировать пароль", command=self.generate_password,
                                      bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.generate_btn.pack(pady=10)

        # Поле вывода пароля
        self.password_var = tk.StringVar()
        password_entry = tk.Entry(self.root, textvariable=self.password_var, font=("Courier", 14), width=40, justify="center")
        password_entry.pack(pady=5)

        # Кнопка копирования
        copy_btn = tk.Button(self.root, text="Копировать в буфер", command=self.copy_to_clipboard)
        copy_btn.pack(pady=2)

        # Таблица истории
        history_frame = tk.LabelFrame(self.root, text="История паролей", padx=5, pady=5)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("Дата и время", "Пароль", "Длина", "Цифры", "Буквы", "Спецсимволы")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100 if col != "Пароль" else 200)

        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопки управления историей
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="Очистить историю", command=self.clear_history, bg="#f44336", fg="white").pack(side="left", padx=5)
        tk.Button(btn_frame, text="Обновить таблицу", command=self.update_table).pack(side="left", padx=5)

    def generate_password(self):
        # Проверка: выбран хотя бы один набор символов
        if not (self.use_digits.get() or self.use_letters.get() or self.use_symbols.get()):
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов!")
            return
            length = self.password_length.get()
        chars = ""

        if self.use_digits.get():
            chars += string.digits
        if self.use_letters.get():
            chars += string.ascii_letters
        if self.use_symbols.get():
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?/~"

        # Генерация пароля
        password = ''.join(random.choice(chars) for _ in range(length))

        # Отображение
        self.password_var.set(password)

        # Сохранение в историю
        self.save_to_history(password, length)

        # Обновление таблицы
        self.update_table()

    def save_to_history(self, password, length):
        record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "password": password,
            "length": length,
            "digits": self.use_digits.get(),
            "letters": self.use_letters.get(),
            "symbols": self.use_symbols.get()
        }
        self.history.append(record)
        self.save_history()

    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_history(self):
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=4, ensure_ascii=False)

    def update_table(self):
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Заполнение
        for record in reversed(self.history):  # Новые сверху
            self.tree.insert("", "end", values=(
                record["timestamp"],
                record["password"],
                record["length"],
                "Да" if record["digits"] else "Нет",
                "Да" if record["letters"] else "Нет",
                "Да" if record["symbols"] else "Нет"
            ))

    def clear_history(self):
        if messagebox.askyesno("Подтверждение", "Очистить всю историю паролей?"):
            self.history = []
            self.save_history()
            self.update_table()
            messagebox.showinfo("Готово", "История очищена")

    def copy_to_clipboard(self):
        password = self.password_var.get()
        if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена")
        else:
            messagebox.showwarning("Предупреждение", "Нет пароля для копирования")

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGenerator(root)
    root.mainloop()