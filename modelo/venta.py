"""
venta.py

Modelo de ventas/pedidos para el sistema.

Contiene:
- `VentaModel`: modelo ORM Peewee asociado a la tabla `ventas`.
- `Venta`: clase de dominio que expone operaciones:
    - Listar stock disponible (motos OK).
    - Generar número de pedido diario.
    - Crear un pedido (registrar venta y descontar stock).
    - Listar ventas registradas.

Suposición importante del esquema:
    Cada moto es una unidad única, por lo tanto `cantidad` debe ser 1.
"""

from peewee import SqliteDatabase, Model, CharField, IntegerField, AutoField
from datetime import date
import os

# Configurar la base de datos
db = SqliteDatabase(os.path.join(os.path.dirname(__file__), "linea_produccion.db"))


class VentaModel(Model):
    """
    Modelo ORM Peewee para la tabla `ventas`.

    Guarda el historial de pedidos/ventas con datos básicos de logística.
    """
    id = AutoField()
    pedido_num = CharField()
    num_moto = CharField()
    num_chasis = CharField()
    cantidad = IntegerField()
    comprador = CharField()
    darsena = CharField()
    fecha = CharField()
    
    class Meta:
        database = db
        table_name = 'ventas'


class Venta:
    """
    API de dominio para gestionar pedidos y ventas.

    Encapsula reglas de negocio simples:
    - Solo se puede vender una moto si está en stock (tabla `motos_ok`).
    - Cada moto es única, así que la cantidad aceptada es 1.
    - Al crear un pedido, se registra en `ventas` y se elimina del stock.
    """

    def __init__(self):
        """
        Inicializa el modelo asegurando la existencia de la tabla de ventas.
        """
        db.create_tables([VentaModel], safe=True)

    def listar_stock(self):
        """
        Lista el stock disponible para venta.

        Importa `MotoOk` dentro del método para evitar dependencias circulares
        entre módulos.

        Returns:
            list[tuple[str, str]]: Lista de (num_moto, num_motor) disponibles.
        """
        # Importar aquí para evitar dependencias circulares
        from modelo.moto import MotoOk
        return [(m.num_moto, m.num_motor) for m in MotoOk.select()]

    def generar_num_pedido(self):
        """
        Genera un número de pedido simple basado en la fecha y un contador diario.

        Formato:
            YYYYMMDD-<n>

        Donde `<n>` es la cantidad de pedidos ya registrados en el día + 1.

        Returns:
            str: Número de pedido generado.
        """
        # Genera un número de pedido simple: YYYYMMDD-<contador del día>
        hoy = date.today().isoformat().replace("-", "")
        contador = VentaModel.select().where(VentaModel.fecha == date.today().isoformat()).count()
        return f"{hoy}-{contador + 1}"

    def crear_pedido(self, num_moto, num_chasis, cantidad, comprador, darsena):
        """
        Crea un pedido/venta si la moto está disponible en stock.

        Validaciones:
        - Debe existir `num_moto`.
        - La moto debe existir en `MotoOk` (stock).
        - `cantidad` debe ser 1 (esquema de unidad única).

        Efectos:
        - Inserta un registro en la tabla `ventas`.
        - Elimina la moto del stock (`MotoOk`) para reflejar que fue vendida.

        Args:
            num_moto (str): Número/ID de moto a vender.
            num_chasis (str): Número/ID de chasis (dato de la operación).
            cantidad (str | int): Cantidad solicitada (debe ser 1).
            comprador (str): Comprador asociado a la venta.
            darsena (str): Dársena/sector logístico.

        Returns:
            tuple[bool, str]:
                - (True, pedido_num) si se creó correctamente.
                - (False, mensaje_error) si falla por validación o stock.
        """
        from modelo.moto import MotoOk
        
        # Verifica que la moto exista en stock
        if not num_moto:
            return False, "Falta número de moto"

        try:
            MotoOk.get(MotoOk.num_moto == num_moto)
        except:
            return False, "La moto no está en stock"

        # En el esquema actual cada moto es una unidad única
        if cantidad is None or int(cantidad) < 1:
            return False, "Cantidad inválida"
        if int(cantidad) != 1:
            return False, "En este esquema cada moto es una unidad; la cantidad debe ser 1"

        pedido_num = self.generar_num_pedido()
        fecha = date.today().isoformat()

        VentaModel.create(
            pedido_num=pedido_num,
            num_moto=num_moto,
            num_chasis=num_chasis,
            cantidad=int(cantidad),
            comprador=comprador,
            darsena=darsena,
            fecha=fecha
        )

        # Quitar la moto del stock (se considera vendida)
        MotoOk.delete().where(MotoOk.num_moto == num_moto).execute()

        return True, pedido_num

    def listar_ventas(self):
        """
        Lista las ventas registradas, ordenadas por fecha (desc) e id (desc).

        Returns:
            list[tuple]: Tuplas con:
                (id, pedido_num, num_moto, num_chasis, cantidad, comprador, darsena, fecha)
        """
        return [(v.id, v.pedido_num, v.num_moto, v.num_chasis, v.cantidad, v.comprador, v.darsena, v.fecha) 
                for v in VentaModel.select().order_by(VentaModel.fecha.desc(), VentaModel.id.desc())]