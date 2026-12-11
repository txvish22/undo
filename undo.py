import tkinter as tk
from tkinter import ttk
from collections import deque

# Session-only prototype: no background recording or disk storage.
root = tk.Tk()
root.title("Undo — clipboard history")
root.geometry("720x480")
history = deque(maxlen=200)
last = None
active = tk.BooleanVar(value=False)
query = tk.StringVar()
visible = []

def refresh(*args):
    global visible
    visible = [s for s in history if query.get().casefold() in s.casefold()]
    listing.delete(0, tk.END)
    for s in visible:
        listing.insert(tk.END, s.replace("\n", " ")[:140])

def poll():
    global last
    if active.get():
        try:
            s = root.clipboard_get()
            if s != last:
                last = s
                if s and len(s) <= 100000:
                    history.appendleft(s)
                    refresh()
        except tk.TclError:
            pass
    root.after(500, poll)

def restore():
    global last
    selected = listing.curselection()
    if selected:
        last = visible[selected[0]]
        root.clipboard_clear()
        root.clipboard_append(last)

def clear():
    global last
    history.clear()
    last = None
    active.set(False)
    refresh()

ttk.Label(root, text="Undo", font=("Segoe UI", 26)).pack(pady=12)
ttk.Label(root, text="Session-only history. Pause before copying private information.").pack()
ttk.Checkbutton(root, text="Enable clipboard capture", variable=active).pack(pady=8)
ttk.Entry(root, textvariable=query).pack(fill="x", padx=20, pady=8)
listing = tk.Listbox(root)
listing.pack(fill="both", expand=True, padx=20)
ttk.Button(root, text="Restore selected", command=restore).pack(pady=5)
ttk.Button(root, text="Clear and pause", command=clear).pack(pady=5)
query.trace_add("write", refresh)
root.after(500, poll)
root.mainloop()
