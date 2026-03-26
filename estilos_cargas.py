"""
estilos_cargas.py
Tema verde agrícola corporativo
"""

from tkinter import ttk

def aplicar_tema_oscuro(root):
    """Aplicar tema verde agrícola"""
    BG_DARK   = "#f0f5f0"   # fondo blanco verdoso
    BG_MEDIUM = "#dceede"   # verde muy claro
    BG_LIGHT  = "#b8d9bc"   # verde claro medio
    FG_TEXT   = "#1a3320"   # texto verde oscuro
    ACCENT    = "#2e7d32"   # verde oscuro corporativo
    FG_DIM    = "#5a7a5e"   # verde gris suave

    root.configure(bg=BG_DARK)

    style = ttk.Style()
    style.theme_use('clam')

    style.configure('TFrame', background=BG_DARK)
    style.configure('TLabelframe', background=BG_DARK, foreground=FG_TEXT, borderwidth=1)
    style.configure('TLabelframe.Label', background=BG_DARK, foreground=ACCENT,
                   font=('Arial', 10, 'bold'))

    style.configure('TLabel', background=BG_DARK, foreground=FG_TEXT)

    style.configure('TButton', background=BG_LIGHT, foreground=FG_TEXT,
                   borderwidth=1, focuscolor='none', padding=[10, 5])
    style.map('TButton',
              background=[('active', ACCENT)],
              foreground=[('active', '#ffffff')])

    style.configure('TEntry', fieldbackground='#ffffff', foreground=FG_TEXT,
                   borderwidth=1, insertcolor=FG_TEXT)

    style.configure('TCombobox', fieldbackground='#ffffff', foreground=FG_TEXT,
                   background=BG_LIGHT, borderwidth=1, arrowcolor=FG_TEXT)

    style.configure('Treeview', background='#ffffff', foreground=FG_TEXT,
                   fieldbackground='#ffffff', borderwidth=0)
    style.configure('Treeview.Heading', background=BG_MEDIUM, foreground=ACCENT,
                   borderwidth=1, font=('Arial', 9, 'bold'))
    style.map('Treeview',
              background=[('selected', ACCENT)],
              foreground=[('selected', '#ffffff')])

    style.configure('TCheckbutton', background=BG_DARK, foreground=FG_TEXT)
    style.map('TCheckbutton', background=[('active', BG_DARK)])

    style.configure('Horizontal.TProgressbar', background=ACCENT,
                   troughcolor=BG_LIGHT, borderwidth=0)
