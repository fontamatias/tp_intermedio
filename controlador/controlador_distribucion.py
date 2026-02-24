"""
controlador_distribucion.py

Este módulo contiene el controlador del subsistema de Distribución.

Responsabilidades principales:
- Gestionar el inicio de sesión del usuario de distribución.
- Coordinar la interacción entre la vista de distribución y los modelos
  relacionados a ventas/stock.
- Exponer métodos de alto nivel para listar stock, crear pedidos y listar ventas.
"""

from modelo.usuario_distribucion import UsuarioDistribucion
from modelo.venta import Venta


class ControladorDistribucion:
    """
    Controlador de la sección de Distribución.

    Actúa como intermediario entre:
    - La vista (UI) del área de distribución.
    - Los modelos de dominio (UsuarioDistribucion y Venta).

    No implementa reglas complejas por sí mismo: delega la validación y
    persistencia a los modelos, y se encarga de la navegación entre pantallas.
    """

    def __init__(self):
        """
        Inicializa el controlador creando instancias de los modelos necesarios.

        Atributos:
            usuario_model (UsuarioDistribucion): Modelo encargado de la autenticación
                y validaciones del usuario de distribución.
            venta_model (Venta): Modelo encargado de operaciones de stock y ventas.
        """
        self.usuario_model = UsuarioDistribucion()
        self.venta_model = Venta()

    def login(self, usuario, password, ventana):
        """
        Inicia sesión en el sistema de distribución.

        Valida credenciales utilizando el modelo UsuarioDistribucion. Si las
        credenciales son correctas, cierra la ventana actual y abre la vista
        de distribución.

        Args:
            usuario (str): Nombre de usuario.
            password (str): Contraseña.
            ventana: Ventana actual de la UI (por ejemplo, una ventana de Tkinter)
                que debe cerrarse si el login es exitoso.

        Returns:
            str | None: Devuelve un mensaje de error (str) si falla el login,
            o None si el login fue exitoso.
        """
        error = self.usuario_model.login(usuario, password)
        if error:
            return error

        ventana.destroy()
        # la vista de distribución será la que muestre el stock y permita vender
        from vista.distribucionvista import DistribucionVista
        DistribucionVista(self, usuario)
        return None

    def listar_stock(self):
        """
        Obtiene el stock disponible desde el modelo de ventas.

        Returns:
            Any: Estructura devuelta por el modelo (por ejemplo, lista/tupla/dict)
            con la información de stock. El formato exacto depende de Venta.listar_stock().
        """
        return self.venta_model.listar_stock()

    def crear_pedido(self, num_moto, num_chasis, cantidad, comprador, darsena):
        """
        Crea un pedido/venta a partir de los datos ingresados en la vista.

        Este método delega la creación al modelo Venta, que debería encargarse de:
        - Validaciones (existencia de stock, valores válidos, etc.).
        - Persistencia / registro de la operación.

        Args:
            num_moto: Identificador o número de moto.
            num_chasis: Identificador o número de chasis.
            cantidad (int): Cantidad solicitada.
            comprador (str): Nombre o identificador del comprador.
            darsena (str | int): Dársena o sector/logística asociada al pedido.

        Returns:
            Any: Resultado devuelto por Venta.crear_pedido(), típicamente un mensaje
            de éxito/error o un objeto con el estado de la operación.
        """
        return self.venta_model.crear_pedido(num_moto, num_chasis, cantidad, comprador, darsena)

    def listar_ventas(self):
        """
        Lista las ventas/pedidos registrados.

        Returns:
            Any: Estructura devuelta por Venta.listar_ventas() con la información
            de ventas. El formato exacto depende del modelo.
        """
        return self.venta_model.listar_ventas()