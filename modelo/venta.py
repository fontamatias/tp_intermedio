from peewee import SqliteDatabase, Model, CharField, IntegerField, AutoField
from datetime import date
import os

# Configurar la base de datos
db = SqliteDatabase(os.path.join(os.path.dirname(__file__), "linea_produccion.db"))

class VentaModel(Model):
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
    def __init__(self):
        db.create_tables([VentaModel], safe=True)

    def listar_stock(self):
        # Importar aquí para evitar dependencias circulares
        from modelo.moto import MotoOk
        return [(m.num_moto, m.num_motor) for m in MotoOk.select()]

    def generar_num_pedido(self):
        # Genera un número de pedido simple: YYYYMMDD-<contador del día>
        hoy = date.today().isoformat().replace("-", "")
        contador = VentaModel.select().where(VentaModel.fecha == date.today().isoformat()).count()
        return f"{hoy}-{contador + 1}"

    def crear_pedido(self, num_moto, num_chasis, cantidad, comprador, darsena):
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
        return [(v.id, v.pedido_num, v.num_moto, v.num_chasis, v.cantidad, v.comprador, v.darsena, v.fecha) 
                for v in VentaModel.select().order_by(VentaModel.fecha.desc(), VentaModel.id.desc())]