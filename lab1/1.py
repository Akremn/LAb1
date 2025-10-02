import requests
import os
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "Lab1.db")

# --- База даних ---
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ip_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT,
            city TEXT,
            region TEXT,
            country TEXT,
            loc TEXT,
            org TEXT,
            timezone TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_to_db(data):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ip_data (ip, city, region, country, loc, org, timezone)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (data.get("ip"), data.get("city"), data.get("region"), 
          data.get("country"), data.get("loc"), data.get("org"), data.get("timezone")))
    conn.commit()
    conn.close()

def get_all_from_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ip_data")
    rows = cursor.fetchall()
    conn.close()
    return rows

# --- API ---
def get_ip_info(ip):
    url = f"https://ipinfo.io/{ip}/geo"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            data["ip"] = ip  # додаємо ip
            return data
        else:
            messagebox.showerror("Помилка", f"API повернуло код {response.status_code}")
            return None
    except Exception as e:
        messagebox.showerror("Помилка", str(e))
        return None

# --- GUI ---
def fetch_ip():
    ip = entry_ip.get().strip()
    if not ip:
        messagebox.showwarning("Увага", "Введіть IP адресу")
        return
    
    data = get_ip_info(ip)
    if data:
        # Вивід в текстове поле
        text_output.delete(1.0, tk.END)
        for k, v in data.items():
            text_output.insert(tk.END, f"{k}: {v}\n")
        
        # Збереження в БД
        save_to_db(data)
        messagebox.showinfo("Готово", "Дані збережені у базу")

def show_db_data():
    rows = get_all_from_db()
    db_window = tk.Toplevel(root)
    db_window.title("Збережені IP дані")

    tree = ttk.Treeview(db_window, columns=("id","ip","city","region","country","loc","org","timezone"), show="headings")
    tree.pack(fill=tk.BOTH, expand=True)

    # Заголовки
    for col in ("id","ip","city","region","country","loc","org","timezone"):
        tree.heading(col, text=col)
        tree.column(col, width=120)

    # Додавання даних
    for row in rows:
        tree.insert("", tk.END, values=row)


# --- Основне вікно ---
root = tk.Tk()
root.title("IP Info App")
root.geometry("600x400")

frame = tk.Frame(root)
frame.pack(pady=10)

label_ip = tk.Label(frame, text="Введіть IP:")
label_ip.grid(row=0, column=0, padx=5)

entry_ip = tk.Entry(frame, width=30)
entry_ip.grid(row=0, column=1, padx=5)

btn_fetch = tk.Button(frame, text="Отримати дані", command=fetch_ip)
btn_fetch.grid(row=0, column=2, padx=5)

btn_show_db = tk.Button(frame, text="Показати базу", command=show_db_data)
btn_show_db.grid(row=0, column=3, padx=5)

text_output = tk.Text(root, height=15, width=70)
text_output.pack(pady=10)

init_db()
root.mainloop()
