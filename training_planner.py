import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

PLANNER_FILE = "trainings.json"

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner (План тренировок)")
        self.trainings = []
        self.filtered_trainings = []
        self.load_trainings()

        # --- Форма для ввода тренировки ---
        frm = tk.Frame(root)
        frm.pack(pady=8)

        tk.Label(frm, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0)
        self.date_entry = tk.Entry(frm, width=12)
        self.date_entry.grid(row=0, column=1)

        tk.Label(frm, text="Тип тренировки:").grid(row=0, column=2)
        self.type_entry = tk.Entry(frm, width=15)
        self.type_entry.grid(row=0, column=3)

        tk.Label(frm, text="Длительность (мин):").grid(row=0, column=4)
        self.duration_entry = tk.Entry(frm, width=7)
        self.duration_entry.grid(row=0, column=5)

        add_btn = tk.Button(frm, text="Добавить тренировку", command=self.add_training)
        add_btn.grid(row=0, column=6, padx=6)

        # --- Фильтр ---
        filter_frm = tk.Frame(root)
        filter_frm.pack(pady=4)
        tk.Label(filter_frm, text="Фильтр по типу:").pack(side=tk.LEFT)
        self.filter_type = tk.Entry(filter_frm, width=13)
        self.filter_type.pack(side=tk.LEFT, padx=2)

        tk.Label(filter_frm, text="Дата:").pack(side=tk.LEFT)
        self.filter_date = tk.Entry(filter_frm, width=12)
        self.filter_date.pack(side=tk.LEFT, padx=2)

        filter_btn = tk.Button(filter_frm, text="Фильтровать", command=self.apply_filter)
        filter_btn.pack(side=tk.LEFT, padx=3)

        reset_btn = tk.Button(filter_frm, text="Сбросить", command=self.reset_filter)
        reset_btn.pack(side=tk.LEFT, padx=3)

        # --- Таблица тренировок ---
        columns = ("date", "type", "duration")
        self.tree = ttk.Treeview(root, columns=columns, show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип")
        self.tree.heading("duration", text="Длительность (мин)")
        self.tree.pack(pady=6, fill=tk.X)
        self.update_table()

        # --- Кнопки (сохранить/загрузить) ---
        hl_frm = tk.Frame(root)
        hl_frm.pack(pady=2)
        save_btn = tk.Button(hl_frm, text="Сохранить", command=self.save_trainings)
        save_btn.pack(side=tk.LEFT, padx=4)
        load_btn = tk.Button(hl_frm, text="Загрузить", command=self.load_trainings)
        load_btn.pack(side=tk.LEFT, padx=4)

    def add_training(self):
        date = self.date_entry.get().strip()
        type_ = self.type_entry.get().strip()
        duration = self.duration_entry.get().strip()

        # Проверка данных
        if not date or not type_ or not duration:
            messagebox.showwarning("Ошибка", "Заполните все поля.")
            return

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except Exception:
            messagebox.showwarning("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД.")
            return

        try:
            duration_val = float(duration)
            if duration_val <= 0:
                raise ValueError
        except Exception:
            messagebox.showwarning("Ошибка", "Длительность должна быть положительным числом.")
            return

        training = {"date": date, "type": type_, "duration": duration_val}
        self.trainings.append(training)
        self.update_table()
        self.save_trainings(auto=True)
        # Очистка полей ввода
        self.date_entry.delete(0, tk.END)
        self.type_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)

    def update_table(self):
        self.tree.delete(*self.tree.get_children())
        data = self.filtered_trainings if self.filtered_trainings else self.trainings
        for tr in data:
            self.tree.insert("", tk.END, values=(tr["date"], tr["type"], tr["duration"]))

    def apply_filter(self):
        type_ = self.filter_type.get().strip().lower()
        date = self.filter_date.get().strip()
        self.filtered_trainings = [
            tr for tr in self.trainings
            if (type_ in tr["type"].lower() if type_ else True) and
               (tr["date"] == date if date else True)
        ]
        self.update_table()

    def reset_filter(self):
        self.filtered_trainings = []
        self.update_table()
        self.filter_type.delete(0, tk.END)
        self.filter_date.delete(0, tk.END)

    def save_trainings(self, auto=False):
        try:
            with open(PLANNER_FILE, "w", encoding="utf-8") as f:
                json.dump(self.trainings, f, ensure_ascii=False, indent=2)
            if not auto:
                messagebox.showinfo("Сохранено", "Данные сохранены в trainings.json.")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def load_trainings(self):
        if os.path.exists(PLANNER_FILE):
            try:
                with open(PLANNER_FILE, "r", encoding="utf-8") as f:
                    self.trainings = json.load(f)
            except Exception:
                self.trainings = []
        self.update_table()

if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()
