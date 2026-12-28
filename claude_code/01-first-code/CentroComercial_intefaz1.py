"""
Centro Comercial - Interfaz gráfica (Tkinter)

Versión gráfica de CentroComercial.py.
Usa las mismas clases (Producto, alimento, electrodomestico, moda)
y las mismas operaciones: listar productos y vender productos.
"""

import tkinter as tk
from tkinter import ttk, messagebox


# ----------------------------------------------------------------------
# Clases (las mismas de CentroComercial.py)
# ----------------------------------------------------------------------

class Producto:
    def __init__(self, referencia, nombre, pvp):
        self.referencia = referencia
        self.nombre = nombre
        self.pvp = pvp

    def __str__(self):
        return f"Producto: {self.referencia}, Nombre: {self.nombre}, Precio: {self.pvp}"


class alimento(Producto):
    def __init__(self, referencia, nombre, pvp, alimento):
        super().__init__(referencia, nombre, pvp)
        self.tipo = alimento


class electrodomestico(Producto):
    def __init__(self, referencia, nombre, pvp, electrodomestico):
        super().__init__(referencia, nombre, pvp)
        self.tipo = electrodomestico


class moda(Producto):
    def __init__(self, referencia, nombre, pvp, moda):
        super().__init__(referencia, nombre, pvp)
        self.tipo = moda


# ----------------------------------------------------------------------
# Datos iniciales
# ----------------------------------------------------------------------

alimentos = [
    alimento(1, "Manzana", 1.5, "Alimento"),
    alimento(2, "Peras", 2, "Alimento"),
]
electrodomesticos = [
    electrodomestico(3, "Lavadora", 100, "Electrodoméstico"),
    electrodomestico(4, "Nevera", 100, "Electrodoméstico"),
]
modas = [
    moda(5, "Camiseta", 10, "Moda"),
    moda(6, "Pantalón", 10, "Moda"),
]

# Nombre de la sección -> (lista de productos, color)
SECCIONES = {
    "Alimentos": (alimentos, "#2F7D4A"),
    "Electrodomésticos": (electrodomesticos, "#1E6B86"),
    "Moda": (modas, "#A34768"),
}

# Colores generales
FONDO = "#F4F1EC"
PANEL = "#FFFFFF"
TEXTO = "#2B2B2B"
SUAVE = "#6B6B6B"
LATERAL = "#2B2D42"


# ----------------------------------------------------------------------
# Aplicación
# ----------------------------------------------------------------------

class CentroComercialApp:
    def __init__(self, ventana):
        self.ventana = ventana
        self.seccion = "Alimentos"
        self.ventas = []  # productos vendidos

        ventana.title("Centro Comercial")
        ventana.geometry("860x520")
        ventana.minsize(760, 460)
        ventana.configure(bg=FONDO)

        self._estilos()
        self._barra_lateral()
        self._zona_principal()
        self.mostrar_seccion("Alimentos")

    # ---------------- Estilos ----------------
    def _estilos(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Helvetica", 13), rowheight=30,
                        background=PANEL, fieldbackground=PANEL, foreground=TEXTO,
                        borderwidth=0)
        style.configure("Treeview.Heading", font=("Helvetica", 12, "bold"),
                        background="#E6E1D8", foreground=TEXTO, relief="flat")
        style.map("Treeview", background=[("selected", "#F2C14E")],
                  foreground=[("selected", TEXTO)])

    # ---------------- Barra lateral ----------------
    def _barra_lateral(self):
        lateral = tk.Frame(self.ventana, bg=LATERAL, width=200)
        lateral.pack(side=tk.LEFT, fill=tk.Y)
        lateral.pack_propagate(False)

        tk.Label(lateral, text="🛍  Centro\nComercial", bg=LATERAL, fg="white",
                 font=("Helvetica", 18, "bold"), justify=tk.LEFT
                 ).pack(anchor="w", padx=20, pady=(24, 30))

        self.botones = {}
        for nombre, (_, color) in SECCIONES.items():
            b = tk.Label(lateral, text=f"  {nombre}", bg=LATERAL, fg="white",
                         font=("Helvetica", 14), anchor="w", padx=12, pady=10,
                         cursor="hand2")
            b.pack(fill=tk.X, padx=10, pady=3)
            b.bind("<Button-1>", lambda e, n=nombre: self.mostrar_seccion(n))
            self.botones[nombre] = b

        salir = tk.Label(lateral, text="  Salir", bg=LATERAL, fg="#BBBBBB",
                         font=("Helvetica", 14), anchor="w", padx=12, pady=10,
                         cursor="hand2")
        salir.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=20)
        salir.bind("<Button-1>", lambda e: self.salir())

    # ---------------- Zona principal ----------------
    def _zona_principal(self):
        principal = tk.Frame(self.ventana, bg=FONDO)
        principal.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=24, pady=20)

        # Título de la sección
        self.titulo = tk.Label(principal, text="", bg=FONDO, fg=TEXTO,
                               font=("Helvetica", 22, "bold"), anchor="w")
        self.titulo.pack(fill=tk.X)
        self.subtitulo = tk.Label(principal, text="", bg=FONDO, fg=SUAVE,
                                  font=("Helvetica", 12), anchor="w")
        self.subtitulo.pack(fill=tk.X, pady=(0, 12))

        # Tabla de productos
        columnas = ("referencia", "nombre", "precio", "tipo")
        self.tabla = ttk.Treeview(principal, columns=columnas, show="headings",
                                  selectmode="browse", height=8)
        for col, texto, ancho, alin in [
            ("referencia", "Ref.", 70, tk.CENTER),
            ("nombre", "Nombre", 220, tk.W),
            ("precio", "Precio", 110, tk.E),
            ("tipo", "Tipo", 160, tk.W),
        ]:
            self.tabla.heading(col, text=texto)
            self.tabla.column(col, width=ancho, anchor=alin)
        self.tabla.pack(fill=tk.BOTH, expand=True)
        self.tabla.bind("<Double-1>", lambda e: self.vender())

        # Barra de acciones
        acciones = tk.Frame(principal, bg=FONDO)
        acciones.pack(fill=tk.X, pady=14)

        tk.Label(acciones, text="Selecciona un producto (o doble clic) para venderlo.",
                 bg=FONDO, fg=SUAVE, font=("Helvetica", 12)).pack(side=tk.LEFT)

        self.boton_vender = tk.Label(acciones, text="Vender producto", fg="white",
                                     font=("Helvetica", 13, "bold"), padx=18, pady=8,
                                     cursor="hand2")
        self.boton_vender.pack(side=tk.RIGHT)
        self.boton_vender.bind("<Button-1>", lambda e: self.vender())

        boton_agregar = tk.Label(acciones, text="+ Agregar producto", bg="#E6E1D8",
                                 fg=TEXTO, font=("Helvetica", 13, "bold"),
                                 padx=18, pady=8, cursor="hand2")
        boton_agregar.pack(side=tk.RIGHT, padx=8)
        boton_agregar.bind("<Button-1>", lambda e: self.abrir_formulario())

        # Resumen de ventas
        resumen = tk.Frame(principal, bg=PANEL, highlightthickness=1,
                           highlightbackground="#E0DBD2")
        resumen.pack(fill=tk.X)
        self.texto_resumen = tk.Label(resumen, text="", bg=PANEL, fg=TEXTO,
                                      font=("Helvetica", 12), anchor="w",
                                      justify=tk.LEFT, padx=14, pady=10)
        self.texto_resumen.pack(fill=tk.X)
        self._actualizar_resumen()

    # ---------------- Acciones ----------------
    def mostrar_seccion(self, nombre):
        """Equivale a listar_productos() del programa original."""
        self.seccion = nombre
        productos, color = SECCIONES[nombre]

        # Resaltar el botón activo
        for n, b in self.botones.items():
            b.configure(bg=SECCIONES[n][1] if n == nombre else LATERAL)
        self.boton_vender.configure(bg=color)

        self.titulo.configure(text=nombre)
        cantidad = len(productos)
        self.subtitulo.configure(
            text=f"{cantidad} producto{'s' if cantidad != 1 else ''} disponible{'s' if cantidad != 1 else ''}"
            if cantidad else "No quedan productos en esta sección."
        )

        self.tabla.delete(*self.tabla.get_children())
        for p in productos:
            self.tabla.insert("", tk.END, iid=str(p.referencia),
                              values=(p.referencia, p.nombre, f"{p.pvp:,.2f} €", p.tipo))

    def vender(self):
        """Equivale a vender_producto() del programa original."""
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showinfo("Vender", "Primero selecciona un producto de la tabla.")
            return

        referencia = int(seleccion[0])
        productos, _ = SECCIONES[self.seccion]
        producto = next((p for p in productos if p.referencia == referencia), None)
        if producto is None:
            messagebox.showerror("Vender", "Producto no encontrado.")
            return

        if not messagebox.askyesno(
            "Confirmar venta",
            f"¿Vender este producto?\n\n{producto.nombre}\nPrecio: {producto.pvp:,.2f} €",
        ):
            return

        productos.remove(producto)
        self.ventas.append(producto)
        self.mostrar_seccion(self.seccion)
        self._actualizar_resumen()

    # ---------------- Formulario para agregar productos ----------------
    def abrir_formulario(self):
        form = tk.Toplevel(self.ventana)
        form.title("Agregar producto")
        form.configure(bg=FONDO, padx=24, pady=20)
        form.resizable(False, False)
        form.transient(self.ventana)
        form.grab_set()  # bloquea la ventana principal mientras está abierto

        tk.Label(form, text="Nuevo producto", bg=FONDO, fg=TEXTO,
                 font=("Helvetica", 18, "bold")).grid(row=0, column=0, columnspan=2,
                                                     sticky="w", pady=(0, 14))

        # Variables de los campos
        var_seccion = tk.StringVar(value=self.seccion)
        var_ref = tk.StringVar(value=str(self._siguiente_referencia()))
        var_nombre = tk.StringVar()
        var_precio = tk.StringVar()

        def etiqueta(texto, fila):
            tk.Label(form, text=texto, bg=FONDO, fg=TEXTO,
                     font=("Helvetica", 13)).grid(row=fila, column=0, sticky="w",
                                                  pady=6, padx=(0, 12))

        etiqueta("Sección", 1)
        ttk.Combobox(form, textvariable=var_seccion, values=list(SECCIONES),
                     state="readonly", width=22, font=("Helvetica", 13)
                     ).grid(row=1, column=1, sticky="we", pady=6)

        etiqueta("Referencia", 2)
        e_ref = tk.Entry(form, textvariable=var_ref, width=24, font=("Helvetica", 13))
        e_ref.grid(row=2, column=1, sticky="we", pady=6, ipady=3)

        etiqueta("Nombre", 3)
        e_nombre = tk.Entry(form, textvariable=var_nombre, width=24, font=("Helvetica", 13))
        e_nombre.grid(row=3, column=1, sticky="we", pady=6, ipady=3)

        etiqueta("Precio (€)", 4)
        e_precio = tk.Entry(form, textvariable=var_precio, width=24, font=("Helvetica", 13))
        e_precio.grid(row=4, column=1, sticky="we", pady=6, ipady=3)

        error = tk.Label(form, text="", bg=FONDO, fg="#B3261E", font=("Helvetica", 12))
        error.grid(row=5, column=0, columnspan=2, sticky="w", pady=(6, 0))

        def guardar(event=None):
            ok, mensaje = self.agregar_producto(var_seccion.get(), var_ref.get(),
                                                var_nombre.get(), var_precio.get())
            if ok:
                form.destroy()
            else:
                error.configure(text=mensaje)

        botones = tk.Frame(form, bg=FONDO)
        botones.grid(row=6, column=0, columnspan=2, sticky="e", pady=(14, 0))
        cancelar = tk.Label(botones, text="Cancelar", bg="#E6E1D8", fg=TEXTO,
                            font=("Helvetica", 13), padx=16, pady=7, cursor="hand2")
        cancelar.pack(side=tk.LEFT, padx=6)
        cancelar.bind("<Button-1>", lambda e: form.destroy())
        aceptar = tk.Label(botones, text="Guardar", bg=SECCIONES[self.seccion][1],
                           fg="white", font=("Helvetica", 13, "bold"),
                           padx=16, pady=7, cursor="hand2")
        aceptar.pack(side=tk.LEFT)
        aceptar.bind("<Button-1>", guardar)

        # El botón Guardar toma el color de la sección elegida
        var_seccion.trace_add("write", lambda *a: aceptar.configure(
            bg=SECCIONES[var_seccion.get()][1]))

        form.bind("<Return>", guardar)
        form.bind("<Escape>", lambda e: form.destroy())
        e_nombre.focus_set()

    def _siguiente_referencia(self):
        todas = [p.referencia for lista, _ in SECCIONES.values() for p in lista]
        todas += [p.referencia for p in self.ventas]
        return max(todas, default=0) + 1

    def agregar_producto(self, seccion, referencia, nombre, precio):
        """Valida los datos y crea el producto con la clase que le corresponde.
        Devuelve (True, "") si todo va bien, o (False, mensaje_de_error)."""
        referencia = referencia.strip()
        nombre = nombre.strip()
        precio = precio.strip().replace(",", ".")

        if not referencia.isdigit():
            return False, "La referencia tiene que ser un número entero."
        referencia = int(referencia)
        usadas = {p.referencia for lista, _ in SECCIONES.values() for p in lista}
        usadas |= {p.referencia for p in self.ventas}
        if referencia in usadas:
            return False, f"La referencia {referencia} ya existe."
        if not nombre:
            return False, "Escribe el nombre del producto."
        try:
            precio = float(precio)
        except ValueError:
            return False, "El precio tiene que ser un número (ej. 12.50)."
        if precio <= 0:
            return False, "El precio tiene que ser mayor que 0."

        # Cada sección usa su propia clase (herencia de Producto)
        clases = {
            "Alimentos": (alimento, "Alimento"),
            "Electrodomésticos": (electrodomestico, "Electrodoméstico"),
            "Moda": (moda, "Moda"),
        }
        clase, tipo = clases[seccion]
        SECCIONES[seccion][0].append(clase(referencia, nombre, precio, tipo))

        self.mostrar_seccion(seccion)
        self.tabla.selection_set(str(referencia))
        return True, ""

    def _actualizar_resumen(self):
        if not self.ventas:
            self.texto_resumen.configure(text="Ventas: todavía no se ha vendido nada.")
            return
        total = sum(p.pvp for p in self.ventas)
        nombres = ", ".join(p.nombre for p in self.ventas)
        self.texto_resumen.configure(
            text=f"Ventas: {len(self.ventas)}   ·   Total: {total:,.2f} €\nVendidos: {nombres}"
        )

    def salir(self):
        if messagebox.askyesno("Salir", "¿Quieres salir del Centro Comercial?"):
            self.ventana.destroy()


if __name__ == "__main__":
    ventana = tk.Tk()
    CentroComercialApp(ventana)
    ventana.lift()
    ventana.attributes("-topmost", True)
    ventana.after(500, lambda: ventana.attributes("-topmost", False))
    ventana.mainloop()
