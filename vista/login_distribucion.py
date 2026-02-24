"""
login_distribucion.py

Vista (UI) de login para el subsistema de Distribución usando Tkinter.

Responsabilidades:
- Solicitar usuario y contraseña.
- Delegar la validación/autenticación al controlador.
- Mostrar mensajes de error cuando el login falla.

Nota:
    Esta ventana se cierra desde el controlador cuando el login es exitoso,
    y luego se abre la vista principal de distribución.
"""

import tkinter as tk
from tkinter import messagebox


class LoginDistribucion:
    """
    Ventana de acceso para Distribución.

    Args:
        controlador: ControladorDistribucion (o compatible) con un método:
            login(usuario, password, ventana) -> str | None

    Attributes:
        root (tk.Tk): Ventana principal de login.
        usuario (tk.Entry): Entrada para nombre de usuario.
        password (tk.Entry): Entrada para contraseña (oculta).
    """

    def __init__(self, controlador):
        """
        Construye la interfaz del login y arranca el loop principal.

        Nota:
            Este constructor llama a `self.root.mainloop()`.
        """
        self.controlador = controlador

        self.root = tk.Tk()
        self.root.title("Acceso Distribución")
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
        Ejecuta el intento de login usando los datos ingresados por el usuario.

        Llama al controlador pasando también la ventana (`self.root`) para que,
        en caso de éxito, el controlador pueda cerrarla y abrir la siguiente vista.

        Si el controlador devuelve un error (str), se muestra en un messagebox.
        """
        error = self.controlador.login(
            self.usuario.get(),
            self.password.get(),
            self.root
        )

        if error:
            messagebox.showerror("Error", error)