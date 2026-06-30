import customtkinter as ctk
import json, os, threading, webbrowser, urllib.parse
from tkinter import messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from math import pi
from engine import SongRecommenderEngine
from collections import Counter

# --- DOSYA YOLLARI ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(BASE_DIR, "kullanicilar.json")

ctk.set_appearance_mode("Dark")

class KullaniciYonetimi:
    def __init__(self): 
        self.kullanicilar = {}
        self.verileri_yukle()

    def verileri_yukle(self):
        if os.path.exists(JSON_FILE):
            try:
                with open(JSON_FILE, 'r', encoding='utf-8') as f:
                    self.kullanicilar = json.load(f)
            except: self.kullanicilar = {}
        else: self.kaydet()

    def kaydet(self):
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.kullanicilar, f, ensure_ascii=False, indent=4)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("UHBMusic - AI Dashboard")
        self.geometry("1250x800")
        
        self.ky = KullaniciYonetimi()
        self.aktif_kullanici = None
        self.engine = None
        self.feats = ['danceability', 'energy', 'valence', 'acousticness', 'instrumentalness']
        
        self.mood_colors = {
            "Euphoric/Energetic": "#FFD700", "Happy/Upbeat": "#1DB954",
            "Angry/Aggressive": "#E0245E", "Tense/Anxious": "#FF8C00",
            "Depressed/Dark": "#6A5ACD", "Sad/Melancholic": "#4682B4",
            "Peaceful/Zen": "#87CEEB", "Chill/Relaxed": "#20B2AA"
        }

        threading.Thread(target=self.load_engine, daemon=True).start()
        self.goster_giris()

    def load_engine(self):
        try: self.engine = SongRecommenderEngine(BASE_DIR)
        except Exception as e: print(f"Yükleme hatası: {e}")

    def goster_giris(self):
        if hasattr(self, 'main_f'): self.main_f.destroy()
        self.login_f = ctk.CTkFrame(self, corner_radius=20, fg_color="#1e1e1e", border_width=2, border_color="#333")
        self.login_f.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(self.login_f, text="UHBMusic", font=("Helvetica", 32, "bold"), text_color="#1DB954").pack(pady=(30, 10), padx=50)
        self.u_ent = ctk.CTkEntry(self.login_f, placeholder_text="Kullanıcı Adı", width=280, height=45)
        self.u_ent.pack(pady=10)
        self.p_ent = ctk.CTkEntry(self.login_f, placeholder_text="Şifre", show="*", width=280, height=45)
        self.p_ent.pack(pady=10)
        
        ctk.CTkButton(self.login_f, text="Giriş Yap", font=("Helvetica", 14, "bold"), height=45, width=280, command=self.login).pack(pady=20)
        ctk.CTkButton(self.login_f, text="Hesap Oluştur", fg_color="transparent", text_color="gray", command=self.register).pack(pady=(0, 20))

    def login(self):
        u, p = self.u_ent.get().strip(), self.p_ent.get().strip()
        if u in self.ky.kullanicilar and self.ky.kullanicilar[u]["sifre"] == p:
            self.aktif_kullanici = u
            self.goster_ana()
        else: messagebox.showerror("Hata", "Giriş başarısız.")

    def register(self):
        u, p = self.u_ent.get().strip(), self.p_ent.get().strip()
        if u and p:
            self.ky.kullanicilar[u] = {"sifre": p, "kutuphane": []}
            self.ky.kaydet()
            messagebox.showinfo("Başarılı", "Kayıt yapıldı.")

    def goster_ana(self):
        self.login_f.destroy()
        self.main_f = ctk.CTkFrame(self, fg_color="#121212")
        self.main_f.pack(fill="both", expand=True)
        
        # --- HEADER (Logout Burda) ---
        header = ctk.CTkFrame(self.main_f, height=70, fg_color="#1db954", corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text=f"👤 {self.aktif_kullanici}", font=("Helvetica", 18, "bold"), text_color="white").pack(side="left", padx=30)
        ctk.CTkButton(header, text="Çıkış Yap", width=100, fg_color="#000", hover_color="#333", command=self.goster_giris).pack(side="right", padx=30)
        
        body = ctk.CTkFrame(self.main_f, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=10, pady=10)
        
        # --- SOL PANEL (Stats + Library) ---
        sol = ctk.CTkFrame(body, width=350, fg_color="#1e1e1e", corner_radius=15) # 300'den 350'ye çıkarıldı
        sol.pack(side="left", fill="y", padx=5, pady=5)
        sol.pack_propagate(False) # Genişliğin sabit kalmasını sağlar
        
        self.stats_f = ctk.CTkFrame(sol, fg_color="#282828", corner_radius=10)
        self.stats_f.pack(fill="x", padx=15, pady=15)
        self.count_lbl = ctk.CTkLabel(self.stats_f, text="Şarkı Sayısı: 0")
        self.count_lbl.pack(pady=2)
        self.fav_mood_lbl = ctk.CTkLabel(self.stats_f, text="Favori Mod: -", text_color="#1db954")
        self.fav_mood_lbl.pack(pady=2)

        ctk.CTkLabel(sol, text="📚 Kütüphanem", font=("Helvetica", 16, "bold")).pack(pady=5)
        self.lib_scroll = ctk.CTkScrollableFrame(sol, fg_color="transparent")
        self.lib_scroll.pack(fill="both", expand=True, padx=5, pady=5)
        
        # --- ORTA PANEL (Search + Feed) ---
        orta = ctk.CTkFrame(body, fg_color="#181818", corner_radius=15)
        orta.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        ara_f = ctk.CTkFrame(orta, fg_color="transparent")
        ara_f.pack(fill="x", pady=20, padx=30)
        
        # ANA SAYFA BUTONU (YENİ)
        ctk.CTkButton(ara_f, text="🏠", width=45, height=45, corner_radius=22, fg_color="#333", command=self.go_home).pack(side="left", padx=(0,10))
        
        self.s_ent = ctk.CTkEntry(ara_f, placeholder_text="Şarkı ara...", height=45, corner_radius=25)
        self.s_ent.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(ara_f, text="🔍 Ara", width=100, height=45, corner_radius=25, command=self.ara).pack(side="right")
        
        self.status = ctk.CTkLabel(orta, text="Popüler Keşifler", font=("Helvetica", 14), text_color="gray")
        self.status.pack()
        self.rec_scroll = ctk.CTkScrollableFrame(orta, fg_color="transparent")
        self.rec_scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # --- SAĞ PANEL (Radar) ---
        self.radar_panel = ctk.CTkFrame(body, width=300, fg_color="#1e1e1e", corner_radius=15)
        self.radar_panel.pack(side="right", fill="both", padx=5, pady=5)
        ctk.CTkLabel(self.radar_panel, text="Yapay Zeka Analizi", font=("Helvetica", 16, "bold")).pack(pady=20)
        self.radar_f = ctk.CTkFrame(self.radar_panel, fg_color="transparent")
        self.radar_f.pack(fill="both", expand=True)
        self.canvas = None

        self.refresh_lib()
        self.after(2000, self.load_initial)

    def go_home(self):
        self.s_ent.delete(0, 'end')
        self.load_initial()

    def ara(self):
        t = self.s_ent.get().strip()
        if not t or not self.engine: return
        mask = (self.engine.df['track_name'].str.contains(t, case=False, na=False)) | \
               (self.engine.df['artists'].str.contains(t, case=False, na=False))
        res = self.engine.df[mask].head(25)
        self.status.configure(text=f"'{t}' için sonuçlar", text_color="white")
        for w in self.rec_scroll.winfo_children(): w.destroy()
        lib = self.ky.kullanicilar[self.aktif_kullanici]["kutuphane"]
        for _, s in res.iterrows():
            if s['track_name'] not in lib:
                self.add_row(self.rec_scroll, s['track_name'], s['emotion_label'], False, is_search_result=True)

    def run_ai(self, ad, update_list=True):
        # Eğer bir aramadan geldiysek update_list False olacak
        res = self.engine.df[self.engine.df['track_name'] == ad].iloc[0]
        f_vals = [float(res[col]) for col in self.feats]
        
        def task():
            try:
                out = self.engine.recommend(ad, f_vals)
                self.after(0, lambda: self.update_ui(ad, out, f_vals, update_list))
            except Exception as e: print(e)
        threading.Thread(target=task, daemon=True).start()

    def update_ui(self, ad, out, f_vals, update_list):
        m = out['mood']
        self.status.configure(text=f"Analiz: {ad} ({m})", text_color=self.mood_colors.get(m, "white"))
        self.draw_rad(f_vals, self.mood_colors.get(m, "#1db954"))
        
        if update_list: # Sadece ana analiz veya eklemede listeyi yeniler
            for w in self.rec_scroll.winfo_children(): w.destroy()
            lib = self.ky.kullanicilar[self.aktif_kullanici]["kutuphane"]
            for r in out['recommendations']:
                if r['name'] not in lib:
                    self.add_row(self.rec_scroll, r['name'], r['mood'], False)

    def add_row(self, frame, ad, mood, is_lib, is_search_result=False):
        max_c = 15 if is_lib else 40
        d_name = ad[:max_c] + "..." if len(ad) > max_c else ad
        m_base = mood.split(" - ")[0]
        c = self.mood_colors.get(m_base, "#1DB954")
        
        row = ctk.CTkFrame(frame, fg_color="#282828", corner_radius=8, border_width=1, border_color="#333")
        row.pack(fill="x", pady=4, padx=5)
        
        ctk.CTkButton(row, text=f"🎵 {d_name} | {mood}", fg_color="transparent", anchor="w", 
                      command=lambda: webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote(ad)}")).pack(side="left", fill="x", expand=True, padx=5)
        
        if is_search_result:
            # Arama sonuçlarında Analiz butonu listeyi SIFIRLAMAZ (update_list=False)
            ctk.CTkButton(row, text="Analiz", width=60, height=28, fg_color="#333", 
                          command=lambda: self.run_ai(ad, update_list=False)).pack(side="right", padx=5)

        if not is_lib:
            ctk.CTkButton(row, text="+", width=32, height=32, fg_color=c, command=lambda: self.add_to_lib(ad)).pack(side="right", padx=5)
        else:
            ctk.CTkButton(row, text="✕", width=28, height=28, fg_color="#E0245E", command=lambda: self.rem_from_lib(ad)).pack(side="right", padx=10)

    def add_to_lib(self, ad):
        if ad not in self.ky.kullanicilar[self.aktif_kullanici]["kutuphane"]:
            self.ky.kullanicilar[self.aktif_kullanici]["kutuphane"].append(ad)
            self.ky.kaydet()
            self.refresh_lib()
            self.run_ai(ad, update_list=True) # Ekleme yapınca benzerleri getirir

    def rem_from_lib(self, ad):
        self.ky.kullanicilar[self.aktif_kullanici]["kutuphane"].remove(ad)
        self.ky.kaydet()
        self.refresh_lib()

    def refresh_lib(self):
        for w in self.lib_scroll.winfo_children(): w.destroy()
        lib = self.ky.kullanicilar[self.aktif_kullanici]["kutuphane"]
        self.count_lbl.configure(text=f"Şarkı Sayısı: {len(lib)}")
        if lib and self.engine:
            moods = []
            for s in lib:
                res = self.engine.df[self.engine.df['track_name'] == s]
                if not res.empty: moods.append(res.iloc[0]['emotion_label'])
            if moods:
                fav = Counter(moods).most_common(1)[0][0]
                self.fav_mood_lbl.configure(text=f"Favori Mod: {fav}")

        for sname in reversed(lib):
            res = self.engine.df[self.engine.df['track_name'] == sname]
            mood = res.iloc[0]['emotion_label'] if not res.empty else "Mood: -"
            self.add_row(self.lib_scroll, sname, mood, True)

    def load_initial(self):
        if not self.engine: return
        for w in self.rec_scroll.winfo_children(): w.destroy()
        lib = self.ky.kullanicilar[self.aktif_kullanici]["kutuphane"]
        if lib:
            self.run_ai(lib[-1], update_list=True)
        else:
            self.status.configure(text="Popüler Keşifler", text_color="#1DB954")
            for _, r in self.engine.df.sample(10).iterrows():
                self.add_row(self.rec_scroll, r['track_name'], r['emotion_label'], False)

    def draw_rad(self, vals, color):
        if self.canvas: self.canvas.get_tk_widget().destroy()
        fig, ax = plt.subplots(figsize=(3.5, 3.5), subplot_kw=dict(polar=True), facecolor='#1e1e1e')
        ax.set_facecolor('#1e1e1e')
        angles = np.linspace(0, 2*np.pi, 5, endpoint=False).tolist(); angles += angles[:1]
        v = list(vals) + [vals[0]]
        ax.plot(angles, v, color=color, linewidth=2); ax.fill(angles, v, color=color, alpha=0.3)
        ax.set_yticklabels([]); ax.set_xticks(angles[:-1])
        ax.set_xticklabels(['Dance', 'Energy', 'Valence', 'Acoust', 'Instr'], color='white', size=9)
        ax.grid(color='#333')
        self.canvas = FigureCanvasTkAgg(fig, master=self.radar_f); self.canvas.draw()
        self.canvas.get_tk_widget().pack(pady=20, fill="both", expand=True)

if __name__ == "__main__":
    App().mainloop()