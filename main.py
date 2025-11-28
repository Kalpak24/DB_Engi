import tkinter as tk
from tkinter import ttk, messagebox
from pymongo import MongoClient
from bson import ObjectId

# ------------------ Database Connection ------------------
client = MongoClient("mongodb://localhost:27017/")
db = client["school"]
collection = db["students"]

# ------------------ Functions ------------------
def clear_fields():
    for entry in [name_entry, roll_entry, course_entry, dob_entry, search_entry]:
        entry.delete(0, tk.END)
    gender_combobox.set("Select Gender")
    tree.selection_remove(tree.selection())

def add_student():
    name = name_entry.get().strip()
    roll = roll_entry.get().strip()
    course = course_entry.get().strip()
    gender = gender_combobox.get()
    dob = dob_entry.get().strip()

    if not all([name, roll, course, gender != "Select Gender", dob]):
        messagebox.showerror("Error", "Please fill all fields.")
        return

    if collection.find_one({"roll": roll}):
        messagebox.showerror("Error", "Roll number already exists.")
        return

    collection.insert_one({
        "name": name,
        "roll": roll,
        "course": course,
        "gender": gender,
        "dob": dob
    })
    messagebox.showinfo("Success", "Student added successfully.")
    clear_fields()
    show_students()

def show_students(filter_query=None):
    for i in tree.get_children():
        tree.delete(i)
    students = collection.find(filter_query or {}).sort("roll")
    for student in students:
        tree.insert("", "end", values=(
            str(student.get("_id", "")),
            student.get("name", ""),
            student.get("roll", ""),
            student.get("course", ""),
            student.get("gender", "-"),
            student.get("dob", "-")
        ))

def delete_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a student to delete.")
        return
    student_id = tree.item(selected)["values"][0]
    if messagebox.askyesno("Confirm", "Are you sure you want to delete this record?"):
        collection.delete_one({"_id": ObjectId(student_id)})
        show_students()
        clear_fields()

def update_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a student to update.")
        return

    student_id = tree.item(selected)["values"][0]
    updated_data = {
        "name": name_entry.get().strip(),
        "roll": roll_entry.get().strip(),
        "course": course_entry.get().strip(),
        "gender": gender_combobox.get(),
        "dob": dob_entry.get().strip()
    }

    if not all([updated_data["name"], updated_data["roll"], updated_data["course"], updated_data["dob"], updated_data["gender"] != "Select Gender"]):
        messagebox.showerror("Error", "All fields are required.")
        return

    collection.update_one({"_id": ObjectId(student_id)}, {"$set": updated_data})
    messagebox.showinfo("Success", "Student updated successfully.")
    clear_fields()
    show_students()

def search_student():
    keyword = search_entry.get().strip()
    if keyword == "":
        show_students()
    else:
        query = {"$or": [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"roll": {"$regex": keyword, "$options": "i"}}
        ]}
        show_students(query)

def on_tree_select(event):
    selected = tree.selection()
    if not selected:
        return
    item = tree.item(selected)
    values = item["values"]
    name_entry.delete(0, tk.END)
    roll_entry.delete(0, tk.END)
    course_entry.delete(0, tk.END)
    dob_entry.delete(0, tk.END)
    name_entry.insert(0, values[1])
    roll_entry.insert(0, values[2])
    course_entry.insert(0, values[3])
    gender_combobox.set(values[4])
    dob_entry.insert(0, values[5])

# ------------------ UI Setup ------------------
root = tk.Tk()
root.title("🎓 Smart Student Management System")
root.geometry("950x650")
root.configure(bg="#eef2f7")

style = ttk.Style()
style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"), background="#0078D7", foreground="white")
style.configure("Treeview", font=("Helvetica", 10), rowheight=25)
style.map("Treeview", background=[("selected", "#0078D7")], foreground=[("selected", "white")])

# Title Frame with gradient-like look
title_frame = tk.Frame(root, bg="#0078D7")
title_frame.pack(fill="x")
tk.Label(title_frame, text="Smart Student Management System", font=("Helvetica", 20, "bold"),
         bg="#0078D7", fg="white", pady=10).pack()

# Form Section
form_frame = tk.Frame(root, bg="#eef2f7", pady=15)
form_frame.pack(fill="x", padx=30)

# Labels and Inputs
fields = [
    ("Name:", 0, 0), ("Roll No:", 0, 2),
    ("Course:", 1, 0), ("Gender:", 1, 2),
    ("DOB (YYYY-MM-DD):", 2, 0)
]

for text, r, c in fields:
    tk.Label(form_frame, text=text, bg="#eef2f7", font=("Helvetica", 10, "bold")).grid(row=r, column=c, sticky="w", padx=10, pady=8)

name_entry = tk.Entry(form_frame, width=25, font=("Helvetica", 10))
roll_entry = tk.Entry(form_frame, width=25, font=("Helvetica", 10))
course_entry = tk.Entry(form_frame, width=25, font=("Helvetica", 10))
dob_entry = tk.Entry(form_frame, width=25, font=("Helvetica", 10))
gender_combobox = ttk.Combobox(form_frame, values=["Male", "Female", "Other"], width=22, state="readonly", font=("Helvetica", 10))
gender_combobox.set("Select Gender")

name_entry.grid(row=0, column=1, pady=5)
roll_entry.grid(row=0, column=3, pady=5)
course_entry.grid(row=1, column=1, pady=5)
gender_combobox.grid(row=1, column=3, pady=5)
dob_entry.grid(row=2, column=1, pady=5)

# Button Styles
def hover_in(e): e.widget.config(bg=e.widget.hover_bg)
def hover_out(e): e.widget.config(bg=e.widget.default_bg)

def make_button(parent, text, color, command):
    btn = tk.Button(parent, text=text, width=12, bg=color, fg="white", font=("Helvetica", 10, "bold"), bd=0, relief="ridge", command=command)
    btn.default_bg = color
    btn.hover_bg = "#0056b3" if color == "#007bff" else "#1e7e34" if color == "#28a745" else "#138496" if color == "#17a2b8" else "#c82333" if color == "#dc3545" else "#5a6268"
    btn.bind("<Enter>", hover_in)
    btn.bind("<Leave>", hover_out)
    btn.pack(side="left", padx=10)
    return btn

# Buttons Frame
btn_frame = tk.Frame(root, bg="#eef2f7")
btn_frame.pack(fill="x", pady=10)
make_button(btn_frame, "Add", "#28a745", add_student)
make_button(btn_frame, "Update", "#17a2b8", update_student)
make_button(btn_frame, "Delete", "#dc3545", delete_student)
make_button(btn_frame, "Clear", "#6c757d", clear_fields)

# Search Section
search_frame = tk.Frame(root, bg="#eef2f7")
search_frame.pack(fill="x", pady=5)
tk.Label(search_frame, text="🔍 Search:", bg="#eef2f7", font=("Helvetica", 10, "bold")).pack(side="left", padx=10)
search_entry = tk.Entry(search_frame, width=30, font=("Helvetica", 10))
search_entry.pack(side="left", padx=5)
make_button(search_frame, "Search", "#007bff", search_student)

# Treeview (Table)
tree_frame = tk.Frame(root, bg="#eef2f7")
tree_frame.pack(fill="both", expand=True, padx=20, pady=10)

columns = ("ID", "Name", "Roll", "Course", "Gender", "DOB")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=140)

# Alternating Row Colors
tree.tag_configure('oddrow', background="#ffffff")
tree.tag_configure('evenrow', background="#f2f2f2")

def style_rows():
    for index, iid in enumerate(tree.get_children()):
        tag = 'evenrow' if index % 2 == 0 else 'oddrow'
        tree.item(iid, tags=(tag,))
tree.bind("<<TreeviewSelect>>", on_tree_select)
tree.pack(fill="both", expand=True)
tree.bind("<Motion>", lambda e: style_rows())

show_students()
root.mainloop()
