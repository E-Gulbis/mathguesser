import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import json
import os
from datetime import datetime

class ModernButton(tk.Canvas):
    """Moderna poga ar hover efektiem"""
    def __init__(self, parent, text, command, width=240, height=50, 
                 bg_color="#6C5CE7", hover_color="#5F4DD4", text_color="#FFFFFF"):
        super().__init__(parent, width=width, height=height, 
                        bg=parent['bg'], highlightthickness=0)
        
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.width = width
        self.height = height
        
        self.button = self.create_rounded_rect(0, 0, width, height, 15, fill=bg_color)
        self.text_id = self.create_text(width/2, height/2, text=text, 
                                       font=("Segoe UI", 12, "bold"), 
                                       fill=text_color)
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        
    def create_rounded_rect(self, x1, y1, x2, y2, radius, **kwargs):
        points = [x1+radius, y1,
                  x1+radius, y1,
                  x2-radius, y1,
                  x2-radius, y1,
                  x2, y1,
                  x2, y1+radius,
                  x2, y1+radius,
                  x2, y2-radius,
                  x2, y2-radius,
                  x2, y2,
                  x2-radius, y2,
                  x2-radius, y2,
                  x1+radius, y2,
                  x1+radius, y2,
                  x1, y2,
                  x1, y2-radius,
                  x1, y2-radius,
                  x1, y1+radius,
                  x1, y1+radius,
                  x1, y1]
        return self.create_polygon(points, smooth=True, **kwargs)
    
    def on_enter(self, e):
        self.itemconfig(self.button, fill=self.hover_color)
        self.config(cursor="hand2")
        
    def on_leave(self, e):
        self.itemconfig(self.button, fill=self.bg_color)
        self.config(cursor="")
        
    def on_click(self, e):
        self.command()

class ModernEntry(tk.Frame):
    """Moderna ievades lauks"""
    def __init__(self, parent, placeholder="", width=30, show=""):
        super().__init__(parent, bg="#2D3436")
        
        self.placeholder = placeholder
        self.show_char = show
        
        self.entry = tk.Entry(self, font=("Segoe UI", 14), width=width, 
                             bg="#2D3436", fg="#FFFFFF", 
                             insertbackground="#FFFFFF", bd=0,
                             relief=tk.FLAT, show=show)
        self.entry.pack(padx=15, pady=12, ipady=8)
        
        if placeholder and not show:
            self.entry.insert(0, placeholder)
            self.entry.config(fg="#7F8C8D")
            self.entry.bind("<FocusIn>", self.on_focus_in)
            self.entry.bind("<FocusOut>", self.on_focus_out)
    
    def on_focus_in(self, e):
        if self.entry.get() == self.placeholder and self.entry.cget('fg') == '#7F8C8D':
            self.entry.delete(0, tk.END)
            self.entry.config(fg="#FFFFFF")
    
    def on_focus_out(self, e):
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.config(fg="#7F8C8D")
    
    def get(self):
        text = self.entry.get()
        if text == self.placeholder:
            return ""
        return text
    
    def focus(self):
        self.entry.focus()
    
    def bind(self, *args, **kwargs):
        self.entry.bind(*args, **kwargs)

class MathGuesserGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Mathguesser")
        self.root.geometry("1000x750")
        
        self.colors = {
            'bg': '#0F1419',
            'card': '#1A1F2E',
            'accent': '#6C5CE7',
            'accent_hover': '#5F4DD4',
            'success': '#00D9A3',
            'danger': '#FF6B6B',
            'warning': '#FFD93D',
            'text': '#FFFFFF',
            'text_secondary': '#B2BAC2',
            'hp_player': '#00D9A3',
            'hp_opponent': '#FF6B6B'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        self.current_user = None
        self.users_data = self.load_users()
        self.game_mode = "algebra"
        self.difficulty = "medium"
        self.player1_hp = 100
        self.player2_hp = 100
        self.current_problem = None
        self.correct_answer = None
        self.player1_answer = None
        self.player2_answer = None
        self.timer_seconds = 10
        self.timer_running = False
        self.is_ai_opponent = False
        self.is_training_mode = False
        self.training_points = 0
        self.training_problems_solved = 0
        self.problem_variants = []
        self.current_variant_index = 0
        self.player1_submitted = False
        self.player2_submitted = False
        self.hint_used = False
        
        self.show_main_menu()
    
    def load_users(self):
        """Ielādē lietotāju datus"""
        try:
            if os.path.exists('users.json'):
                with open('users.json', 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        return {}
    
    def save_users(self):
        """Saglabā lietotāju datus"""
        try:
            with open('users.json', 'w', encoding='utf-8') as f:
                json.dump(self.users_data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Kļūda saglabājot datus: {e}")
    
    def clear_window(self):
        """Notīra logu"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_card(self, parent, width=None, height=None):
        """Izveido modernu karti"""
        card = tk.Frame(parent, bg=self.colors['card'], relief=tk.FLAT)
        if width:
            card.config(width=width)
        if height:
            card.config(height=height)
        return card
    
    def create_gradient_header(self, title, subtitle=""):
        """Izveido gradientu ar virsrakstu"""
        header = tk.Frame(self.root, bg=self.colors['bg'], height=180)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title_label = tk.Label(header, text=title, 
                              font=("Segoe UI", 42, "bold"),
                              bg=self.colors['bg'], 
                              fg=self.colors['accent'])
        title_label.pack(pady=(40, 5))
        
        if subtitle:
            subtitle_label = tk.Label(header, text=subtitle,
                                     font=("Segoe UI", 14),
                                     bg=self.colors['bg'],
                                     fg=self.colors['text_secondary'])
            subtitle_label.pack()
        
        line = tk.Frame(header, height=3, bg=self.colors['accent'])
        line.pack(fill=tk.X, padx=350, pady=(10, 0))
        
        return header
    
    def show_main_menu(self):
        """Galvenā izvēlne"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        if self.current_user:
            self.create_gradient_header("MATHGUESSER", 
                                       f"Sveicināts, {self.current_user}!")
        else:
            self.create_gradient_header("MATHGUESSER", 
                                       "Matemātikas sacensību spēle")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True, fill=tk.BOTH, padx=50, pady=20)
        
        if self.current_user:
            stats_card = self.create_card(main_container, height=120)
            stats_card.pack(fill=tk.X, pady=(0, 30))
            stats_card.pack_propagate(False)
            
            stats_inner = tk.Frame(stats_card, bg=self.colors['card'])
            stats_inner.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
            
            user_data = self.users_data[self.current_user]
            
            rating_frame = tk.Frame(stats_inner, bg=self.colors['card'])
            rating_frame.pack(side=tk.LEFT, padx=20)
            
            tk.Label(rating_frame, text="REITINGS", 
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors['card'], 
                    fg=self.colors['text_secondary']).pack()
            tk.Label(rating_frame, text=str(user_data['rating']),
                    font=("Segoe UI", 28, "bold"),
                    bg=self.colors['card'],
                    fg=self.colors['accent']).pack()
            
            tk.Frame(stats_inner, width=2, bg=self.colors['bg']).pack(side=tk.LEFT, fill=tk.Y, padx=20)
            
            games_frame = tk.Frame(stats_inner, bg=self.colors['card'])
            games_frame.pack(side=tk.LEFT, padx=20)
            
            tk.Label(games_frame, text="SPĒLES", 
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors['card'], 
                    fg=self.colors['text_secondary']).pack()
            tk.Label(games_frame, text=str(user_data['games_played']),
                    font=("Segoe UI", 28, "bold"),
                    bg=self.colors['card'],
                    fg=self.colors['success']).pack()
            
            tk.Frame(stats_inner, width=2, bg=self.colors['bg']).pack(side=tk.LEFT, fill=tk.Y, padx=20)
            
            wins_frame = tk.Frame(stats_inner, bg=self.colors['card'])
            wins_frame.pack(side=tk.LEFT, padx=20)
            
            tk.Label(wins_frame, text="UZVARAS", 
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors['card'], 
                    fg=self.colors['text_secondary']).pack()
            tk.Label(wins_frame, text=str(user_data['wins']),
                    font=("Segoe UI", 28, "bold"),
                    bg=self.colors['card'],
                    fg=self.colors['warning']).pack()
            
            tk.Frame(stats_inner, width=2, bg=self.colors['bg']).pack(side=tk.LEFT, fill=tk.Y, padx=20)
            
            wr_frame = tk.Frame(stats_inner, bg=self.colors['card'])
            wr_frame.pack(side=tk.LEFT, padx=20)
            
            tk.Label(wr_frame, text="WIN RATE", 
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors['card'], 
                    fg=self.colors['text_secondary']).pack()
            win_rate = (user_data['wins']/max(user_data['games_played'], 1)*100)
            tk.Label(wr_frame, text=f"{win_rate:.0f}%",
                    font=("Segoe UI", 28, "bold"),
                    bg=self.colors['card'],
                    fg=self.colors['danger']).pack()
        
        buttons_frame = tk.Frame(main_container, bg=self.colors['bg'])
        buttons_frame.pack(expand=True)
        
        if not self.current_user:
            btn_container = tk.Frame(buttons_frame, bg=self.colors['bg'])
            btn_container.pack(pady=10)
            ModernButton(btn_container, "📝  REĢISTRĒTIES", 
                        self.show_register, width=300, height=60,
                        bg_color=self.colors['success'],
                        hover_color="#00B882").pack(pady=8)
            
            ModernButton(btn_container, "🔑  IERAKSTĪTIES", 
                        self.show_login, width=300, height=60,
                        bg_color=self.colors['accent'],
                        hover_color=self.colors['accent_hover']).pack(pady=8)
        else:
            left_col = tk.Frame(buttons_frame, bg=self.colors['bg'])
            left_col.pack(side=tk.LEFT, padx=15)
            
            ModernButton(left_col, "🎮  UZSĀKT SPĒLI", 
                        self.show_difficulty_selection, width=280, height=65,
                        bg_color=self.colors['success'],
                        hover_color="#00B882").pack(pady=8)
            
            ModernButton(left_col, "🎯  IZVĒLĒTIES REŽĪMU", 
                        self.show_mode_selection, width=280, height=65,
                        bg_color=self.colors['accent'],
                        hover_color=self.colors['accent_hover']).pack(pady=8)
            
            right_col = tk.Frame(buttons_frame, bg=self.colors['bg'])
            right_col.pack(side=tk.LEFT, padx=15)
            
            ModernButton(right_col, "🤖  TRENĒTIES AR MI", 
                        self.show_difficulty_for_training, width=280, height=65,
                        bg_color=self.colors['warning'],
                        hover_color="#E6C235").pack(pady=8)
            
            ModernButton(right_col, "🚪  IZIET", 
                        self.logout, width=280, height=65,
                        bg_color=self.colors['danger'],
                        hover_color="#E85555").pack(pady=8)
    
    def show_register(self):
        """Reģistrācijas ekrāns"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        self.create_gradient_header("REĢISTRĀCIJA", "Izveido jaunu kontu")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True)
        
        register_card = self.create_card(main_container, width=450, height=380)
        register_card.pack()
        register_card.pack_propagate(False)
        
        inner_frame = tk.Frame(register_card, bg=self.colors['card'])
        inner_frame.pack(expand=True, padx=40, pady=40)
        
        tk.Label(inner_frame, text="Lietotājvārds",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text']).pack(anchor=tk.W, pady=(0, 10))
        
        username_entry = ModernEntry(inner_frame, placeholder="Ievadi vārdu...", width=25)
        username_entry.pack(fill=tk.X, pady=(0, 15))
        username_entry.focus()
        
        tk.Label(inner_frame, text="PIN kods (4 cipari)",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text']).pack(anchor=tk.W, pady=(0, 10))
        
        pin_entry = ModernEntry(inner_frame, width=25, show="*")
        pin_entry.pack(fill=tk.X, pady=(0, 25))
        
        def register():
            username = username_entry.get().strip()
            pin = pin_entry.get().strip()
            
            if not username or username == "Ievadi vārdu...":
                messagebox.showwarning("Kļūda", "Lūdzu ievadi lietotājvārdu!")
                return
            
            if not pin or len(pin) != 4 or not pin.isdigit():
                messagebox.showwarning("Kļūda", "PIN kodam jābūt 4 cipariem!")
                return
            
            if username in self.users_data:
                messagebox.showwarning("Kļūda", "Šis lietotājvārds jau pastāv!")
                return
            
            self.users_data[username] = {
                'pin': pin,
                'rating': 1000,
                'games_played': 0,
                'wins': 0,
                'created': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            self.save_users()
            messagebox.showinfo("Veiksmīgi", "Konts izveidots veiksmīgi!")
            self.show_main_menu()
        
        button_frame = tk.Frame(inner_frame, bg=self.colors['card'])
        button_frame.pack(fill=tk.X)
        
        ModernButton(button_frame, "✓  REĢISTRĒTIES", register, 
                    width=160, height=50,
                    bg_color=self.colors['success'],
                    hover_color="#00B882").pack(side=tk.LEFT, padx=5)
        
        ModernButton(button_frame, "←  ATPAKAĻ", self.show_main_menu,
                    width=160, height=50,
                    bg_color=self.colors['danger'],
                    hover_color="#E85555").pack(side=tk.LEFT, padx=5)
    
    def show_login(self):
        """Ierakstīšanās ekrāns"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        self.create_gradient_header("IERAKSTĪŠANĀS", "Ievadi savus datus")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True)
        
        login_card = self.create_card(main_container, width=450, height=380)
        login_card.pack()
        login_card.pack_propagate(False)
        
        inner_frame = tk.Frame(login_card, bg=self.colors['card'])
        inner_frame.pack(expand=True, padx=40, pady=40)
        
        tk.Label(inner_frame, text="Lietotājvārds",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text']).pack(anchor=tk.W, pady=(0, 10))
        
        username_entry = ModernEntry(inner_frame, placeholder="Ievadi vārdu...", width=25)
        username_entry.pack(fill=tk.X, pady=(0, 15))
        username_entry.focus()
        
        tk.Label(inner_frame, text="PIN kods",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text']).pack(anchor=tk.W, pady=(0, 10))
        
        pin_entry = ModernEntry(inner_frame, width=25, show="*")
        pin_entry.pack(fill=tk.X, pady=(0, 25))
        
        def login():
            username = username_entry.get().strip()
            pin = pin_entry.get().strip()
            
            if not username or username == "Ievadi vārdu...":
                messagebox.showwarning("Kļūda", "Lūdzu ievadi lietotājvārdu!")
                return
            
            if username not in self.users_data:
                messagebox.showerror("Kļūda", "Lietotājs nav atrasts!")
                return
            
            if self.users_data[username].get('pin', '') != pin:
                messagebox.showerror("Kļūda", "Nepareizs PIN kods!")
                return
            
            self.current_user = username
            self.show_main_menu()
        
        pin_entry.bind('<Return>', lambda e: login())
        
        button_frame = tk.Frame(inner_frame, bg=self.colors['card'])
        button_frame.pack(fill=tk.X)
        
        ModernButton(button_frame, "✓  IERAKSTĪTIES", login, 
                    width=160, height=50,
                    bg_color=self.colors['success'],
                    hover_color="#00B882").pack(side=tk.LEFT, padx=5)
        
        ModernButton(button_frame, "←  ATPAKAĻ", self.show_main_menu,
                    width=160, height=50,
                    bg_color=self.colors['danger'],
                    hover_color="#E85555").pack(side=tk.LEFT, padx=5)
    
    def logout(self):
        """Iziet"""
        self.current_user = None
        self.show_main_menu()
    
    def show_mode_selection(self):
        """Režīma izvēle"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        self.create_gradient_header("IZVĒLIES TĒMU", "Katrai tēmai ir unikāli uzdevumi")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True, fill=tk.BOTH, padx=80, pady=20)
        
        modes = [
            ("📐 ALGEBRA", "algebra", "Vienādojumi un polinomi", self.colors['accent']),
            ("📏 ĢEOMETRIJA", "geometry", "Figūras un aprēķini", self.colors['success']),
            ("🎲 KOMBINATORIKA", "combinatorics", "Izvēles un permutācijas", self.colors['warning']),
            ("🔢 SKAITĻU TEORIJA", "number_theory", "Pirmskaitļi un dalāmība", self.colors['danger'])
        ]
        
        grid_frame = tk.Frame(main_container, bg=self.colors['bg'])
        grid_frame.pack(expand=True)
        
        for i, (name, key, desc, color) in enumerate(modes):
            row = i // 2
            col = i % 2
            
            card = self.create_card(grid_frame, width=380, height=140)
            card.grid(row=row, column=col, padx=15, pady=15)
            card.grid_propagate(False)
            
            inner = tk.Frame(card, bg=self.colors['card'])
            inner.pack(expand=True, fill=tk.BOTH, padx=25, pady=20)
            
            header_frame = tk.Frame(inner, bg=self.colors['card'])
            header_frame.pack(anchor=tk.W)
            
            tk.Label(header_frame, text=name,
                    font=("Segoe UI", 18, "bold"),
                    bg=self.colors['card'],
                    fg=color).pack(anchor=tk.W)
            
            tk.Label(inner, text=desc,
                    font=("Segoe UI", 11),
                    bg=self.colors['card'],
                    fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=(5, 15))
            
            def select_mode(m=key, n=name):
                self.game_mode = m
                messagebox.showinfo("Režīms izvēlēts", f"Izvēlēts: {n}")
                self.show_main_menu()
            
            ModernButton(inner, "IZVĒLĒTIES", select_mode,
                        width=140, height=40,
                        bg_color=color,
                        hover_color=color).pack(anchor=tk.W)
        
        back_frame = tk.Frame(main_container, bg=self.colors['bg'])
        back_frame.pack(pady=(20, 0))
        
        ModernButton(back_frame, "←  ATPAKAĻ", self.show_main_menu,
                    width=200, height=50,
                    bg_color=self.colors['card'],
                    hover_color=self.colors['bg']).pack()
    
    def show_difficulty_selection(self):
        """Grūtības izvēle pirms spēles"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        self.create_gradient_header("IZVĒLIES GRŪTĪBU", "Atlasi piemērotu līmeni")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True, pady=20)
        
        cards_container = tk.Frame(main_container, bg=self.colors['bg'])
        cards_container.pack(expand=True)
        
        difficulties = [
            ("😊 EASY", "easy", "Vienkārši uzdevumi", self.colors['success']),
            ("😐 MEDIUM", "medium", "Vidēji uzdevumi", self.colors['warning']),
            ("😈 HARD", "hard", "Grūti uzdevumi", self.colors['danger'])
        ]
        
        for name, key, desc, color in difficulties:
            card = self.create_card(cards_container, width=600, height=130)
            card.pack(pady=12)
            card.pack_propagate(False)
            
            inner = tk.Frame(card, bg=self.colors['card'])
            inner.pack(expand=True, fill=tk.BOTH, padx=35, pady=25)
            
            left_frame = tk.Frame(inner, bg=self.colors['card'])
            left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            tk.Label(left_frame, text=name,
                    font=("Segoe UI", 22, "bold"),
                    bg=self.colors['card'],
                    fg=color).pack(anchor=tk.W)
            
            tk.Label(left_frame, text=desc,
                    font=("Segoe UI", 13),
                    bg=self.colors['card'],
                    fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=(8, 0))
            
            def select_diff(d=key):
                self.difficulty = d
                self.search_opponent()
            
            ModernButton(inner, "IZVĒLĒTIES", select_diff,
                        width=170, height=50,
                        bg_color=color,
                        hover_color=color).pack(side=tk.RIGHT, padx=10)
        
        back_frame = tk.Frame(main_container, bg=self.colors['bg'])
        back_frame.pack(pady=(30, 0))
        
        ModernButton(back_frame, "←  ATPAKAĻ", self.show_main_menu,
                    width=200, height=50,
                    bg_color=self.colors['card'],
                    hover_color=self.colors['bg']).pack()
    
    def show_difficulty_for_training(self):
        """Grūtības izvēle treniņam"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        self.create_gradient_header("IZVĒLIES GRŪTĪBU", "Atlasi piemērotu līmeni treningam")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True, pady=20)
        
        cards_container = tk.Frame(main_container, bg=self.colors['bg'])
        cards_container.pack(expand=True)
        
        difficulties = [
            ("😊 EASY", "easy", "Vienkārši uzdevumi", self.colors['success']),
            ("😐 MEDIUM", "medium", "Vidēji uzdevumi", self.colors['warning']),
            ("😈 HARD", "hard", "Grūti uzdevumi", self.colors['danger'])
        ]
        
        for name, key, desc, color in difficulties:
            card = self.create_card(cards_container, width=600, height=130)
            card.pack(pady=12)
            card.pack_propagate(False)
            
            inner = tk.Frame(card, bg=self.colors['card'])
            inner.pack(expand=True, fill=tk.BOTH, padx=35, pady=25)
            
            left_frame = tk.Frame(inner, bg=self.colors['card'])
            left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            tk.Label(left_frame, text=name,
                    font=("Segoe UI", 22, "bold"),
                    bg=self.colors['card'],
                    fg=color).pack(anchor=tk.W)
            
            tk.Label(left_frame, text=desc,
                    font=("Segoe UI", 13),
                    bg=self.colors['card'],
                    fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=(8, 0))
            
            def select_diff(d=key):
                self.difficulty = d
                self.start_training()
            
            ModernButton(inner, "IZVĒLĒTIES", select_diff,
                        width=170, height=50,
                        bg_color=color,
                        hover_color=color).pack(side=tk.RIGHT, padx=10)
        
        back_frame = tk.Frame(main_container, bg=self.colors['bg'])
        back_frame.pack(pady=(30, 0))
        
        ModernButton(back_frame, "←  ATPAKAĻ", self.show_main_menu,
                    width=200, height=50,
                    bg_color=self.colors['card'],
                    hover_color=self.colors['bg']).pack()
    
    def start_training(self):
        """Treniņš ar MI"""
        self.is_training_mode = True
        self.is_ai_opponent = False
        self.training_points = 0
        self.training_problems_solved = 0
        self.generate_problem_variants()
        self.show_training_screen()
    
    def show_training_screen(self):
        """Treniņa ekrāns"""
        self.clear_window()
        self.root.geometry("1000x800")
        
        header = tk.Frame(self.root, bg=self.colors['card'], height=100)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_inner = tk.Frame(header, bg=self.colors['card'])
        header_inner.pack(expand=True, pady=20)
        
        tk.Label(header_inner, text="🎓 TRENIŅŠ AR MI",
                font=("Segoe UI", 20, "bold"),
                bg=self.colors['card'],
                fg=self.colors['accent']).pack(side=tk.LEFT, padx=30)
        
        self.points_label = tk.Label(header_inner, text=f"⭐ Punkti: {self.training_points}",
                                     font=("Segoe UI", 18, "bold"),
                                     bg=self.colors['card'],
                                     fg=self.colors['warning'])
        self.points_label.pack(side=tk.LEFT, padx=30)
        
        self.problems_label = tk.Label(header_inner, text=f"✓ Atrisināti: {self.training_problems_solved}",
                                       font=("Segoe UI", 18, "bold"),
                                       bg=self.colors['card'],
                                       fg=self.colors['success'])
        self.problems_label.pack(side=tk.LEFT, padx=30)
        
        self.training_container = tk.Frame(self.root, bg=self.colors['bg'])
        self.training_container.pack(expand=True, fill=tk.BOTH, padx=60, pady=30)
        
        self.show_new_training_problem()
    
    def show_new_training_problem(self):
        """Parāda jaunu treniņa problēmu"""
        for widget in self.training_container.winfo_children():
            widget.destroy()
        
        if self.current_variant_index >= len(self.problem_variants):
            self.generate_problem_variants()
        
        self.current_problem, self.correct_answer = self.problem_variants[self.current_variant_index]
        self.current_variant_index += 1
        self.hint_used = False
        
        problem_card = self.create_card(self.training_container)
        problem_card.pack(expand=True, fill=tk.BOTH)
        
        inner = tk.Frame(problem_card, bg=self.colors['card'])
        inner.pack(expand=True, padx=50, pady=40)
        
        tk.Label(inner, text="MATEMĀTIKAS UZDEVUMS",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['card'],
                fg=self.colors['accent']).pack(pady=(0, 20))
        
        problem_label = tk.Label(inner, text=self.current_problem,
                                font=("Segoe UI", 18, "bold"),
                                bg=self.colors['card'],
                                fg=self.colors['text'],
                                wraplength=700,
                                justify=tk.CENTER)
        problem_label.pack(pady=20)
        
        hint_frame = tk.Frame(inner, bg=self.colors['card'])
        hint_frame.pack(pady=15)
        
        self.hint_label = tk.Label(hint_frame, text="",
                                   font=("Segoe UI", 11, "italic"),
                                   bg=self.colors['card'],
                                   fg=self.colors['warning'],
                                   wraplength=650,
                                   justify=tk.LEFT)
        self.hint_label.pack(pady=(0, 10))
        
        ModernButton(hint_frame, "💡 PADOMS", self.show_hint,
                    width=140, height=40,
                    bg_color=self.colors['warning'],
                    hover_color="#E6C235").pack()
        
        tk.Frame(inner, height=2, bg=self.colors['bg']).pack(fill=tk.X, pady=20)
        
        answer_section = tk.Frame(inner, bg=self.colors['card'])
        answer_section.pack()
        
        tk.Label(answer_section, text="TAVA ATBILDE",
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack(pady=(0, 15))
        
        self.training_answer_entry = ModernEntry(answer_section, width=25)
        self.training_answer_entry.pack(pady=(0, 20))
        self.training_answer_entry.focus()
        
        button_frame = tk.Frame(inner, bg=self.colors['card'])
        button_frame.pack(pady=(20, 0))
        
        ModernButton(button_frame, "✓  PĀRBAUDĪT", self.check_training_answer,
                    width=200, height=55,
                    bg_color=self.colors['success'],
                    hover_color="#00B882").pack(side=tk.LEFT, padx=10)
        
        ModernButton(button_frame, "🏠  GALVENĀ IZVĒLNE", self.show_main_menu,
                    width=200, height=55,
                    bg_color=self.colors['danger'],
                    hover_color="#E85555").pack(side=tk.LEFT, padx=10)
        
        self.training_answer_entry.bind('<Return>', lambda e: self.check_training_answer())
    
    def show_hint(self):
        """Parāda padomu"""
        if self.hint_used:
            return
        
        self.hint_used = True
        hint_text = self.get_hint_for_problem()
        self.hint_label.config(text=f"💡 Padoms: {hint_text}")
    
    def get_hint_for_problem(self):
        """Ģenerē padomu problēmai"""
        if self.game_mode == "algebra":
            if self.difficulty == "easy":
                return "Izolē x, veicot matemātiskās darbības abās vienādojuma pusēs."
            elif self.difficulty == "medium":
                return "Izmanto kvadrātvienādojuma formulu: x = (-b ± √(b²-4ac)) / 2a"
            else:
                return "Logaritms pārvērš pakāpes par reizinājumiem. Izmanto log₂."
        elif self.game_mode == "geometry":
            if self.difficulty == "easy":
                return "Taisnstūra laukums = platums × garums"
            elif self.difficulty == "medium":
                return "Riņķa laukums = π × r². Izmanto π ≈ 3.14"
            else:
                return "Vienādsānu trijstūrī augstums sadala pamatu uz pusēm. Izmanto Pitagora teorēmu."
        elif self.game_mode == "combinatorics":
            if self.difficulty == "easy":
                return "n! (faktoriāls) = 1 × 2 × 3 × ... × n"
            elif self.difficulty == "medium":
                return "Kombinācijas: C(n,k) = n! / (k! × (n-k)!)"
            else:
                return "Grupēšanai izmanto faktoriālu dalījumu."
        else:
            if self.difficulty == "easy":
                return "Izmanto Eiklīda algoritmu: dalīt un atrast atlikumu, līdz atlikums = 0"
            elif self.difficulty == "medium":
                return "Pārbaudīt katru skaitli no 2 līdz n-1, vai tas ir pirmskaitlis."
            else:
                return "Saskaitīt visus ciparus skaitlī: summa = cipars₁ + cipars₂ + ..."
        
        return "Domā par problēmas struktūru un soli pa solim veic aprēķinus."
    
    def check_training_answer(self):
        """Pārbauda treniņa atbildi"""
        try:
            answer_text = self.training_answer_entry.get()
            if not answer_text:
                messagebox.showerror("Kļūda", "Lūdzu ievadi atbildi!")
                return
            user_answer = float(answer_text)
        except ValueError:
            messagebox.showerror("Kļūda", "Lūdzu ievadi skaitli!")
            return
        
        difference = abs(user_answer - self.correct_answer)
        is_correct = difference < 0.1 or (abs(self.correct_answer) > 0 and difference / abs(self.correct_answer) < 0.02)
        
        self.show_training_result(user_answer, is_correct)
    
    def show_training_result(self, user_answer, is_correct):
        """Parāda treniņa rezultātu"""
        result_window = tk.Toplevel(self.root)
        result_window.title("Rezultāts")
        result_window.geometry("600x700")
        result_window.configure(bg=self.colors['bg'])
        result_window.transient(self.root)
        result_window.grab_set()
        
        result_window.update_idletasks()
        x = (result_window.winfo_screenwidth() // 2) - (300)
        y = (result_window.winfo_screenheight() // 2) - (350)
        result_window.geometry(f"600x700+{x}+{y}")
        
        main_frame = tk.Frame(result_window, bg=self.colors['bg'])
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)
        
        result_card = self.create_card(main_frame)
        result_card.pack(expand=True, fill=tk.BOTH)
        
        inner = tk.Frame(result_card, bg=self.colors['card'])
        inner.pack(expand=True, padx=40, pady=30)
        
        if is_correct:
            result_icon = "🎉"
            result_text = "PAREIZI!"
            result_color = self.colors['success']
            points_earned = 10 if not self.hint_used else 5
            self.training_points += points_earned
            self.training_problems_solved += 1
            
            tk.Label(inner, text=result_icon,
                    font=("Segoe UI", 48),
                    bg=self.colors['card']).pack(pady=(0, 10))
            
            tk.Label(inner, text=result_text,
                    font=("Segoe UI", 28, "bold"),
                    bg=self.colors['card'],
                    fg=result_color).pack()
            
            tk.Label(inner, text=f"+ {points_earned} punkti!",
                    font=("Segoe UI", 18, "bold"),
                    bg=self.colors['card'],
                    fg=self.colors['warning']).pack(pady=(5, 10))
            
            if self.hint_used:
                tk.Label(inner, text="(Izmantots padoms: -5 punkti)",
                        font=("Segoe UI", 10, "italic"),
                        bg=self.colors['card'],
                        fg=self.colors['text_secondary']).pack()
        else:
            result_icon = "❌"
            result_text = "NEPAREIZI"
            result_color = self.colors['danger']
            
            tk.Label(inner, text=result_icon,
                    font=("Segoe UI", 48),
                    bg=self.colors['card']).pack(pady=(0, 10))
            
            tk.Label(inner, text=result_text,
                    font=("Segoe UI", 28, "bold"),
                    bg=self.colors['card'],
                    fg=result_color).pack(pady=(0, 20))
        
        tk.Frame(inner, height=2, bg=self.colors['bg']).pack(fill=tk.X, pady=20)
        
        tk.Label(inner, text="PAREIZĀ ATBILDE",
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack()
        
        tk.Label(inner, text=str(self.correct_answer),
                font=("Segoe UI", 32, "bold"),
                bg=self.colors['card'],
                fg=self.colors['accent']).pack(pady=(5, 20))
        
        tk.Label(inner, text=f"Tava atbilde: {user_answer}",
                font=("Segoe UI", 11),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack(pady=(0, 20))
        
        if not is_correct:
            tk.Frame(inner, height=2, bg=self.colors['bg']).pack(fill=tk.X, pady=15)
            
            tk.Label(inner, text="RISINĀŠANAS SOĻI",
                    font=("Segoe UI", 12, "bold"),
                    bg=self.colors['card'],
                    fg=self.colors['accent']).pack(pady=(0, 10))
            
            steps_text = self.get_solution_steps()
            
            steps_label = tk.Label(inner, text=steps_text,
                                  font=("Segoe UI", 10),
                                  bg=self.colors['card'],
                                  fg=self.colors['text'],
                                  wraplength=480,
                                  justify=tk.LEFT)
            steps_label.pack(pady=(0, 20))
        
        self.points_label.config(text=f"⭐ Punkti: {self.training_points}")
        self.problems_label.config(text=f"✓ Atrisināti: {self.training_problems_solved}")
        
        def continue_training():
            result_window.destroy()
            self.show_new_training_problem()
        
        button_frame = tk.Frame(inner, bg=self.colors['card'])
        button_frame.pack(pady=(10, 0))
        
        ModernButton(button_frame, "TURPINĀT", continue_training,
                    width=200, height=50,
                    bg_color=self.colors['accent'],
                    hover_color=self.colors['accent_hover']).pack()
    
    def get_solution_steps(self):
        """Ģenerē risināšanas soļus"""
        if self.game_mode == "algebra":
            if self.difficulty == "easy":
                return f"1. Sākotnējais vienādojums\n2. Atņem konstantu no abām pusēm\n3. Izdali ar koeficientu\n4. Atbilde: {self.correct_answer}"
            elif self.difficulty == "medium":
                return f"1. Atpazīsti kvadrātvienādojumu ax² + bx + c = 0\n2. Aprēķini diskriminantu: D = b² - 4ac\n3. Izmanto formulu: x = (-b ± √D) / 2a\n4. Izvēlies lielāko sakni\n5. Atbilde: {self.correct_answer}"
            else:
                return f"1. Pārvērsti vienādojumu logaritmiskā formā\n2. Izmanto log₂ īpašības\n3. Aprēķini rezultātu\n4. Atbilde: {self.correct_answer}"
        elif self.game_mode == "geometry":
            if self.difficulty == "easy":
                return f"1. Taisnstūra laukums = platums × garums\n2. Ievieto vērtības formulā\n3. Aprēķini reizinājumu\n4. Atbilde: {self.correct_answer} cm²"
            elif self.difficulty == "medium":
                return f"1. Riņķa laukuma formula: S = πr²\n2. Ievieto rādiusu: r\n3. Reizini ar π ≈ 3.14\n4. Noapaļo līdz veselam skaitlim\n5. Atbilde: {self.correct_answer} cm²"
            else:
                return f"1. Izmanto Hērona formulu vai augstuma formulu\n2. Aprēķini pusperimetru s\n3. Aprēķini laukumu\n4. Atbilde: {self.correct_answer}"
        elif self.game_mode == "combinatorics":
            if self.difficulty == "easy":
                return f"1. n! = 1 × 2 × 3 × ... × n\n2. Aprēķini faktoriālu\n3. Atbilde: {self.correct_answer}"
            elif self.difficulty == "medium":
                return f"1. Kombināciju formula: C(n,k) = n! / (k! × (n-k)!)\n2. Aprēķini faktoriālus\n3. Veic dalīšanu\n4. Atbilde: {self.correct_answer}"
            else:
                return f"1. Izmanto faktoriālu īpašības\n2. Sadali grupās\n3. Aprēķini iespējas\n4. Atbilde: {self.correct_answer}"
        else:
            if self.difficulty == "easy":
                return f"1. Izmanto Eiklīda algoritmu\n2. Atkārtoti dali un ņem atlikumu\n3. Turpini, līdz atlikums = 0\n4. Atbilde: {self.correct_answer}"
            elif self.difficulty == "medium":
                return f"1. Pārbaudi katru skaitli no 2 līdz n-1\n2. Skaitlis ir pirmskaitlis, ja tas dalās tikai ar 1 un sevi\n3. Saskaitīt pirmskaitļus\n4. Atbilde: {self.correct_answer}"
            else:
                return f"1. Sadalīt skaitli cipāros\n2. Saskaitīt visus ciparus\n3. Atbilde: {self.correct_answer}"
    
    def search_opponent(self):
        """Meklē pretinieku"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        self.create_gradient_header("MEKLĒ PRETINIEKU")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True)
        
        search_card = self.create_card(main_container, width=500, height=300)
        search_card.pack()
        search_card.pack_propagate(False)
        
        inner = tk.Frame(search_card, bg=self.colors['card'])
        inner.pack(expand=True)
        
        search_label = tk.Label(inner, text="🔍 MEKLĒ SPĒLĒTĀJU", 
                               font=("Segoe UI", 24, "bold"),
                               bg=self.colors['card'], 
                               fg=self.colors['accent'])
        search_label.pack(pady=20)
        
        progress_frame = tk.Frame(inner, bg=self.colors['card'])
        progress_frame.pack(pady=30)
        
        dots = ["●", "●●", "●●●", "●●●●"]
        counter = [0]
        
        dots_label = tk.Label(progress_frame, text="●",
                             font=("Segoe UI", 20),
                             bg=self.colors['card'],
                             fg=self.colors['accent'])
        dots_label.pack()
        
        status_label = tk.Label(inner, text="Gatavs spēlei pret MI...",
                               font=("Segoe UI", 12),
                               bg=self.colors['card'],
                               fg=self.colors['text_secondary'])
        status_label.pack()
        
        def animate():
            counter[0] += 1
            dots_label.config(text=dots[counter[0] % 4])
            
            if counter[0] < 30:
                self.root.after(100, animate)
            else:
                self.is_ai_opponent = True
                self.is_training_mode = False
                self.start_game()
        
        animate()
    
    def generate_problem_variants(self):
        """Ģenerē 3-5 uzdevumu variantus"""
        self.problem_variants = []
        num_variants = random.randint(3, 5)
        
        for _ in range(num_variants):
            problem, answer = self.generate_single_problem()
            self.problem_variants.append((problem, answer))
        
        self.current_variant_index = 0
    
    def generate_single_problem(self):
        """Ģenerē vienu uzdevumu atkarībā no grūtības"""
        if self.difficulty == "easy":
            return self.generate_easy_problem()
        elif self.difficulty == "medium":
            return self.generate_medium_problem()
        else:
            return self.generate_hard_problem()
    
    def generate_easy_problem(self):
        """Vienkārši uzdevumi"""
        if self.game_mode == "algebra":
            a, b = random.randint(1, 20), random.randint(1, 20)
            c = a * random.randint(1, 10) + b
            problem = f"Atrisini vienādojumu: {a}x + {b} = {c}"
            answer = (c - b) / a
        elif self.game_mode == "geometry":
            a, b = random.randint(3, 15), random.randint(3, 15)
            problem = f"Taisnstūra platums ir {a} cm, garums {b} cm. Aprēķini laukumu (cm²)."
            answer = a * b
        elif self.game_mode == "combinatorics":
            n = random.randint(3, 6)
            problem = f"Cik veidos var sakārtot {n} cilvēkus rindā?"
            answer = 1
            for i in range(1, n + 1):
                answer *= i
        else:
            a, b = random.randint(10, 50), random.randint(10, 50)
            problem = f"Atrod lielāko kopīgo dalītāju skaitļiem {a} un {b}."
            answer = self.gcd(a, b)
        
        return problem, answer
    
    def generate_medium_problem(self):
        """Vidēji uzdevumi"""
        if self.game_mode == "algebra":
            a, b, c = random.randint(1, 10), random.randint(-20, 20), random.randint(-50, 50)
            problem = f"Atrisini kvadrātvienādojumu: {a}x² + {b}x + {c} = 0. Atbilde - lielākā sakne (noapaļo līdz 2 zīmēm)."
            d = b**2 - 4*a*c
            if d >= 0:
                answer = round((-b + d**0.5) / (2*a), 2)
            else:
                answer = 0
        elif self.game_mode == "geometry":
            r = random.randint(5, 20)
            problem = f"Aprēķini riņķa laukumu, ja rādiuss ir {r} cm. (π ≈ 3.14, noapaļo līdz veselam skaitlim)"
            answer = round(3.14 * r * r)
        elif self.game_mode == "combinatorics":
            n, k = random.randint(5, 10), random.randint(2, 4)
            problem = f"Cik veidos var izvēlēties {k} priekšmetus no {n}?"
            answer = self.combinations(n, k)
        else:
            n = random.randint(50, 200)
            problem = f"Cik pirmskaitļi ir mazāki par {n}?"
            answer = len([x for x in range(2, n) if self.is_prime(x)])
        
        return problem, answer
    
    def generate_hard_problem(self):
        """Grūti uzdevumi"""
        if self.game_mode == "algebra":
            a = random.randint(2, 8)
            b = random.randint(10, 50)
            problem = f"Ja 2^x = {a**2}, tad x = ? (noapaļo līdz 2 zīmēm)"
            import math
            answer = round(math.log2(a**2), 2)
        elif self.game_mode == "geometry":
            a = random.randint(5, 12)
            problem = f"Trijstūrim ar malām {a}, {a}, un {a} aprēķini augstumu. (noapaļo līdz 2 zīmēm)"
            s = (3*a) / 2
            import math
            area = math.sqrt(s * (s-a) * (s-a) * (s-a))
            answer = round(2 * area / a, 2)
        elif self.game_mode == "combinatorics":
            n = random.randint(6, 10)
            problem = f"Cik veidos var sadalīt {n} dažādas bumbas {n//2} grupās pa 2?"
            answer = 1
            for i in range(n, 0, -2):
                answer *= i
            answer = answer // (2 ** (n//2))
        else:
            n = random.randint(100, 500)
            problem = f"Aprēķini ciparu summu skaitlim {n}."
            answer = sum(int(d) for d in str(n))
        
        return problem, answer
    
    def gcd(self, a, b):
        while b:
            a, b = b, a % b
        return a
    
    def combinations(self, n, k):
        if k > n:
            return 0
        result = 1
        for i in range(k):
            result *= (n - i)
            result //= (i + 1)
        return result
    
    def is_prime(self, n):
        if n < 2:
            return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0:
                return False
        return True
    
    def start_game(self):
        """Sāk spēli"""
        self.player1_hp = 100
        self.player2_hp = 100
        self.player1_submitted = False
        self.player2_submitted = False
        self.generate_problem_variants()
        self.show_game_screen()
    
    def show_game_screen(self):
        """Spēles ekrāns"""
        self.clear_window()
        self.root.geometry("1000x750")
        
        hp_header = tk.Frame(self.root, bg=self.colors['card'], height=140)
        hp_header.pack(fill=tk.X)
        hp_header.pack_propagate(False)
        
        hp_container = tk.Frame(hp_header, bg=self.colors['card'])
        hp_container.pack(expand=True, fill=tk.BOTH, padx=50, pady=25)
        
        p1_card = tk.Frame(hp_container, bg=self.colors['bg'], width=380, height=90)
        p1_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        p1_card.pack_propagate(False)
        
        p1_inner = tk.Frame(p1_card, bg=self.colors['bg'])
        p1_inner.pack(expand=True, padx=20)
        
        tk.Label(p1_inner, text=f"👤 {self.current_user}",
                font=("Segoe UI", 14, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']).pack()
        
        self.p1_hp_label = tk.Label(p1_inner, text=f"{self.player1_hp}",
                                    font=("Segoe UI", 32, "bold"),
                                    bg=self.colors['bg'],
                                    fg=self.colors['hp_player'])
        self.p1_hp_label.pack()
        
        tk.Label(p1_inner, text="HP",
                font=("Segoe UI", 10, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text_secondary']).pack()
        
        vs_frame = tk.Frame(hp_container, bg=self.colors['card'], width=80)
        vs_frame.pack(side=tk.LEFT)
        
        tk.Label(vs_frame, text="⚔",
                font=("Segoe UI", 36),
                bg=self.colors['card'],
                fg=self.colors['accent']).pack(expand=True)
        
        p2_card = tk.Frame(hp_container, bg=self.colors['bg'], width=380, height=90)
        p2_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        p2_card.pack_propagate(False)
        
        p2_inner = tk.Frame(p2_card, bg=self.colors['bg'])
        p2_inner.pack(expand=True, padx=20)
        
        opponent_name = "🤖 MI PRETINIEKS"
        tk.Label(p2_inner, text=opponent_name,
                font=("Segoe UI", 14, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']).pack()
        
        self.p2_hp_label = tk.Label(p2_inner, text=f"{self.player2_hp}",
                                    font=("Segoe UI", 32, "bold"),
                                    bg=self.colors['bg'],
                                    fg=self.colors['hp_opponent'])
        self.p2_hp_label.pack()
        
        tk.Label(p2_inner, text="HP",
                font=("Segoe UI", 10, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text_secondary']).pack()
        
        self.game_container = tk.Frame(self.root, bg=self.colors['bg'])
        self.game_container.pack(expand=True, fill=tk.BOTH, padx=60, pady=30)
        
        self.show_new_problem()
    
    def show_new_problem(self):
        """Parāda jaunu problēmu"""
        for widget in self.game_container.winfo_children():
            widget.destroy()
        
        self.player1_submitted = False
        self.player2_submitted = False
        self.timer_running = False
        
        if self.current_variant_index >= len(self.problem_variants):
            self.generate_problem_variants()
        
        self.current_problem, self.correct_answer = self.problem_variants[self.current_variant_index]
        self.current_variant_index += 1
        
        problem_card = self.create_card(self.game_container)
        problem_card.pack(expand=True, fill=tk.BOTH)
        
        inner = tk.Frame(problem_card, bg=self.colors['card'])
        inner.pack(expand=True, padx=50, pady=40)
        
        tk.Label(inner, text="MATEMĀTIKAS UZDEVUMS",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['card'],
                fg=self.colors['accent']).pack(pady=(0, 20))
        
        problem_label = tk.Label(inner, text=self.current_problem,
                                font=("Segoe UI", 18, "bold"),
                                bg=self.colors['card'],
                                fg=self.colors['text'],
                                wraplength=700,
                                justify=tk.CENTER)
        problem_label.pack(pady=20)
        
        tk.Frame(inner, height=2, bg=self.colors['bg']).pack(fill=tk.X, pady=30)
        
        answer_section = tk.Frame(inner, bg=self.colors['card'])
        answer_section.pack()
        
        tk.Label(answer_section, text="TAVA ATBILDE",
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack(pady=(0, 15))
        
        self.answer_entry = ModernEntry(answer_section, width=25)
        self.answer_entry.pack(pady=(0, 20))
        self.answer_entry.focus()
        
        self.timer_label = tk.Label(answer_section, text="",
                                    font=("Segoe UI", 14, "bold"),
                                    bg=self.colors['card'],
                                    fg=self.colors['warning'])
        self.timer_label.pack(pady=10)
        
        button_frame = tk.Frame(inner, bg=self.colors['card'])
        button_frame.pack(pady=(20, 0))
        
        ModernButton(button_frame, "✓  IESNIEGT", self.submit_answer,
                    width=200, height=55,
                    bg_color=self.colors['success'],
                    hover_color="#00B882").pack(side=tk.LEFT, padx=10)
        
        ModernButton(button_frame, "🚪  PAMEST", self.quit_game,
                    width=200, height=55,
                    bg_color=self.colors['danger'],
                    hover_color="#E85555").pack(side=tk.LEFT, padx=10)
        
        self.answer_entry.bind('<Return>', lambda e: self.submit_answer())
    
    def submit_answer(self):
        """Iesniedz atbildi"""
        if self.player1_submitted:
            return
        
        try:
            answer_text = self.answer_entry.get()
            if not answer_text:
                messagebox.showerror("Kļūda", "Lūdzu ievadi atbildi!")
                return
            self.player1_answer = float(answer_text)
        except ValueError:
            messagebox.showerror("Kļūda", "Lūdzu ievadi skaitli!")
            return
        
        self.player1_submitted = True
        self.answer_entry.entry.config(state='disabled')
        
        if not self.player2_submitted:
            self.timer_seconds = 10
            self.timer_running = True
            self.update_timer()
        else:
            self.evaluate_round()
    
    def update_timer(self):
        """Atjauno taimeri"""
        if self.timer_running and self.timer_seconds > 0:
            self.timer_label.config(text=f"⏱ Pretinieka laiks: {self.timer_seconds}s")
            self.timer_seconds -= 1
            self.root.after(1000, self.update_timer)
        elif self.timer_running:
            self.timer_running = False
            if not self.player2_submitted:
                self.generate_ai_answer()
                self.player2_submitted = True
            self.evaluate_round()
    
    def generate_ai_answer(self):
        """Ģenerē MI atbildi ar 70% precizitāti"""
        if random.random() < 0.70:
            self.player2_answer = self.correct_answer + random.uniform(-0.5, 0.5)
        else:
            error = abs(self.correct_answer) * random.uniform(0.15, 0.4) * random.choice([-1, 1])
            self.player2_answer = self.correct_answer + error
    
    def evaluate_round(self):
        """Izvērtē raunda rezultātus"""
        p1_diff = abs(self.player1_answer - self.correct_answer)
        p2_diff = abs(self.player2_answer - self.correct_answer)
        
        result_window = tk.Toplevel(self.root)
        result_window.title("Raunda rezultāts")
        result_window.geometry("550x650")
        result_window.configure(bg=self.colors['bg'])
        result_window.transient(self.root)
        result_window.grab_set()
        
        result_window.update_idletasks()
        x = (result_window.winfo_screenwidth() // 2) - (275)
        y = (result_window.winfo_screenheight() // 2) - (325)
        result_window.geometry(f"550x650+{x}+{y}")
        
        main_frame = tk.Frame(result_window, bg=self.colors['bg'])
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)
        
        result_card = self.create_card(main_frame)
        result_card.pack(expand=True, fill=tk.BOTH)
        
        inner = tk.Frame(result_card, bg=self.colors['card'])
        inner.pack(expand=True, padx=40, pady=30)
        
        damage = 10
        
        if p1_diff < p2_diff:
            result_icon = "🎉"
            result_text = "UZVARA!"
            result_color = self.colors['success']
            self.player2_hp -= damage
            damage_text = f"Pretinieks zaudē {damage} HP"
        elif p2_diff < p1_diff:
            result_icon = "💔"
            result_text = "ZAUDĒJUMS"
            result_color = self.colors['danger']
            self.player1_hp -= damage
            damage_text = f"Tu zaudē {damage} HP"
        else:
            result_icon = "🤝"
            result_text = "NEIZŠĶIRTS"
            result_color = self.colors['warning']
            damage_text = "Neviens nezaudē HP"
        
        tk.Label(inner, text=result_icon,
                font=("Segoe UI", 48),
                bg=self.colors['card']).pack(pady=(0, 10))
        
        tk.Label(inner, text=result_text,
                font=("Segoe UI", 28, "bold"),
                bg=self.colors['card'],
                fg=result_color).pack()
        
        tk.Label(inner, text=damage_text,
                font=("Segoe UI", 14, "bold"),
                bg=self.colors['card'],
                fg=result_color).pack(pady=(5, 20))
        
        tk.Frame(inner, height=2, bg=self.colors['bg']).pack(fill=tk.X, pady=20)
        
        tk.Label(inner, text="PAREIZĀ ATBILDE",
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack()
        
        tk.Label(inner, text=str(self.correct_answer),
                font=("Segoe UI", 32, "bold"),
                bg=self.colors['card'],
                fg=self.colors['accent']).pack(pady=(5, 20))
        
        answers_frame = tk.Frame(inner, bg=self.colors['card'])
        answers_frame.pack(fill=tk.X)
        
        tk.Label(answers_frame, text=f"Tava atbilde: {self.player1_answer}",
                font=("Segoe UI", 11),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack(pady=(0, 5))
        
        tk.Label(answers_frame, text=f"Pretinieka atbilde: {self.player2_answer:.2f}",
                font=("Segoe UI", 11),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack()
        
        self.p1_hp_label.config(text=f"{max(0, self.player1_hp)}")
        self.p2_hp_label.config(text=f"{max(0, self.player2_hp)}")
        
        def continue_game():
            result_window.destroy()
            if self.player1_hp <= 0 or self.player2_hp <= 0:
                self.end_game()
            else:
                self.show_new_problem()
        
        button_frame = tk.Frame(inner, bg=self.colors['card'])
        button_frame.pack(pady=(25, 0))
        
        ModernButton(button_frame, "TURPINĀT", continue_game,
                    width=200, height=50,
                    bg_color=self.colors['accent'],
                    hover_color=self.colors['accent_hover']).pack()
        
        result_window.after(10000, continue_game)
    
    def end_game(self):
        """Beidz spēli"""
        won = self.player1_hp > 0
        
        user_data = self.users_data[self.current_user]
        old_rating = user_data['rating']
        user_data['games_played'] += 1
        
        if won:
            user_data['wins'] += 1
            rating_change = random.randint(15, 30)
            user_data['rating'] += rating_change
        else:
            rating_change = -random.randint(10, 20)
            user_data['rating'] = max(100, user_data['rating'] + rating_change)
        
        self.save_users()
        
        self.clear_window()
        self.root.geometry("1000x750")
        
        if won:
            self.create_gradient_header("🏆 UZVARA!", "Tu uzvarēji spēli!")
        else:
            self.create_gradient_header("😔 ZAUDĒJUMS", "Nākamreiz veiksies labāk!")
        
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(expand=True, fill=tk.BOTH, padx=80, pady=20)
        
        stats_card = self.create_card(main_container, width=700, height=320)
        stats_card.pack(expand=True)
        stats_card.pack_propagate(False)
        
        inner = tk.Frame(stats_card, bg=self.colors['card'])
        inner.pack(expand=True, padx=50, pady=40)
        
        change_color = self.colors['success'] if rating_change > 0 else self.colors['danger']
        change_symbol = "+" if rating_change > 0 else ""
        
        tk.Label(inner, text="REITINGA IZMAIŅA",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['card'],
                fg=self.colors['text_secondary']).pack()
        
        tk.Label(inner, text=f"{change_symbol}{rating_change}",
                font=("Segoe UI", 48, "bold"),
                bg=self.colors['card'],
                fg=change_color).pack(pady=(5, 20))
        
        stats_grid = tk.Frame(inner, bg=self.colors['card'])
        stats_grid.pack(fill=tk.X, pady=20)
        
        rating_frame = tk.Frame(stats_grid, bg=self.colors['bg'], width=200, height=80)
        rating_frame.pack(side=tk.LEFT, padx=10)
        rating_frame.pack_propagate(False)
        
        tk.Label(rating_frame, text="JAUNS REITINGS",
                font=("Segoe UI", 9, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text_secondary']).pack(pady=(10, 5))
        tk.Label(rating_frame, text=str(user_data['rating']),
                font=("Segoe UI", 24, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['accent']).pack()
        
        games_frame = tk.Frame(stats_grid, bg=self.colors['bg'], width=200, height=80)
        games_frame.pack(side=tk.LEFT, padx=10)
        games_frame.pack_propagate(False)
        
        tk.Label(games_frame, text="KOPĀ SPĒLES",
                font=("Segoe UI", 9, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text_secondary']).pack(pady=(10, 5))
        tk.Label(games_frame, text=str(user_data['games_played']),
                font=("Segoe UI", 24, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['success']).pack()
        
        wins_frame = tk.Frame(stats_grid, bg=self.colors['bg'], width=200, height=80)
        wins_frame.pack(side=tk.LEFT, padx=10)
        wins_frame.pack_propagate(False)
        
        tk.Label(wins_frame, text="UZVARAS",
                font=("Segoe UI", 9, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text_secondary']).pack(pady=(10, 5))
        tk.Label(wins_frame, text=str(user_data['wins']),
                font=("Segoe UI", 24, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['warning']).pack()
        
        button_frame = tk.Frame(main_container, bg=self.colors['bg'])
        button_frame.pack(pady=30)
        
        ModernButton(button_frame, "🔄  SPĒLĒT VĒLREIZ", self.show_difficulty_selection,
                    width=220, height=55,
                    bg_color=self.colors['success'],
                    hover_color="#00B882").pack(side=tk.LEFT, padx=10)
        
        ModernButton(button_frame, "🏠  GALVENĀ IZVĒLNE", self.show_main_menu,
                    width=220, height=55,
                    bg_color=self.colors['accent'],
                    hover_color=self.colors['accent_hover']).pack(side=tk.LEFT, padx=10)
    
    def quit_game(self):
        """Pamet spēli"""
        if messagebox.askyesno("Pamest spēli", 
                              "Vai tiešām vēlies pamest spēli?\nTā tiks ieskaitīta kā zaudējums."):
            self.player1_hp = 0
            self.end_game()

if __name__ == "__main__":
    root = tk.Tk()
    game = MathGuesserGame(root)
    root.mainloop()