import datetime
import usuarios.usuario as modelo

CARGO_ASEG_CALIDAD = 1
CARGOS_EVALUADOR = {
    2: "Coordinador de bienestar",
    3: "Egresado",
    4: "Aprendiz",
    5: "Instructor",
    6: "Instructor SENOVA",
    7: "Subdirector",
}
CARGO_APRENDIZ = 4  


class Acciones:

    def registro(self):
        print("\nRegistro de usuarios al sistema ARC")
        nombre = input("¿Cuál es tu nombre?: ").strip()
        apellidos = input("¿Cuáles son tus apellidos?: ").strip()
        email = input("Introduce tu email: ").strip()
        password = input("Introduce tu contraseña: ").strip()

        if not (nombre and apellidos and email and password):
            print("\nTodos los campos son obligatorios.")
            return

        # elegir rol
        print("\nElige tu rol:\n1) Aseguramiento de la calidad\n2) Evaluador")
        opcion_rol = input("Rol: ").strip()

        if opcion_rol == "1":
            #para que calidad se salte el cargo y rol
            rol = "aseg. Calidad"
            idcargo_fk = CARGO_ASEG_CALIDAD
            ficha = None

        elif opcion_rol == "2":
            rol = "evaluador"
            print("\nElige tu cargo:")
            for id_cargo, nombre_cargo in CARGOS_EVALUADOR.items():
                print(f"{id_cargo}) {nombre_cargo}")

            try:
                idcargo_fk = int(input("Cargo: ").strip())
            except ValueError:
                print("\nEl cargo debe ser un número de los que se muestran.")
                return

            if idcargo_fk not in CARGOS_EVALUADOR:
                print("\nCargo no válido.")
                return

            
            ficha = None
            if idcargo_fk == CARGO_APRENDIZ:
                while True:
                    ficha = input("Número de ficha: ").strip()
                    if ficha:
                        break
                    print("\nLa ficha es obligatoria para aprendices.")
        else:
            print("\nRol no válido. Debes elegir 1 o 2.")
            return

        usuario = modelo.Usuario(nombre, apellidos, email, password, rol, idcargo_fk, ficha)
        resultado = usuario.registrar()

        if resultado[0] >= 1:
            print(f"\nPerfecto {usuario.nombre}, te has registrado con el email {usuario.email}")
        else:
            print("\nNo te has registrado correctamente (¿el email ya existe?).")

    def login(self):
        print("\nIdentifícate en el sistema...")
        email = input("Introduce tu email: ").strip()
        password = input("Introduce tu contraseña: ").strip()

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
        if usuario[5] == "aseg. Calidad":
            self.menu_aseguramiento(usuario)
        else:
            self.menu_evaluador(usuario)

    def menu_aseguramiento(self, usuario):
        while True:
            print(
                "\n--- Menú Aseguramiento de la calidad ---\n"
                "1) Añadir programa\n"
                "2) Evaluaciones\n"
                "3) Evaluadores\n"
                "4) Cerrar sesión"
            )
            opcion = input("Elige una opción: ").strip()

            if opcion == "1":
                self.anadir_programa(usuario)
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
                "\n--- Menú Evaluador ---\n"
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

    def anadir_programa(self, usuario):
        print("\n(Añadir programa: pendiente de implementar)")

    def evaluaciones(self, usuario):
        print("\n(Evaluaciones: pendiente de implementar)")

    def evaluadores(self, usuario):
        print("\n(Evaluadores: pendiente de implementar)")

    def ver_evaluaciones_asignadas(self, usuario):
        print("\n(Evaluaciones asignadas: pendiente de implementar)")