from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import mysql.connector
import subprocess


class PharmacyManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Deepshikha Pharmacy")
        self.root.geometry("1280x720")

        # Variables
        self.addmed_var = StringVar()
        self.refMed_var = StringVar()
        self.ref_var = StringVar()
        self.cmpName_var = StringVar()
        self.typeMed_var = StringVar()
        self.medName_var = StringVar()
        self.lot_var = StringVar()
        self.issuedate_var = StringVar()
        self.expdate_var = StringVar()
        self.uses_var = StringVar()
        self.sideEffect_var = StringVar()
        self.warning_var = StringVar()
        self.dosage_var = StringVar()
        self.price_var = StringVar()
        self.product_var = StringVar()
        self.search_var = StringVar()
        self.searchTxt_var = StringVar()

        # Header
        lbltitle = Label(self.root, text="DEEPSHIKHA PHARMACY", bd=10, relief=RIDGE,
                         font=("times new roman", 35, "bold"), bg="black", fg="gold")
        lbltitle.pack(side=TOP, fill=X)

        # Main Frame
        main_frame = Frame(self.root, bd=10, relief=RIDGE, bg="black")
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)

        # Left Frame
        left_frame = LabelFrame(main_frame, text="Medicine Information", bg="black", fg="white",
                                font=("times new roman", 18, "bold"), bd=10, relief=RIDGE)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Right Frame
        right_frame = LabelFrame(main_frame, text="Medicine Add Department", bg="black", fg="white",
                                 font=("times new roman", 18, "bold"), bd=10, relief=RIDGE)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        main_frame.columnconfigure(0, weight=2)
        main_frame.columnconfigure(1, weight=1)

        # Form Entries in Left Frame
        fields = [
            ("Reference No", self.ref_var),
            ("Company Name", self.cmpName_var),
            ("Type of Medicine", self.typeMed_var),
            ("Medicine Name", self.medName_var),
            ("Lot No", self.lot_var),
            ("Issue Date", self.issuedate_var),
            ("Expiry Date", self.expdate_var),
            ("Uses", self.uses_var),
            ("Side Effects", self.sideEffect_var),
            ("Warnings", self.warning_var),
            ("Dosage", self.dosage_var),
            ("Price", self.price_var),
            ("Product Quantity", self.product_var),
        ]

        for idx, (label_text, var) in enumerate(fields):
            lbl = Label(left_frame, text=label_text + ":", bg="black", fg="gold", font=("arial", 12, "bold"))
            lbl.grid(row=idx, column=0, sticky=W, padx=5, pady=3)
            entry = Entry(left_frame, textvariable=var, font=("arial", 12), width=30)
            entry.grid(row=idx, column=1, padx=5, pady=3)

        # Buttons in Right Frame
        Button(right_frame, text="Add", command=self.add_data, font=("arial", 12, "bold"),
               bg="blue", fg="white", width=20).pack(pady=10)
        Button(right_frame, text="Update", command=self.Update, font=("arial", 12, "bold"),
               bg="orange", fg="white", width=20).pack(pady=10)
        Button(right_frame, text="Delete", command=self.delete, font=("arial", 12, "bold"),
               bg="red", fg="white", width=20).pack(pady=10)
        Button(right_frame, text="Reset", command=self.reset, font=("arial", 12, "bold"),
               bg="green", fg="white", width=20).pack(pady=10)

        # Search Frame
        search_frame = Frame(self.root, bd=10, relief=RIDGE, bg="black")
        search_frame.pack(fill=X, padx=10, pady=5)

        lblSearch = Label(search_frame, text="Search By:", font=("arial", 12, "bold"), bg="black", fg="gold")
        lblSearch.grid(row=0, column=0, padx=5)

        search_combo = ttk.Combobox(search_frame, textvariable=self.search_var, width=15, state="readonly")
        search_combo["values"] = ("Ref_No", "MedName", "LotNo")
        search_combo.current(0)
        search_combo.grid(row=0, column=1, padx=5)

        search_entry = Entry(search_frame, textvariable=self.searchTxt_var, font=("arial", 12), width=20)
        search_entry.grid(row=0, column=2, padx=5)

        Button(search_frame, text="Search", command=self.search_data, font=("arial", 12, "bold"),
               bg="orchid", fg="white").grid(row=0, column=3, padx=5)
        Button(search_frame, text="Show All", command=self.fetch_data, font=("arial", 12, "bold"),
               bg="lime", fg="black").grid(row=0, column=4, padx=5)
        Button(search_frame, text="Refresh", command=self.refresh_page, font=("arial", 12, "bold"),
               bg="orangered", fg="white").grid(row=0, column=5, padx=5)

        # Table Frame
        table_frame = Frame(self.root, bd=10, relief=RIDGE)
        table_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)

        scroll_x = Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = Scrollbar(table_frame, orient=VERTICAL)
        self.medicine_table = ttk.Treeview(table_frame,
                                           columns=("Ref", "Company", "Type", "Issue", "Expiry", "SideEffect", "Warning",
                                                    "Dosage", "Price", "Qty", "Uses", "Name", "Lot"),
                                           xscrollcommand=scroll_x.set,
                                           yscrollcommand=scroll_y.set)
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.medicine_table.xview)
        scroll_y.config(command=self.medicine_table.yview)
        self.medicine_table.pack(fill=BOTH, expand=True)

        # Define headings
        for col in self.medicine_table["columns"]:
            self.medicine_table.heading(col, text=col)
            self.medicine_table.column(col, width=100)

        self.medicine_table["show"] = "headings"
        self.fetch_data()
        self.medicine_table.bind("<ButtonRelease-1>", self.get_cursor)

    # === Function definitions === #
    def add_data(self):
        if self.ref_var.get() == "" or self.lot_var.get() == "":
            messagebox.showerror("Error", "All Fields Are Required")
            return
        conn = mysql.connector.connect(host="localhost", username="root", password="VEENA@2005", database="mydata")
        my_cursor = conn.cursor()
        my_cursor.execute("INSERT INTO pharmacy VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (
            self.ref_var.get(), self.cmpName_var.get(), self.typeMed_var.get(), self.issuedate_var.get(),
            self.expdate_var.get(), self.sideEffect_var.get(), self.warning_var.get(), self.dosage_var.get(),
            self.price_var.get(), self.product_var.get(), self.uses_var.get(), self.medName_var.get(),
            self.lot_var.get()))
        conn.commit()
        conn.close()
        self.fetch_data()
        messagebox.showinfo("Success", "Medicine Added Successfully")

    def fetch_data(self):
        conn = mysql.connector.connect(host="localhost", username="root", password="VEENA@2005", database="mydata")
        my_cursor = conn.cursor()
        my_cursor.execute("SELECT * FROM pharmacy")
        rows = my_cursor.fetchall()
        self.medicine_table.delete(*self.medicine_table.get_children())
        for row in rows:
            self.medicine_table.insert("", END, values=row)
        conn.close()

    def get_cursor(self, event=""):
        selected = self.medicine_table.focus()
        values = self.medicine_table.item(selected, "values")
        if values:
            self.ref_var.set(values[0])
            self.cmpName_var.set(values[1])
            self.typeMed_var.set(values[2])
            self.issuedate_var.set(values[3])
            self.expdate_var.set(values[4])
            self.sideEffect_var.set(values[5])
            self.warning_var.set(values[6])
            self.dosage_var.set(values[7])
            self.price_var.set(values[8])
            self.product_var.set(values[9])
            self.uses_var.set(values[10])
            self.medName_var.set(values[11])
            self.lot_var.set(values[12])

    def delete(self):
        conn = mysql.connector.connect(host="localhost", username="root", password="VEENA@2005", database="mydata")
        my_cursor = conn.cursor()
        my_cursor.execute("DELETE FROM pharmacy WHERE LotNo=%s", (self.lot_var.get(),))
        conn.commit()
        conn.close()
        self.fetch_data()
        messagebox.showinfo("Success", "Record Deleted Successfully")

    def Update(self):
        conn = mysql.connector.connect(host="localhost", username="root", password="VEENA@2005", database="mydata")
        my_cursor = conn.cursor()
        my_cursor.execute("""
            UPDATE pharmacy SET 
                cmpName=%s, TypeMed=%s, Issuedate=%s, Expdate=%s, Sideeffect=%s, warning=%s, dosage=%s, 
                Price=%s, product=%s, Uses=%s, MedName=%s 
            WHERE LotNo=%s
        """, (
            self.cmpName_var.get(), self.typeMed_var.get(), self.issuedate_var.get(), self.expdate_var.get(),
            self.sideEffect_var.get(), self.warning_var.get(), self.dosage_var.get(), self.price_var.get(),
            self.product_var.get(), self.uses_var.get(), self.medName_var.get(), self.lot_var.get()))
        conn.commit()
        conn.close()
        self.fetch_data()
        messagebox.showinfo("Success", "Record Updated")

    def reset(self):
        for var in [self.cmpName_var, self.lot_var, self.issuedate_var, self.expdate_var, self.uses_var,
                    self.sideEffect_var, self.warning_var, self.dosage_var, self.price_var, self.product_var]:
            var.set("")

    def search_data(self):
        conn = mysql.connector.connect(host="localhost", username="root", password="VEENA@2005", database="mydata")
        my_cursor = conn.cursor()
        my_cursor.execute("SELECT * FROM pharmacy WHERE Ref LIKE %s", ('%' + self.searchTxt_var.get() + '%',))
        rows = my_cursor.fetchall()
        self.medicine_table.delete(*self.medicine_table.get_children())
        for row in rows:
            self.medicine_table.insert("", END, values=row)
        conn.close()

    def refresh_page(self):
        self.root.destroy()
        new_root = Tk()
        PharmacyManagementSystem(new_root)
        new_root.mainloop()


if __name__ == "__main__":
    root = Tk()
    PharmacyManagementSystem(root)
    root.mainloop()
