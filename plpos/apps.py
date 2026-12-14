import os
import platform
import psutil
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from pathlib import Path
from datetime import datetime

from .api import GitHubAPI, OSAPI


def calculator(parent, desktop):
    display = tk.StringVar(value="0")
    acc = {"value": 0.0, "op": None, "reset": False}
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    tk.Entry(
        frame,
        textvariable=display,
        justify="right",
        font=("TkFixedFont", 18),
        state="readonly",
        readonlybackground="#000000",
        fg="#00ff00",
    ).pack(fill="x", padx=12, pady=12)
    grid = tk.Frame(frame, bg="#c0c0c0")
    grid.pack(expand=True)

    def press(key):
        if key.isdigit():
            if display.get() == "0" or acc["reset"]:
                display.set(key)
                acc["reset"] = False
            elif len(display.get()) < 14:
                display.set(display.get() + key)
        elif key == "C":
            display.set("0")
            acc.update(value=0.0, op=None, reset=False)
        elif key in "+-*/":
            acc["value"] = float(display.get())
            acc["op"] = key
            acc["reset"] = True
        elif key == "=" and acc["op"]:
            try:
                right = float(display.get())
                if acc["op"] == "+":
                    result = acc["value"] + right
                elif acc["op"] == "-":
                    result = acc["value"] - right
                elif acc["op"] == "*":
                    result = acc["value"] * right
                else:
                    result = acc["value"] / right
                display.set(str(round(result, 12)))
            except ZeroDivisionError:
                display.set("Error")
            acc["op"] = None
            acc["reset"] = True

    keys = [
        ["7", "8", "9", "/"],
        ["4", "5", "6", "*"],
        ["1", "2", "3", "-"],
        ["C", "0", "=", "+"],
    ]
    for row, values in enumerate(keys):
        for col, key in enumerate(values):
            tk.Button(
                grid,
                text=key,
                width=8,
                height=2,
                command=lambda k=key: press(k),
            ).grid(row=row, column=col, padx=4, pady=4)


def notepad(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    toolbar = tk.Frame(frame, bg="#c0c0c0")
    toolbar.pack(fill="x")
    editor = scrolledtext.ScrolledText(frame, wrap="none", undo=True)
    editor.pack(fill="both", expand=True)
    path = {"value": None}

    def open_file():
        selected = filedialog.askopenfilename()
        if selected:
            path["value"] = Path(selected)
            editor.delete("1.0", "end")
            editor.insert("1.0", path["value"].read_text(errors="replace"))

    def save_file():
        if path["value"] is None:
            save_as()
        else:
            path["value"].write_text(editor.get("1.0", "end-1c"), encoding="utf-8")

    def save_as():
        selected = filedialog.asksaveasfilename()
        if selected:
            path["value"] = Path(selected)
            save_file()

    tk.Button(toolbar, text="Open", command=open_file).pack(side="left")
    tk.Button(toolbar, text="Save", command=save_file).pack(side="left")
    tk.Button(toolbar, text="Save As", command=save_as).pack(side="left")


def explorer(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    toolbar = tk.Frame(frame, bg="#c0c0c0")
    toolbar.pack(fill="x")
    path_var = tk.StringVar(value=str(Path.home()))
    tk.Entry(toolbar, textvariable=path_var).pack(side="left", fill="x", expand=True)
    tree = tk.Listbox(frame)
    tree.pack(fill="both", expand=True)

    def refresh():
        tree.delete(0, "end")
        current = Path(path_var.get())
        if current != current.anchor and current.parent != current:
            tree.insert("end", "..")
        try:
            entries = sorted(current.iterdir(), key=lambda item: (not item.is_dir(), item.name.lower()))
            for item in entries:
                tree.insert("end", f"[{item.name}]" if item.is_dir() else item.name)
        except OSError as exc:
            tree.insert("end", str(exc))

    def open_selected(event=None):
        selection = tree.curselection()
        if not selection:
            return
        name = tree.get(selection[0]).strip("[]")
        current = Path(path_var.get())
        target = current.parent if name == ".." else current / name
        if target.is_dir():
            path_var.set(str(target))
            refresh()
        else:
            OSAPI().open_path(target)

    def go_up():
        path_var.set(str(Path(path_var.get()).parent))
        refresh()

    tk.Button(toolbar, text="Up", command=go_up).pack(side="right")
    tk.Button(toolbar, text="Refresh", command=refresh).pack(side="right")
    tree.bind("<Double-Button-1>", open_selected)
    refresh()


def terminal(parent, desktop):
    frame = tk.Frame(parent, bg="#000000")
    frame.pack(fill="both", expand=True)
    output = tk.Text(frame, bg="#111111", fg="#dddddd", insertbackground="#ffffff")
    output.pack(fill="both", expand=True)
    entry = tk.Entry(frame, bg="#111111", fg="#ffffff", insertbackground="#ffffff")
    entry.pack(fill="x")
    output.insert("end", f"{platform.platform()} - {os.getcwd()}\n")

    def execute(event=None):
        command = entry.get()
        entry.delete(0, "end")
        output.insert("end", f"$ {command}\n")
        try:
            completed = subprocess.run(command, shell=True, text=True, capture_output=True, timeout=30)
            result = completed.stdout + completed.stderr
            output.insert("end", result)
        except (OSError, subprocess.TimeoutExpired) as exc:
            output.insert("end", str(exc) + "\n")
        output.see("end")

    entry.bind("<Return>", execute)


def clock(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    label = tk.Label(frame, text="", font=("TkDefaultFont", 30), bg="#c0c0c0")
    label.pack(expand=True)

    def tick():
        label.configure(text=datetime.now().strftime("%H:%M:%S\n%d.%m.%Y"))
        parent.after(1000, tick)

    tick()


def paint(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    canvas = tk.Canvas(frame, bg="white", cursor="cross")
    canvas.pack(fill="both", expand=True)
    color = tk.StringVar(value="#000000")
    size = tk.IntVar(value=3)
    controls = tk.Frame(frame, bg="#c0c0c0")
    controls.pack(fill="x")
    tk.Label(controls, text="Color:", bg="#c0c0c0").pack(side="left")
    for value in ("#000000", "#ff0000", "#00aa00", "#0000ff", "#ffff00"):
        tk.Radiobutton(
            controls,
            variable=color,
            value=value,
            bg=value,
            indicatoron=False,
            width=3,
            command=lambda: None,
        ).pack(side="left")
    tk.Label(controls, text="Size:", bg="#c0c0c0").pack(side="left")
    tk.Spinbox(controls, from_=1, to=20, textvariable=size, width=4).pack(side="left")

    def draw(event):
        radius = size.get()
        canvas.create_oval(
            event.x - radius,
            event.y - radius,
            event.x + radius,
            event.y + radius,
            fill=color.get(),
            outline=color.get(),
        )

    canvas.bind("<B1-Motion>", draw)


def reversi(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    status = tk.StringVar(value="Your turn")
    tk.Label(frame, textvariable=status, bg="#c0c0c0").pack()
    board = tk.Canvas(frame, width=480, height=480, bg="#008000")
    board.pack()
    state = [["" for _ in range(8)] for _ in range(8)]
    state[3][3], state[4][4] = "O", "O"
    state[3][4], state[4][3] = "X", "X"

    def draw():
        board.delete("all")
        for row in range(8):
            for col in range(8):
                x1, y1 = col * 60, row * 60
                board.create_rectangle(x1, y1, x1 + 60, y1 + 60, fill="#008000", outline="#004000")
                value = state[row][col]
                if value:
                    board.create_oval(x1 + 8, y1 + 8, x1 + 52, y1 + 52, fill="white" if value == "O" else "black")

    directions = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]

    def captures(row, col, player):
        if state[row][col]:
            return []
        opponent = "O" if player == "X" else "X"
        result = []
        for dr, dc in directions:
            line = []
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8 and state[r][c] == opponent:
                line.append((r, c))
                r += dr
                c += dc
            if line and 0 <= r < 8 and 0 <= c < 8 and state[r][c] == player:
                result.extend(line)
        return result

    def move(event):
        col, row = event.x // 60, event.y // 60
        if not 0 <= row < 8 or not 0 <= col < 8:
            return
        flips = captures(row, col, "X")
        if not flips:
            status.set("Invalid move")
            return
        state[row][col] = "X"
        for r, c in flips:
            state[r][c] = "X"
        draw()

    board.bind("<Button-1>", move)
    draw()


def minesweeper(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    status = tk.StringVar(value="Minesweeper")
    tk.Label(frame, textvariable=status, bg="#c0c0c0").pack()
    grid = tk.Frame(frame, bg="#c0c0c0")
    grid.pack(expand=True)
    import random
    mines = set(random.sample([(r, c) for r in range(8) for c in range(8)], 10))
    buttons = {}

    def reveal(row, col):
        if (row, col) in mines:
            for r, c in mines:
                buttons[r, c].configure(text="*", bg="#ff6666")
            status.set("Game over")
            return
        count = sum(
            (rr, cc) in mines
            for rr in range(max(0, row - 1), min(8, row + 2))
            for cc in range(max(0, col - 1), min(8, col + 2))
        )
        buttons[row, col].configure(text=str(count) if count else " ", bg="#dddddd", state="disabled")

    for row in range(8):
        for col in range(8):
            button = tk.Button(grid, text=" ", width=3, height=1)
            button.grid(row=row, column=col)
            button.configure(command=lambda r=row, c=col: reveal(r, c))
            buttons[row, col] = button


def control_panel(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    os_api = OSAPI()
    info = os_api.system_info()
    usage = os_api.disk_usage(Path.home())
    for key, value in info.items():
        tk.Label(frame, text=f"{key}: {value}", anchor="w", bg="#c0c0c0").pack(fill="x", padx=12)
    tk.Label(
        frame,
        text=f"Disk: {usage.used // 1024 // 1024} MiB used / {usage.total // 1024 // 1024} MiB",
        anchor="w",
        bg="#c0c0c0",
    ).pack(fill="x", padx=12, pady=8)
    tk.Button(frame, text="Reboot", command=os_api.reboot).pack(side="left", padx=12)
    tk.Button(frame, text="Shutdown", command=os_api.shutdown).pack(side="left", padx=12)


def sysmon(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    labels = {}
    for name in ("CPU", "Memory", "Disk"):
        labels[name] = tk.Label(frame, text="", anchor="w", bg="#c0c0c0")
        labels[name].pack(fill="x", padx=12, pady=8)

    def update():
        labels["CPU"].configure(text=f"CPU: {psutil.cpu_percent(interval=None):.1f}%")
        memory = psutil.virtual_memory()
        labels["Memory"].configure(text=f"Memory: {memory.percent:.1f}% ({memory.used // 1024 // 1024} MiB used)")
        disk = shutil.disk_usage(str(Path.home()))
        disk_used = disk.used / disk.total * 100 if disk.total else 0
        labels["Disk"].configure(text=f"Disk: {disk_used:.1f}% ({disk.used // 1024 // 1024} MiB used)")
        parent.after(1000, update)

    update()


def updater(parent, desktop):
    frame = tk.Frame(parent, bg="#c0c0c0")
    frame.pack(fill="both", expand=True)
    status = tk.StringVar(value="Ready")
    tk.Label(frame, text="Repository: serafimsoff-creator/plpos-py", bg="#c0c0c0").pack(pady=8)
    tk.Label(frame, textvariable=status, bg="#c0c0c0").pack(pady=8)

    def check_update():
        status.set("Checking...")
        api = GitHubAPI("serafimsoff-creator", "plpos-py")
        try:
            data = api.download("plpos/__version__.py")
            status.set("Remote version file downloaded")
        except Exception as exc:
            status.set(str(exc))

    tk.Button(frame, text="Check Update", command=check_update).pack()


APP_FACTORIES = {
    "Calculator": calculator,
    "Notepad": notepad,
    "File Explorer": explorer,
    "Terminal": terminal,
    "Clock": clock,
    "Paint": paint,
    "Reversi": reversi,
    "Minesweeper": minesweeper,
    "Control Panel": control_panel,
    "System Monitor": sysmon,
    "Updater": updater,
}
