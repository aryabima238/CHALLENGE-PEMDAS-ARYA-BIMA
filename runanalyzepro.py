import tkinter as tk 
from tkinter import ttk, messagebox
from datetime import datetime, date

THEME = {
    "dark": {"bg":"#1e1e2e","frame":"#2d3047","card":"#3d405b","fg":"white"},
    "light":{"bg":"#f4f4f4","frame":"#ffffff","card":"#e6e6e6","fg":"black"}
}

class RunningApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Run Analyzer Pro")
        self.geometry("700x750")
        self.mode = "dark"
        self.vars = {x: tk.StringVar() for x in ["jarak","waktu","berat","target_jarak"]}
        self.history = {}
        self.daily_targets = {} 
        self.daily_distances = {} 
        self.make_gui()
        self.apply_theme()

    def make_gui(self):
        self.title_lbl = tk.Label(self, text="RUN ANALYZER PRO", font=("Arial",18,"bold"))
        self.title_lbl.pack(pady=20)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill="both", padx=20, pady=10)
        
        self.tabs = {}
        for name in ["Input","Hasil","Gizi","Jadwal","History"]:
            self.tabs[name] = ttk.Frame(self.notebook)
            self.notebook.add(self.tabs[name], text=name)

        self.make_input_tab()
        tk.Button(self, text="Toggle Theme", command=self.toggle_theme).pack(pady=5)

    def apply_theme(self):
        t = THEME[self.mode]
        self.configure(bg=t["bg"])
        self.title_lbl.configure(bg=t["bg"], fg=t["fg"])
        for tab in self.tabs.values():
            for widget in tab.winfo_children(): 
                widget.destroy()
        self.make_input_tab()
        if hasattr(self, "pace"): 
            self.show_all()

    def toggle_theme(self):
        self.mode = "light" if self.mode=="dark" else "dark"
        self.apply_theme()

    def make_input_tab(self):
        t = THEME[self.mode]
        f = tk.Frame(self.tabs["Input"], bg=t["frame"], padx=25, pady=25)
        f.pack(expand=True, fill="both")

        labels = ["Jarak (km)", "Waktu (menit)", "Berat (kg)", "Target Jarak Harian (km)"]
        keys = ["jarak", "waktu", "berat", "target_jarak"]
        
        for label, key in zip(labels, keys):
            tk.Label(f, text=label, bg=t["frame"], fg=t["fg"]).pack(anchor="w", pady=(5,0))
            tk.Entry(f, textvariable=self.vars[key], font=("Arial",12),
                     bg=t["card"], fg=t["fg"]).pack(fill="x", pady=3)

        tk.Button(f, text="Analisis", command=self.analyze,
                  bg="#ff6b6b", fg="white", font=("Arial",11,"bold"),
                  pady=8).pack(fill="x", pady=20)

    def analyze(self):
        try:
            j = float(self.vars["jarak"].get())
            w = float(self.vars["waktu"].get())
            b = float(self.vars["berat"].get())
            t = float(self.vars["target_jarak"].get()) if self.vars["target_jarak"].get().strip() else None
            if min(j,w,b) <= 0: raise ValueError
            if t is not None and t <= 0: raise ValueError
        except:
            return messagebox.showerror("Error","Input tidak valid!")
        
        today = date.today().strftime("%Y-%m-%d")
        self.pace = w/j
        self.speed = (j/w)*60
        self.kal = j*b*0.653
        
        if t is not None:
            self.daily_targets[today] = t
            self.target_jarak = t
        else:
            if today in self.daily_targets:
                self.target_jarak = self.daily_targets[today]
            elif hasattr(self, 'target_jarak'):
                self.daily_targets[today] = self.target_jarak
            else:
                self.target_jarak = 0
        
        if today not in self.daily_distances:
            self.daily_distances[today] = 0
        self.daily_distances[today] += j
        
        total_jarak_hari_ini = self.daily_distances[today]
        
        if today not in self.history:
            self.history[today] = []
        
        self.history[today].append({
            "time": datetime.now().strftime("%H:%M"),
            "jarak": j,
            "waktu": w,
            "pace": self.pace,
            "speed": self.speed,
            "kal": self.kal,
            "target": self.target_jarak,
            "total_jarak_harian": total_jarak_hari_ini
        })
        
        self.show_all()
        self.notebook.select(1)

    def show_all(self):
        self.show_hasil()
        self.show_gizi()
        self.show_jadwal()
        self.show_history()

    def show_hasil(self):
        t = THEME[self.mode]
        tab = self.tabs["Hasil"]
        for w in tab.winfo_children(): w.destroy()
        
        f = tk.Frame(tab, bg=t["frame"], padx=25, pady=25)
        f.pack(fill="both", expand=True)
        
        tk.Label(f, text="HASIL ANALISIS", bg=t["frame"],
                 fg="#ffd166", font=("Arial",14,"bold")).pack(pady=(0,20))
        
        data = [
            ("Pace", f"{self.pace:.2f} menit/km"),
            ("Kecepatan", f"{self.speed:.1f} km/jam"),
            ("Kalori Terbakar", f"{self.kal:.0f} kalori")
        ]
        
        for label, value in data:
            frame = tk.Frame(f, bg=t["card"], padx=15, pady=10)
            frame.pack(fill="x", pady=5)
            tk.Label(frame, text=label, bg=t["card"], fg=t["fg"],
                     font=("Arial",11)).pack(side="left")
            tk.Label(frame, text=value, bg=t["card"], fg="#4ecdc4",
                     font=("Arial",11,"bold")).pack(side="right")

    def show_gizi(self):
        t = THEME[self.mode]
        tab = self.tabs["Gizi"]
        for w in tab.winfo_children(): 
            w.destroy()
        
        # Frame utama dengan scrollbar
        main_frame = tk.Frame(tab, bg=t["bg"])
        main_frame.pack(fill="both", expand=True)
        
        # Canvas dengan scrollbar
        canvas = tk.Canvas(main_frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=t["bg"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        def configure_canvas(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas.bind('<Configure>', configure_canvas)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))
        scrollbar.pack(side="right", fill="y")
        
        # Container utama di dalam scrollable frame
        container = tk.Frame(scrollable_frame, bg=t["bg"], padx=20, pady=20)
        container.pack(fill="both", expand=True)
        
        # Header
        header_frame = tk.Frame(container, bg=t["bg"])
        header_frame.pack(fill="x", pady=(0, 25))
        
        tk.Label(header_frame, text="🥗 NUTRISI & PROGRES", bg=t["bg"],
                fg="#ffd166", font=("Arial", 20, "bold")).pack()
        tk.Label(header_frame, text="Optimalkan performa lari dengan nutrisi tepat", 
                bg=t["bg"], fg=t["fg"], font=("Arial", 11)).pack(pady=(5, 0))
        
        if hasattr(self, 'target_jarak') and self.target_jarak > 0:
            today = date.today().strftime("%Y-%m-%d")
            current_target = self.daily_targets.get(today, self.target_jarak)
            total_jarak_hari_ini = self.daily_distances.get(today, 0)
            jarak_sekarang = float(self.vars["jarak"].get())
            sisa_jarak = current_target - total_jarak_hari_ini
            persentase = (total_jarak_hari_ini / current_target) * 100 if current_target > 0 else 0
            
            # Baris 1: Progres Harian dan Kalori
            row1_frame = tk.Frame(container, bg=t["bg"])
            row1_frame.pack(fill="x", pady=(0, 25))
            
            # Kartu Progres Harian
            progres_card = tk.Frame(row1_frame, bg=t["frame"], relief="ridge", bd=2)
            progres_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            
            tk.Label(progres_card, text="📊 PROGRES HARIAN", bg=t["frame"],
                    fg="#ffd166", font=("Arial", 14, "bold")).pack(pady=(15, 10))
            
            # Progress bar dengan persentase
            progress_container = tk.Frame(progres_card, bg=t["frame"], pady=15)
            progress_container.pack(fill="x", padx=20)
            
            # Bar background
            bar_bg = tk.Frame(progress_container, bg="#444444" if self.mode=="dark" else "#cccccc", 
                            height=25, width=300)
            bar_bg.pack_propagate(False)
            bar_bg.pack()
            
            # Bar fill dengan warna gradien
            bar_width = min(300, max(0, int(persentase * 3)))
            bar_color = "#4ecdc4" if persentase < 100 else "#ffd166"
            bar_fill = tk.Frame(bar_bg, bg=bar_color, height=25, width=bar_width)
            bar_fill.pack(side="left")
            
            # Label persentase
            tk.Label(bar_bg, text=f"{persentase:.1f}%", bg=bar_color, fg="white",
                    font=("Arial", 10, "bold")).place(relx=0.5, rely=0.5, anchor="center")
            
            # Stats grid
            stats_frame = tk.Frame(progres_card, bg=t["frame"], padx=20)
            stats_frame.pack(fill="x", pady=(0, 15))
            
            stats = [
                ("🎯 Target Harian", f"{current_target:.1f} km", "#ff6b6b"),
                ("🏃 Jarak Hari Ini", f"{total_jarak_hari_ini:.1f} km", "#4ecdc4"),
                ("📈 Persentase", f"{persentase:.1f}%", "#ffd166"),
                ("⏱️ Sisa Target", f"{abs(sisa_jarak):.2f} km", "#888" if sisa_jarak > 0 else "#4ecdc4")
            ]
            
            for i, (label, value, color) in enumerate(stats):
                stat_frame = tk.Frame(stats_frame, bg=t["card"], relief="groove", bd=1)
                stat_frame.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="nsew")
                stat_frame.columnconfigure(0, weight=1)
                
                tk.Label(stat_frame, text=label, bg=t["card"], fg=t["fg"],
                        font=("Arial", 9)).pack(anchor="w", padx=8, pady=(6, 0))
                tk.Label(stat_frame, text=value, bg=t["card"], fg=color,
                        font=("Arial", 11, "bold")).pack(anchor="w", padx=8, pady=(0, 6))
            
            # Status pesan
            status_frame = tk.Frame(progres_card, bg=t["card"], relief="ridge", bd=1)
            status_frame.pack(fill="x", padx=20, pady=(0, 15))
            
            if sisa_jarak <= 0:
                tk.Label(status_frame, text="🎉 TARGET TERCAPAI!", bg=t["card"], fg="#4ecdc4",
                        font=("Arial", 11, "bold")).pack(pady=8)
                if total_jarak_hari_ini > current_target:
                    excess = total_jarak_hari_ini - current_target
                    tk.Label(status_frame, text=f"⭐ Melebihi target sebesar {excess:.1f} km",
                            bg=t["card"], fg="#ffd166", font=("Arial", 9)).pack(pady=(0, 8))
            else:
                tk.Label(status_frame, text="💪 LANJUTKAN PERJUANGAN!", bg=t["card"], fg="#ff6b6b",
                        font=("Arial", 11, "bold")).pack(pady=8)
                tk.Label(status_frame, text=f"Kurang {sisa_jarak:.2f} km untuk mencapai target",
                        bg=t["card"], fg="#ff6b6b", font=("Arial", 9)).pack(pady=(0, 8))
            
            # Kartu Kalori Terbakar
            kalori_card = tk.Frame(row1_frame, bg=t["frame"], relief="ridge", bd=2)
            kalori_card.pack(side="right", fill="both", expand=True, padx=(10, 0))
            
            tk.Label(kalori_card, text="🔥 KALORI TERBAKAR", bg=t["frame"],
                    fg="#ffd166", font=("Arial", 14, "bold")).pack(pady=(15, 10))
            
            # Display kalori besar
            kalori_display = tk.Frame(kalori_card, bg=t["card"], relief="groove", bd=1)
            kalori_display.pack(fill="x", padx=20, pady=15)
            
            tk.Label(kalori_display, text=f"{self.kal:.0f}", bg=t["card"], fg="#ff6b6b",
                    font=("Arial", 36, "bold")).pack(pady=15)
            tk.Label(kalori_display, text="KALORI", bg=t["card"], fg=t["fg"],
                    font=("Arial", 12)).pack(pady=(0, 15))
            
            # Konversi ke makanan
            conv_frame = tk.Frame(kalori_card, bg=t["frame"])
            conv_frame.pack(fill="x", padx=20, pady=(0, 15))
            
            conv_data = [
                ("🍌", f"{self.kal/55:.0f} pisang"),
                ("🍚", f"{self.kal/240:.1f} porsi nasi"),
                ("🍎", f"{self.kal/52:.0f} apel"),
                ("🍗", f"{self.kal/165:.1f} porsi dada ayam")
            ]
            
            for icon, text in conv_data:
                item_frame = tk.Frame(conv_frame, bg=t["card"])
                item_frame.pack(side="left", expand=True, padx=2)
                tk.Label(item_frame, text=icon, bg=t["card"], font=("Arial", 12)).pack(side="left", padx=(0, 5))
                tk.Label(item_frame, text=text, bg=t["card"], fg="#888", font=("Arial", 9)).pack(side="left")
            
            # Baris 2: Rekomendasi Nutrisi
            tk.Label(container, text="🥗 REKOMENDASI NUTRISI", bg=t["bg"],
                    fg="#ffd166", font=("Arial", 16, "bold")).pack(anchor="w", pady=(20, 15))
            
            nutrisi_card = tk.Frame(container, bg=t["frame"], relief="ridge", bd=2)
            nutrisi_card.pack(fill="x", pady=(0, 20))
            
            nutrisi_grid = tk.Frame(nutrisi_card, bg=t["frame"], padx=15, pady=15)
            nutrisi_grid.pack()
            
            makanan = [
                ("🍗 Dada Ayam", "31g protein", "Protein tinggi untuk pemulihan otot"),
                ("🥚 Telur", "13g protein", "Protein lengkap dengan asam amino esensial"),
                ("🐟 Salmon", "25g protein", "Omega-3 untuk anti-inflamasi"),
                ("🧈 Tahu", "8g protein", "Protein nabati yang mudah dicerna"),
                ("🍚 Nasi Merah", "23g karbo", "Karbohidrat kompleks, energi tahan lama"),
                ("🌾 Oatmeal", "30g karbo", "Serat tinggi, baik untuk pencernaan"),
                ("🍠 Ubi", "20g karbo", "Vitamin A & C, sumber energi sehat"),
                ("🍌 Pisang", "27g karbo", "Kalium untuk kram otot")
            ]
            
            for i, (nama, nutrisi, desc) in enumerate(makanan):
                row = i // 2
                col = i % 2
                
                item_frame = tk.Frame(nutrisi_grid, bg=t["card"], relief="groove", bd=1)
                item_frame.grid(row=row, column=col, padx=10, pady=8, sticky="nsew")
                
                tk.Label(item_frame, text=nama, bg=t["card"], fg="#4ecdc4",
                        font=("Arial", 11, "bold")).pack(anchor="w", padx=10, pady=(8, 3))
                tk.Label(item_frame, text=nutrisi, bg=t["card"], fg="#ff6b6b",
                        font=("Arial", 9, "bold")).pack(anchor="w", padx=10, pady=(0, 3))
                tk.Label(item_frame, text=desc, bg=t["card"], fg="#888",
                        font=("Arial", 8), wraplength=250, justify="left").pack(anchor="w", padx=10, pady=(0, 8))
            
            # Baris 3: Tips Cepat
            tk.Label(container, text="💡 TIPS CEPAT UNTUK PELARI", bg=t["bg"],
                    fg="#ffd166", font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 15))
            
            tips_card = tk.Frame(container, bg=t["frame"], relief="ridge", bd=2)
            tips_card.pack(fill="x", pady=(0, 20))
            
            tips_frame = tk.Frame(tips_card, bg=t["frame"], padx=20, pady=20)
            tips_frame.pack()
            
            tips = [
                ("⏱️", "Protein dalam 30 Menit", "Konsumsi protein setelah lari untuk pemulihan otot optimal"),
                ("💧", "Hidrasi Teratur", "Minum 500ml air setiap 30 menit saat berlari"),
                ("🍞", "Karbohidrat Kompleks", "Makan oatmeal atau nasi merah 2-3 jam sebelum lari"),
                ("🚫", "Hindari Makan Berat", "Tidak makan besar 2 jam sebelum berlari"),
                ("🍎", "Snack Sehat", "Pisang atau apel 30 menit sebelum lari untuk energi"),
                ("🛌", "Istirahat Cukup", "Tidur 7-8 jam untuk pemulihan maksimal")
            ]
            
            for i, (icon, judul, desc) in enumerate(tips):
                tip_frame = tk.Frame(tips_frame, bg=t["card"], relief="groove", bd=1)
                tip_frame.grid(row=i//3, column=i%3, padx=8, pady=8, sticky="nsew")
                
                tk.Label(tip_frame, text=icon, bg=t["card"], font=("Arial", 14)).pack(pady=(10, 5))
                tk.Label(tip_frame, text=judul, bg=t["card"], fg="#4ecdc4",
                        font=("Arial", 10, "bold")).pack(pady=(0, 5))
                tk.Label(tip_frame, text=desc, bg=t["card"], fg="#888",
                        font=("Arial", 8), wraplength=150, justify="center").pack(pady=(0, 10), padx=8)
        
        else:
            # Tampilan jika belum ada target
            empty_card = tk.Frame(container, bg=t["frame"], relief="ridge", bd=2, padx=40, pady=60)
            empty_card.pack(expand=True, fill="both", pady=50)
            
            tk.Label(empty_card, text="🎯", bg=t["frame"], font=("Arial", 48), fg="#888").pack(pady=(0, 20))
            tk.Label(empty_card, text="BELUM ADA TARGET HARIAN", bg=t["frame"],
                    fg="#ffd166", font=("Arial", 16, "bold")).pack(pady=(0, 10))
            tk.Label(empty_card, text="Masukkan target jarak harian di tab Input\nuntuk melihat analisis nutrisi dan progres", 
                    bg=t["frame"], fg=t["fg"], font=("Arial", 11), justify="center").pack(pady=(0, 30))
            
            tk.Button(empty_card, text="📝 Ke Tab Input", 
                     command=lambda: self.notebook.select(0),
                     bg="#ff6b6b", fg="white", font=("Arial", 11, "bold"),
                     pady=10, padx=30, cursor="hand2", relief="raised").pack()

    def show_jadwal(self):
        t = THEME[self.mode]
        tab = self.tabs["Jadwal"]
        for w in tab.winfo_children(): w.destroy()
        
        f = tk.Frame(tab, bg=t["frame"], padx=25, pady=25)
        f.pack(fill="both", expand=True)
        
        tk.Label(f, text="JADWAL LATIHAN", bg=t["frame"],
                 fg="#ffd166", font=("Arial",14,"bold")).pack(pady=(0,20))
        
        hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        jadwal = [
            ("Lari Ringan", "30 menit", "Pemanasan"),
            ("Interval Run", "45 menit", "Kecepatan"),
            ("Recovery", "20 menit", "Pemulihan"),
            ("Long Run", "60 menit", "Daya tahan"),
            ("Cross Training", "40 menit", "Variasi"),
            ("Tempo Run", "50 menit", "Konsistensi"),
            ("Rest Day", "-", "Pemulihan total")
        ]
        
        for i, (latihan, durasi, tipe) in enumerate(jadwal):
            frame = tk.Frame(f, bg=t["card"], padx=15, pady=10)
            frame.pack(fill="x", pady=4)
            
            tk.Label(frame, text=hari[i], bg=t["card"], fg=t["fg"],
                     font=("Arial",11,"bold"), width=8).pack(side="left", padx=(0,10))
            
            tk.Label(frame, text=latihan, bg=t["card"], fg="#4ecdc4",
                     font=("Arial",11,"bold"), width=15).pack(side="left", padx=(0,10))
            
            tk.Label(frame, text=f"{durasi} | {tipe}", bg=t["card"], fg=t["fg"],
                     font=("Arial",10)).pack(side="left")
            
            color = "#ff6b6b" if i % 3 == 0 else "#4ecdc4" if i % 3 == 1 else "#ffd166"
            tk.Label(frame, text="●", bg=t["card"], fg=color,
                     font=("Arial",12)).pack(side="right")

    def show_history(self):
        t = THEME[self.mode]
        tab = self.tabs["History"]
        for w in tab.winfo_children(): w.destroy()

        f = tk.Frame(tab, bg=t["frame"], padx=25, pady=25)
        f.pack(fill="both", expand=True)
        
        tk.Label(f, text="Riwayat Analisis", bg=t["frame"],
                 fg="#ffd166", font=("Arial",14,"bold")).pack(pady=(0,20))
        
        if not self.history:
            tk.Label(f, text="Belum ada riwayat", fg=t["fg"], bg=t["frame"]).pack()
            return

        dates_frame = tk.Frame(f, bg=t["frame"])
        dates_frame.pack(anchor="center")

        row_frame = None
        for i, tanggal in enumerate(sorted(self.history.keys(), reverse=True)):
            if i % 3 == 0:
                row_frame = tk.Frame(dates_frame, bg=t["frame"])
                row_frame.pack(anchor="center", pady=6)

            btn = tk.Button(
                row_frame, text=tanggal,
                command=lambda tgl=tanggal: self.show_date_detail(tgl),
                bg=t["card"], fg=t["fg"], font=("Arial",10),
                relief="flat", padx=18, pady=8, cursor="hand2"
            )
            btn.pack(side="left", padx=6)

            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#444444" if self.mode=="dark" else "#dddddd"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=t["card"]))

    def show_date_detail(self, tanggal):
        detail = tk.Toplevel(self)
        detail.title(f"Detail {tanggal}")
        detail.geometry("600x450")
        t = THEME[self.mode]
        detail.configure(bg=t["bg"])

        main_frame = tk.Frame(detail, bg=t["bg"])
        main_frame.pack(expand=True, fill="both")

        tk.Label(main_frame, text=f"Detail Tanggal {tanggal}", bg=t["bg"], fg="#ffd166",
                 font=("Arial",14,"bold")).pack(pady=15)

        center_frame = tk.Frame(main_frame, bg=t["bg"])
        center_frame.pack(expand=True)

        container = tk.Frame(center_frame, bg=t["frame"], padx=20, pady=20)
        container.pack()

        target_harian = self.daily_targets.get(tanggal, "Tidak ada target")
        total_jarak = self.daily_distances.get(tanggal, 0)
        
        target_frame = tk.Frame(container, bg=t["card"], padx=10, pady=8)
        target_frame.pack(fill="x", pady=5)
        tk.Label(target_frame, text=f"Target Harian: {target_harian} km | Total Jarak: {total_jarak:.1f} km", 
                 bg=t["card"], fg=t["fg"], font=("Arial",10, "bold")).pack()
        
        for item in self.history[tanggal]:
            row_frame = tk.Frame(container, bg=t["card"], padx=10, pady=8)
            row_frame.pack(fill="x", pady=4)

            info = f"{item['time']} | {item['jarak']}km | {item['waktu']}m | Pace {item['pace']:.2f} | {item['kal']:.0f} cal"
            
            label = tk.Label(row_frame, text=info, bg=t["card"], fg=t["fg"],
                     font=("Arial",10))
            label.pack(expand=True)

RunningApp().mainloop()