"""
main_cargas.py
Interfaz principal - Sistema de Registro de Cargas
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import os
import sys

from database_cargas import DatabaseCargas
from logica_cargas import LogicaCargas
from estilos_cargas import aplicar_tema_oscuro

# ──────────────────────────────────────────────────────────────────────────────
# COLORES (mismo esquema que estilos_cargas.py)
# ──────────────────────────────────────────────────────────────────────────────
BG_DARK   = "#f0f5f0"
BG_MEDIUM = "#dceede"
BG_LIGHT  = "#b8d9bc"
FG_TEXT   = "#1a3320"
ACCENT    = "#2e7d32"
FG_DIM    = "#5a7a5e"


# ══════════════════════════════════════════════════════════════════════════════
# VENTANA PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════
class AppCargas(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Registro de Cargas")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=BG_DARK)

        aplicar_tema_oscuro(self)

        self.db     = DatabaseCargas()
        self.logica = LogicaCargas(self.db)

        # Contenedor de páginas
        self.container = tk.Frame(self, bg=BG_DARK)
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for PageClass in (PaginaPrincipal, PaginaClientes, PaginaRegistroCarga, PaginaHistorialCliente):
            frame = PageClass(self.container, self)
            self.frames[PageClass.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.mostrar_pagina("PaginaPrincipal")

        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

    def mostrar_pagina(self, nombre, **kwargs):
        frame = self.frames[nombre]
        if hasattr(frame, 'al_mostrar'):
            frame.al_mostrar(**kwargs)
        frame.tkraise()

    def _al_cerrar(self):
        self.db.cerrar()
        self.destroy()


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA 1 – PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════
class PaginaPrincipal(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG_DARK)
        self.app = app
        self._construir()

    def _construir(self):
        # ── Título ──
        tk.Label(self, text="🚛  Sistema de Registro de Cargas",
                 font=("Arial", 22, "bold"), bg=BG_DARK, fg=ACCENT).pack(pady=(40, 6))
        tk.Label(self, text="Seleccione una opción para continuar",
                 font=("Arial", 11), bg=BG_DARK, fg=FG_DIM).pack(pady=(0, 30))

        btn_frame = tk.Frame(self, bg=BG_DARK)
        btn_frame.pack()

        # Botón: Nuevo cliente
        self._boton_grande(btn_frame, "➕  Registrar Nuevo Cliente",
                           "Agregar una empresa y comenzar\nsu registro de cargas",
                           self._nuevo_cliente).grid(row=0, column=0, padx=30)

        # Botón: Ver clientes
        self._boton_grande(btn_frame, "📋  Ver Clientes",
                           "Buscar clientes existentes\ny gestionar sus cargas",
                           self._ver_clientes).grid(row=0, column=1, padx=30)

        # ── Banner propaganda ZCoder ──
        banner = tk.Frame(self, bg=BG_MEDIUM,
                          highlightbackground=ACCENT, highlightthickness=1)
        banner.pack(pady=(45, 0), ipadx=30, ipady=12)

        tk.Label(banner, text="⚡  ¿Necesitas un programa personalizado para tu negocio?",
                 font=("Arial", 10, "bold"), bg=BG_MEDIUM, fg=FG_TEXT).pack()
        tk.Label(banner, text="Contáctanos y te cotizamos sin compromiso",
                 font=("Arial", 9), bg=BG_MEDIUM, fg=FG_DIM).pack(pady=(2, 6))

        contacto = tk.Frame(banner, bg=BG_MEDIUM)
        contacto.pack()
        tk.Label(contacto, text="⚡ ZCoder", font=("Arial", 11, "bold"),
                 bg=BG_MEDIUM, fg=ACCENT).pack(side="left", padx=(0, 20))
        tk.Label(contacto, text="📱 +56 9 5678 1928",
                 font=("Arial", 11, "bold"), bg=BG_MEDIUM, fg=FG_TEXT).pack(side="left")
        tk.Label(contacto, text="  •  WhatsApp / Llamadas",
                 font=("Arial", 9), bg=BG_MEDIUM, fg=FG_DIM).pack(side="left")

    def _boton_grande(self, parent, titulo, descripcion, comando):
        COLOR_BASE  = BG_MEDIUM
        COLOR_HOVER = "#b8d9bc"

        frame = tk.Frame(parent, bg=COLOR_BASE, relief="flat", bd=0,
                         highlightbackground=ACCENT, highlightthickness=1)

        lbl_titulo = tk.Label(frame, text=titulo, font=("Arial", 13, "bold"),
                              bg=COLOR_BASE, fg=FG_TEXT, pady=8)
        lbl_titulo.pack(padx=30)

        lbl_desc = tk.Label(frame, text=descripcion, font=("Arial", 9),
                            bg=COLOR_BASE, fg=FG_DIM, justify="center")
        lbl_desc.pack(padx=30, pady=(0, 10))

        btn = tk.Button(frame, text="Seleccionar", command=comando,
                        bg=ACCENT, fg="white", font=("Arial", 10, "bold"),
                        relief="flat", cursor="hand2", padx=20, pady=6,
                        activebackground="#e05520", activeforeground="white")
        btn.pack(pady=(5, 15))

        # Hover controlado widget por widget (el botón naranja NO cambia)
        def _enter(e):
            frame.config(bg=COLOR_HOVER)
            lbl_titulo.config(bg=COLOR_HOVER)
            lbl_desc.config(bg=COLOR_HOVER)
        def _leave(e):
            frame.config(bg=COLOR_BASE)
            lbl_titulo.config(bg=COLOR_BASE)
            lbl_desc.config(bg=COLOR_BASE)

        for w in [frame, lbl_titulo, lbl_desc]:
            w.bind("<Enter>", _enter)
            w.bind("<Leave>", _leave)

        return frame

    def _nuevo_cliente(self):
        self.app.mostrar_pagina("PaginaClientes", modo="nuevo")

    def _ver_clientes(self):
        self.app.mostrar_pagina("PaginaClientes", modo="ver")


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA 2 – GESTIÓN DE CLIENTES
# ══════════════════════════════════════════════════════════════════════════════
class PaginaClientes(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG_DARK)
        self.app  = app
        self.modo = "ver"
        self._construir()

    def al_mostrar(self, modo="ver", **kwargs):
        self.modo = modo
        self._actualizar_lista()
        if modo == "nuevo":
            self._limpiar_form()
            self.entry_nombre.focus()

    def _construir(self):
        # ── Header ──
        header = tk.Frame(self, bg=BG_MEDIUM, pady=10)
        header.pack(fill="x")

        tk.Button(header, text="← Volver", command=lambda: self.app.mostrar_pagina("PaginaPrincipal"),
                  bg=BG_LIGHT, fg=FG_TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=4).pack(side="left", padx=15)

        tk.Label(header, text="Gestión de Clientes", font=("Arial", 15, "bold"),
                 bg=BG_MEDIUM, fg=ACCENT).pack(side="left", padx=20)

        # ── Cuerpo principal ──
        body = tk.Frame(self, bg=BG_DARK)
        body.pack(fill="both", expand=True, padx=20, pady=15)

        # Panel izquierdo – formulario nuevo/editar cliente
        self._cliente_editando_id = None
        left = ttk.LabelFrame(body, text="Datos del Cliente")
        left.pack(side="left", fill="y", padx=(0, 10), ipadx=10, ipady=10)

        tk.Label(left, text="Nombre / Empresa:").grid(row=0, column=0, sticky="w", pady=5, padx=10)
        self.entry_nombre = ttk.Entry(left, width=28)
        self.entry_nombre.grid(row=0, column=1, pady=5, padx=10)

        tk.Label(left, text="RUT:").grid(row=1, column=0, sticky="w", pady=5, padx=10)
        self.entry_rut = ttk.Entry(left, width=28)
        self.entry_rut.grid(row=1, column=1, pady=5, padx=10)

        self.lbl_modo_form = tk.Label(left, text="➕ Modo: Nuevo cliente",
                                      bg=BG_DARK, fg=ACCENT, font=("Arial", 8, "italic"))
        self.lbl_modo_form.grid(row=2, column=0, columnspan=2, pady=(6, 0))

        btn_form = tk.Frame(left, bg=BG_DARK)
        btn_form.grid(row=3, column=0, columnspan=2, pady=10)
        self.btn_guardar_cliente = tk.Button(btn_form, text="💾 Guardar",
                  command=self._guardar_cliente,
                  bg=ACCENT, fg="white", font=("Arial", 9, "bold"),
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  activebackground="#1b5e20", activeforeground="white")
        self.btn_guardar_cliente.pack(side="left", padx=4)
        ttk.Button(btn_form, text="✖ Cancelar",
                   command=self._cancelar_edicion_cliente).pack(side="left", padx=4)

        self.lbl_estado = tk.Label(left, text="", bg=BG_DARK, fg=ACCENT,
                                   wraplength=260, font=("Arial", 8))
        self.lbl_estado.grid(row=4, column=0, columnspan=2, pady=4)

        # Botones sobre tabla
        tk.Frame(left, bg=BG_LIGHT, height=1).grid(row=5, column=0, columnspan=2, sticky="ew", pady=8)
        tk.Label(left, text="Acciones sobre cliente seleccionado:",
                 bg=BG_DARK, fg=FG_DIM, font=("Arial", 8)).grid(row=6, column=0, columnspan=2)

        btn_acc = tk.Frame(left, bg=BG_DARK)
        btn_acc.grid(row=7, column=0, columnspan=2, pady=6)
        ttk.Button(btn_acc, text="✏ Editar Cliente",
                   command=self._cargar_cliente_edicion).pack(fill="x", pady=3)
        tk.Button(btn_acc, text="🗑 Eliminar Cliente",
                  command=self._eliminar_cliente,
                  bg="#8b1a1a", fg="white", font=("Arial", 9, "bold"),
                  relief="flat", cursor="hand2", padx=10, pady=4,
                  activebackground="#cc2222", activeforeground="white").pack(fill="x", pady=3)

        # Panel derecho – lista de clientes
        right = ttk.LabelFrame(body, text="Clientes Registrados")
        right.pack(side="left", fill="both", expand=True)

        # Búsqueda
        busq_frame = tk.Frame(right, bg=BG_DARK)
        busq_frame.pack(fill="x", padx=10, pady=(8, 0))
        tk.Label(busq_frame, text="🔍 Buscar:", bg=BG_DARK, fg=FG_TEXT).pack(side="left")
        self.entry_busqueda = ttk.Entry(busq_frame, width=30)
        self.entry_busqueda.pack(side="left", padx=8)
        self.entry_busqueda.bind("<KeyRelease>", lambda e: self._buscar())
        ttk.Button(busq_frame, text="Limpiar", command=self._limpiar_busqueda).pack(side="left")

        # Tabla
        cols = ("ID", "Nombre / Empresa", "RUT")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", height=18)
        for c, w in zip(cols, (60, 300, 160)):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=8)
        self.tree.bind("<Double-1>", self._abrir_cliente)

        scroll = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        # Botones bajo la tabla
        btn_row = tk.Frame(right, bg=BG_DARK)
        btn_row.pack(pady=5)
        ttk.Button(btn_row, text="Ver Historial / Registrar Carga",
                   command=self._abrir_cliente_btn).pack(side="left", padx=5)

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _guardar_cliente(self):
        nombre = self.entry_nombre.get().strip()
        rut    = self.entry_rut.get().strip()
        if not nombre or not rut:
            self.lbl_estado.config(text="⚠ Complete nombre y RUT", fg="#ff4444")
            return
        if self._cliente_editando_id:
            ok, msg = self.app.logica.editar_cliente(self._cliente_editando_id, nombre, rut)
        else:
            ok, msg, _ = self.app.logica.agregar_cliente(nombre, rut)
        self.lbl_estado.config(text=("✔ " if ok else "✘ ") + msg, fg=ACCENT if ok else "#ff4444")
        if ok:
            self._cancelar_edicion_cliente()
            self._actualizar_lista()

    def _limpiar_form(self):
        self.entry_nombre.delete(0, tk.END)
        self.entry_rut.delete(0, tk.END)
        self.lbl_estado.config(text="")

    def _actualizar_lista(self, clientes=None):
        self.tree.delete(*self.tree.get_children())
        datos = clientes if clientes is not None else self.app.logica.obtener_clientes()
        for row in datos:
            self.tree.insert("", "end", values=row)

    def _buscar(self):
        texto = self.entry_busqueda.get().strip()
        if texto:
            self._actualizar_lista(self.app.logica.buscar_clientes(texto))
        else:
            self._actualizar_lista()

    def _limpiar_busqueda(self):
        self.entry_busqueda.delete(0, tk.END)
        self._actualizar_lista()

    def _obtener_cliente_seleccionado(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Seleccione un cliente de la lista.", parent=self)
            return None
        return self.tree.item(sel[0])["values"]

    def _abrir_cliente(self, event=None):
        cliente = self._obtener_cliente_seleccionado()
        if cliente:
            self.app.mostrar_pagina("PaginaHistorialCliente", cliente_id=cliente[0], cliente_nombre=cliente[1])

    def _cargar_cliente_edicion(self):
        """Cargar datos del cliente seleccionado en el formulario para editar"""
        cliente = self._obtener_cliente_seleccionado()
        if not cliente:
            return
        self._cliente_editando_id = cliente[0]
        self.entry_nombre.delete(0, tk.END)
        self.entry_nombre.insert(0, cliente[1])
        self.entry_rut.delete(0, tk.END)
        self.entry_rut.insert(0, cliente[2])
        self.lbl_modo_form.config(text=f"✏ Modo: Editando → {cliente[1]}", fg="#cc7700")
        self.lbl_estado.config(text="")
        self.entry_nombre.focus()

    def _cancelar_edicion_cliente(self):
        """Volver al modo de nuevo cliente"""
        self._cliente_editando_id = None
        self.entry_nombre.delete(0, tk.END)
        self.entry_rut.delete(0, tk.END)
        self.lbl_modo_form.config(text="➕ Modo: Nuevo cliente", fg=ACCENT)
        self.lbl_estado.config(text="")

    def _eliminar_cliente(self):
        """Eliminar cliente y todas sus cargas"""
        cliente = self._obtener_cliente_seleccionado()
        if not cliente:
            return
        # Contar cargas
        cargas = self.app.logica.obtener_cargas_cliente(cliente[0])
        n = len(cargas)
        aviso = f"\n\n⚠ ADVERTENCIA: Este cliente tiene {n} carga(s) registrada(s).\nTodas serán eliminadas también." if n > 0 else ""
        confirmar = messagebox.askyesno(
            "Eliminar Cliente",
            f"¿Eliminar al cliente?\n\n  {cliente[1]}\n  RUT: {cliente[2]}{aviso}\n\nEsta acción NO se puede deshacer.",
            icon="warning", parent=self)
        if confirmar:
            ok, msg = self.app.logica.eliminar_cliente(cliente[0])
            if ok:
                self._cancelar_edicion_cliente()
                self._actualizar_lista()
                messagebox.showinfo("Eliminado", msg, parent=self)
            else:
                messagebox.showerror("Error", msg, parent=self)

    def _abrir_cliente_btn(self):
        self._abrir_cliente()


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA 3 – HISTORIAL DEL CLIENTE + ACCESO A NUEVA CARGA
# ══════════════════════════════════════════════════════════════════════════════
class PaginaHistorialCliente(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG_DARK)
        self.app          = app
        self.cliente_id   = None
        self.cliente_nombre = ""
        self._construir()

    def al_mostrar(self, cliente_id=None, cliente_nombre="", **kwargs):
        self.cliente_id     = cliente_id
        self.cliente_nombre = cliente_nombre
        self.lbl_titulo.config(text=f"📦  {cliente_nombre}")
        self._cargar_historial()

    def _construir(self):
        # ── Header ──
        header = tk.Frame(self, bg=BG_MEDIUM, pady=10)
        header.pack(fill="x")
        tk.Button(header, text="← Volver", command=lambda: self.app.mostrar_pagina("PaginaClientes"),
                  bg=BG_LIGHT, fg=FG_TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=4).pack(side="left", padx=15)
        self.lbl_titulo = tk.Label(header, text="", font=("Arial", 15, "bold"),
                                   bg=BG_MEDIUM, fg=ACCENT)
        self.lbl_titulo.pack(side="left", padx=20)

        ttk.Button(header, text="➕  Nueva Carga",
                   command=self._nueva_carga).pack(side="right", padx=15)

        # ── Filtros ──
        filtro = tk.Frame(self, bg=BG_DARK, pady=6)
        filtro.pack(fill="x", padx=20)
        tk.Label(filtro, text="🔍 Filtrar por patente / fruta / chofer:",
                 bg=BG_DARK, fg=FG_TEXT).pack(side="left")
        self.entry_filtro = ttk.Entry(filtro, width=30)
        self.entry_filtro.pack(side="left", padx=8)
        self.entry_filtro.bind("<KeyRelease>", lambda e: self._cargar_historial())
        ttk.Button(filtro, text="Limpiar", command=self._limpiar_filtro).pack(side="left")
        ttk.Button(filtro, text="📤 Exportar Excel",
                   command=self._exportar_excel).pack(side="right")

        # ── Tabla de historial ──
        tabla_frame = tk.Frame(self, bg=BG_DARK)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)

        cols = ("ID", "Fecha/Hora", "Patente", "Chofer", "Fruta", "Bins", "Peso Bruto", "Peso Neto", "Obs.", "✏")
        self.tree = ttk.Treeview(tabla_frame, columns=cols, show="headings")
        widths    = (50, 140, 90, 160, 110, 60, 90, 90, 110, 30)
        for c, w in zip(cols, widths):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="center")

        scroll_y = ttk.Scrollbar(tabla_frame, orient="vertical",   command=self.tree.yview)
        scroll_x = ttk.Scrollbar(tabla_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        tabla_frame.grid_rowconfigure(0, weight=1)
        tabla_frame.grid_columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", self._editar_carga)

        # Botón editar (alternativa al doble clic)
        btn_row = tk.Frame(self, bg=BG_DARK)
        btn_row.pack(pady=8)
        ttk.Button(btn_row, text="✏  Editar Carga Seleccionada",
                   command=self._editar_carga).pack(side="left", padx=5)
        tk.Button(btn_row, text="🗑  Eliminar Carga",
                  command=self._eliminar_carga,
                  bg="#8b1a1a", fg="white", font=("Arial", 9, "bold"),
                  relief="flat", cursor="hand2", padx=12, pady=4,
                  activebackground="#cc2222", activeforeground="white").pack(side="left", padx=5)
        tk.Label(btn_row, text="(o haz doble clic en la fila para editar)",
                 bg=BG_DARK, fg=FG_DIM, font=("Arial", 9)).pack(side="left", padx=8)

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _cargar_historial(self):
        self.tree.delete(*self.tree.get_children())
        if not self.cliente_id:
            return

        filtro = self.entry_filtro.get().strip().lower()
        cargas = self.app.logica.obtener_cargas_cliente(self.cliente_id)

        for carga in cargas:
            carga_id, fecha, patente, chofer_nombre, chofer_rut, obs, editado, *_ = carga
            frutas = self.app.logica.obtener_frutas_carga(carga_id)
            fruta = frutas[0] if frutas else (None, "-", 0, 0, 0, 1, 0)

            peso_bruto = fruta[5] if len(fruta) > 5 else 0
            peso_neto  = fruta[6] if len(fruta) > 6 else 0
            fila = (carga_id, fecha, patente, chofer_nombre,
                    fruta[1], fruta[2],
                    f"{float(peso_bruto):,.0f} kg" if peso_bruto else "-",
                    f"{float(peso_neto):,.0f} kg" if peso_neto else "-",
                    obs or "", "✏" if editado else "")

            # Filtro de texto
            if filtro and not any(filtro in str(v).lower() for v in fila):
                continue

            tag = "editado" if editado else ""
            self.tree.insert("", "end", values=fila, tags=(tag,))

        self.tree.tag_configure("editado", foreground="#aaaaff")

    def _limpiar_filtro(self):
        self.entry_filtro.delete(0, tk.END)
        self._cargar_historial()

    def _nueva_carga(self):
        self.app.mostrar_pagina("PaginaRegistroCarga",
                                cliente_id=self.cliente_id,
                                cliente_nombre=self.cliente_nombre,
                                carga_id=None)

    def _editar_carga(self, event=None):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Seleccione una carga de la lista.", parent=self)
            return
        carga_id = self.tree.item(sel[0])["values"][0]
        self.app.mostrar_pagina("PaginaRegistroCarga",
                                cliente_id=self.cliente_id,
                                cliente_nombre=self.cliente_nombre,
                                carga_id=carga_id)

    def _eliminar_carga(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Seleccione una carga de la lista.", parent=self)
            return
        valores   = self.tree.item(sel[0])["values"]
        carga_id  = valores[0]
        fecha     = valores[1]
        patente   = valores[2]

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Estás seguro de que deseas eliminar esta carga?\n\n"
            f"  ID:      {carga_id}\n"
            f"  Fecha:   {fecha}\n"
            f"  Patente: {patente}\n\n"
            f"Esta acción no se puede deshacer.",
            icon="warning", parent=self)

        if confirmar:
            ok, msg = self.app.logica.eliminar_carga(carga_id)
            if ok:
                self._cargar_historial()
                messagebox.showinfo("Eliminado", msg, parent=self)
            else:
                messagebox.showerror("Error", msg, parent=self)

    def _exportar_excel(self):
        """Exportar historial del cliente a Excel"""
        if not self.cliente_id:
            return
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
        except ImportError:
            messagebox.showerror("Módulo faltante",
                                 "Instale openpyxl:\n  pip install openpyxl", parent=self)
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            initialfile=f"cargas_{self.cliente_nombre.replace(' ','_')}.xlsx",
            parent=self)
        if not ruta:
            return

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Cargas"

        # Cabecera
        headers = ["ID", "Fecha/Hora", "Patente", "Chofer", "RUT Chofer",
                   "Fruta", "Bins Total", "Bins Madera", "Bins Plástico", "Peso Bruto (kg)", "Peso Neto (kg)", "Observaciones", "Editado"]
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font    = Font(bold=True, color="FFFFFF")
            cell.fill    = PatternFill("solid", fgColor="1A3A5C")
            cell.alignment = Alignment(horizontal="center")

        cargas = self.app.logica.obtener_cargas_cliente(self.cliente_id)
        for r, carga in enumerate(cargas, 2):
            carga_id, fecha, patente, chofer_nombre, chofer_rut, obs, editado, *_ = carga
            frutas = self.app.logica.obtener_frutas_carga(carga_id)
            fruta  = frutas[0] if frutas else (None, "-", 0, 0, 0, 1, 0)
            pb = fruta[5] if len(fruta) > 5 else 0
            pn = fruta[6] if len(fruta) > 6 else 0
            row_data = [carga_id, fecha, patente, chofer_nombre, chofer_rut,
                        fruta[1], fruta[2], fruta[3], fruta[4], pb, pn,
                        obs or "", "Sí" if editado else "No"]
            for col, val in enumerate(row_data, 1):
                ws.cell(row=r, column=col, value=val)

        # Ajustar anchos
        for col in ws.columns:
            max_w = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_w + 4, 40)

        wb.save(ruta)
        messagebox.showinfo("Exportado", f"Archivo guardado en:\n{ruta}", parent=self)


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA 4 – REGISTRO / EDICIÓN DE CARGA
# ══════════════════════════════════════════════════════════════════════════════
class PaginaRegistroCarga(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG_DARK)
        self.app            = app
        self.cliente_id     = None
        self.cliente_nombre = ""
        self.carga_id       = None   # None = nueva carga
        self._construir()

    def al_mostrar(self, cliente_id=None, cliente_nombre="", carga_id=None, **kwargs):
        self.cliente_id     = cliente_id
        self.cliente_nombre = cliente_nombre
        self.carga_id       = carga_id

        modo = "Editar Carga" if carga_id else "Nueva Carga"
        self.lbl_titulo.config(text=f"{modo}  —  {cliente_nombre}")
        self.lbl_modo.config(text="✏ Modo edición" if carga_id else "➕ Modo registro")

        if carga_id:
            self._cargar_datos_edicion(carga_id)
        else:
            self._limpiar_formulario()

    # ── Construcción ─────────────────────────────────────────────────────────

    def _construir(self):
        # ── Header ──
        header = tk.Frame(self, bg=BG_MEDIUM, pady=10)
        header.pack(fill="x")
        tk.Button(header, text="← Volver",
                  command=self._volver,
                  bg=BG_LIGHT, fg=FG_TEXT, relief="flat", cursor="hand2",
                  padx=12, pady=4).pack(side="left", padx=15)
        self.lbl_titulo = tk.Label(header, text="", font=("Arial", 15, "bold"),
                                   bg=BG_MEDIUM, fg=ACCENT)
        self.lbl_titulo.pack(side="left", padx=20)
        self.lbl_modo = tk.Label(header, text="", font=("Arial", 10),
                                 bg=BG_MEDIUM, fg=FG_DIM)
        self.lbl_modo.pack(side="right", padx=20)

        # ── Cuerpo con scroll ──
        canvas = tk.Canvas(self, bg=BG_DARK, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        self.form = tk.Frame(canvas, bg=BG_DARK)
        canvas_win = canvas.create_window((0, 0), window=self.form, anchor="nw")

        def _on_configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas_win, width=canvas.winfo_width())
        self.form.bind("<Configure>", _on_configure)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_win, width=e.width))

        # Scroll con rueda del ratón
        self.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._construir_form()

    def _construir_form(self):
        PAD = {"padx": 15, "pady": 6}
        COL_W = 22  # ancho de entries

        # ── Sección: Fecha/Hora ──
        sec0 = ttk.LabelFrame(self.form, text="📅  Fecha y Hora del Registro")
        sec0.pack(fill="x", padx=25, pady=(20, 8))

        self.lbl_fechahora = tk.Label(sec0, text="", font=("Arial", 12, "bold"),
                                      bg=BG_DARK, fg=ACCENT)
        self.lbl_fechahora.grid(row=0, column=0, columnspan=4, padx=15, pady=10, sticky="w")
        self._actualizar_reloj()

        # ── Sección: Vehículo / Chofer ──
        sec1 = ttk.LabelFrame(self.form, text="🚛  Vehículo y Chofer")
        sec1.pack(fill="x", padx=25, pady=8)

        tk.Label(sec1, text="Patente:").grid(row=0, column=0, sticky="w", **PAD)
        self.entry_patente = ttk.Entry(sec1, width=COL_W)
        self.entry_patente.grid(row=0, column=1, **PAD)

        tk.Label(sec1, text="Nombre Chofer:").grid(row=0, column=2, sticky="w", **PAD)
        self.entry_chofer_nombre = ttk.Entry(sec1, width=COL_W)
        self.entry_chofer_nombre.grid(row=0, column=3, **PAD)

        tk.Label(sec1, text="RUT Chofer:").grid(row=1, column=0, sticky="w", **PAD)
        self.entry_chofer_rut = ttk.Entry(sec1, width=COL_W)
        self.entry_chofer_rut.grid(row=1, column=1, **PAD)

        # ── Sección: Fruta ──
        sec2 = ttk.LabelFrame(self.form, text="🍎  Datos de la Fruta")
        sec2.pack(fill="x", padx=25, pady=8)

        tk.Label(sec2, text="Tipo de Fruta:").grid(row=0, column=0, sticky="w", **PAD)
        self.entry_fruta = ttk.Entry(sec2, width=COL_W)
        self.entry_fruta.grid(row=0, column=1, **PAD)

        tk.Label(sec2, text="Bins Total:").grid(row=0, column=2, sticky="w", **PAD)
        self.entry_bins_total = ttk.Entry(sec2, width=12)
        self.entry_bins_total.grid(row=0, column=3, **PAD)
        self.entry_bins_total.bind("<FocusOut>", self._auto_calcular_peso)

        tk.Label(sec2, text="Bins Madera:").grid(row=1, column=0, sticky="w", **PAD)
        self.entry_bins_madera = ttk.Entry(sec2, width=12)
        self.entry_bins_madera.grid(row=1, column=1, **PAD)
        self.entry_bins_madera.bind("<FocusOut>", self._auto_calcular_peso)

        tk.Label(sec2, text="Bins Plástico:").grid(row=1, column=2, sticky="w", **PAD)
        self.entry_bins_plastico = ttk.Entry(sec2, width=12)
        self.entry_bins_plastico.grid(row=1, column=3, **PAD)
        self.entry_bins_plastico.bind("<FocusOut>", self._auto_calcular_peso)

        # Fila peso
        tk.Label(sec2, text="Peso Bruto (kg):", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="w", **PAD)
        self.entry_peso_bruto = ttk.Entry(sec2, width=12)
        self.entry_peso_bruto.grid(row=2, column=1, **PAD)
        self.entry_peso_bruto.bind("<FocusOut>", self._auto_calcular_peso)
        tk.Label(sec2, text="(peso total bins + fruta en báscula)",
                 font=("Arial", 8), fg=FG_DIM).grid(row=2, column=2, columnspan=2, sticky="w", **PAD)

        # Resultado peso neto
        resultado_peso = tk.Frame(sec2, bg=BG_MEDIUM, highlightbackground=ACCENT, highlightthickness=1)
        resultado_peso.grid(row=3, column=0, columnspan=4, sticky="ew", padx=15, pady=(0, 10))

        tk.Label(resultado_peso, text="Descuento bins:", bg=BG_MEDIUM, fg=FG_DIM,
                 font=("Arial", 9)).grid(row=0, column=0, padx=12, pady=6, sticky="w")
        self.lbl_descuento = tk.Label(resultado_peso, text="— kg", bg=BG_MEDIUM, fg=FG_TEXT,
                                      font=("Arial", 9, "bold"))
        self.lbl_descuento.grid(row=0, column=1, padx=8, pady=6, sticky="w")

        tk.Label(resultado_peso, text="PESO NETO FRUTA:", bg=BG_MEDIUM, fg=FG_DIM,
                 font=("Arial", 10, "bold")).grid(row=0, column=2, padx=20, pady=6, sticky="w")
        self.lbl_peso_neto = tk.Label(resultado_peso, text="— kg", bg=BG_MEDIUM, fg=ACCENT,
                                      font=("Arial", 13, "bold"))
        self.lbl_peso_neto.grid(row=0, column=3, padx=8, pady=6, sticky="w")

        # Indicador de validación bins
        self.lbl_bins_status = tk.Label(sec2, text="", bg=BG_DARK, fg="#44ff88",
                                        font=("Arial", 9))
        self.lbl_bins_status.grid(row=4, column=0, columnspan=4, sticky="w", padx=15, pady=(0, 8))

        # ── Sección: Observaciones ──
        sec3 = ttk.LabelFrame(self.form, text="📝  Observaciones / Detalles")
        sec3.pack(fill="x", padx=25, pady=8)

        self.text_obs = tk.Text(sec3, height=5, bg=BG_LIGHT, fg=FG_TEXT,
                                insertbackground=FG_TEXT, relief="flat",
                                font=("Arial", 10), wrap="word")
        self.text_obs.pack(fill="x", padx=15, pady=10)

        # ── Botones ──
        btn_frame = tk.Frame(self.form, bg=BG_DARK)
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="💾  Guardar Carga",
                  command=self._guardar,
                  bg=ACCENT, fg="white", font=("Arial", 11, "bold"),
                  relief="flat", cursor="hand2", padx=25, pady=8,
                  activebackground="#1b5e20", activeforeground="white").pack(side="left", padx=10)

        tk.Button(btn_frame, text="📄  Generar Word",
                  command=self._generar_word,
                  bg="#1d5c3a", fg="white", font=("Arial", 11, "bold"),
                  relief="flat", cursor="hand2", padx=20, pady=8,
                  activebackground="#27a25a", activeforeground="white").pack(side="left", padx=10)

        ttk.Button(btn_frame, text="🗑  Limpiar",
                   command=self._limpiar_formulario).pack(side="left", padx=10)

        self.lbl_resultado = tk.Label(self.form, text="", bg=BG_DARK, fg=ACCENT,
                                      font=("Arial", 10, "bold"))
        self.lbl_resultado.pack(pady=5)

    # ── Reloj en tiempo real ──────────────────────────────────────────────────

    def _actualizar_reloj(self):
        now = datetime.now().strftime("%d/%m/%Y   %H:%M:%S")
        self.lbl_fechahora.config(text=f"🕐  {now}")
        self.after(1000, self._actualizar_reloj)

    # ── Validación bins y cálculo peso ───────────────────────────────────────

    def _auto_calcular_peso(self, event=None):
        t = self.entry_bins_total.get().strip()
        m = self.entry_bins_madera.get().strip()
        p = self.entry_bins_plastico.get().strip()
        pb = self.entry_peso_bruto.get().strip()

        # Validar bins
        if t and m and p:
            ok, msg = self.app.logica.validar_bins(t, m, p)
            self.lbl_bins_status.config(
                text=("✔ " if ok else "✘ ") + msg,
                fg="#44ff88" if ok else "#ff4444")
        else:
            self.lbl_bins_status.config(text="")

        # Calcular peso neto si hay peso bruto y bins
        if pb and m and p:
            ok_p, peso_neto, descuento = self.app.logica.calcular_peso_neto(pb, m or 0, p or 0)
            if ok_p:
                self.lbl_descuento.config(text=f"{descuento:,.1f} kg  (M:{m}×60 + P:{p}×45)")
                self.lbl_peso_neto.config(text=f"{peso_neto:,.1f} kg")
            else:
                self.lbl_descuento.config(text="Error en cálculo")
                self.lbl_peso_neto.config(text="—")
        else:
            self.lbl_descuento.config(text="— kg")
            self.lbl_peso_neto.config(text="— kg")

    # ── Formulario ───────────────────────────────────────────────────────────

    def _limpiar_formulario(self):
        for e in (self.entry_patente, self.entry_chofer_nombre, self.entry_chofer_rut,
                  self.entry_fruta, self.entry_bins_total, self.entry_bins_madera,
                  self.entry_bins_plastico, self.entry_peso_bruto):
            e.delete(0, tk.END)
        self.text_obs.delete("1.0", tk.END)
        self.lbl_bins_status.config(text="")
        self.lbl_resultado.config(text="")
        self.lbl_descuento.config(text="— kg")
        self.lbl_peso_neto.config(text="— kg")

    def _cargar_datos_edicion(self, carga_id):
        self._limpiar_formulario()
        carga, frutas = self.app.logica.obtener_carga_completa(carga_id)
        if not carga:
            return

        # carga: (id, cliente_id, fecha_hora, patente, chofer_nombre, chofer_rut, observaciones)
        self.entry_patente.insert(0, carga[3])
        self.entry_chofer_nombre.insert(0, carga[4])
        self.entry_chofer_rut.insert(0, carga[5])
        if carga[6]:
            self.text_obs.insert("1.0", carga[6])

        if frutas:
            f = frutas[0]  # (id, tipo_fruta, bins_total, bins_madera, bins_plastico, peso_bruto, peso_neto, orden, editado)
            self.entry_fruta.insert(0, f[1])
            self.entry_bins_total.insert(0, str(f[2]))
            self.entry_bins_madera.insert(0, str(f[3]))
            self.entry_bins_plastico.insert(0, str(f[4]))
            if f[5]:
                self.entry_peso_bruto.insert(0, str(f[5]))
            self._auto_calcular_peso()

    # ── Guardar ──────────────────────────────────────────────────────────────

    def _guardar(self):
        # Recopilar datos
        patente       = self.entry_patente.get().strip().upper()
        chofer_nombre = self.entry_chofer_nombre.get().strip()
        chofer_rut    = self.entry_chofer_rut.get().strip()
        fruta         = self.entry_fruta.get().strip()
        bins_total    = self.entry_bins_total.get().strip()
        bins_madera   = self.entry_bins_madera.get().strip()
        bins_plastico = self.entry_bins_plastico.get().strip()
        peso_bruto    = self.entry_peso_bruto.get().strip()
        obs           = self.text_obs.get("1.0", tk.END).strip()

        # Validaciones básicas
        campos_req = [
            (patente,       "Patente del camión"),
            (chofer_nombre, "Nombre del chofer"),
            (chofer_rut,    "RUT del chofer"),
            (fruta,         "Tipo de fruta"),
            (bins_total,    "Bins total"),
            (bins_madera,   "Bins madera"),
            (bins_plastico, "Bins plástico"),
            (peso_bruto,    "Peso bruto (kg)"),
        ]
        for valor, nombre in campos_req:
            if not valor:
                self.lbl_resultado.config(text=f"⚠ Campo requerido: {nombre}", fg="#ff4444")
                return

        # Validar bins
        ok_bins, msg_bins = self.app.logica.validar_bins(bins_total, bins_madera, bins_plastico)
        if not ok_bins:
            self.lbl_resultado.config(text=f"✘ {msg_bins}", fg="#ff4444")
            return

        # Calcular peso neto
        _, peso_neto, _ = self.app.logica.calcular_peso_neto(peso_bruto, bins_madera, bins_plastico)

        frutas_data = [{
            'tipo':       fruta,
            'total':      int(bins_total),
            'madera':     int(bins_madera),
            'plastico':   int(bins_plastico),
            'peso_bruto': float(peso_bruto),
            'peso_neto':  peso_neto,
        }]

        # Nueva o edición
        if self.carga_id:
            ok, msg = self.app.logica.editar_carga(
                self.carga_id, patente, chofer_nombre, chofer_rut, obs, frutas_data)
        else:
            ok, msg = self.app.logica.registrar_carga(
                self.cliente_id, patente, chofer_nombre, chofer_rut, obs, frutas_data)

        self.lbl_resultado.config(
            text=("✔ " if ok else "✘ ") + msg,
            fg=ACCENT if ok else "#ff4444")

        if ok and not self.carga_id:
            self._limpiar_formulario()


    def _guardar_y_word(self):
        """Guardar la carga y luego generar documento Word"""
        self._guardar()
        # Verificar que el guardado fue exitoso
        resultado = self.lbl_resultado.cget("text")
        if not resultado.startswith("✔"):
            return
        # Confirmar antes de abrir el explorador
        self.update()           # Forzar que la UI se refresque
        self.after(300, self._generar_word)   # Esperar 300ms antes de abrir el Word

    def _generar_word(self):
        """Generar documento Word profesional con los datos de la carga"""
        try:
            from docx import Document as DocxDocument
            from docx.shared import Pt, RGBColor, Inches, Cm
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
            from docx.oxml.ns import qn
            from docx.oxml import OxmlElement
        except ImportError:
            messagebox.showerror("Módulo faltante",
                                 "Instale python-docx:\n  pip install python-docx", parent=self)
            return

        # Recopilar datos del formulario
        patente       = self.entry_patente.get().strip().upper()
        chofer_nombre = self.entry_chofer_nombre.get().strip()
        chofer_rut    = self.entry_chofer_rut.get().strip()
        fruta         = self.entry_fruta.get().strip()
        bins_total    = self.entry_bins_total.get().strip()
        bins_madera   = self.entry_bins_madera.get().strip()
        bins_plastico = self.entry_bins_plastico.get().strip()
        peso_bruto    = self.entry_peso_bruto.get().strip()
        obs           = self.text_obs.get("1.0", "end").strip()
        fecha_hora    = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        # Calcular peso neto
        _, peso_neto, descuento = self.app.logica.calcular_peso_neto(
            peso_bruto, bins_madera, bins_plastico)

        # Info del cliente
        cliente = self.app.logica.obtener_cliente_por_id(self.cliente_id)
        cliente_nombre = cliente[1] if cliente else self.cliente_nombre
        cliente_rut    = cliente[2] if cliente else ""

        # Colores BN para impresión
        NEGRO     = RGBColor(0x00, 0x00, 0x00)
        GRIS_OSC  = RGBColor(0x33, 0x33, 0x33)
        GRIS_MED  = RGBColor(0x66, 0x66, 0x66)
        BLANCO    = RGBColor(0xff, 0xff, 0xff)
        # Alias para no cambiar referencias
        AZUL_OSC  = NEGRO
        AZUL_MED  = GRIS_OSC
        AZUL_CLAR = RGBColor(0xff, 0xff, 0xff)
        VERDE     = NEGRO

        def _set_cell_bg(cell, hex_color):
            tc   = cell._tc
            tcPr = tc.get_or_add_tcPr()
            shd  = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), hex_color)
            tcPr.append(shd)

        def _cell_text(cell, texto, bold=False, size=10, color=None, align=WD_ALIGN_PARAGRAPH.LEFT):
            cell.text = ""
            para = cell.paragraphs[0]
            para.alignment = align
            run  = para.add_run(texto)
            run.bold      = bold
            run.font.size = Pt(size)
            if color:
                run.font.color.rgb = color

        doc  = DocxDocument()

        # Márgenes
        for section in doc.sections:
            section.top_margin    = Cm(1.8)
            section.bottom_margin = Cm(1.8)
            section.left_margin   = Cm(2.0)
            section.right_margin  = Cm(2.0)

        # ── ENCABEZADO EMPRESA ──
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("INMOBILIARIA REYES CONTRERAS")
        r.bold = True; r.font.size = Pt(16); r.font.color.rgb = NEGRO

        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run("RUT: 76.062.370-9")
        r2.font.size = Pt(11); r2.font.color.rgb = GRIS_MED

        # Línea separadora
        p3 = doc.add_paragraph("─" * 72)
        p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p3.runs[0].font.color.rgb = GRIS_MED
        p3.runs[0].font.size = Pt(8)

        # Título del documento
        p4 = doc.add_paragraph()
        p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r4 = p4.add_run("REGISTRO DE RECEPCIÓN DE CARGA")
        r4.bold = True; r4.font.size = Pt(13); r4.font.color.rgb = NEGRO

        doc.add_paragraph()

        # ── TABLA DATOS GENERALES ──
        tbl1 = doc.add_table(rows=2, cols=4)
        tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl1.style = "Table Grid"

        # Fila encabezado
        hdrs = ["Fecha y Hora", "N° Registro", "Cliente", "RUT Cliente"]
        for i, h in enumerate(hdrs):
            c = tbl1.rows[0].cells[i]
            _set_cell_bg(c, "dddddd")
            _cell_text(c, h, bold=True, size=9, color=NEGRO, align=WD_ALIGN_PARAGRAPH.CENTER)

        # Fila datos
        vals = [fecha_hora, f"#{self.carga_id or 'Nueva'}", cliente_nombre, cliente_rut]
        for i, v in enumerate(vals):
            c = tbl1.rows[1].cells[i]
            _set_cell_bg(c, "f8f8f8")
            _cell_text(c, str(v), bold=(i==2), size=10, color=NEGRO, align=WD_ALIGN_PARAGRAPH.CENTER)

        doc.add_paragraph()

        # ── TABLA VEHÍCULO Y CHOFER ──
        p_sec1 = doc.add_paragraph()
        r_sec1 = p_sec1.add_run("  DATOS DEL VEHÍCULO Y CONDUCTOR")
        r_sec1.bold = True; r_sec1.font.size = Pt(11); r_sec1.font.color.rgb = NEGRO
        p_sec1.runs[0].font.highlight_color = None
        shd_p = OxmlElement("w:shd")
        shd_p.set(qn("w:val"), "clear"); shd_p.set(qn("w:fill"), "cccccc")
        p_sec1._p.get_or_add_pPr().append(shd_p)

        tbl2 = doc.add_table(rows=2, cols=4)
        tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl2.style = "Table Grid"

        hdrs2 = ["Patente Camión", "Nombre Conductor", "RUT Conductor", ""]
        for i, h in enumerate(hdrs2):
            c = tbl2.rows[0].cells[i]
            _set_cell_bg(c, "dddddd")
            _cell_text(c, h, bold=True, size=9, color=NEGRO, align=WD_ALIGN_PARAGRAPH.CENTER)

        vals2 = [patente, chofer_nombre, chofer_rut, ""]
        for i, v in enumerate(vals2):
            c = tbl2.rows[1].cells[i]
            _set_cell_bg(c, "ffffff")
            _cell_text(c, v, bold=(i==0), size=10, color=NEGRO, align=WD_ALIGN_PARAGRAPH.CENTER)

        doc.add_paragraph()

        # ── TABLA DATOS DE FRUTA Y PESO ──
        p_sec2 = doc.add_paragraph()
        r_sec2 = p_sec2.add_run("  DATOS DE CARGA Y PESO")
        r_sec2.bold = True; r_sec2.font.size = Pt(11); r_sec2.font.color.rgb = NEGRO
        shd_p2 = OxmlElement("w:shd")
        shd_p2.set(qn("w:val"), "clear"); shd_p2.set(qn("w:fill"), "cccccc")
        p_sec2._p.get_or_add_pPr().append(shd_p2)

        tbl3 = doc.add_table(rows=5, cols=4)
        tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl3.style = "Table Grid"

        datos_fruta = [
            ("Tipo de Fruta",    fruta,             "Bins Total",      bins_total),
            ("Bins Madera",      f"{bins_madera} u  ×  60 kg = {int(bins_madera or 0)*60} kg",
             "Bins Plástico",    f"{bins_plastico} u  ×  45 kg = {int(bins_plastico or 0)*45} kg"),
            ("Peso Bruto Total", f"{float(peso_bruto or 0):,.1f} kg",
             "Descuento Bins",   f"{descuento:,.1f} kg"),
            ("", "", "", ""),
            ("PESO NETO FRUTA",  f"{peso_neto:,.1f} kg", "", ""),
        ]

        colores_fila = ["dddddd", "ffffff", "f8f8f8", "eeeeee", "eeeeee"]
        colores_txt  = [NEGRO,    NEGRO,    NEGRO,    NEGRO,     NEGRO]

        for r_idx, (fila, col_hex, col_txt) in enumerate(zip(datos_fruta, colores_fila, colores_txt)):
            row = tbl3.rows[r_idx]
            for c_idx, texto in enumerate(fila):
                cell = row.cells[c_idx]
                _set_cell_bg(cell, col_hex)
                es_label = (c_idx % 2 == 0)
                _cell_text(cell, texto,
                           bold=(es_label or r_idx == 4),
                           size=11 if r_idx == 4 else 10,
                           color=col_txt,
                           align=WD_ALIGN_PARAGRAPH.CENTER)

        doc.add_paragraph()

        # ── OBSERVACIONES ──
        if obs:
            p_obs_t = doc.add_paragraph()
            r_obs_t = p_obs_t.add_run("  OBSERVACIONES")
            r_obs_t.bold = True; r_obs_t.font.size = Pt(11); r_obs_t.font.color.rgb = NEGRO
            shd_obs = OxmlElement("w:shd")
            shd_obs.set(qn("w:val"), "clear"); shd_obs.set(qn("w:fill"), "dddddd")
            p_obs_t._p.get_or_add_pPr().append(shd_obs)

            p_obs = doc.add_paragraph(obs)
            p_obs.runs[0].font.size = Pt(10)
            p_obs.runs[0].italic = True

            doc.add_paragraph()

        # ── PIE DE PÁGINA ──
        # ── PIE DE PÁGINA ──
        doc.add_paragraph()  # espacio

        # Tabla de 2 columnas: info documento (izq) | propaganda ZCoder (der)
        from docx.shared import Pt, RGBColor
        tbl_pie = doc.add_table(rows=1, cols=2)
        tbl_pie.style = "Table Grid"

        # Quitar bordes de la tabla pie
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn as qn2
        def _quitar_borde(tabla):
            tbl = tabla._tbl
            tbl_pr = tbl.find(qn2("w:tblPr"))
            if tbl_pr is None:
                tbl_pr = OxmlElement("w:tblPr")
                tbl.insert(0, tbl_pr)
            tbl_brd = OxmlElement("w:tblBorders")
            for lado in ["top","left","bottom","right","insideH","insideV"]:
                b = OxmlElement(f"w:{lado}")
                b.set(qn2("w:val"), "none")
                tbl_brd.append(b)
            tbl_pr.append(tbl_brd)
        _quitar_borde(tbl_pie)

        # Celda izquierda: info documento
        cel_iz = tbl_pie.rows[0].cells[0]
        cel_iz.width = Inches(4)
        p_iz = cel_iz.paragraphs[0]
        p_iz.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r_fecha = p_iz.add_run(
            f"Documento generado: {datetime.now().strftime('%d/%m/%Y  %H:%M')}\n"
            f"Inmobiliaria Reyes Contreras  |  RUT 76.062.370-9")
        r_fecha.font.size = Pt(9)
        r_fecha.font.color.rgb = RGBColor(0x77, 0x77, 0x77)

        # Celda derecha: propaganda ZCoder
        cel_der = tbl_pie.rows[0].cells[1]
        cel_der.width = Inches(2.5)

        # Fondo gris muy suave en celda ZCoder
        def _bg_cell(cell, hex_c):
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            shd = OxmlElement("w:shd")
            shd.set(qn2("w:val"), "clear")
            shd.set(qn2("w:color"), "auto")
            shd.set(qn2("w:fill"), hex_c)
            tcPr.append(shd)
        _bg_cell(cel_der, "f0f0f0")

        p_der = cel_der.paragraphs[0]
        p_der.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        r_z1 = p_der.add_run("⚡ ZCoder  ")
        r_z1.bold = True
        r_z1.font.size = Pt(11)
        r_z1.font.color.rgb = RGBColor(0x22, 0x22, 0x22)

        r_z2 = p_der.add_run("+56 9 5678 1928\n")
        r_z2.bold = True
        r_z2.font.size = Pt(11)
        r_z2.font.color.rgb = RGBColor(0x22, 0x22, 0x22)

        r_z3 = p_der.add_run("Desarrollo de software a medida\n")
        r_z3.font.size = Pt(9)
        r_z3.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        r_z3.italic = True

        r_z4 = p_der.add_run("WhatsApp  •  Cotización sin compromiso")
        r_z4.font.size = Pt(8.5)
        r_z4.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

        # Guardar
        nombre_archivo = f"Carga_{patente}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        ruta = filedialog.asksaveasfilename(
            defaultextension=".docx",
            filetypes=[("Word", "*.docx")],
            initialfile=nombre_archivo,
            parent=self)
        if not ruta:
            return

        doc.save(ruta)
        messagebox.showinfo("✅ Documento generado",
                            f"Documento Word guardado en:\n{ruta}\n\n"
                            f"Ya puede imprimirlo directamente desde Word.", parent=self)

    def _volver(self):
        self.app.mostrar_pagina("PaginaHistorialCliente",
                                cliente_id=self.cliente_id,
                                cliente_nombre=self.cliente_nombre)


# ══════════════════════════════════════════════════════════════════════════════
# SPLASH SCREEN – ZCoder  (tema Matrix)
# ══════════════════════════════════════════════════════════════════════════════
class SplashScreen(tk.Toplevel):
    MX_BG    = "#0d0d0d"   # negro Matrix
    MX_GREEN = "#00ff41"   # verde neón Matrix
    MX_DIM   = "#00aa2a"   # verde más suave
    MX_DARK  = "#003b10"   # verde muy oscuro

    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True)
        self.configure(bg=self.MX_BG)
        self.attributes("-topmost", True)

        ancho, alto = 440, 420
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{ancho}x{alto}+{(sw-ancho)//2}+{(sh-alto)//2}")

        # Borde verde neón
        borde = tk.Frame(self, bg=self.MX_GREEN, padx=2, pady=2)
        borde.pack(fill="both", expand=True)
        inner = tk.Frame(borde, bg=self.MX_BG)
        inner.pack(fill="both", expand=True)

        import random

        # Canvas para lluvia Matrix (ocupa toda la parte superior del inner)
        self.canvas_rain = tk.Canvas(inner, width=400, height=140,
                                     bg=self.MX_BG, highlightthickness=0)
        self.canvas_rain.pack(fill="x", padx=0, pady=0)

        # Logo sobre el canvas (encima de la lluvia)
        tk.Label(inner, text="[ ZCoder ]", font=("Courier", 28, "bold"),
                 bg=self.MX_BG, fg=self.MX_GREEN).pack(pady=(6, 0))
        tk.Label(inner, text="> Desarrollo de Software a Medida_",
                 font=("Courier", 10), bg=self.MX_BG, fg=self.MX_DIM).pack(pady=(2, 0))

        tk.Frame(inner, bg=self.MX_GREEN, height=1).pack(fill="x", padx=30, pady=10)

        tk.Label(inner, text="> CONTACTO:",
                 font=("Courier", 9), bg=self.MX_BG, fg=self.MX_DIM).pack()
        tk.Label(inner, text="+56 9 5678 1928",
                 font=("Courier", 15, "bold"), bg=self.MX_BG, fg=self.MX_GREEN).pack(pady=(2, 2))
        tk.Label(inner, text="[ WhatsApp  //  Llamadas ]",
                 font=("Courier", 9), bg=self.MX_BG, fg=self.MX_DIM).pack()

        tk.Frame(inner, bg=self.MX_DARK, height=1).pack(fill="x", padx=30, pady=(10, 4))
        self.canvas_bar = tk.Canvas(inner, height=12, bg=self.MX_BG,
                                    highlightthickness=0, width=360)
        self.canvas_bar.pack()
        self.lbl_cargando = tk.Label(inner, text="> Inicializando sistema...",
                                     font=("Courier", 8), bg=self.MX_BG, fg=self.MX_DIM)
        self.lbl_cargando.pack(pady=(4, 8))

        # Columnas de lluvia Matrix: cada columna tiene posición x y fila actual
        self._col_w   = 12   # ancho por columna en px
        self._rain_h  = 140  # alto del canvas lluvia
        self._ncols   = 34   # número de columnas
        self._drops   = [random.randint(-20, 0) for _ in range(self._ncols)]
        self._chars   = "01"
        self._rain_running = True
        self._animar_lluvia()
        self._avanzar(0)

    def _animar_lluvia(self):
        if not self._rain_running:
            return
        import random
        c = self.canvas_rain
        # Fondo semi-transparente para efecto de desvanecimiento
        c.delete("all")
        c.create_rectangle(0, 0, 440, self._rain_h, fill=self.MX_BG, outline="")

        for i, row in enumerate(self._drops):
            x = i * self._col_w + 6
            for j in range(8):   # rastro de 8 caracteres por gota
                y = (row - j) * 14
                if 0 <= y <= self._rain_h:
                    alfa = 1.0 - j * 0.13
                    if j == 0:
                        color = self.MX_GREEN   # cabeza de gota: verde brillante
                    elif j < 3:
                        color = self.MX_DIM     # cuerpo: verde medio
                    else:
                        color = self.MX_DARK    # cola: verde oscuro
                    ch = random.choice(self._chars)
                    c.create_text(x, y, text=ch, fill=color,
                                  font=("Courier", 9, "bold"), anchor="center")
            # Avanzar gota
            self._drops[i] += 1
            if self._drops[i] * 14 > self._rain_h + 80:
                self._drops[i] = random.randint(-15, 0)

        self.after(60, self._animar_lluvia)

    def _avanzar(self, valor):
        self.canvas_bar.delete("all")
        ancho_total = 360
        ancho_fill  = int(ancho_total * valor / 100)
        self.canvas_bar.create_rectangle(0, 0, ancho_total, 12,
                                         fill=self.MX_DARK, outline=self.MX_GREEN)
        self.canvas_bar.create_rectangle(0, 0, ancho_fill, 12,
                                         fill=self.MX_GREEN, outline="")
        if valor < 100:
            self.after(45, self._avanzar, valor + 1)
        else:
            self._rain_running = False
            self.lbl_cargando.config(text="> Sistema listo. [OK]", fg=self.MX_GREEN)
            self.after(1200, self.destroy)


# ══════════════════════════════════════════════════════════════════════════════
# PUNTO DE ENTRADA
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = AppCargas()
    app.withdraw()                # Ocultar app mientras carga el splash
    splash = SplashScreen(app)
    app.wait_window(splash)       # Esperar que el splash cierre
    app.deiconify()               # Mostrar app ya lista, sin minimizar
    app.lift()                    # Traer al frente
    app.focus_force()             # Dar foco
    app.mainloop()
