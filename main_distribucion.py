"""
Punto de entrada de la aplicación de Distribución.

Este módulo inicializa el controlador principal de la capa de negocio
(`ControladorDistribucion`) y lanza la interfaz de login (`LoginDistribucion`),
inyectando el controlador para que la vista pueda delegar acciones y acceder
a la lógica de la aplicación.

Ejecución:
    python main.py
"""

from controlador.controlador_distribucion import ControladorDistribucion
from vista.login_distribucion import LoginDistribucion


if __name__ == "__main__":
    # Se crea el controlador y se inyecta en la vista inicial (login) para
    # mantener separadas las responsabilidades (MVC).
    controlador = ControladorDistribucion()
    LoginDistribucion(controlador)