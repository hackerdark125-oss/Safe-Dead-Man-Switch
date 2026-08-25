import json
import time
import threading
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog

APP_DIR = Path(__file__).parent
STATE_FILE = APP_DIR / "state.json"

DEFAULT_HOURS = 24
WARNING_MINUTES = 60

def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {
        "enabled": True,
        "interval_seconds": DEFAULT_HOURS * 3600,
        "last_checkin": time.time(),
        "warning_minutes": WARNING_MINUTES,
    }

state = load_state()

def save_state():
    STATE_FILE.write_text(json.dumps(state, indent=2))

def check_in():
    state["last_checkin"] = time.time()
    state["enabled"] = True
    save_state()
    status_var.set("Status: Active — timer reset.")
    update_countdown()

def disable_switch():
    state["enabled"] = False
    save_state()
    status_var.set("Status: Disabled.")
    update_countdown()

def enable_switch():
    state["enabled"] = True
    state["last_checkin"] = time.time()
    save_state()
    status_var.set("Status: Active — timer started.")
    update_countdown()

def set_interval():
    hours = simpledialog.askfloat(
        "Timer",
        "Set countdown in hours (minimum 0.1):",
        initialvalue=state["interval_seconds"] / 3600,
        minvalue=0.1,
    )
    if hours is not None:
        state["interval_seconds"] = hours * 3600
        state["last_checkin"] = time.time()
        state["enabled"] = True
        save_state()
        status_var.set(f"Timer set to {hours:g} hour(s).")
        update_countdown()

def expiry_action():
    # Safe action: display a local alert only.
    root.after(0, lambda: messagebox.showwarning(
        "Dead-Man Switch",
        "The countdown expired without a check-in.\n\n"
        "No files were deleted and no harmful action was taken."
    ))
    state["enabled"] = False
    save_state()

def update_countdown():
    if not state["enabled"]:
        countdown_var.set("Timer is disabled")
        return

    remaining = state["interval_seconds"] - (time.time() - state["last_checkin"])

    if remaining <= 0:
        countdown_var.set("EXPIRED")
        expiry_action()
        return

    days, rem = divmod(int(remaining), 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    countdown_var.set(f"{days}d {hours:02d}h {minutes:02d}m {seconds:02d}s remaining")

    warning = state["warning_minutes"] * 60
    if remaining <= warning:
        warning_var.set("⚠ WARNING: Timer is close to expiry.")
    else:
        warning_var.set("")

    root.after(1000, update_countdown)

root = tk.Tk()
root.title("Safe Dead-Man Switch")
root.geometry("520x330")
root.resizable(False, False)

title = tk.Label(root, text="SAFE DEAD-MAN SWITCH", font=("Segoe UI", 18, "bold"))
title.pack(pady=(22, 8))

subtitle = tk.Label(
    root,
    text="Check in before the countdown expires.",
    font=("Segoe UI", 10)
)
subtitle.pack()

countdown_var = tk.StringVar()
countdown = tk.Label(root, textvariable=countdown_var, font=("Consolas", 20, "bold"))
countdown.pack(pady=20)

status_var = tk.StringVar(value="Status: Active")
status = tk.Label(root, textvariable=status_var, font=("Segoe UI", 10))
status.pack()

warning_var = tk.StringVar()
warning = tk.Label(root, textvariable=warning_var, font=("Segoe UI", 10))
warning.pack(pady=5)

frame = tk.Frame(root)
frame.pack(pady=15)

tk.Button(frame, text="✓ I'M OK — RESET", width=18, height=2, command=check_in).grid(row=0, column=0, padx=5)
tk.Button(frame, text="Set Timer", width=12, command=set_interval).grid(row=0, column=1, padx=5)

frame2 = tk.Frame(root)
frame2.pack()

tk.Button(frame2, text="Disable", width=12, command=disable_switch).grid(row=0, column=0, padx=5)
tk.Button(frame2, text="Enable / Restart", width=16, command=enable_switch).grid(row=0, column=1, padx=5)

note = tk.Label(
    root,
    text="Safe demo: expiry only shows an alert and never deletes files or causes harm.",
    font=("Segoe UI", 8)
)
note.pack(side="bottom", pady=15)

save_state()
update_countdown()
root.mainloop()
