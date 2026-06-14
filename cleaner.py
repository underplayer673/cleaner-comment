import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import re
import os
import ctypes
import threading
import difflib
import io
import tokenize

# Улучшение четкости текста на Windows (High DPI)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

# --- ЦВЕТОВЫЕ СХЕМЫ (Премиальные) ---
THEMES = {
    "light": {
        "bg": "#f5f6fa",
        "fg": "#2f3640",
        "panel_bg": "#ffffff",
        "text_bg": "#ffffff",
        "text_fg": "#2f3640",
        "btn_bg": "#dcdde1",
        "btn_fg": "#2f3640",
        "accent": "#0097e6",
        "select_bg": "#71bcff",
        "select_fg": "#ffffff",
        "tag_comment": "#7f8c8d",
        "tag_string": "#27ae60",
        "tag_keyword": "#2980b9",
        "tag_removed": "#e84118"
    },
    "dark": {
        "bg": "#1e272e",
        "fg": "#d2dae2",
        "panel_bg": "#2f3640",
        "text_bg": "#1e272e",
        "text_fg": "#d2dae2",
        "btn_bg": "#3d4e5f",
        "btn_fg": "#ffffff",
        "accent": "#00d2d3",
        "select_bg": "#54a0ff",
        "select_fg": "#ffffff",
        "tag_comment": "#718093",
        "tag_string": "#55efc4",
        "tag_keyword": "#a29bfe",
        "tag_removed": "#ff4d4d"
    }
}

class ModernCodeCleaner:
    def __init__(self, root):
        self.root = root
        self.root.title("Ultra Code Cleaner Pro Max v3.0")
        self.root.geometry("1250x850")
        self.root.minsize(1050, 750)
        
        self.current_theme = "dark"
        self.colors = THEMES[self.current_theme]
        self.processing = False
        self.ultra_mode = tk.BooleanVar(value=True)
        self.lang_var = tk.StringVar()
        self.auto_detect = tk.BooleanVar(value=True)
        
        self.setup_styles()
        self.build_ui()
        self.apply_theme()
        
        # Подсветка при вводе
        self.txt_in.bind("<<Modified>>", self.on_text_modified)
        
        self.status_lbl.config(text="Готов к ультра-очистке")

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        c = self.colors
        
        self.style.configure("TFrame", background=c["panel_bg"])
        self.style.configure("TLabel", background=c["panel_bg"], foreground=c["fg"], font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground=c["accent"])
        
        self.style.configure("TButton", 
                             background=c["btn_bg"], 
                             foreground=c["btn_fg"], 
                             borderwidth=0, 
                             font=("Segoe UI", 10, "bold"),
                             padding=8)
        
        self.style.map("TButton",
                       background=[('active', c["accent"]), ('pressed', c["accent"])],
                       foreground=[('active', '#ffffff')])

        self.style.configure("Accent.TButton", background=c["accent"], foreground="#ffffff")
        
        self.style.configure("TCheckbutton", background=c["panel_bg"], foreground=c["fg"], font=("Segoe UI", 10))
        self.style.configure("TCombobox", fieldbackground=c["text_bg"], background=c["btn_bg"], foreground=c["fg"], arrowcolor=c["fg"])
        
        self.style.configure("Horizontal.TProgressbar", background=c["accent"], troughcolor=c["panel_bg"], borderwidth=0, thickness=6)

    def build_ui(self):
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # --- HEADER ---
        header = ttk.Frame(self.main_container)
        header.pack(fill=tk.X, padx=25, pady=20)
        
        ttk.Label(header, text="ULTRA CODE CLEANER", style="Header.TLabel").pack(side=tk.LEFT)
        
        theme_controls = ttk.Frame(header)
        theme_controls.pack(side=tk.RIGHT)
        
        ttk.Checkbutton(theme_controls, text="🔥 ULTRA Режим", variable=self.ultra_mode).pack(side=tk.LEFT, padx=15)
        self.theme_btn = ttk.Button(theme_controls, text="🌗 Переключить тему", command=self.toggle_theme)
        self.theme_btn.pack(side=tk.LEFT)

        # --- TOOLBAR ---
        toolbar = ttk.Frame(self.main_container)
        toolbar.pack(fill=tk.X, padx=25, pady=(0, 15))

        controls_left = ttk.Frame(toolbar)
        controls_left.pack(side=tk.LEFT)

        ttk.Button(controls_left, text="📂 Открыть файл", command=self.load_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(controls_left, text="🧹 Очистить папку", command=self.process_folder_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls_left, text="🗑 Сброс", command=self.clear_all).pack(side=tk.LEFT, padx=5)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=20)

        ttk.Label(toolbar, text="Язык:").pack(side=tk.LEFT, padx=5)
        self.combo_lang = ttk.Combobox(toolbar, textvariable=self.lang_var, state="readonly", width=35)
        self.combo_lang['values'] = (
            "🤖 Авто-определение",
            "Python (Full support)",
            "C / C++ / C# / Java / Rust / Go",
            "JavaScript / TypeScript / Node.js",
            "HTML / Vue / JSX (Mixed Mode)",
            "PHP (Full Mode)",
            "SQL (MySQL, PG, Oracle)",
            "CSS / SCSS / LESS",
            "Config / INI / Shell / Batch"
        )
        self.combo_lang.current(0)
        self.combo_lang.pack(side=tk.LEFT, padx=5)
        self.combo_lang.bind("<<ComboboxSelected>>", self.on_combo_change)

        self.btn_run = ttk.Button(toolbar, text="⚡ ОБРАБОТАТЬ", style="Accent.TButton", command=self.start_processing)
        self.btn_run.pack(side=tk.RIGHT, padx=5)

        # --- PROGRESS BAR ---
        self.progress_frame = ttk.Frame(self.main_container)
        self.progress_frame.pack(fill=tk.X, padx=25)
        self.progress = ttk.Progressbar(self.progress_frame, orient=tk.HORIZONTAL, mode='determinate', style="Horizontal.TProgressbar")
        self.progress.pack(fill=tk.X, pady=5)
        self.progress.pack_forget()

        # --- WORK AREA ---
        self.paned = ttk.PanedWindow(self.main_container, orient=tk.HORIZONTAL)
        self.paned.pack(fill=tk.BOTH, expand=True, padx=25, pady=5)

        # Left Editor
        left_editor = ttk.Frame(self.paned)
        self.paned.add(left_editor, weight=1)
        ttk.Label(left_editor, text="ИСХОДНЫЙ КОД (С подсветкой)", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0,5))
        
        self.txt_in = tk.Text(left_editor, wrap=tk.NONE, undo=True, font=("Consolas", 12), borderwidth=0, padx=10, pady=10)
        self.setup_scrollbars(left_editor, self.txt_in)

        # Right Editor
        right_editor = ttk.Frame(self.paned)
        self.paned.add(right_editor, weight=1)
        ttk.Label(right_editor, text="РЕЗУЛЬТАТ (Зоны удаления подсвечены)", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0,5))
        
        self.txt_out = tk.Text(right_editor, wrap=tk.NONE, font=("Consolas", 12), borderwidth=0, padx=10, pady=10)
        self.setup_scrollbars(right_editor, self.txt_out)

        # --- FOOTER ---
        footer = ttk.Frame(self.main_container)
        footer.pack(fill=tk.X, padx=25, pady=15)

        self.status_lbl = ttk.Label(footer, text="...", foreground="grey")
        self.status_lbl.pack(side=tk.LEFT)

        self.btn_save = ttk.Button(footer, text="💾 Сохранить результат", command=self.save_file)
        self.btn_save.pack(side=tk.RIGHT)

    def setup_scrollbars(self, parent, text_widget):
        sy = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=text_widget.yview)
        sx = ttk.Scrollbar(parent, orient=tk.HORIZONTAL, command=text_widget.xview)
        text_widget.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        sx.pack(side=tk.BOTTOM, fill=tk.X)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.colors = THEMES[self.current_theme]
        self.setup_styles()
        self.apply_theme()
        self.highlight_syntax(self.txt_in)

    def apply_theme(self):
        c = self.colors
        self.root.configure(bg=c["bg"])
        self.main_container.configure(style="TFrame")
        
        for txt in [self.txt_in, self.txt_out]:
            txt.configure(bg=c["text_bg"], fg=c["text_fg"], 
                          insertbackground=c["fg"], 
                          selectbackground=c["select_bg"], 
                          selectforeground=c["select_fg"])
            
            txt.tag_configure("comment", foreground=c["tag_comment"])
            txt.tag_configure("string", foreground=c["tag_string"])
            txt.tag_configure("keyword", foreground=c["tag_keyword"], font=("Consolas", 12, "bold"))
            txt.tag_configure("removed", background=c["tag_removed"], foreground="#ffffff", overstrike=True)

    def on_combo_change(self, event=None):
        self.auto_detect.set(self.combo_lang.get().startswith("🤖"))

    def on_text_modified(self, event=None):
        if self.txt_in.edit_modified():
            self.highlight_syntax(self.txt_in)
            self.txt_in.edit_modified(False)

    def clear_all(self):
        self.txt_in.delete("1.0", tk.END)
        self.txt_out.delete("1.0", tk.END)
        self.status_lbl.config(text="Очищено")

    def load_file(self):
        path = filedialog.askopenfilename()
        if not path: return
        try:
            with open(path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            self.txt_in.delete("1.0", tk.END)
            self.txt_in.insert("1.0", content)
            self.status_lbl.config(text=f"Файл готов: {os.path.basename(path)}")
            self.highlight_syntax(self.txt_in)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def save_file(self):
        # Важно: сохраняем именно ЧИСТЫЙ текст, а не то что в txt_out с тегами
        if not hasattr(self, 'last_cleaned_code'):
            messagebox.showwarning("Внимание", "Сначала обработайте код!")
            return
            
        path = filedialog.asksaveasfilename(defaultextension=".txt")
        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(self.last_cleaned_code)
                messagebox.showinfo("Успех", "Файл успешно сохранен")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    # --- CORE LOGIC ---

    def start_processing(self):
        if self.processing: return
        text = self.txt_in.get("1.0", tk.END).strip()
        if not text: return
        mode = self.get_mode(text)
        ultra_enabled = self.ultra_mode.get()

        self.processing = True
        self.btn_run.config(state=tk.DISABLED)
        self.progress.pack(fill=tk.X, pady=5)
        self.progress['value'] = 0
        self.status_lbl.config(text="Ультра-парсинг запущен...")
        
        threading.Thread(target=self.process_task, args=(text, mode, ultra_enabled), daemon=True).start()

    def process_task(self, text, mode, ultra_enabled):
        try:
            # Парсинг
            if mode == "HTML_MIXED":
                cleaned = self.clean_html_logic(text)
            else:
                cleaned = self.clean_standard_logic(text, mode)
            
            # Ультра-оптимизация (только если включена)
            if ultra_enabled:
                cleaned = self.apply_ultra_rules(cleaned)
            
            self.last_cleaned_code = cleaned
            
            # Генерация диффа для визуализации
            diff_indices = self.get_diff_indices(text, cleaned)
            
            self.root.after(0, lambda: self.show_result(text, diff_indices, mode))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка парсера", str(e)))
        finally:
            self.processing = False
            self.root.after(0, self.cleanup_ui_after_task)

    def cleanup_ui_after_task(self):
        self.btn_run.config(state=tk.NORMAL)
        self.progress.pack_forget()

    def show_result(self, original_text, diff_indices, mode):
        self.txt_out.delete("1.0", tk.END)
        self.txt_out.insert("1.0", original_text)
        
        # Подсвечиваем всё, что было удалено
        for start, end in diff_indices:
            self.txt_out.tag_add("removed", f"1.0 + {start} chars", f"1.0 + {end} chars")
        
        # Расчет статистики
        saved_bytes = len(original_text) - len(self.last_cleaned_code)
        blocks = len(diff_indices)
        
        status_msg = f"Готово! Режим: {mode} | Удалено блоков: {blocks} | Экономия: {saved_bytes} байт"
        self.status_lbl.config(text=status_msg)

    def get_mode(self, text, auto_detect=None, selected_lang=None):
        if auto_detect is None:
            auto_detect = self.auto_detect.get()
        if selected_lang is None:
            selected_lang = self.combo_lang.get()

        if not auto_detect:
            sel = selected_lang
            if "Python" in sel: return "PYTHON"
            if "C / C++" in sel: return "C_STYLE"
            if "JavaScript" in sel: return "C_STYLE"
            if "HTML" in sel: return "HTML_MIXED"
            if "PHP" in sel: return "PHP"
            if "SQL" in sel: return "SQL"
            if "CSS" in sel: return "CSS"
            return "C_STYLE"
            
        # Умное определение
        if re.search(r'<(html|body|script|div|style|!DOCTYPE)', text, re.I): return "HTML_MIXED"
        if re.search(r'def\s+\w+\(|import\s+\w+|#\s', text): return "PYTHON"
        if re.search(r'function\s+\w+\(|const\s+\w+\s*=|console\.log', text): return "C_STYLE"
        return "C_STYLE"

    # --- ADVANCED CLEANERS ---

    def clean_standard_logic(self, text, mode):
        # Огромная регулярка для отлова строк и комментариев одновременно (чтобы не удалить // внутри "http://")
        if mode == "PYTHON":
            return self.clean_python_logic(text)
        elif mode == "C_STYLE":
            return self.clean_c_family_logic(text, slash_line=True, hash_line=False, block=True)
        elif mode == "PHP":
            return self.clean_c_family_logic(text, slash_line=True, hash_line=True, block=True)
        elif mode == "SQL":
            regex = r'(\'(?:\'\'|\\.|[^\'\\])*\'|\"(?:\"\"|\\.|[^\"\\])*\")|(--.*|/\*[\s\S]*?\*/)'
        elif mode == "CSS":
            return self.clean_c_family_logic(text, slash_line=False, hash_line=False, block=True)
        else:
            # Универсальный (Config/Bash/Python)
            regex = r'(\"(?:\\.|[^"\\])*\"|\'(?:\\.|[^\'\\])*\')|(#.*|//.*|;.*)'

        def handler(match):
            if match.group(1): return match.group(1) # Это строка, возвращаем как есть
            return "" # Это комментарий, удаляем
            
        return re.sub(regex, handler, text)

    def clean_c_family_logic(self, text, slash_line=True, hash_line=False, block=True):
        result = []
        i = 0
        n = len(text)

        while i < n:
            ch = text[i]

            if ch in ('"', "'", "`"):
                quote = ch
                result.append(ch)
                i += 1
                while i < n:
                    result.append(text[i])
                    if text[i] == "\\" and i + 1 < n:
                        i += 1
                        result.append(text[i])
                    elif text[i] == quote:
                        i += 1
                        break
                    i += 1
                continue

            if block and text.startswith("/*", i):
                end = text.find("*/", i + 2)
                i = n if end == -1 else end + 2
                continue

            if slash_line and text.startswith("//", i):
                end = text.find("\n", i + 2)
                if end == -1:
                    break
                result.append("\n")
                i = end + 1
                continue

            if hash_line and ch == "#":
                end = text.find("\n", i + 1)
                if end == -1:
                    break
                result.append("\n")
                i = end + 1
                continue

            result.append(ch)
            i += 1

        return "".join(result)

    def clean_python_logic(self, text):
        """Удаляет Python-комментарии через tokenize, чтобы не трогать # внутри строк."""
        try:
            spans = []
            reader = io.StringIO(text).readline
            for tok in tokenize.generate_tokens(reader):
                if tok.type == tokenize.COMMENT:
                    (start_row, start_col), (end_row, end_col) = tok.start, tok.end
                    spans.append((start_row, start_col, end_row, end_col))
            return self.remove_position_spans(text, spans)
        except tokenize.TokenError:
            regex = r'(\"\"\"[\s\S]*?\"\"\"|\'\'\'[\s\S]*?\'\'\'|\"(?:\\.|[^"\\])*\"|\'(?:\\.|[^\'\\])*\')|(#.*)'
            return re.sub(regex, lambda m: m.group(1) or "", text)

    def remove_position_spans(self, text, spans):
        if not spans:
            return text

        lines = text.splitlines(keepends=True)
        offsets = []
        cursor = 0
        for line in lines:
            offsets.append(cursor)
            cursor += len(line)

        absolute_spans = []
        for start_row, start_col, end_row, end_col in spans:
            if start_row - 1 >= len(offsets) or end_row - 1 >= len(offsets):
                continue
            absolute_spans.append((
                offsets[start_row - 1] + start_col,
                offsets[end_row - 1] + end_col
            ))

        result = []
        cursor = 0
        for start, end in sorted(absolute_spans):
            result.append(text[cursor:start])
            cursor = end
        result.append(text[cursor:])
        return "".join(result)

    def clean_html_logic(self, text):
        """Продвинутая очистка HTML с вложенными стилями и скриптами"""
        
        # 1. Удаляем HTML комментарии <!-- -->
        text = re.sub(r'<!--[\s\S]*?-->', '', text)
        
        # 2. Обработка тегов <script>
        def script_repl(m):
            tag_open = m.group(1)
            content = m.group(2)
            tag_close = m.group(3)
            # Чистим JS внутри
            cleaned_js = self.clean_standard_logic(content, "C_STYLE")
            return f"{tag_open}{cleaned_js}{tag_close}"

        text = re.sub(r'(<script[^>]*>)([\s\S]*?)(</script>)', script_repl, text, flags=re.I)
        
        # 3. Обработка тегов <style>
        def style_repl(m):
            tag_open = m.group(1)
            content = m.group(2)
            tag_close = m.group(3)
            # Чистим CSS внутри
            cleaned_css = self.clean_standard_logic(content, "CSS")
            return f"{tag_open}{cleaned_css}{tag_close}"

        text = re.sub(r'(<style[^>]*>)([\s\S]*?)(</style>)', style_repl, text, flags=re.I)
        
        return text

    def apply_ultra_rules(self, text):
        """Дополнительная полировка кода"""
        # Удаление висячих пробелов в конце строк
        text = "\n".join([line.rstrip() for line in text.splitlines()])
        # Схлопывание 3+ пустых строк в одну
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Удаление пустых тегов/блоков которые могли остаться от комментариев
        # (Осторожно, может быть излишне)
        return text.strip()

    def get_diff_indices(self, original, cleaned):
        """Возвращает список (start, end) удаленных фрагментов"""
        s = difflib.SequenceMatcher(None, original, cleaned)
        deleted = []
        for tag, i1, i2, j1, j2 in s.get_opcodes():
            if tag in ('delete', 'replace'):
                deleted.append((i1, i2))
        return deleted

    # --- BATCH FOLDER ---
    def process_folder_dialog(self):
        src = filedialog.askdirectory(title="Выберите папку с кодом")
        if not src: return
        dst = filedialog.askdirectory(title="Куда сохранить очищенный код?")
        if not dst: return

        src_abs = os.path.abspath(src)
        dst_abs = os.path.abspath(dst)
        if os.path.normcase(src_abs) == os.path.normcase(dst_abs):
            messagebox.showerror("Ошибка", "Папка назначения не должна совпадать с исходной. Так можно потерять данные.")
            return
        
        ultra_enabled = self.ultra_mode.get()
        auto_detect = self.auto_detect.get()
        selected_lang = self.combo_lang.get()
        threading.Thread(target=self.batch_task, args=(src, dst, ultra_enabled, auto_detect, selected_lang), daemon=True).start()

    def batch_task(self, src, dst, ultra_enabled, auto_detect, selected_lang):
        self.root.after(0, lambda: self.progress.pack(fill=tk.X, pady=5))
        extensions = ('.py', '.c', '.cpp', '.h', '.cs', '.java', '.js', '.ts', '.html', '.css', '.php', '.sql', '.sh')
        
        files = []
        for r, _, fnames in os.walk(src):
            for f in fnames:
                if f.lower().endswith(extensions):
                    files.append(os.path.join(r, f))
        
        if not files:
            self.root.after(0, lambda: messagebox.showinfo("Инфо", "Файлов для обработки не найдено"))
            self.root.after(0, self.cleanup_ui_after_task)
            return

        errors = []
        for i, fpath in enumerate(files):
            try:
                with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
                
                mode = self.get_mode(content, auto_detect, selected_lang)
                if mode == "HTML_MIXED": cleaned = self.clean_html_logic(content)
                else: cleaned = self.clean_standard_logic(content, mode)
                
                if ultra_enabled: cleaned = self.apply_ultra_rules(cleaned)
                
                rel = os.path.relpath(fpath, src)
                out = os.path.join(dst, rel)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                
                with open(out, 'w', encoding='utf-8') as f:
                    f.write(cleaned)
                    
                progress = int((i + 1) / len(files) * 100)
                filename = os.path.basename(fpath)
                self.root.after(0, lambda p=progress, name=filename: (self.progress.configure(value=p), self.status_lbl.config(text=f"Файл: {name}")))
            except Exception as e:
                errors.append(f"{fpath}: {e}")
            
        if errors:
            message = f"Обработка завершена с ошибками.\nУспешно: {len(files) - len(errors)}\nОшибок: {len(errors)}\n\n" + "\n".join(errors[:10])
            if len(errors) > 10:
                message += f"\n...и еще {len(errors) - 10}"
            self.root.after(0, lambda msg=message: messagebox.showwarning("Готово с ошибками", msg))
        else:
            self.root.after(0, lambda: messagebox.showinfo("Успех", f"Обработка завершена! Файлов: {len(files)}"))
        self.root.after(0, self.cleanup_ui_after_task)

    # --- HIGH-QUALITY HIGHLIGHTER ---
    def highlight_syntax(self, widget):
        # Удаляем старое быстро
        for tag in ["comment", "string", "keyword"]:
            widget.tag_remove(tag, "1.0", tk.END)
        
        content = widget.get("1.0", tk.END)
        
        # Определяем язык для подсветки на лету (упрощенно)
        patterns = {
            "comment": r'#.*|//.*|/\*[\s\S]*?\*/|<!--[\s\S]*?-->',
            "string": r'\"(?:\\.|[^"\\])*\"|\'(?:\\.|[^\'\\])*\'',
            "keyword": r'\b(def|class|if|else|elif|for|while|return|import|from|with|try|except|public|static|void|int|function|let|const|var|async|await|html|body|script|style|div|span|SELECT|FROM|WHERE)\b'
        }
        
        for tag, pattern in patterns.items():
            for m in re.finditer(pattern, content):
                start = f"1.0 + {m.start()} chars"
                end = f"1.0 + {m.end()} chars"
                widget.tag_add(tag, start, end)

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernCodeCleaner(root)
    root.mainloop()
