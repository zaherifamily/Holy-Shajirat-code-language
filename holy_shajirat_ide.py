import tkinter as tk
from tkinter import filedialog, messagebox
import re
from holy_shajirat_interpreter import HolyShajiratInterpreter

class HolyShajiratIDE(tk.Tk):
    COLOR_MAP = {
        "say": "#1E90FF",
        "x": "#228B22",
        "sayx": "#FF8C00",
        "sayfor": "#8A2BE2",
        "sayforx": "#8A2BE2",
        "setlib": "#FF0000",
        "Qmor": "#FF4500",
        "Qmoc": "#FF4500",
        "Qdae": "#FF4500",
        "sayinQ": "#DA70D6",
        "bu": "#20B2AA",
        "math": "#FF6347",
    }

    def __init__(self):
        super().__init__()
        self.title("Holy Shajirat IDE")
        self.geometry("900x700")

        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="New", command=self.new_file)
        filemenu.add_command(label="Open", command=self.open_file)
        filemenu.add_command(label="Save", command=self.save_file)
        filemenu.add_command(label="Save As", command=self.save_file_as)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.on_closing)
        menubar.add_cascade(label="File", menu=filemenu)

        runmenu = tk.Menu(menubar, tearoff=0)
        runmenu.add_command(label="Run", command=self.run_code)
        menubar.add_cascade(label="Run", menu=runmenu)

        self.config(menu=menubar)

        self.code_text = tk.Text(self, font=("Consolas", 14), undo=True, wrap="none")
        self.code_text.pack(fill=tk.BOTH, expand=True)

        self.code_text.bind("<KeyRelease>", self.on_key_release)
        # مطمئن شویم پرچم ویرایش اولیه خاموش است
        try:
            self.code_text.edit_modified(False)
        except Exception:
            pass

        self.output_text = tk.Text(self, height=12, bg="black", fg="white", font=("Consolas", 12), state=tk.DISABLED)
        self.output_text.pack(fill=tk.X)

        self.interpreter = HolyShajiratInterpreter()

        self.filename = None

        # هنگام بستن پنجره اصلی، ذخیره تغییرات را چک کن
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def new_file(self):
        if self.confirm_discard_changes():
            self.code_text.delete("1.0", tk.END)
            self.output_text.config(state=tk.NORMAL)
            self.output_text.delete("1.0", tk.END)
            self.output_text.config(state=tk.DISABLED)
            self.filename = None
            self.title("Holy Shajirat IDE")
            try:
                self.code_text.edit_modified(False)
            except Exception:
                pass

    def open_file(self):
        if not self.confirm_discard_changes():
            return
        file_path = filedialog.askopenfilename(defaultextension=".hsj", filetypes=[("Holy Shajirat Files", "*.hsj"), ("All Files", "*.*")])
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در باز کردن فایل: {e}")
                return
            self.code_text.delete("1.0", tk.END)
            self.code_text.insert(tk.END, content)
            self.filename = file_path
            self.title(f"Holy Shajirat IDE - {file_path}")
            self.output_text.config(state=tk.NORMAL)
            self.output_text.delete("1.0", tk.END)
            self.output_text.config(state=tk.DISABLED)
            try:
                self.code_text.edit_modified(False)
            except Exception:
                pass

    def save_file(self):
        # بازنویسی‌شده تا نتیجهٔ ذخیره را گزارش دهد
        if self.filename:
            try:
                with open(self.filename, "w", encoding="utf-8") as f:
                    f.write(self.code_text.get("1.0", tk.END))
                try:
                    self.code_text.edit_modified(False)
                except Exception:
                    pass
                return True
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ذخیره فایل: {e}")
                return False
        else:
            return self.save_file_as()

    def save_file_as(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".hsj", filetypes=[("Holy Shajirat Files", "*.hsj"), ("All Files", "*.*")])
        if file_path:
            try:
                self.filename = file_path
                with open(self.filename, "w", encoding="utf-8") as f:
                    f.write(self.code_text.get("1.0", tk.END))
                self.title(f"Holy Shajirat IDE - {file_path}")
                try:
                    self.code_text.edit_modified(False)
                except Exception:
                    pass
                return True
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ذخیره فایل: {e}")
                return False
        return False

    def confirm_discard_changes(self):
        try:
            if self.code_text.edit_modified():
                ans = messagebox.askyesnocancel("توجه", "تغییرات ذخیره نشده‌اند. ذخیره شود؟")
                if ans is None:
                    return False
                elif ans:
                    saved = self.save_file()
                    if not saved:
                        return False
                    return True
                else:
                    return True
        except Exception:
            # اگر پرچم قابل خواندن نبود، فرض می‌کنیم هیچ تغییری نیست
            return True
        return True

    def run_code(self):
        code = self.code_text.get("1.0", tk.END)
        try:
            output = self.interpreter.run_code(code)
        except Exception as e:
            messagebox.showerror("خطا در تفسیر", str(e))
            output = f"خطا: {e}"
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, output)
        self.output_text.config(state=tk.DISABLED)

    def on_key_release(self, event):
        self.highlight_syntax()

    def highlight_syntax(self):
        # حذف همه تگ‌ها
        for tag in list(self.COLOR_MAP.keys()) + ["math"]:
            try:
                self.code_text.tag_remove(tag, "1.0", tk.END)
            except Exception:
                pass

        text = self.code_text.get("1.0", tk.END)
        lines = text.split("\n")

        for index_line, raw_line in enumerate(lines, start=1):
            if raw_line.strip() == "":
                continue
            pos = raw_line.find("shajirat<")
            if pos == -1:
                continue
            # بررسی کلیدها
            for key in self.COLOR_MAP:
                chunk = raw_line[pos:]
                if chunk.startswith("shajirat<" + key):
                    start = f"{index_line}.{pos}"
                    end = f"{index_line}.{len(raw_line)}"
                    try:
                        self.code_text.tag_add(key, start, end)
                        self.code_text.tag_config(key, foreground=self.COLOR_MAP[key])
                    except Exception:
                        pass
                    break
            else:
                # اگر شروع با shajirat< بود ولی هیچ یک از کلیدها پیدا نشد، ممکن است یک عبارت ریاضی باشد (؛ در انتها)
                chunk = raw_line[pos:]
                if chunk.startswith("shajirat<") and chunk.strip().endswith(";"):
                    start = f"{index_line}.{pos}"
                    end = f"{index_line}.{len(raw_line)}"
                    try:
                        self.code_text.tag_add("math", start, end)
                        self.code_text.tag_config("math", foreground=self.COLOR_MAP["math"])
                    except Exception:
                        pass

    def on_closing(self):
        if self.confirm_discard_changes():
            try:
                self.destroy()
            except Exception:
                self.quit()

if __name__ == "__main__":
    app = HolyShajiratIDE()
    app.mainloop()
