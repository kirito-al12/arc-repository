import datetime
import usuarios.usuario as modelo

# Todos los cargos (ids de la tabla cargos)
CARGOS = {
    1: "Aseguramiento de Calidad",
    2: "Coordinador de bienestar",
    3: "Egresado",
    4: "Aprendiz",
    5: "Instructor",
    6: "Instructor SENOVA",
    7: "Subdirector",
}
CARGO_ASEG_CALIDAD = 1
CARGO_APRENDIZ = 4  # solo el aprendiz escribe ficha


def pedir_campo(mensaje):
    """Repite la pregunta hasta que el usuario escriba algo."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print("\nEste campo es obligatorio.")


class Acciones:

    def registro(self):
        print("\nRegistro de usuarios al sistema ARC")
        nombre = pedir_campo("¿Cuál es tu nombre?: ")
        apellidos = pedir_campo("¿Cuáles son tus apellidos?: ")
        email = pedir_campo("Introduce tu email: ")
        password = pedir_campo("Introduce tu contraseña: ")

        # Elegir cargo (el rol se deduce del cargo)
        print("\nElige tu cargo:")
        for id_cargo, nombre_cargo in CARGOS.items():
            print(f"{id_cargo}) {nombre_cargo}")

        while True:
            try:
                idcargo_fk = int(input("Cargo: ").strip())
            except ValueError:
                print("\nEl cargo debe ser un número de los que se muestran.")
                continue

            if idcargo_fk in CARGOS:
                break
            print("\nCargo no válido.")

        # Aseguramiento de calidad -> rol aseg. Calidad; los demás -> evaluador
        if idcargo_fk == CARGO_ASEG_CALIDAD:
            rol = "aseg. Calidad"
        else:
            rol = "evaluador"

        # Solo el aprendiz escribe ficha; los demás quedan en NULL
        ficha = None
        if idcargo_fk == CARGO_APRENDIZ:
            ficha = pedir_campo("Número de ficha: ")

        usuario = modelo.Usuario(nombre, apellidos, email, password, rol, idcargo_fk, ficha)
        resultado = usuario.registrar()

        if resultado[0] >= 1:
            print(f"\nPerfecto {usuario.nombre}, te has registrado con el email {usuario.email}")
        else:
            print("\nNo te has registrado correctamente (¿el email ya existe?).")

    def login(self):
        print("\nIdentifícate en el sistema...")
        email = pedir_campo("Introduce tu email: ")
        password = pedir_campo("Introduce tu contraseña: ")

        try:
            usuario = modelo.Usuario(email=email, password=password)
            login = usuario.identificar()
        except Exception as e:
            print(f"\nError al conectar con la base de datos: {e}")
            return

        if login:
            print(f"\nBienvenido {login[1]} ({login[5]}), "
                  f"has ingresado correctamente el {datetime.date.today()}")
            self.proximasAcciones(login)
        else:
            print("\nEmail o contraseña incorrectos.")

    def proximasAcciones(self, usuario):
        # usuario[5] = rol
        if usuario[5] == "aseg. Calidad":
            self.menu_aseguramiento(usuario)
        else:
            self.menu_evaluador(usuario)

    def menu_aseguramiento(self, usuario):
        while True:
            print(
                "\n----- Menu Aseguramiento de la calidad ---\n"
                "1) Añadir registro calificado\n"
                "2) Evaluaciones\n"
                "3) Evaluadores\n"
                "4) Cerrar sesión"
            )
            opcion = input("Elige una opción: ").strip()

            if opcion == "1":
                self.anadir_registro_calificado(usuario)
            elif opcion == "2":
                self.evaluaciones(usuario)
            elif opcion == "3":
                self.evaluadores(usuario)
            elif opcion == "4":
                print("\nSesión cerrada.")
                break
            else:
                print("\nOpción no válida.")

    def menu_evaluador(self, usuario):
        while True:
            print(
                "\n----- Menu Evaluador ---\n"
                "1) Ver evaluaciones asignadas\n"
                "2) Cerrar sesión"
            )
            opcion = input("Elige una opción: ").strip()

            if opcion == "1":
                self.ver_evaluaciones_asignadas(usuario)
            elif opcion == "2":
                print("\nSesión cerrada.")
                break
            else:
                print("\nOpción no válida.")

    # Pendientes de implementar
    def anadir_registro_calificado(self, usuario):
        print("\n(Añadir registro calificado: pendiente de implementar)")

    def evaluaciones(self, usuario):
        print("\n(Evaluaciones: pendiente de implementar)")

    def evaluadores(self, usuario):
        print("\n(Evaluadores: pendiente de implementar)")

    def ver_evaluaciones_asignadas(self, usuario):
        print("\n(Evaluaciones asignadas: pendiente de implementar)")
