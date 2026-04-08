import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
import matplotlib.pyplot as plt

FILE_NAME = "students.csv"

# ---------- 1. CREATE FILE ----------
def create_file():
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Room No", "Room Type", "Fees", "Phone", "City", "Gender"])

# ---------- 2. ADD STUDENT ----------
def add_student():
    student_id = id_entry.get().strip()
    name = name_entry.get().strip()
    room_no = room_entry.get().strip()
    room_type = room_type_var.get()
    fees = fees_var.get()
    phone = phone_entry.get().strip()
    city = city_entry.get().strip()
    gender = gender_var.get()

    if student_id == "" or name == "" or room_no == "":
        messagebox.showerror("Error", "ID, Name, and Room No are required!")
        return

    # --- Room Type Validation (AC/Non-AC check) ---
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'r') as f:
            reader = csv.reader(f)
            next(reader, None)  
            for row in reader:
                if row and row[2] == room_no:
                    existing_room_type = row[3]
                    if existing_room_type != room_type:
                        messagebox.showerror(
                            "Room Type Error", 
                            f"Room No {room_no} pehle se '{existing_room_type}' room hai.\nAap isme '{room_type}' student nahi daal sakte!"
                        )
                        return

    # Check if ID already exists
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, 'r') as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0] == student_id:
                    messagebox.showerror("Error", "This Student ID already exists!")
                    return

    data = [student_id, name, room_no, room_type, fees, phone, city, gender]
    with open(FILE_NAME, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(data)

    messagebox.showinfo("Success", "Student Added Successfully!")
    clear_entries()
    view_students()

# ---------- 3. FILL DATA ON CLICK ----------
def fill_data(event):
    clear_entries()
    selected_row = tree.focus()
    data = tree.item(selected_row, 'values')

    if data:
        id_entry.insert(0, data[0])
        name_entry.insert(0, data[1])
        room_entry.insert(0, data[2])
        room_type_var.set(data[3])
        fees_var.set(data[4])
        phone_entry.insert(0, data[5])
        city_entry.insert(0, data[6])
        gender_var.set(data[7])

# ---------- 4. UPDATE STUDENT ----------
def update_student():
    student_id = id_entry.get().strip()
    if student_id == "":
        messagebox.showerror("Error", "Please enter ID or select a student from the table to update!")
        return

    name = name_entry.get().strip()
    room_no = room_entry.get().strip()
    room_type = room_type_var.get()
    fees = fees_var.get()
    phone = phone_entry.get().strip()
    city = city_entry.get().strip()
    gender = gender_var.get()

    updated_data = [student_id, name, room_no, room_type, fees, phone, city, gender]
    rows = []
    found = False

    with open(FILE_NAME, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows.append(header)
        for row in reader:
            if row:
                if row[0] == student_id:
                    rows.append(updated_data) 
                    found = True
                else:
                    rows.append(row) 

    if found:
        with open(FILE_NAME, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(rows)
        messagebox.showinfo("Success", "Student Record Updated Successfully!")
        clear_entries()
        view_students()
    else:
        messagebox.showerror("Error", "Student ID not found!")

# ---------- 5. DELETE STUDENT ----------
def delete_student():
    student_id = id_entry.get().strip()
    if student_id == "":
        messagebox.showwarning("Warning", "Please enter ID to delete!")
        return

    rows = []
    found = False

    with open(FILE_NAME, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows.append(header)
        for row in reader:
            if row and row[0] != student_id:
                rows.append(row)
            else:
                found = True

    if found:
        with open(FILE_NAME, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(rows)
        messagebox.showinfo("Deleted", "Student Data Deleted!")
        clear_entries()
        view_students()
    else:
        messagebox.showerror("Not Found", "Student ID not found!")

# ---------- 6. CLEAR ENTRIES ----------
def clear_entries():
    id_entry.delete(0, tk.END)
    name_entry.delete(0, tk.END)
    room_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)
    city_entry.delete(0, tk.END)
    room_type_var.set("AC")
    fees_var.set("Paid")
    gender_var.set("Male")

# ---------- 7. VIEW STUDENTS ----------
def view_students():
    for row in tree.get_children():
        tree.delete(row)
        
    if not os.path.exists(FILE_NAME):
        return

    with open(FILE_NAME, 'r') as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if row: 
                tree.insert("", tk.END, values=row)

# ---------- 8. SHOW CHARTS ----------
def show_chart():
    paid = 0
    pending = 0
    room_data = {}

    try:
        with open(FILE_NAME, 'r') as f:
            reader = csv.reader(f)
            next(reader, None) 
            for row in reader:
                if row:
                    if row[4].lower() == "paid":
                        paid += 1
                    else:
                        pending += 1
                    
                    room = row[2]
                    if room:
                        room_data[room] = room_data.get(room, 0) + 1
    except FileNotFoundError:
        messagebox.showerror("Error", "Data file nahi mili.")
        return

    if not room_data:
        messagebox.showinfo("No Data", "Chart dikhane ke liye data nahi hai.")
        return

    # Pie Chart
    plt.figure("Fees Status Chart", figsize=(6, 5))
    plt.pie([paid, pending], labels=["Paid", "Pending"], autopct='%1.1f%%', colors=['#4CAF50', '#F44336'])
    plt.title("Hostel Fees Status")

    # Bar Chart (With Integer Fix)
    plt.figure("Room Occupancy Chart", figsize=(6, 5))
    plt.bar(room_data.keys(), room_data.values(), color='#2196F3')
    plt.title("Room Occupancy Details")
    plt.xlabel("Room Number")
    plt.ylabel("Number of Students")
    max_val = max(room_data.values())
    plt.yticks(range(0, max_val + 2))

    plt.show()

# ==================== GUI LAYOUT ====================
create_file()

root = tk.Tk()
root.title("Hostel Management System")
root.geometry("1100x650")
root.configure(bg="#e9ecef") 

style = ttk.Style()
style.theme_use('clam')
style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#d3d3d3")
style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)

header_frame = tk.Frame(root, bg="#343a40", pady=15)
header_frame.pack(fill=tk.X)
tk.Label(header_frame, text="🏫 Hostel Management System", font=("Segoe UI", 22, "bold"), bg="#343a40", fg="white").pack()

main_frame = tk.Frame(root, bg="#e9ecef")
main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

# --- LEFT PANEL ---
left_frame = tk.Frame(main_frame, bg="white", bd=1, relief=tk.RAISED, padx=20, pady=20)
left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20)) 

tk.Label(left_frame, text="Manage Students", font=("Segoe UI", 14, "bold"), bg="white", fg="#007bff").grid(row=0, column=0, columnspan=2, pady=(0, 15))

room_type_var = tk.StringVar(value="AC")
fees_var = tk.StringVar(value="Paid")
gender_var = tk.StringVar(value="Male")

fields = [
    ("ID:", id_entry := ttk.Entry(left_frame, font=("Segoe UI", 11), width=25)),
    ("Name:", name_entry := ttk.Entry(left_frame, font=("Segoe UI", 11), width=25)),
    ("Room No:", room_entry := ttk.Entry(left_frame, font=("Segoe UI", 11), width=25)),
    ("Room Type:", ttk.Combobox(left_frame, textvariable=room_type_var, values=["AC", "Non-AC"], font=("Segoe UI", 11), state="readonly", width=23)),
    ("Fees:", ttk.Combobox(left_frame, textvariable=fees_var, values=["Paid", "Pending"], font=("Segoe UI", 11), state="readonly", width=23)),
    ("Phone:", phone_entry := ttk.Entry(left_frame, font=("Segoe UI", 11), width=25)),
    ("City:", city_entry := ttk.Entry(left_frame, font=("Segoe UI", 11), width=25)),
    ("Gender:", ttk.Combobox(left_frame, textvariable=gender_var, values=["Male", "Female"], font=("Segoe UI", 11), state="readonly", width=23))
]

for i, (label_text, widget) in enumerate(fields):
    tk.Label(left_frame, text=label_text, font=("Segoe UI", 11), bg="white").grid(row=i+1, column=0, sticky="w", pady=8)
    widget.grid(row=i+1, column=1, pady=8, padx=5)

# --- BUTTONS ---
btn_frame = tk.Frame(left_frame, bg="white", pady=15)
btn_frame.grid(row=len(fields)+1, column=0, columnspan=2)

ttk.Button(btn_frame, text="➕ Add", command=add_student, width=12).grid(row=0, column=0, padx=5, pady=5)
ttk.Button(btn_frame, text="🔄 Update", command=update_student, width=12).grid(row=0, column=1, padx=5, pady=5)
ttk.Button(btn_frame, text="🗑️ Delete", command=delete_student, width=12).grid(row=1, column=0, padx=5, pady=5)
ttk.Button(btn_frame, text="🧹 Clear", command=clear_entries, width=12).grid(row=1, column=1, padx=5, pady=5)
ttk.Button(btn_frame, text="📊 Charts", command=show_chart, width=26).grid(row=2, column=0, columnspan=2, padx=5, pady=5)

# --- RIGHT PANEL (TABLE) ---
right_frame = tk.Frame(main_frame, bg="white", bd=1, relief=tk.RAISED)
right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True) 

columns = ("ID", "Name", "Room No", "Room Type", "Fees", "Phone", "City", "Gender")
tree = ttk.Treeview(right_frame, columns=columns, show="headings", height=15)

scroll_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=tree.yview)
scroll_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=tree.xview)
tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
tree.pack(fill=tk.BOTH, expand=True)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100, anchor=tk.CENTER)

# Bind Click Event for Update
tree.bind("<ButtonRelease-1>", fill_data)

view_students()
root.mainloop()
