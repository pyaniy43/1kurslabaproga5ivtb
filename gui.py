# gui.py
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
import subprocess
from gen import generate_csv
from external_sort_py import external_sort as sort_python

GENRES = ['Sci-Fi', 'Drama', 'Comedy', 'Horror', 'Action', 'Romance', 'Thriller', 'Fantasy',
          'Documentary', 'Animation', 'Mystery', 'Adventure', 'Crime', 'War', 'Musical']

class App:
    def __init__(self, root):
        self.root = root
        root.title("Внешняя сортировка фильмов (Python + C++)")
        root.geometry("720x700")
        root.resizable(True, True)

        # === 1. Данные ===
        row1 = tk.Frame(root)
        row1.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(row1, text="1. Данные:").pack(side=tk.LEFT)
        tk.Button(row1, text="Сгенерировать (~1.1 ГБ)", command=self.generate).pack(side=tk.LEFT, padx=5)
        tk.Button(row1, text="Выбрать файл", command=self.select_file).pack(side=tk.LEFT, padx=5)
        self.file_label = tk.Label(row1, text="Файл не выбран", fg="gray")
        self.file_label.pack(side=tk.LEFT, padx=10)
        self.gen_status = tk.Label(row1, text="", fg="gray")
        self.gen_status.pack(side=tk.LEFT)

        # === 2. Ключи сортировки ===
        row2 = tk.LabelFrame(root, text="2. Ключи сортировки (можно выбрать несколько, порядок = приоритет)")
        row2.pack(fill=tk.X, padx=10, pady=5)

        keys_frame = tk.Frame(row2)
        keys_frame.pack(fill=tk.X, pady=5)

        # --- Title ---
        self.title_enabled = tk.BooleanVar(value=True)
        tk.Checkbutton(keys_frame, text="Название", variable=self.title_enabled,
                       command=self.update_key_order).grid(row=0, column=0, sticky='w', padx=5)
        self.title_order = tk.StringVar(value="asc")
        self.btn_title = tk.Button(keys_frame, text="A→Z", width=6,
                                   command=lambda: self.toggle_order('title'))
        self.btn_title.grid(row=0, column=1, padx=2)
        self.title_priority = tk.IntVar(value=1)
        tk.Spinbox(keys_frame, from_=1, to=4, width=3, textvariable=self.title_priority).grid(row=0, column=2, padx=2)

        # --- Genre ---
        self.genre_enabled = tk.BooleanVar(value=False)
        tk.Checkbutton(keys_frame, text="Жанр", variable=self.genre_enabled,
                       command=self.update_key_order).grid(row=0, column=3, sticky='w', padx=5)
        self.genre_index = 0
        self.btn_genre = tk.Button(keys_frame, text="все", width=12,
                                   command=self.toggle_genre)
        self.btn_genre.grid(row=0, column=4, padx=2)
        self.genre_priority = tk.IntVar(value=2)
        tk.Spinbox(keys_frame, from_=1, to=4, width=3, textvariable=self.genre_priority).grid(row=0, column=5, padx=2)

        # --- Year ---
        self.year_enabled = tk.BooleanVar(value=False)
        tk.Checkbutton(keys_frame, text="Год", variable=self.year_enabled,
                       command=self.update_key_order).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.year_order = tk.StringVar(value="asc")
        self.btn_year = tk.Button(keys_frame, text="возр.", width=6,
                                  command=lambda: self.toggle_order('year'))
        self.btn_year.grid(row=1, column=1, padx=2, pady=5)
        self.year_priority = tk.IntVar(value=3)
        tk.Spinbox(keys_frame, from_=1, to=4, width=3, textvariable=self.year_priority).grid(row=1, column=2, padx=2, pady=5)

        # --- Rating ---
        self.rating_enabled = tk.BooleanVar(value=False)
        tk.Checkbutton(keys_frame, text="Рейтинг", variable=self.rating_enabled,
                       command=self.update_key_order).grid(row=1, column=3, sticky='w', padx=5, pady=5)
        self.rating_order = tk.StringVar(value="asc")
        self.btn_rating = tk.Button(keys_frame, text="возр.", width=6,
                                    command=lambda: self.toggle_order('rating'))
        self.btn_rating.grid(row=1, column=4, padx=2, pady=5)
        self.rating_priority = tk.IntVar(value=4)
        tk.Spinbox(keys_frame, from_=1, to=4, width=3, textvariable=self.rating_priority).grid(row=1, column=5, padx=2, pady=5)

        tk.Label(keys_frame, text="Приоритет: 1 = главный ключ").grid(row=2, column=0, columnspan=6, pady=2)

        # === 3. Сортировка ===
        row3 = tk.Frame(root)
        row3.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(row3, text="3. Сортировка:").pack(side=tk.LEFT)
        tk.Button(row3, text="Python", bg="#27ae60", fg="white", width=10,
                  command=self.sort_py).pack(side=tk.LEFT, padx=5)
        tk.Button(row3, text="C++", bg="#2980b9", fg="white", width=10,
                  command=self.sort_cpp).pack(side=tk.LEFT, padx=5)
        self.sort_status = tk.Label(row3, text="", fg="blue")
        self.sort_status.pack(side=tk.LEFT, padx=10)

        # === 4. Проверка ===
        row4 = tk.LabelFrame(root, text="4. Просмотр отсортированного файла")
        row4.pack(fill=tk.X, padx=10, pady=5)

        # выбора режима: первые, последние, диапазон
        view_frame = tk.Frame(row4)
        view_frame.pack(fill=tk.X, pady=5)
        self.view_mode = tk.StringVar(value="first")
        tk.Radiobutton(view_frame, text="Первые 50", variable=self.view_mode, value="first").pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(view_frame, text="Последние 50", variable=self.view_mode, value="last").pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(view_frame, text="Диапазон", variable=self.view_mode, value="range").pack(side=tk.LEFT, padx=5)
        tk.Label(view_frame, text="С:").pack(side=tk.LEFT)
        self.range_start = tk.Entry(view_frame, width=8)
        self.range_start.pack(side=tk.LEFT, padx=2)
        tk.Label(view_frame, text="по:").pack(side=tk.LEFT)
        self.range_end = tk.Entry(view_frame, width=8)
        self.range_end.pack(side=tk.LEFT, padx=2)
        tk.Button(view_frame, text="Показать", command=self.view_sorted).pack(side=tk.LEFT, padx=10)

        self.total_lines_label = tk.Label(row4, text="", fg="gray")
        self.total_lines_label.pack()

        self.preview = scrolledtext.ScrolledText(root, height=18)
        self.preview.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    # === Переключатели ===
    def toggle_order(self, key):
        if key == 'title':
            if self.title_order.get() == 'asc':
                self.title_order.set('desc')
                self.btn_title.config(text='Z→A')
            else:
                self.title_order.set('asc')
                self.btn_title.config(text='A→Z')
        elif key == 'year':
            if self.year_order.get() == 'asc':
                self.year_order.set('desc')
                self.btn_year.config(text='убыв.')
            else:
                self.year_order.set('asc')
                self.btn_year.config(text='возр.')
        elif key == 'rating':
            if self.rating_order.get() == 'asc':
                self.rating_order.set('desc')
                self.btn_rating.config(text='убыв.')
            else:
                self.rating_order.set('asc')
                self.btn_rating.config(text='возр.')

    def toggle_genre(self):
        self.genre_index = (self.genre_index + 1) % (len(GENRES) + 1)
        if self.genre_index == 0:
            self.btn_genre.config(text='все')
        else:
            self.btn_genre.config(text=f'{GENRES[self.genre_index - 1]}')

    def update_key_order(self):
        pass  # можно не реализовывать

    def get_sort_spec(self):
        specs = []
        data = []
        if self.title_enabled.get():
            data.append((self.title_priority.get(), 'title', self.title_order.get(), None))
        if self.genre_enabled.get():
            genre_filter = None if self.genre_index == 0 else GENRES[self.genre_index - 1]
            data.append((self.genre_priority.get(), 'genre', 'asc', genre_filter))
        if self.year_enabled.get():
            data.append((self.year_priority.get(), 'year', self.year_order.get(), None))
        if self.rating_enabled.get():
            data.append((self.rating_priority.get(), 'rating', self.rating_order.get(), None))

        data.sort(key=lambda x: x[0])
        return [(key, order, filt) for _, key, order, filt in data]

    # === Генерация ===
    def generate(self):
        self.gen_status.config(text="Генерация... (3-5 мин)", fg="orange")
        self.root.update()
        try:
            generate_csv()
            self.gen_status.config(text="✅ Готово", fg="green")
        except Exception as e:
            self.gen_status.config(text=f"❌ {e}", fg="red")

    # === Выбор файла ===
    def select_file(self):
        filename = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("All", "*.*")])
        if filename:
            self.filename = filename
            size_gb = os.path.getsize(filename) / (1024**3)
            self.file_label.config(text=f"✅ {size_gb:.2f} ГБ", fg="green")

    # === Сортировка ===
    def sort_py(self):
        self._run_sort("python")

    def sort_cpp(self):
        self._run_sort("cpp")

    def _run_sort(self, engine):
        if not hasattr(self, 'filename'):
            messagebox.showerror("Ошибка", "Сначала выберите файл!")
            return

        specs = self.get_sort_spec()
        if not specs:
            messagebox.showerror("Ошибка", "Выберите хотя бы один ключ!")
            return

        key_parts = []
        for k, o, f in specs:
            part = k
            if o == 'desc':
                part += '_desc'
            if f:
                part += f'_{f}'
            key_parts.append(part)
        keys_str = "_".join(key_parts)
        out_file = f"sorted_{keys_str}_{engine}.txt"

        self.sort_status.config(text=f"{engine.upper()} — сортировка...", fg="orange")
        self.root.update()

        try:
            if engine == "python":
                sort_python(self.filename, out_file, specs)
            else:
                exe = "external_sort_cpp.exe"
                if not os.path.exists(exe):
                    messagebox.showerror("Ошибка", f"Скомпилируйте {exe}!")
                    return
                args = [exe, self.filename, out_file]
                for k, o, f in specs:
                    args.append(f"{k},{o},{f or ''}")
                subprocess.run(args, check=True)

            self.output_file = out_file
            self.total_lines = None  # сбросим кэш длины
            self.sort_status.config(text=f"✅ {engine.upper()} готов", fg="green")
            # покажем первые 50 строк по умолчанию
            self.view_sorted()
        except Exception as e:
            self.sort_status.config(text=f"❌ {e}", fg="red")

    # === Подсчёт строк в файле (один раз) ===
    def file_len(self):
        if hasattr(self, 'total_lines') and self.total_lines:
            return self.total_lines
        if not hasattr(self, 'output_file'):
            return 0
        count = 0
        with open(self.output_file, 'r', encoding='utf-8') as f:
            while True:
                chunk = f.read(8 * 1024 * 1024)
                if not chunk:
                    break
                count += chunk.count('\n')
        self.total_lines = count
        return count

    # === Просмотр отсортированного файла ===
    def view_sorted(self):
        if not hasattr(self, 'output_file'):
            messagebox.showerror("Ошибка", "Сначала выполните сортировку!")
            return

        mode = self.view_mode.get()
        total = self.file_len()
        self.total_lines_label.config(text=f"Всего строк в файле: {total}")

        try:
            if mode == "first":
                lines = self.read_lines(0, 50)
            elif mode == "last":
                start = max(0, total - 50)
                lines = self.read_lines(start, 50)
            else:  # диапазон
                start = int(self.range_start.get()) - 1
                end = int(self.range_end.get())
                count = end - start + 1
                lines = self.read_lines(start, count)
        except Exception as e:
            lines = [f"Ошибка: {e}"]

        self.preview.delete(1.0, tk.END)
        self.preview.insert(tk.END, ''.join(lines))

    def read_lines(self, start, count):
        """Читает count строк начиная с номера start (0-based)."""
        if start < 0:
            start = 0
        lines = []
        with open(self.output_file, 'r', encoding='utf-8') as f:
            # пропускаем start строк
            while start > 0:
                chunk = f.readline()
                if not chunk:
                    break
                start -= 1
            # читаем count строк
            for _ in range(count):
                line = f.readline()
                if not line:
                    break
                lines.append(line)
        return lines

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()