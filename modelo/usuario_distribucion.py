from peewee import SqliteDatabase, Model, CharField
import re
import os

# Configurar la base de datos
db = SqliteDatabase(os.path.join(os.path.dirname(__file__), "distribucion_usuarios.db"))

class UsuarioDistribucionModel(Model):
    usuario = CharField(primary_key=True)
    password = CharField()
    
    class Meta:
        database = db
        table_name = 'usuarios'

class UsuarioDistribucion:

    regex_usuario = r"^[A-Za-z]{3,20}$"
    regex_password = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&#])[A-Za-z\d@$!%*?&#]{8,}$"

    def __init__(self):
        db.create_tables([UsuarioDistribucionModel], safe=True)

    def validar_usuario(self, usuario):
        if not re.match(self.regex_usuario, usuario):
            return "Nombre inválido. Debe contener solo letras y entre 3 y 20 caracteres"
        return None

    def validar_password(self, password):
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
        try:
            user = UsuarioDistribucionModel.get(UsuarioDistribucionModel.usuario == usuario)
            return (user.password,)
        except:
            return None

    def crear(self, usuario, password):
        UsuarioDistribucionModel.create(usuario=usuario, password=password)
    
    def login(self, usuario, password):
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