import tkinter as tk
from tkinter import scrolledtext
import subprocess
import os

def run_code():
    code = editor.get("1.0", tk.END)
    
    # write program to file
    with open("program.mylang", "w", encoding="utf-8") as f:
        f.write(code)

    try:
        # run interpreter (main.py)
        output = subprocess.check_output(
            ["python", "main.py", "program.mylang"],
            stderr=subprocess.STDOUT,
            text=True
        )
    except subprocess.CalledProcessError as e:
        output = e.output
    
    output_box.config(state=tk.NORMAL)
    output_box.delete("1.0", tk.END)
    output_box.insert(tk.END, output)
    output_box.config(state=tk.DISABLED)

# GUI setup
root = tk.Tk()
root.title("MyLang IDE")
root.geometry("900x600")
root.configure(bg="#1E1E1E")

editor = scrolledtext.ScrolledText(
    root, font=("Consolas",14), bg="#252526", fg="white", insertbackground="white"
)
editor.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

run_btn = tk.Button(
    root, text="▶ Run", command=run_code,
    bg="#007ACC", fg="white", font=("Segoe UI",12,"bold")
)
run_btn.pack(pady=5)

output_box = scrolledtext.ScrolledText(
    root, height=10, font=("Consolas",12),
    bg="#1E1E1E", fg="#00FF00", insertbackground="white"
)
output_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
output_box.config(state=tk.DISABLED)

root.mainloop()
