"""
basedatos.py

Este módulo define una clase utilitaria para trabajar con SQLite a través de Peewee.

La clase `BaseDeDatos` encapsula:
- La construcción de la ruta al archivo .db dentro del directorio del módulo.
- La ejecución de SQL crudo (queries directas), devolviendo resultados de forma simple.

Nota:
    En el resto del proyecto se utilizan también modelos Peewee (ORM). Esta clase
    sirve como alternativa para casos donde se prefiera ejecutar SQL directo.
"""

from peewee import SqliteDatabase
import os


class BaseDeDatos:
    """
    Wrapper simple alrededor de `peewee.SqliteDatabase` para ejecutar SQL crudo.

    Args:
        nombre_db (str): Nombre del archivo de base de datos (por ejemplo, "app.db").
            Se asume que dicho archivo vive en el mismo directorio que este módulo.

    Attributes:
        db (SqliteDatabase): Instancia de base de datos Peewee conectada al archivo SQLite.
    """

    def __init__(self, nombre_db):
        """
        Inicializa la conexión a una base SQLite ubicada en el directorio del módulo.

        Args:
            nombre_db (str): Nombre del archivo de base de datos.
        """
        ruta = os.path.join(os.path.dirname(__file__), nombre_db)
        self.db = SqliteDatabase(ruta)

    def ejecutar(self, sql, params=()):
        """
        Ejecuta una sentencia SQL directa (sin ORM).

        Args:
            sql (str): Sentencia SQL a ejecutar.
            params (tuple): Parámetros posicionales para la query (placeholders).

        Returns:
            Any: Objeto devuelto por `execute_sql` (típicamente un cursor).
        """
        return self.db.execute_sql(sql, params)

    def fetchone(self, sql, params=()):
        """
        Ejecuta una query y devuelve una sola fila.

        Útil para consultas que retornan un único registro (o cuando solo interesa el primero).

        Args:
            sql (str): Query SQL.
            params (tuple): Parámetros para la query.

        Returns:
            tuple | None: La fila obtenida o None si no hay resultados.
        """
        cursor = self.db.execute_sql(sql, params)
        return cursor.fetchone()
    
    def fetchall(self, sql, params=()):
        """
        Ejecuta una query y devuelve todas las filas.

        Args:
            sql (str): Query SQL.
            params (tuple): Parámetros para la query.

        Returns:
            list[tuple]: Lista de filas (posiblemente vacía).
        """
        cursor = self.db.execute_sql(sql, params)
        return cursor.fetchall()