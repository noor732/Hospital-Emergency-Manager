import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
exe = ROOT / "Hospital_GUI_Backend.exe"

class HospitalApp:
    def __init__(self, root):
        self.root = root
        root.title("Hospital Emergency Manager")
        root.geometry("1150x760")
        root.minsize(950, 650)
        root.configure(bg="#f3f6fb")
        try:
            self.backend = subprocess.Popen(
                [str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, bufsize=1
            )
        except Exception as e:
            messagebox.showerror("Backend error", f"Backend start nahi hua:\n{e}")
            root.destroy()
            return

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        self.build()
        self.refresh()

    def command(self, line):
        try:
            self.backend.stdin.write(line + "\n")
            self.backend.stdin.flush()
            return self.backend.stdout.readline().strip()
        except Exception:
            return "ERR|Backend connection lost"

    def build(self):
        sidebar = tk.Frame(self.root, bg="#14243a", width=225)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="✚  CARE POINT", bg="#14243a", fg="white",
                 font=("Segoe UI", 18, "bold")).pack(pady=(30, 5))
        tk.Label(sidebar, text="HOSPITAL MANAGEMENT", bg="#14243a", fg="#9fb3c8",
                 font=("Segoe UI", 8, "bold")).pack(pady=(0, 35))
        nav_items = [
            ("Dashboard", self.refresh),
            ("Register Emergency", lambda: self.show_form(True)),
            ("Register OPD", lambda: self.show_form(False)),
            ("Search Patient", self.search_patient),
            ("Visit History", self.show_history),
        ]
        for label, action in nav_items:
            tk.Button(sidebar, text=label, command=action, anchor="w",
                      bg="#203650", fg="white", activebackground="#287c83",
                      activeforeground="white", relief="flat", padx=18,
                      font=("Segoe UI", 11), cursor="hand2").pack(
                          fill="x", padx=14, pady=5, ipady=9)
        tk.Label(sidebar, text="DSA Semester Project", bg="#14243a",
                 fg="#9fb3c8", font=("Segoe UI", 9)).pack(side="bottom", pady=20)

        self.main = tk.Frame(self.root, bg="#f3f6fb")
        self.main.pack(side="left", fill="both", expand=True, padx=25, pady=22)
        self.title = tk.Label(self.main, text="Hospital Dashboard", bg="#f3f6fb",
                              fg="#14243a", font=("Segoe UI", 23, "bold"))
        self.title.pack(anchor="w")
        tk.Label(self.main, text="Manage emergency and OPD patients in one place",
                 bg="#f3f6fb", fg="#718096", font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 14))
        self.cards = tk.Frame(self.main, bg="#f3f6fb")
        self.cards.pack(fill="x", pady=(0, 12))
        self.emergency_count = self.card(self.cards, "Emergency Waiting", "0", "#eaf3ff")
        self.opd_count = self.card(self.cards, "OPD Waiting", "0", "#e7f7f3")
        self.patient_count = self.card(self.cards, "System Status", "Active", "#fff4e5")

        actions = tk.Frame(self.main, bg="#f3f6fb")
        actions.pack(fill="x", pady=(0, 12))
        ttk.Button(actions, text="Serve Next Emergency Patient",
                   command=lambda: self.serve_patient(True)).pack(side="left", padx=(0, 10))
        ttk.Button(actions, text="Serve Next OPD Patient",
                   command=lambda: self.serve_patient(False)).pack(side="left")

        self.table_area = tk.Frame(self.main, bg="white")
        self.table_area.pack(fill="both", expand=True)

    def card(self, parent, heading, value, color):
        box = tk.Frame(parent, bg=color, padx=16, pady=10)
        box.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(box, text=heading, bg=color, fg="#526174",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        val = tk.Label(box, text=value, bg=color, fg="#14243a",
                       font=("Segoe UI", 20, "bold"))
        val.pack(anchor="w", pady=(3, 0))
        return val

    def clear_table(self):
        for w in self.table_area.winfo_children():
            w.destroy()

    def make_table(self, parent, heading, rows, columns):
        tk.Label(parent, text=heading, bg="white", fg="#14243a",
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=14, pady=(10, 5))
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=5)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=115, anchor="center")
        tree.pack(fill="x", padx=12, pady=(0, 7))
        for row in rows:
            tree.insert("", "end", values=row)
        if not rows:
            tk.Label(parent, text="No patients waiting.", bg="white",
                     fg="#718096", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 5))
        return tree

    def refresh(self):
        self.title.config(text="Hospital Dashboard")
        data = self.command("LIST").split("|", 2)
        if len(data) != 3 or data[0] != "LIST":
            messagebox.showerror("Error", data[-1] if data else "No response")
            return
        emergency = [r.split(",") for r in data[1].split("~") if r]
        opd = [r.split(",") for r in data[2].split("~") if r]
        self.emergency_count.config(text=str(len(emergency)))
        self.opd_count.config(text=str(len(opd)))

        self.clear_table()
        emergency_rows = []
        for r in emergency:
            if len(r) >= 5:
                level = {"1": "Critical", "2": "High", "3": "Medium", "4": "Low"}.get(r[4], r[4])
                emergency_rows.append((r[0], r[1], r[2], r[3], level))
        opd_rows = [(r[0], r[1], r[2], r[3], "Normal") for r in opd if len(r) >= 4]
        self.make_table(self.table_area, "Emergency Queue — Highest priority first",
                        emergency_rows, ("ID", "Name", "Age", "Problem", "Urgency"))
        self.make_table(self.table_area, "OPD Queue — First come, first served",
                        opd_rows, ("ID", "Name", "Age", "Problem", "Type"))

    def serve_patient(self, emergency):
        cmd = "SERVE_E" if emergency else "SERVE_O"
        result = self.command(cmd).split("|")
        if result[0] == "OK":
            messagebox.showinfo("Patient Served", "|".join(result[1:]).strip())
            self.refresh()
        else:
            messagebox.showwarning("No patient", result[-1] if result else "No patient waiting.")

    def show_form(self, is_emergency):
        self.title.config(text="Register Emergency Patient" if is_emergency else "Register OPD Patient")
        self.clear_table()
        form = tk.Frame(self.table_area, bg="white", padx=25, pady=22)
        form.pack(fill="both", expand=True)
        fields = {}
        for label in ("Patient Name", "Age", "Problem / Symptoms"):
            tk.Label(form, text=label, bg="white", fg="#344256",
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 3))
            entry = ttk.Entry(form, width=45, font=("Segoe UI", 11))
            entry.pack(anchor="w", ipady=5)
            fields[label] = entry
        urgency = tk.StringVar(value="1 - Critical")
        if is_emergency:
            tk.Label(form, text="Urgency Level", bg="white", fg="#344256",
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 3))
            ttk.Combobox(form, textvariable=urgency, values=[
                "1 - Critical", "2 - High", "3 - Medium", "4 - Low"],
                state="readonly", width=20).pack(anchor="w")
        def submit():
            name = fields["Patient Name"].get().strip()
            age = fields["Age"].get().strip()
            problem = fields["Problem / Symptoms"].get().strip()
            if not name or not age or not problem:
                messagebox.showwarning("Missing information", "Please fill in all fields.")
                return
            if not age.isdigit() or int(age) < 1 or int(age) > 120:
                messagebox.showwarning("Invalid age", "Age 1 se 120 ke darmiyan enter karein.")
                return
            cmd = "ADD_E" if is_emergency else "ADD_O"
            line = f"{cmd}\t{name}\t{age}\t{problem}"
            if is_emergency:
                line += "\t" + urgency.get()[0]
            result = self.command(line).split("|")
            if result[0] == "OK":
                messagebox.showinfo("Success", f"Patient registered successfully!\nPatient ID: {result[-1].strip()}")
                self.refresh()
            else:
                messagebox.showerror("Error", result[-1])
        ttk.Button(form, text="Register Patient", command=submit).pack(anchor="w", pady=22)

    def search_patient(self):
        self.title.config(text="Search Patient")
        self.clear_table()
        box = tk.Frame(self.table_area, bg="white", padx=25, pady=25)
        box.pack(fill="both", expand=True)
        tk.Label(box, text="Enter Patient ID", bg="white", fg="#344256",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        entry = ttk.Entry(box, width=25)
        entry.pack(anchor="w", pady=10, ipady=5)
        result_label = tk.Label(box, text="", bg="white", fg="#14243a",
                                font=("Segoe UI", 11), justify="left")
        result_label.pack(anchor="w", pady=15)
        def search():
            if not entry.get().strip().isdigit():
                messagebox.showwarning("Invalid ID", "Patient ID number enter karein.")
                return
            p = self.command("SEARCH\t" + entry.get().strip()).split("|")
            if p[0] == "PAT":
                result_label.config(text=f"ID: {p[1]}\nName: {p[2]}\nAge: {p[3]}\nProblem: {p[4]}\nStatus: {p[5]}")
            else:
                result_label.config(text=p[-1])
        ttk.Button(box, text="Search", command=search).pack(anchor="w")

    def show_history(self):
        self.title.config(text="Patient Visit History")
        result = self.command("HISTORY").split("|", 1)
        rows = [(x,) for x in result[1].split("~") if x] if len(result) > 1 else []
        self.clear_table()
        self.make_table(self.table_area, "Registration and service history",
                        rows, ("History",))

    def on_close(self):
        try:
            self.command("QUIT")
            self.backend.terminate()
        except Exception:
            pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
