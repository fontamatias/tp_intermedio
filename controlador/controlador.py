"""
controlador.py

Este módulo define el controlador principal del sistema.

Responsabilidades principales:
- Gestionar el inicio de sesión del usuario principal.
- Servir de intermediario entre la vista del sistema y el modelo de motos.
- Exponer operaciones de negocio sobre motos (alta, baja, mover a OK, búsqueda,
  listados y resumen de fin de día).
- Incluir una acción de UI (cambiar color de fondo) usada por la vista.
"""

from modelo.usuario import Usuario
from modelo.moto import Moto
from vista.sistemavista import Sistema
import random


class Controlador:
    """
    Controlador principal de la aplicación.

    Coordina:
    - Autenticación del usuario (Modelo: Usuario).
    - Operaciones sobre el estado de motos (Modelo: Moto).
    - Navegación/arranque de la interfaz principal (Vista: Sistema).

    La lógica específica de validación y manipulación de datos se delega a los
    modelos; el controlador ofrece una API simple para la vista.
    """

    def __init__(self):
        """
        Inicializa el controlador creando instancias de los modelos base.

        Atributos:
            usuario_model (Usuario): Modelo responsable del login/autenticación.
            moto_model (Moto): Modelo responsable del CRUD y flujos sobre motos.
        """
        self.usuario_model = Usuario()
        self.moto_model = Moto()

    def login(self, usuario, password, ventana):
        """
        Inicia sesión en el sistema principal.

        Valida credenciales con el modelo Usuario. Si son correctas, cierra la
        ventana de login y abre la vista principal del sistema.

        Args:
            usuario (str): Nombre de usuario.
            password (str): Contraseña.
            ventana: Ventana actual de la UI (por ejemplo, Tkinter) a cerrar
                si el login es exitoso.

        Returns:
            str | None: Mensaje de error si el login falla, o None si fue exitoso.
        """
        error = self.usuario_model.login(usuario, password)
        if error:
            return error

        ventana.destroy()
        Sistema(self, usuario)
        return None

    def alta(self, moto, motor):
        """
        Da de alta (registra) una moto en el sistema.

        Args:
            moto: Identificador/datos de la moto (según el modelo).
            motor: Identificador/datos del motor (según el modelo).

        Returns:
            Any: Resultado devuelto por Moto.alta().
        """
        return self.moto_model.alta(moto, motor)

    def baja(self, moto, motor, defecto):
        """
        Da de baja una moto, usualmente por defecto o descarte.

        Args:
            moto: Identificador/datos de la moto.
            motor: Identificador/datos del motor.
            defecto: Información sobre el defecto o motivo de baja.

        Returns:
            Any: Resultado devuelto por Moto.baja().
        """
        return self.moto_model.baja(moto, motor, defecto)

    def mover_a_ok(self, moto):
        """
        Cambia el estado de una moto a 'OK' (apta/validada), delegando en el modelo.

        Args:
            moto: Identificador de la moto a mover a OK.

        Returns:
            Any: Resultado devuelto por Moto.mover_a_ok().
        """
        return self.moto_model.mover_a_ok(moto)

    def buscar(self, moto):
        """
        Busca una moto en el sistema según el criterio provisto.

        Args:
            moto: Criterio o identificador de búsqueda (según el modelo).

        Returns:
            Any: Resultado devuelto por Moto.buscar().
        """
        return self.moto_model.buscar(moto)

    def listar_ok(self):
        """
        Lista las motos en estado OK.

        Returns:
            Any: Resultado devuelto por Moto.listar_ok().
        """
        return self.moto_model.listar_ok()

    def listar_no_ok(self):
        """
        Lista las motos que NO están en estado OK (por ejemplo, en revisión o con defectos).

        Returns:
            Any: Resultado devuelto por Moto.listar_no_ok().
        """
        return self.moto_model.listar_no_ok()
    
    def resumen(self):
        """
        Obtiene un resumen/estado de fin de día.

        Este método delega en el modelo la generación del resumen.

        Returns:
            Any: Resultado devuelto por Moto.final_dia().
        """
        return self.moto_model.final_dia()
    
    def cambiar_color(self, root):
        """
        Cambia el color de fondo (botón 'Sorpresa').

        Selecciona aleatoriamente un color de una lista predefinida y lo aplica
        como background a la ventana principal.

        Args:
            root: Objeto de ventana (por ejemplo, Tkinter root) sobre el cual
                se aplicará el cambio de color.
        """
        colores = ["#FFC0CB", "#ADD8E6", "#90EE90", "#FFFFE0", "#D3D3D3", "#9F24E3"]
        root.configure(bg=random.choice(colores))