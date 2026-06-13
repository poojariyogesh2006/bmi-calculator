import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt

# ==========================
# DATABASE
# ==========================

conn = sqlite3.connect("bmi_data.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS bmi_records(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    weight REAL,
    height REAL,
    bmi REAL,
    category TEXT,
    date TEXT
)
""")

conn.commit()

# ==========================
# FUNCTIONS
# ==========================

def get_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def calculate_bmi():
    try:
        name = name_entry.get().strip()

        if not name:
            raise ValueError("Please enter your name")

        weight = float(weight_entry.get())
        height = float(height_entry.get())

        if weight <= 0 or height <= 0:
            raise ValueError("Enter valid values")

        bmi = weight / ((height / 100) ** 2)

        category = get_category(bmi)

        color = "#16a34a"

        if category == "Underweight":
            color = "#2563eb"
        elif category == "Overweight":
            color = "#f59e0b"
        elif category == "Obese":
            color = "#dc2626"

        result_label.config(
            text=f"BMI = {bmi:.2f}\nCategory: {category}",
            fg=color
        )

        save_record(
            name,
            weight,
            height,
            bmi,
            category
        )

        load_history()

    except Exception as e:
        messagebox.showerror(
            "Error",
            str(e)
        )


def save_record(name, weight, height, bmi, category):

    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    cursor.execute("""
    INSERT INTO bmi_records
    (name, weight, height, bmi, category, date)
    VALUES(?,?,?,?,?,?)
    """,
    (name, weight, height, bmi, category, date))

    conn.commit()


def load_history():

    history_box.delete(*history_box.get_children())

    cursor.execute("""
    SELECT name,bmi,category,date
    FROM bmi_records
    ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    for row in rows:
        history_box.insert("", tk.END, values=row)


def show_statistics():

    name = name_entry.get().strip()

    if not name:
        messagebox.showwarning(
            "Warning",
            "Enter a name first"
        )
        return

    cursor.execute(
        "SELECT bmi FROM bmi_records WHERE name=?",
        (name,)
    )

    rows = cursor.fetchall()

    if not rows:
        messagebox.showinfo(
            "Info",
            "No records found"
        )
        return

    values = [row[0] for row in rows]

    avg_bmi = sum(values) / len(values)

    stats = (
        f"Records : {len(values)}\n\n"
        f"Average BMI : {avg_bmi:.2f}\n"
        f"Minimum BMI : {min(values):.2f}\n"
        f"Maximum BMI : {max(values):.2f}"
    )

    messagebox.showinfo(
        "BMI Statistics",
        stats
    )


def show_graph():

    name = name_entry.get().strip()

    if not name:
        messagebox.showwarning(
            "Warning",
            "Enter a name first"
        )
        return

    cursor.execute("""
    SELECT bmi
    FROM bmi_records
    WHERE name=?
    """, (name,))

    rows = cursor.fetchall()

    if not rows:
        messagebox.showinfo(
            "Info",
            "No records found"
        )
        return

    bmi_values = [row[0] for row in rows]

    plt.figure(figsize=(8,4))
    plt.plot(
        bmi_values,
        marker="o",
        linewidth=2
    )

    plt.title(f"BMI Trend - {name}")
    plt.xlabel("Record Number")
    plt.ylabel("BMI")
    plt.grid(True)
    plt.tight_layout()
    plt.show()


# ==========================
# GUI
# ==========================

root = tk.Tk()
root.title("BMI Tracker Pro")
root.geometry("1000x700")
root.configure(bg="#f0f4f8")

# Style
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TButton",
    font=("Segoe UI", 11, "bold"),
    padding=8
)

style.configure(
    "Treeview",
    rowheight=28,
    font=("Segoe UI", 10)
)

style.configure(
    "Treeview.Heading",
    font=("Segoe UI", 11, "bold")
)

# Title
title = tk.Label(
    root,
    text="BMI Calculator & Tracker",
    font=("Segoe UI", 24, "bold"),
    bg="#f0f4f8",
    fg="#1e3a8a"
)

title.pack(pady=15)

# Input Frame
frame = tk.LabelFrame(
    root,
    text="Enter Details",
    font=("Segoe UI", 12, "bold"),
    bg="white",
    padx=20,
    pady=20
)

frame.pack(pady=10)

# Name
tk.Label(
    frame,
    text="Name",
    font=("Segoe UI", 11),
    bg="white"
).grid(row=0, column=0, padx=10, pady=10)

name_entry = tk.Entry(
    frame,
    font=("Segoe UI", 11),
    width=25
)
name_entry.grid(row=0, column=1)

# Weight
tk.Label(
    frame,
    text="Weight (kg)",
    font=("Segoe UI", 11),
    bg="white"
).grid(row=1, column=0, padx=10, pady=10)

weight_entry = tk.Entry(
    frame,
    font=("Segoe UI", 11),
    width=25
)
weight_entry.grid(row=1, column=1)

# Height
tk.Label(
    frame,
    text="Height (cm)",
    font=("Segoe UI", 11),
    bg="white"
).grid(row=2, column=0, padx=10, pady=10)

height_entry = tk.Entry(
    frame,
    font=("Segoe UI", 11),
    width=25
)
height_entry.grid(row=2, column=1)

# Buttons
btn_frame = tk.Frame(
    root,
    bg="#f0f4f8"
)

btn_frame.pack(pady=10)

ttk.Button(
    btn_frame,
    text="Calculate BMI",
    command=calculate_bmi
).grid(row=0, column=0, padx=10)

ttk.Button(
    btn_frame,
    text="Statistics",
    command=show_statistics
).grid(row=0, column=1, padx=10)

ttk.Button(
    btn_frame,
    text="Graph",
    command=show_graph
).grid(row=0, column=2, padx=10)

# Result Card
result_label = tk.Label(
    root,
    text="BMI Result",
    font=("Segoe UI", 16, "bold"),
    bg="white",
    relief="ridge",
    bd=2,
    padx=25,
    pady=15
)

result_label.pack(pady=15)

# History Section
history_title = tk.Label(
    root,
    text="BMI History",
    font=("Segoe UI", 16, "bold"),
    bg="#f0f4f8"
)

history_title.pack()

table_frame = tk.Frame(root)
table_frame.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)

scrollbar = ttk.Scrollbar(table_frame)

columns = (
    "Name",
    "BMI",
    "Category",
    "Date"
)

history_box = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

for col in columns:
    history_box.heading(col, text=col)
    history_box.column(
        col,
        width=220,
        anchor="center"
    )

scrollbar.pack(
    side="right",
    fill="y"
)

history_box.pack(
    side="left",
    fill="both",
    expand=True
)

history_box.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.configure(
    command=history_box.yview
)

load_history()

root.mainloop()

conn.close()
