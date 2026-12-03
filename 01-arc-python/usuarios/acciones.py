import datetime
import usuarios.usuario as modelo
from registros_calificados.consultas import consultar_centros, consultar_programas_por_centro
from registros_calificados.fechas_alertas import calcular_fechas_registro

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

        centros = consultar_centros()
        if not centros:
            print("\nNo hay centros disponibles para el registro.")
            return

        print("\nElige tu centro:")
        for centro in centros:
            if isinstance(centro, dict):
                id_centro = centro["id_centro"]
                nombre_centro = centro["nombre_centro"]
            else:
                id_centro, nombre_centro = centro
            print(f"{id_centro}) {nombre_centro}")

        ids_centros = {
            centro["id_centro"] if isinstance(centro, dict) else centro[0]
            for centro in centros
        }
        while True:
            try:
                idcentro_fk = int(input("Centro: ").strip())
            except ValueError:
                print("\nEl centro debe ser un número de los que se muestran.")
                continue

            if idcentro_fk in ids_centros:
                break
            print("\nCentro no válido.")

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

        usuario = modelo.Usuario(
            nombre, apellidos, email, password, rol, idcargo_fk, ficha,
            idcentro_fk=idcentro_fk,
        )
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
            print(
                f"\nBienvenido {login[1]} ({login[5]}), "
                f"has ingresado correctamente el {datetime.date.today()}"
            )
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
                "1) Consultar programas por centro y fechas RC\n"
                "2) Añadir registro calificado\n"
                "3) Evaluaciones\n"
                "4) Evaluadores / Resultados\n"
                "5) Cerrar sesión"
            )
            opcion = input("Elige una opción: ").strip()

            if opcion == "1":
                self.consultar_programas(usuario)
            elif opcion == "2":
                self.anadir_registro_calificado(usuario)
            elif opcion == "3":
                self.evaluaciones(usuario)
            elif opcion == "4":
                self.evaluadores(usuario)
            elif opcion == "5":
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

    def consultar_programas(self, usuario):
        consultar_programas_por_centro()

    def anadir_registro_calificado(self, usuario):
        print("\n--- Registro Calificado (Cálculo Automático) ---")
        codigo = pedir_campo("Código del registro calificado: ")
        while True:
            texto_fecha = pedir_campo("Fecha de inicio (AAAA-MM-DD): ")
            try:
                fecha_inicio = datetime.date.fromisoformat(texto_fecha)
                break
            except ValueError:
                print("\nFormato inválido. Usa AAAA-MM-DD (ejemplo: 2025-03-15).")

        datos = calcular_fechas_registro(fecha_inicio)
        print(f"\nCódigo RC:           {codigo}")
        print(f"Fecha inicio:        {datos['fecha_inicio']}")
        print(f"Fecha fin (7 años):  {datos['fecha_fin']}")
        print(f"Próxima evaluación:  {datos['proxima_evaluacion']}")
        print(f"Aviso renovación:    {datos['fecha_aviso_renovacion']}")
        if datos["debe_avisar_renovacion"]:
            print("[ALERTA] Ya está activo el aviso de renovación (1 año y 1 día antes del vencimiento).")

    def evaluaciones(self, usuario):
        print("\n(Evaluaciones / Autoevaluación y evidencias: pendiente de conectar a autoevaluacion/)")

    def evaluadores(self, usuario):
        print("\n(Evaluadores / Reporte por evidencia y cargo: pendiente de conectar a autoevaluacion/reportes.py)")

    def ver_evaluaciones_asignadas(self, usuario):
        print("\n(Evaluaciones asignadas: pendiente de conectar a evaluaciones/)")