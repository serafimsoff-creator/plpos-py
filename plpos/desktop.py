import tkinter as tk
from tkinter import messagebox
from datetime import datetime

from .api import OSAPI
from .apps import APP_FACTORIES


class PLPOSDesktop:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.os_api = OSAPI()
        self.open_windows = {}
        self.menu_open = False
        self.root.title("PLPOS Python")
        self.root.geometry("960x640")
        self.root.configure(bg="#007878")
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.build_ui()
        self.update_clock()

    def build_ui(self):
        self.menu_bar = tk.Frame(self.root, bg="#c0c0c0", height=30)
        self.menu_bar.pack(side="top", fill="x")
        self.menu_bar.pack_propagate(False)
        tk.Button(
            self.menu_bar,
            text="System",
            relief="flat",
            bg="#c0c0c0",
            activebackground="#dcdcdc",
            command=self.toggle_menu,
        ).pack(side="left", padx=4, pady=3)
        tk.Button(
            self.menu_bar,
            text="Programs",
            relief="flat",
            bg="#c0c0c0",
            activebackground="#dcdcdc",
            command=self.toggle_menu,
        ).pack(side="left", padx=4, pady=3)
        tk.Frame(self.root, bg="#007878").pack(fill="both", expand=True)
        self.taskbar = tk.Frame(self.root, bg="#c0c0c0", height=32)
        self.taskbar.pack(side="bottom", fill="x")
        self.taskbar.pack_propagate(False)
        self.task_buttons = tk.Frame(self.taskbar, bg="#c0c0c0")
        self.task_buttons.pack(side="left", fill="y")
        self.clock_label = tk.Label(
            self.taskbar,
            text="",
            bg="#c0c0c0",
            fg="#111111",
            padx=10,
        )
        self.clock_label.pack(side="right", fill="y")
        self.menu = tk.Frame(self.root, bg="#c0c0c0", bd=2, relief="raised")

    def toggle_menu(self):
        if self.menu_open:
            self.menu.place_forget()
            self.menu_open = False
            return
        self.menu.place(x=8, y=32)
        self.menu_open = True
        for widget in self.menu.winfo_children():
            widget.destroy()
        tk.Label(
            self.menu,
            text="PLPOS Programs",
            bg="#000080",
            fg="white",
            width=24,
            anchor="w",
            padx=8,
        ).pack(fill="x")
        for name in APP_FACTORIES:
            tk.Button(
                self.menu,
                text=name,
                bg="#c0c0c0",
                relief="flat",
                anchor="w",
                width=22,
                command=lambda n=name: self.open_app(n),
            ).pack(fill="x")
        tk.Button(
            self.menu,
            text="About",
            bg="#c0c0c0",
            relief="flat",
            anchor="w",
            width=22,
            command=self.about,
        ).pack(fill="x")

    def about(self):
        self.toggle_menu()
        messagebox.showinfo("About PLPOS", "PLPOS Python 2.0")

    def open_app(self, name: str):
        self.menu.place_forget()
        self.menu_open = False
        if name in self.open_windows:
            window = self.open_windows[name]
            if window.winfo_exists():
                window.deiconify()
                window.lift()
                return
        factory = APP_FACTORIES[name]
        window = tk.Toplevel(self.root)
        window.title(name)
        window.geometry("720x480")
        window.configure(bg="#c0c0c0")
        window.protocol("WM_DELETE_WINDOW", lambda n=name, w=window: self.close_app(n, w))
        frame = tk.Frame(window, bg="#c0c0c0")
        frame.pack(fill="both", expand=True)
        factory(frame, self)
        self.open_windows[name] = window
        button = tk.Button(
            self.task_buttons,
            text=f"[ {name} ]",
            relief="raised",
            bg="#c0c0c0",
            command=lambda w=window: self.restore_window(w),
        )
        button.pack(side="left", fill="y")
        window._task_button = button

    def restore_window(self, window: tk.Toplevel):
        if window.winfo_exists():
            if window.state() == "iconic":
                window.deiconify()
            window.lift()

    def close_app(self, name: str, window: tk.Toplevel):
        if hasattr(window, "_task_button"):
            window._task_button.destroy()
        self.open_windows.pop(name, None)
        window.destroy()

    def update_clock(self):
        self.clock_label.configure(text=datetime.now().strftime("%H:%M  "))
        self.root.after(1000, self.update_clock)


def main():
    root = tk.Tk()
    PLPOSDesktop(root)
    root.mainloop()
