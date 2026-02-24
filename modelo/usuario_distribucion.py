"""
usuario_distribucion.py

Modelo de usuarios para el subsistema de Distribución.

Características:
- Persistencia en una base SQLite separada: `distribucion_usuarios.db`.
- Validación de usuario y contraseña por expresiones regulares.
- Login con comportamiento "auto-registro":
    - Si el usuario no existe, se crea con la contraseña provista.
    - Si existe y la contraseña no coincide, se rechaza.
"""

from peewee import SqliteDatabase, Model, CharField
import re
import os

# Configurar la base de datos
db = SqliteDatabase(os.path.join(os.path.dirname(__file__), "distribucion_usuarios.db"))


class UsuarioDistribucionModel(Model):
    """
    Modelo ORM Peewee de la tabla `usuarios` para distribución.

    Campos:
        usuario: clave primaria.
        password: contraseña almacenada (en esta implementación, en texto plano).
    """
    usuario = CharField(primary_key=True)
    password = CharField()
    
    class Meta:
        database = db
        table_name = 'usuarios'


class UsuarioDistribucion:
    """
    API de dominio para autenticación de usuarios del área de distribución.

    Implementa:
    - Validación de formato de usuario y contraseña.
    - Obtención/creación de usuarios.
    - Login con auto-creación de usuario si no existe.
    """

    regex_usuario = r"^[A-Za-z]{3,20}$"
    regex_password = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&#])[A-Za-z\d@$!%*?&#]{8,}$"

    def __init__(self):
        """
        Inicializa el modelo asegurando la existencia de la tabla de usuarios.
        """
        db.create_tables([UsuarioDistribucionModel], safe=True)

    def validar_usuario(self, usuario):
        """
        Valida el formato del nombre de usuario.

        Reglas:
        - Solo letras (A-Z, a-z).
        - Longitud entre 3 y 20.

        Args:
            usuario (str): Nombre de usuario.

        Returns:
            str | None: Mensaje de error si es inválido, None si es válido.
        """
        if not re.match(self.regex_usuario, usuario):
            return "Nombre inválido. Debe contener solo letras y entre 3 y 20 caracteres"
        return None

    def validar_password(self, password):
        """
        Valida el formato de la contraseña.

        Reglas (por regex):
        - Al menos 1 minúscula.
        - Al menos 1 mayúscula.
        - Al menos 1 dígito.
        - Al menos 1 símbolo de la lista permitida.
        - Mínimo 8 caracteres.

        Args:
            password (str): Contraseña.

        Returns:
            str | None: Mensaje de error si es inválida, None si es válida.
        """
        if not re.match(self.regex_password, password):
            return (
                "Contraseña inválida.\n"
                "Debe tener:\n"
                "- Mayúscula\n"
                "- Minúscula\n"
                "- Número\n"
                "- Símbolo\n"
                "- Mínimo 8 caracteres"
            )
        return None

    def obtener(self, usuario):
        """
        Obtiene un usuario desde la base.

        Args:
            usuario (str): Nombre de usuario.

        Returns:
            tuple[str] | None: Tupla con (password,) si existe, o None si no existe.
        """
        try:
            user = UsuarioDistribucionModel.get(UsuarioDistribucionModel.usuario == usuario)
            return (user.password,)
        except:
            return None

    def crear(self, usuario, password):
        """
        Crea un usuario nuevo.

        Args:
            usuario (str): Nombre de usuario.
            password (str): Contraseña a persistir.
        """
        UsuarioDistribucionModel.create(usuario=usuario, password=password)
    
    def login(self, usuario, password):
        """
        Realiza login/registro del usuario de distribución.

        Flujo:
        1) Valida formato de usuario y contraseña.
        2) Busca el usuario en DB.
        3) Si existe y la contraseña no coincide -> error.
        4) Si no existe -> crea el usuario (auto-registro).
        5) Si todo OK -> None.

        Args:
            usuario (str): Nombre de usuario.
            password (str): Contraseña.

        Returns:
            str | None: Mensaje de error si falla, o None si el login es exitoso.
        """
        error = self.validar_usuario(usuario)
        if error:
            return error

        error = self.validar_password(password)
        if error:
            return error

        user = self.obtener(usuario)

        if user and user[0] != password:
            return "Contraseña incorrecta"

        if not user:
            self.crear(usuario, password)

        return None