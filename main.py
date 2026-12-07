import os
import time
import shutil
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

APP_NAME = "OGTAIMSE PC Cleaner"
DAYS_OLD = 7
BLACK = "#000000"
BLUE = "#1677ff"
WHITE = "#ffffff"

candidates = []


def format_size(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def disk_space():
    return shutil.disk_usage("C:\\").free


def scan():
    global candidates
    candidates = []
    file_list.delete(0, tk.END)

    cutoff = time.time() - DAYS_OLD * 86400
    temp_locations = [
        Path(os.environ.get("TEMP", "")),
        Path("C:/Windows/Temp"),
    ]

    total = 0

    for folder in temp_locations:
        if not folder.is_dir():
            continue

        for root, dirs, files in os.walk(folder):
            dirs[:] = [
                d for d in dirs
                if not (Path(root) / d).is_symlink()
            ]

            for filename in files:
                path = Path(root) / filename

                try:
                    if path.is_symlink():
                        continue

                    if path.stat().st_mtime < cutoff:
                        size = path.stat().st_size
                        candidates.append((path, size))
                        total += size
                        file_list.insert(
                            tk.END,
                            f"{format_size(size):>10}  {path}"
                        )
                except (OSError, PermissionError):
                    continue

    status.config(
        text=f"Found {len(candidates)} files | "
             f"Potential space: {format_size(total)}"
    )


def clean_selected():
    selected = file_list.curselection()

    if not selected:
        messagebox.showinfo(
            APP_NAME,
            "Select the files you want to clean first."
        )
        return

    answer = messagebox.askyesno(
        APP_NAME,
        f"Delete {len(selected)} selected temporary files?"
    )

    if not answer:
        return

    before = disk_space()
    deleted = 0

    for index in selected:
        path, size = candidates[index]

        try:
            path.unlink()
            deleted += 1
        except OSError:
            pass

    after = disk_space()

    scan()
    messagebox.showinfo(
        APP_NAME,
        f"Files deleted: {deleted}\n"
        f"Space recovered: {format_size(max(0, after - before))}"
    )


root = tk.Tk()
icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "OGTAIMSE-PC-Cleaner.ico")
root.iconbitmap(default=icon_path)
root.title(APP_NAME)
root.geometry("950x600")
root.configure(bg=BLACK)

title = tk.Label(
    root,
    text=APP_NAME,
    bg=BLACK,
    fg=WHITE,
    font=("Segoe UI", 22, "bold")
)
title.pack(pady=15)

subtitle = tk.Label(
    root,
    text="Safe Mode | Review files before deleting",
    bg=BLACK,
    fg="#aaaaaa",
    font=("Segoe UI", 10)
)
subtitle.pack()

buttons = tk.Frame(root, bg=BLACK)
buttons.pack(pady=15)

scan_button = tk.Button(
    buttons,
    text="SCAN TEMP FILES",
    command=scan,
    bg=BLUE,
    fg=WHITE,
    font=("Segoe UI", 11, "bold"),
    padx=20,
    pady=10
)
scan_button.pack(side=tk.LEFT, padx=8)

clean_button = tk.Button(
    buttons,
    text="DELETE SELECTED",
    command=clean_selected,
    bg=BLUE,
    fg=WHITE,
    font=("Segoe UI", 11, "bold"),
    padx=20,
    pady=10
)
clean_button.pack(side=tk.LEFT, padx=8)

status = tk.Label(
    root,
    text="Press SCAN TEMP FILES to begin.",
    bg=BLACK,
    fg=WHITE,
    font=("Segoe UI", 10)
)
status.pack(pady=8)

list_frame = tk.Frame(root, bg=BLACK)
list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

scrollbar = tk.Scrollbar(list_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

file_list = tk.Listbox(
    list_frame,
    selectmode=tk.EXTENDED,
    bg="#111111",
    fg=WHITE,
    selectbackground=BLUE,
    font=("Consolas", 9),
    yscrollcommand=scrollbar.set
)
file_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.config(command=file_list.yview)

footer = tk.Label(
    root,
    text="OGTAIMSE | Safe cleanup only",
    bg=BLACK,
    fg="#777777"
)
footer.pack(pady=8)

root.mainloop()
