import tkinter as tk
from tkinter import messagebox


class Usuario:
    def __init__(self, nombre, pin, saldo):
        self.nombre = nombre
        self.pin = pin
        self.saldo = saldo


class Banco:
    def __init__(self, usuarios=None):
        self.usuarios = usuarios if usuarios is not None else []

    def buscar(self, nombre):
        for usuario in self.usuarios:
            if usuario.nombre == nombre:
                return usuario
        return None

    def autenticar(self, nombre, pin):
        usuario = self.buscar(nombre)
        if usuario is None:
            return False, "Usuario no existe"
        if usuario.pin != pin:
            return False, "PIN incorrecto"
        return True, "Estás logueado"

    def sacar_dinero(self, nombre, cantidad):
        usuario = self.buscar(nombre)
        if usuario is None:
            return False, "Usuario no existe"
        if cantidad <= 0:
            return False, "La cantidad debe ser mayor que cero"
        if usuario.saldo < cantidad:
            return False, "Saldo insuficiente"
        usuario.saldo -= cantidad
        return True, f"Retiro exitoso. Saldo disponible: {usuario.saldo}"


class AppBanco(tk.Tk):
    def __init__(self, banco):
        super().__init__()
        self.banco = banco
        self.usuario_actual = None

        self.title("Banco")
        self.geometry("360x320")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.salir)

        self.contenedor = tk.Frame(self, padx=20, pady=20)
        self.contenedor.pack(expand=True, fill="both")

        self.mostrar_login()

    def limpiar(self):
        for widget in self.contenedor.winfo_children():
            widget.destroy()

    def mostrar_login(self):
        self.limpiar()
        self.usuario_actual = None

        tk.Label(self.contenedor, text="Bienvenido al Banco",
                 font=("Arial", 14, "bold")).pack(pady=(0, 15))

        tk.Label(self.contenedor, text="Nombre:").pack(anchor="w")
        self.entry_nombre = tk.Entry(self.contenedor)
        self.entry_nombre.pack(fill="x")

        tk.Label(self.contenedor, text="PIN:").pack(anchor="w", pady=(10, 0))
        self.entry_pin = tk.Entry(self.contenedor, show="*")
        self.entry_pin.pack(fill="x")
        self.entry_pin.bind("<Return>", lambda e: self.ingresar())

        self.lbl_estado = tk.Label(self.contenedor, text="", fg="red")
        self.lbl_estado.pack(pady=5)

        tk.Button(self.contenedor, text="Ingresar", command=self.ingresar).pack(fill="x", pady=3)
        tk.Button(self.contenedor, text="Salir del programa", command=self.salir).pack(fill="x", pady=3)

        self.entry_nombre.focus_set()

    def ingresar(self):
        nombre = self.entry_nombre.get().strip()
        pin = self.entry_pin.get()
        ok, mensaje = self.banco.autenticar(nombre, pin)
        if ok:
            self.usuario_actual = nombre
            self.mostrar_menu()
        else:
            self.lbl_estado.config(text=mensaje, fg="red")
            self.entry_pin.delete(0, tk.END)

    def mostrar_menu(self):
        self.limpiar()
        usuario = self.banco.buscar(self.usuario_actual)

        tk.Label(self.contenedor, text=f"Hola, {usuario.nombre}",
                 font=("Arial", 14, "bold")).pack(pady=(0, 5))

        self.lbl_saldo = tk.Label(self.contenedor, text=f"Saldo: {usuario.saldo}")
        self.lbl_saldo.pack(pady=(0, 10))

        tk.Label(self.contenedor, text="Cantidad a sacar:").pack(anchor="w")
        self.entry_cantidad = tk.Entry(self.contenedor)
        self.entry_cantidad.pack(fill="x")
        self.entry_cantidad.bind("<Return>", lambda e: self.sacar())

        self.lbl_estado = tk.Label(self.contenedor, text="", fg="blue")
        self.lbl_estado.pack(pady=5)

        tk.Button(self.contenedor, text="Sacar dinero", command=self.sacar).pack(fill="x", pady=3)
        tk.Button(self.contenedor, text="Terminar sesión", command=self.mostrar_login).pack(fill="x", pady=3)
        tk.Button(self.contenedor, text="Salir del programa", command=self.salir).pack(fill="x", pady=3)

        self.entry_cantidad.focus_set()

    def sacar(self):
        texto = self.entry_cantidad.get().strip()
        try:
            cantidad = int(texto)
        except ValueError:
            self.lbl_estado.config(text="Debe ingresar un número entero", fg="red")
            return

        ok, mensaje = self.banco.sacar_dinero(self.usuario_actual, cantidad)
        saldo = self.banco.buscar(self.usuario_actual).saldo
        self.lbl_saldo.config(text=f"Saldo: {saldo}")
        self.lbl_estado.config(text=mensaje, fg="green" if ok else "red")
        self.entry_cantidad.delete(0, tk.END)

    def salir(self):
        if messagebox.askyesno("Salir", "¿Desea salir del programa?"):
            self.destroy()


if __name__ == "__main__":
    ana = Usuario("Ana", "1234", 1000)
    juan = Usuario("Juan", "5678", 2000)
    rodrigo = Usuario("Rodrigo", "9101", 3000)

    banco = Banco(usuarios=[ana, juan, rodrigo])
    AppBanco(banco).mainloop()
