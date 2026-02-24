"""
loginvista.py

Vista (UI) de login para el sistema principal (línea de producción) usando Tkinter.

Responsabilidades:
- Solicitar credenciales (usuario y contraseña).
- Delegar autenticación/validación al controlador principal.
- Mostrar errores si el login falla.

Nota:
    Si el login es exitoso, el controlador destruye esta ventana y abre `Sistema`.
"""

import tkinter as tk
from tkinter import messagebox


class Login:
    """
    Ventana de acceso a la línea de producción.

    Args:
        controlador: Controlador (o compatible) con:
            login(usuario, password, ventana) -> str | None

    Attributes:
        root (tk.Tk): Ventana principal de login.
        usuario (tk.Entry): Entrada para nombre de usuario.
        password (tk.Entry): Entrada para contraseña (oculta).
    """

    def __init__(self, controlador):
        """
        Construye la interfaz de login y arranca el loop principal.

        Nota:
            Este constructor llama a `self.root.mainloop()`.
        """
        self.controlador = controlador

        self.root = tk.Tk()
        self.root.title("Acceso a linea de produccion")
        self.root.geometry("350x250")
        self.root.config(bg="#222")

        tk.Label(self.root, text="Usuario", fg="white", bg="#222").pack()
        self.usuario = tk.Entry(self.root)
        self.usuario.pack()

        tk.Label(self.root, text="Contraseña:", fg="white", bg="#222").pack()
        self.password = tk.Entry(self.root, show="*")
        self.password.pack()

        tk.Button(
            self.root,
            text="ingresar",
            command=self.login,
            bg="#00A884",
            fg="white",
            width=20
        ).pack()
        
        self.root.mainloop()

    def login(self):
        """
        Ejecuta el intento de login usando los datos del formulario.

        Si el controlador devuelve un error (str), se muestra en un messagebox.
        En caso contrario, el controlador se encarga de cerrar esta ventana
        y abrir la vista principal.
        """
        error = self.controlador.login(
            self.usuario.get(),
            self.password.get(),
            self.root
        )

        if error:
            messagebox.showerror("Error", error)