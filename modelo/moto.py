"""
moto.py

Este módulo define la capa de modelo (ORM con Peewee) para gestionar motos en la
línea de producción.

Se manejan dos estados principales:
- `motos_ok`: motos aprobadas / en stock OK.
- `motos_no_ok`: motos observadas / con defecto registrado.

La clase `Moto` expone métodos de alto nivel para:
- Alta (registrar o mover a OK).
- Baja (registrar en NO OK con defecto).
- Mover una moto desde NO OK a OK.
- Buscar por número de moto.
- Listar motos OK y NO OK.
- Generar resumen de fin de día (conteos).
"""

from peewee import SqliteDatabase, Model, CharField, fn
import os

# Configurar la base de datos
db = SqliteDatabase(os.path.join(os.path.dirname(__file__), "linea_produccion.db"))


class MotoOk(Model):
    """
    Modelo ORM para motos en estado OK.

    Representa el stock de motos aprobadas.
    """
    num_moto = CharField(primary_key=True)
    num_motor = CharField()
    
    class Meta:
        database = db
        table_name = 'motos_ok'


class MotoNoOk(Model):
    """
    Modelo ORM para motos en estado NO OK.

    Representa motos rechazadas/observadas, con un defecto asociado.
    """
    num_moto = CharField(primary_key=True)
    num_motor = CharField()
    defecto = CharField()
    
    class Meta:
        database = db
        table_name = 'motos_no_ok'


class Moto:
    """
    API de dominio para gestionar motos OK / NO OK.

    Esta clase encapsula operaciones comunes que la vista/controlador necesita
    y utiliza los modelos Peewee `MotoOk` y `MotoNoOk` para persistir cambios.
    """

    defectos = [
        "Defectos pieza origen",
        "Defecto montaje",
        "Otros"
    ]
    
    def __init__(self):
        """
        Inicializa el modelo asegurando la existencia de las tablas.

        Crea (si no existen) las tablas `motos_ok` y `motos_no_ok`.
        """
        db.create_tables([MotoOk, MotoNoOk], safe=True)

    def alta(self, moto, motor):
        """
        Registra una moto como OK.

        - Inserta o reemplaza el registro en `motos_ok`.
        - Si la moto existía en `motos_no_ok`, la elimina de allí (pasa a OK).

        Args:
            moto (str): Número/ID de moto.
            motor (str): Número/ID de motor.

        Returns:
            bool: True si la operación se realizó correctamente, False en caso contrario.
        """
        if not moto or not motor:
            return False
        
        try:
            MotoOk.replace(num_moto=moto, num_motor=motor).execute()
            MotoNoOk.delete().where(MotoNoOk.num_moto == moto).execute()
            return True
        except:
            return False

    def baja(self, moto, motor, defecto):
        """
        Registra una moto como NO OK con un defecto.

        En esta implementación `defecto` se espera como índice (1..N) enviado por UI,
        y se traduce a un texto usando la lista `Moto.defectos`.

        Args:
            moto (str): Número/ID de moto.
            motor (str): Número/ID de motor.
            defecto (str | int): Índice (1-based) del defecto seleccionado.

        Returns:
            bool: True si se registró correctamente, False si hay error de formato o rango.
        """
        try:
            prueba = int(defecto) - 1
            if prueba < 0 or prueba >= len(self.defectos):
                return False
            
            defecto = self.defectos[prueba]
            MotoNoOk.replace(num_moto=moto, num_motor=motor, defecto=defecto).execute()
            return True
        except ValueError:
            return False

    def mover_a_ok(self, moto):
        """
        Mueve una moto desde NO OK a OK.

        Busca la moto en `motos_no_ok`, la elimina de esa tabla y la inserta/reemplaza
        en `motos_ok`.

        Args:
            moto (str): Número/ID de moto a mover.

        Returns:
            bool: True si se movió correctamente, False si no existe o falla la operación.
        """
        try:
            moto_no_ok = MotoNoOk.get(MotoNoOk.num_moto == moto)
            MotoNoOk.delete().where(MotoNoOk.num_moto == moto).execute()
            MotoOk.replace(num_moto=moto_no_ok.num_moto, num_motor=moto_no_ok.num_motor).execute()
            return True
        except:
            return False
    
    def buscar(self, moto):
        """
        Busca una moto por número e informa su estado.

        Orden de búsqueda:
        1) `motos_ok` -> "Moto OK"
        2) `motos_no_ok` -> "Moto NO OK - Defecto: ..."

        Args:
            moto (str): Número/ID de moto.

        Returns:
            str: Mensaje indicando el estado o que no fue encontrada.
        """
        try:
            MotoOk.get(MotoOk.num_moto == moto)
            return "Moto OK"
        except:
            pass
        
        try:
            moto_no_ok = MotoNoOk.get(MotoNoOk.num_moto == moto)
            return f"Moto NO OK - Defecto: {moto_no_ok.defecto}"
        except:
            return "Moto no encontrada"
    
    def listar_ok(self):
        """
        Lista todas las motos en estado OK.

        Returns:
            list[tuple[str, str]]: Lista de tuplas (num_moto, num_motor).
        """
        return [(m.num_moto, m.num_motor) for m in MotoOk.select()]
    
    def listar_no_ok(self):
        """
        Lista todas las motos en estado NO OK.

        Returns:
            list[tuple[str, str, str]]: Lista de tuplas (num_moto, num_motor, defecto).
        """
        return [(m.num_moto, m.num_motor, m.defecto) for m in MotoNoOk.select()]
    
    def final_dia(self):
        """
        Genera un resumen simple de fin de día (conteo de registros).

        Returns:
            tuple[int, int]: (cantidad_ok, cantidad_no_ok)
        """
        contador_ok = MotoOk.select(fn.COUNT('*')).scalar()
        contador_no_ok = MotoNoOk.select(fn.COUNT('*')).scalar()
        return contador_ok, contador_no_ok