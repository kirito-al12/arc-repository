import datetime
import hashlib
import usuarios.conexion as conexion

connect = conexion.conectar()
database = connect[0]
cursor = connect[1]

class Usuario:

    def __init__(self, nombre="", apellidos="", email="", password="",
                 rol=None, idcargo_fk=None, ficha=None):
        self.nombre = nombre
        self.apellidos = apellidos
        self.email = email
        self.password = password
        self.rol = rol
        self.idcargo_fk = idcargo_fk
        self.ficha = ficha

    def _cifrar_password(self):
        return hashlib.sha256(self.password.encode("utf8")).hexdigest()

    def registrar(self):
        fecha = datetime.date.today()

        sql = (
            "INSERT INTO usuarios "
            "(nombre, apellidos, email, password, rol, idcargo_fk, ficha, fecha) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        )
        datos = (self.nombre, self.apellidos, self.email, self._cifrar_password(),
                 self.rol, self.idcargo_fk, self.ficha, fecha)

        try:
            cursor.execute(sql, datos)
            database.commit()
            return [cursor.rowcount, self]
        except Exception as e:
            database.rollback()
            print(f"\n(Detalle del error: {e})")  # p. ej. email repetido
            return [0, self]

    def identificar(self):
        # Orden de columnas: 0 id, 1 nombre, 2 apellidos, 3 email,
        # 4 password, 5 rol, 6 idcargo_fk, 7 ficha, 8 fecha
        sql = "SELECT * FROM usuarios WHERE email = %s AND password = %s"
        cursor.execute(sql, (self.email, self._cifrar_password()))
        return cursor.fetchone()
"""
    def consultar_regional(self):
        sql = "SELECT * FROM regional"
        cursor.execute(sql)
        return cursor.fetchall()
"""