import math
import re
import tkinter as tk
from tkinter import messagebox

class QuickWindow(tk.Toplevel):
    def __init__(self, master=None, on_close=None):
        super().__init__(master=master)
        self.on_close = on_close
        self.title("Quick Library Window")
        self.geometry("600x400")
        self.config(bg="white")

        self.shapes = {}
        self.buttons = {}
        self.text_labels = {}

        # مختصات موس (x,y,z)
        self.coord_label = tk.Label(self, text="Coordinates: (x=0, y=0, z=0)", bg="white")
        self.coord_label.pack(anchor="nw")

        self.bind("<Motion>", self.mouse_move)
        # اطمینان از اینکه وقتی پنجره بسته شد callback اجرا شود
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self):
        try:
            if callable(self.on_close):
                self.on_close()
        except Exception:
            pass
        try:
            self.destroy()
        except Exception:
            pass

    def mouse_move(self, event):
        # چون موس فقط x,y داره، z=0 پیش‌فرض می‌ذاریم
        self.coord_label.config(text=f"Coordinates: (x={event.x}, y={event.y}, z=0)")

    def add_square(self, n, c, s, an, xyz):
        if n in self.shapes:
            try:
                self.shapes[n].destroy()
            except Exception:
                pass
        frame = tk.Frame(self, width=s, height=s, bg=c)
        frame.place(x=int(xyz[0]), y=int(xyz[1]))
        if an:
            frame.bind("<ButtonPress-1>", lambda e, w=frame: self.start_move(e, w))
            frame.bind("<B1-Motion>", lambda e, w=frame: self.do_move(e, w))
        self.shapes[n] = frame

    def add_triangle(self, n, c, s, an, xyz):
        if n in self.shapes:
            try:
                self.shapes[n].destroy()
            except Exception:
                pass
        canvas = tk.Canvas(self, width=s, height=s, bg="white", highlightthickness=0)
        points = [0, s, s/2, 0, s, s]
        canvas.create_polygon(points, fill=c)
        canvas.place(x=int(xyz[0]), y=int(xyz[1]))
        if an:
            canvas.bind("<ButtonPress-1>", lambda e, w=canvas: self.start_move(e, w))
            canvas.bind("<B1-Motion>", lambda e, w=canvas: self.do_move(e, w))
        self.shapes[n] = canvas

    def add_circle(self, n, c, s, an, xyz):
        if n in self.shapes:
            try:
                self.shapes[n].destroy()
            except Exception:
                pass
        canvas = tk.Canvas(self, width=s, height=s, bg="white", highlightthickness=0)
        canvas.create_oval(0, 0, s, s, fill=c)
        canvas.place(x=int(xyz[0]), y=int(xyz[1]))
        if an:
            canvas.bind("<ButtonPress-1>", lambda e, w=canvas: self.start_move(e, w))
            canvas.bind("<B1-Motion>", lambda e, w=canvas: self.do_move(e, w))
        self.shapes[n] = canvas

    def add_button(self, title, code, interpreter):
        if title in self.buttons:
            try:
                self.buttons[title].destroy()
            except Exception:
                pass
        btn = tk.Button(self, text=title, command=lambda: self._on_button_press(code, interpreter))
        btn.pack(pady=5)
        self.buttons[title] = btn

    def _on_button_press(self, code, interpreter):
        # اجرای کد دکمه با run_line (تا متغیرها پاک نشوند)
        try:
            interpreter.run_line(code)
        except Exception as e:
            # نمایش خطای سبک و جلوگیری از کرش
            try:
                messagebox.showerror("خطا در اجرای دکمه", str(e))
            except Exception:
                print("Error running button code:", e)

    def start_move(self, event, widget):
        widget._drag_start_x = event.x
        widget._drag_start_y = event.y

    def do_move(self, event, widget):
        x = widget.winfo_x() - widget._drag_start_x + event.x
        y = widget.winfo_y() - widget._drag_start_y + event.y
        widget.place(x=x, y=y)

    def say_in_position(self, text, pos='c'):
        # حذف لیبل قبلیِ sayin (اگر وجود داشت)
        if 'sayin' in self.text_labels:
            try:
                self.text_labels['sayin'].destroy()
            except Exception:
                pass

        lbl = tk.Label(self, text=text, bg="white")
        p = str(pos).strip()
        # موقعیت‌دهی: مرکز، مختصات یا موقعیت‌های نیمرخ
        if p == '' or p.lower() in ('c', 'center'):
            lbl.place(relx=0.5, rely=0.5, anchor='center')
        elif ',' in p:
            # ممکنه فرمت (x,y) یا x,y
            try:
                coords = p.lstrip('(').rstrip(')').split(',')
                x = int(coords[0].strip())
                y = int(coords[1].strip())
                lbl.place(x=x, y=y)
            except Exception:
                lbl.place(relx=0.5, rely=0.5, anchor='center')
        else:
            positions = {
                'nw': (0.0, 0.0, 'nw'),
                'ne': (1.0, 0.0, 'ne'),
                'sw': (0.0, 1.0, 'sw'),
                'se': (1.0, 1.0, 'se'),
                'n': (0.5, 0.0, 'n'),
                's': (0.5, 1.0, 's'),
                'e': (1.0, 0.5, 'e'),
                'w': (0.0, 0.5, 'w'),
            }
            key = p.lower()
            if key in positions:
                relx, rely, anchor = positions[key]
                lbl.place(relx=relx, rely=rely, anchor=anchor)
            else:
                lbl.place(relx=0.5, rely=0.5, anchor='center')

        self.text_labels['sayin'] = lbl


class HolyShajiratInterpreter:
    def __init__(self):
        self.variables = {}
        self.quick_win = None

    def run_line(self, line):
        raw = line.strip()
        if raw == "":
            return ""
        if not raw.startswith("shajirat<"):
            return "خطا: دستور باید با 'shajirat<' شروع شود."

        content = raw[len("shajirat<"):].rstrip(">").strip()

        # 1. say:
        if content.startswith("say:"):
            return content[len("say:"):]

        # 2. x(var):value
        elif content.startswith("x("):
            try:
                var_end = content.index("):")
                var_name = content[2:var_end].strip()
                value_str = content[var_end+2:].strip()
                # اگر ; در انتها بود حذف کن
                if value_str.endswith(";"):
                    value_str = value_str[:-1].strip()

                # رشته‌های quoted را نگه دار
                if (value_str.startswith('"') and value_str.endswith('"')) or (value_str.startswith("'") and value_str.endswith("'")):
                    value = value_str[1:-1]
                else:
                    # تلاش برای evalِ امن (استفاده از متغیرهای موجود)
                    try:
                        value = eval(value_str, {"__builtins__": None}, self.variables)
                    except Exception:
                        # fallback به تبدیل‌های عددی ساده
                        try:
                            value = int(value_str)
                        except Exception:
                            try:
                                value = float(value_str)
                            except Exception:
                                value = value_str
                self.variables[var_name] = value
                return f"متغیر '{var_name}' برابر {value} ثبت شد."
            except Exception as e:
                return f"خطا در تعریف متغیر: {e}"

        # 3. sayx:
        elif content.startswith("sayx:"):
            var_name = content[len("sayx:"):].strip()
            if var_name in self.variables:
                return str(self.variables[var_name])
            else:
                return f"خطا: متغیر '{var_name}' تعریف نشده."

        # 4. sayfor(n):text
        elif content.startswith("sayfor("):
            try:
                paren_close = content.index("):")
                count_str = content[len("sayfor("):paren_close]
                count = int(count_str)
                text = content[paren_close+2:]
                return (text + "\n") * count
            except Exception as e:
                return f"خطا در دستور sayfor: {e}"

        # 5. sayforx(n):var
        elif content.startswith("sayforx("):
            try:
                paren_close = content.index("):")
                count_str = content[len("sayforx("):paren_close]
                count = int(count_str)
                var_name = content[paren_close+2:].strip()
                if var_name not in self.variables:
                    return f"خطا: متغیر '{var_name}' تعریف نشده."
                value = str(self.variables[var_name])
                return (value + "\n") * count
            except Exception as e:
                return f"خطا در دستور sayforx: {e}"

        # 7. ریشه دوم: expr rl;
        if content.endswith(" rl;"):
            expr = content[:-4].strip()
            try:
                val = eval(expr, {"__builtins__": None}, self.variables)
                val = float(val)
                if val < 0:
                    return "خطا: مقدار منفی برای ریشه دوم"
                return str(math.sqrt(val))
            except Exception as e:
                return f"خطا در محاسبه ریشه دوم: {e}"

        # 6. عملیات ریاضی کلی: اگر با ; تمام شده باشد
        if content.endswith(";"):
            expr = content[:-1].strip()
            # تبدیل 'tv' به عملگر توان
            expr = re.sub(r'\btv\b', '**', expr)
            try:
                result = eval(expr, {"__builtins__": None}, self.variables)
                return str(result)
            except Exception as e:
                return f"خطا در محاسبه عبارت ریاضی: {e}"

        # 9. setlib:Quick
        if content.startswith("setlib:"):
            libname = content[len("setlib:"):].strip()
            if libname.lower() == "quick":
                try:
                    if self.quick_win is None or not getattr(self.quick_win, "winfo_exists", lambda: 0)():
                        # متصل شدن به ریشه اصلی (اگر موجود باشد)
                        master = getattr(tk, "_default_root", None)
                        self.quick_win = QuickWindow(master=master, on_close=lambda: setattr(self, "quick_win", None))
                        return "کتابخانه Quick فعال شد."
                    else:
                        return "کتابخانه Quick قبلاً فعال شده."
                except Exception as e:
                    return f"خطا در باز کردن پنجره Quick: {e}"
            else:
                return f"کتابخانه '{libname}' ناشناخته است."

        # 10. Quick library commands
        if content.startswith("Qmor:"):
            if self.quick_win is None or not self.quick_win.winfo_exists():
                return "خطا: کتابخانه Quick فعال نیست."
            try:
                params = self.parse_params(content[len("Qmor:"):])
                self.quick_win.add_square(
                    n=params.get("n", "square"),
                    c=params.get("c", "black"),
                    s=int(params.get("s", 50)),
                    an=self.str_to_bool(params.get("an", "false")),
                    xyz=self.parse_xyz(params.get("xyz", "0,0,0"))
                )
                return f"مربع '{params.get('n','square')}' ساخته شد."
            except Exception as e:
                return f"خطا در ساخت مربع: {e}"

        if content.startswith("Qmoc:"):
            if self.quick_win is None or not self.quick_win.winfo_exists():
                return "خطا: کتابخانه Quick فعال نیست."
            try:
                params = self.parse_params(content[len("Qmoc:"):])
                self.quick_win.add_triangle(
                    n=params.get("n", "triangle"),
                    c=params.get("c", "black"),
                    s=int(params.get("s", 50)),
                    an=self.str_to_bool(params.get("an", "false")),
                    xyz=self.parse_xyz(params.get("xyz", "0,0,0"))
                )
                return f"مثلث '{params.get('n','triangle')}' ساخته شد."
            except Exception as e:
                return f"خطا در ساخت مثلث: {e}"

        if content.startswith("Qdae:"):
            if self.quick_win is None or not self.quick_win.winfo_exists():
                return "خطا: کتابخانه Quick فعال نیست."
            try:
                params = self.parse_params(content[len("Qdae:"):])
                self.quick_win.add_circle(
                    n=params.get("n", "circle"),
                    c=params.get("c", "black"),
                    s=int(params.get("s", 50)),
                    an=self.str_to_bool(params.get("an", "false")),
                    xyz=self.parse_xyz(params.get("xyz", "0,0,0"))
                )
                return f"دایره '{params.get('n','circle')}' ساخته شد."
            except Exception as e:
                return f"خطا در ساخت دایره: {e}"

        if content.startswith("sayinQ:"):
            if self.quick_win is None or not self.quick_win.winfo_exists():
                return "خطا: کتابخانه Quick فعال نیست."
            try:
                data = content[len("sayinQ:"):]
                # جدا کردن متن و موقعیت؛ اگر ':' بیشتر از یکی بود از آخرین ':' استفاده می‌کنیم
                idx = data.rfind(":")
                if idx != -1:
                    text = data[:idx]
                    pos = data[idx+1:].strip()
                else:
                    text = data
                    pos = "c"
                self.quick_win.say_in_position(text, pos)
                return f"متن '{text}' در پنجره Quick نمایش داده شد."
            except Exception as e:
                return f"خطا در نمایش متن در Quick: {e}"

        if content.startswith("bu("):
            if self.quick_win is None or not self.quick_win.winfo_exists():
                return "خطا: کتابخانه Quick فعال نیست."
            try:
                idx_close = content.index("):")
                title = content[3:idx_close]
                code = content[idx_close+2:]
                self.quick_win.add_button(title, code, self)
                return f"دکمه '{title}' ساخته شد."
            except Exception as e:
                return f"خطا در ساخت دکمه: {e}"

        # دستور نامشخص
        return "دستور نامشخص است."

    def parse_params(self, text):
        # پارس پارامترها به صورت (key=value),(key=value),...
        # پشتیبانی از مقادیر درون پرانتز (مثلاً xyz=(10,20,0))
        result = {}
        t = text.strip()
        if t.startswith("(") and t.endswith(")"):
            t = t[1:-1]

        parts = []
        current = ""
        depth = 0
        for ch in t:
            if ch == '(':
                depth += 1
                current += ch
            elif ch == ')':
                depth -= 1
                current += ch
            elif ch == ',' and depth == 0:
                parts.append(current)
                current = ""
            else:
                current += ch
        if current.strip():
            parts.append(current)

        for part in parts:
            if "=" in part:
                k, v = part.split("=", 1)
                val = v.strip().lstrip('(').rstrip(')')
                result[k.strip()] = val.strip()
        return result

    def str_to_bool(self, s):
        if s is None:
            return False
        s = str(s).strip().lower()
        return s in ("true", "1", "yes", "y", "on")

    def parse_xyz(self, s):
        if s is None:
            return (0, 0, 0)
        t = str(s).strip().lstrip('(').rstrip(')')
        parts = [p.strip() for p in t.split(",") if p.strip() != ""]
        try:
            x = int(parts[0]) if len(parts) > 0 else 0
            y = int(parts[1]) if len(parts) > 1 else 0
            z = int(parts[2]) if len(parts) > 2 else 0
            return (x, y, z)
        except Exception:
            return (0, 0, 0)

    def run_code(self, code_text):
        # شروع اجرای برنامه — متغیرها برای هر اجرای کامل پاک می‌شوند
        self.variables.clear()
        output = ""
        for line in code_text.strip().split("\n"):
            if not line.strip():
                continue
            try:
                res = self.run_line(line)
            except Exception as e:
                res = f"خطا هنگام اجرا: {e}"
            output += str(res) + "\n"
        return output.strip()
