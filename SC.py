import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class KoperasiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Koperasi Sukses Lancar Rezeki")
        self.root.geometry("1000x600")
        self.root.configure(bg="#f0f0f0")

        # Inisialisasi Database
        self.conn = sqlite3.connect("data_koperasi.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS barang 
                            (id_barang TEXT PRIMARY KEY, nama_barang TEXT, 
                             jumlah INTEGER, harga_item REAL, total_harga REAL)''')
        self.conn.commit()

        # --- SIDEBAR ---
        self.sidebar = tk.Frame(self.root, bg="#2c3e50", width=250)
        self.sidebar.pack(side="left", fill="y")

        # Logo Koin (Menggunakan Canvas)
        self.canvas_logo = tk.Canvas(self.sidebar, width=100, height=100, bg="#2c3e50", highlightthickness=0)
        self.canvas_logo.pack(pady=20)
        # Menggambar lingkaran koin kuning
        self.canvas_logo.create_oval(10, 10, 90, 90, fill="#f1c40f", outline="#f39c12", width=3)
        self.canvas_logo.create_text(50, 50, text="$", fill="#b7950b", font=("Arial", 40, "bold"))

        # Nama Software di Sidebar
        self.lbl_nama_app = tk.Label(self.sidebar, text="Koperasi\nSukses Lancar\nRezeki", 
                                     fg="white", bg="#2c3e50", font=("Arial", 14, "bold"))
        self.lbl_nama_app.pack(pady=10)

        # --- MAIN CONTENT ---
        self.main_content = tk.Frame(self.root, bg="#f0f0f0", padx=20, pady=20)
        self.main_content.pack(side="right", fill="both", expand=True)

        # Title
        tk.Label(self.main_content, text="Manajemen Data Barang", font=("Arial", 18, "bold"), bg="#f0f0f0").pack(pady=(0, 20))

        # Form Input
        self.frame_input = tk.Frame(self.main_content, bg="#f0f0f0")
        self.frame_input.pack(fill="x", pady=10)

        # Baris 1: ID dan Nama
        tk.Label(self.frame_input, text="ID Barang:", bg="#f0f0f0").grid(row=0, column=0, sticky="w", padx=5)
        self.ent_id = tk.Entry(self.frame_input)
        self.ent_id.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.frame_input, text="Nama Barang:", bg="#f0f0f0").grid(row=0, column=2, sticky="w", padx=5)
        self.ent_nama = tk.Entry(self.frame_input)
        self.ent_nama.grid(row=0, column=3, padx=5, pady=5)

        # Baris 2: Jumlah dan Harga
        tk.Label(self.frame_input, text="Jumlah:", bg="#f0f0f0").grid(row=1, column=0, sticky="w", padx=5)
        self.ent_jumlah = tk.Entry(self.frame_input)
        self.ent_jumlah.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(self.frame_input, text="Harga / Item:", bg="#f0f0f0").grid(row=1, column=2, sticky="w", padx=5)
        self.ent_harga = tk.Entry(self.frame_input)
        self.ent_harga.grid(row=1, column=3, padx=5, pady=5)

        # Buttons
        self.btn_tambah = tk.Button(self.frame_input, text="Tambah Barang", command=self.tambah_data, bg="#27ae60", fg="white", width=15)
        self.btn_tambah.grid(row=2, column=1, pady=15)

        self.btn_hapus = tk.Button(self.frame_input, text="Hapus Terpilih", command=self.hapus_data, bg="#e74c3c", fg="white", width=15)
        self.btn_hapus.grid(row=2, column=3, pady=15)

        # --- TABEL DATA ---
        self.tree_frame = tk.Frame(self.main_content)
        self.tree_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(self.tree_frame, columns=("ID", "Nama", "Jumlah", "Harga", "Total"), show='headings')
        self.tree.heading("ID", text="ID Barang")
        self.tree.heading("Nama", text="Nama Barang")
        self.tree.heading("Jumlah", text="Jumlah")
        self.tree.heading("Harga", text="Harga/Item")
        self.tree.heading("Total", text="Total Harga")
        
        self.tree.column("ID", width=100)
        self.tree.column("Nama", width=200)
        self.tree.column("Jumlah", width=80)
        self.tree.column("Harga", width=120)
        self.tree.column("Total", width=120)

        self.tree.pack(side="left", fill="both", expand=True)

        # Scrollbar untuk tabel
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.tampilkan_data()

    def tambah_data(self):
        id_b = self.ent_id.get()
        nama = self.ent_nama.get()
        qty = self.ent_jumlah.get()
        harga = self.ent_harga.get()

        if not (id_b and nama and qty and harga):
            messagebox.showwarning("Input Error", "Semua kolom harus diisi!")
            return

        try:
            qty = int(qty)
            harga = float(harga)
            total = qty * harga

            self.cursor.execute("INSERT INTO barang VALUES (?, ?, ?, ?, ?)", (id_b, nama, qty, harga, total))
            self.conn.commit()
            self.tampilkan_data()
            self.bersihkan_form()
            messagebox.showinfo("Sukses", "Data berhasil ditambahkan!")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "ID Barang sudah ada!")
        except ValueError:
            messagebox.showerror("Error", "Jumlah dan Harga harus berupa angka!")

    def tampilkan_data(self):
        # Bersihkan tabel dulu
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Ambil dari database
        self.cursor.execute("SELECT * FROM barang")
        rows = self.cursor.fetchall()
        for row in rows:
            # Format mata uang sederhana
            row_list = list(row)
            row_list[3] = f"Rp {row[3]:,.0f}"
            row_list[4] = f"Rp {row[4]:,.0f}"
            self.tree.insert("", "end", values=row_list)

    def hapus_data(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Hapus", "Pilih data di tabel yang ingin dihapus!")
            return
        
        if messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus data ini?"):
            item_values = self.tree.item(selected_item)['values']
            id_b = item_values[0]
            
            self.cursor.execute("DELETE FROM barang WHERE id_barang=?", (id_b,))
            self.conn.commit()
            self.tampilkan_data()

    def bersihkan_form(self):
        self.ent_id.delete(0, tk.END)
        self.ent_nama.delete(0, tk.END)
        self.ent_jumlah.delete(0, tk.END)
        self.ent_harga.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = KoperasiApp(root)
    root.mainloop()
