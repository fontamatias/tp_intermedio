"""
Punto de entrada de la aplicación.

Este módulo crea la instancia del controlador principal (`Controlador`) y
lanza la vista de login (`Login`), inyectando el controlador para que la vista
pueda invocar la lógica de negocio y coordinar el flujo de la aplicación.

Ejecución:
    python main.py
"""

from controlador.controlador import Controlador
from vista.loginvista import Login


if __name__ == "__main__":
    # Inicializa el controlador y arranca la pantalla de login.
    controlador = Controlador()
    Login(controlador)