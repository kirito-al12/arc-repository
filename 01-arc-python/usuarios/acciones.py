import datetime
import usuarios.sobras as sobras
import direccion_general.cargar_programas as carga_programas
import usuarios.usuario as modelo
from registros_calificados.consultas import consultar_programas_por_centro
from registros_calificados.fechas_alertas import calcular_fechas_registro
from autoevaluacion.gestion import iniciar_autoevaluacion
from autoevaluacion.evidencias import registrar_evidencia_documental

# Todos los cargos (ids de la tabla cargos)
CARGOS = {
    1: "Aseguramiento de Calidad",
    2: "Coordinador de bienestar",
    3: "Egresado",
    4: "Aprendiz",
    5: "Instructor",
    6: "Instructor SENOVA",
    7: "Subdirector",
    8: "Dirección General",
}

CARGO_ASEG_CALIDAD = 1
CARGO_APRENDIZ = 4  # solo el aprendiz escribe ficha
CARGO_DIR_GENERAL = 8



class Acciones:

    def __init__(self):
        # Almacén temporal en sesión para evidencias creadas en ejecución
        self.evidencias_sesion = []
        self.autoevaluacion_activa = None

    def registro(self):
        print("\nRegistro de usuarios al sistema ARC")
        nombre = sobras.pedir_campo("¿Cuál es tu nombre?: ")
        apellidos = sobras.pedir_campo("¿Cuáles son tus apellidos?: ")
        email = sobras.pedir_campo("Introduce tu email: ")
        password = sobras.pedir_campo("Introduce tu contraseña: ")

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

        if idcargo_fk == CARGO_ASEG_CALIDAD:
            rol = "aseg. Calidad"
        elif idcargo_fk == CARGO_DIR_GENERAL:
            rol = "direccion_general"
        else:
            rol = "evaluador"

        ficha = None
        if idcargo_fk == CARGO_APRENDIZ:
            ficha = sobras.pedir_campo("Número de ficha: ")

        usuario = modelo.Usuario(nombre, apellidos, email, password, rol, idcargo_fk, ficha)
        resultado = usuario.registrar()

        if resultado[0] >= 1:
            print(f"\nPerfecto {usuario.nombre}, te has registrado con el email {usuario.email}")
        else:
            print("\nNo te has registrado correctamente (¿el email ya existe?).")

    def login(self):
        print("\nIdentifícate en el sistema...")
        email = sobras.pedir_campo("Introduce tu email: ")
        password = sobras.pedir_campo("Introduce tu contraseña: ")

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
        rol = usuario[5]
        if rol == "aseg. Calidad":
            self.menu_aseguramiento(usuario)
        elif rol == "direccion_general":
            self.menu_direccion_general(usuario)
        else:
            self.menu_evaluador(usuario)

    def menu_direccion_general(self, usuario):
            while True:
                print(
                    "\n----- Menú Dirección General (Nivel Nacional) ---\n"
                    "1) Subir programas a nivel nacional (individual o masivo .xlsx)\n"
                    "2) Consultar programas existentes\n"
                    "3) Cerrar sesión"
                )
                opcion = input("Elige una opción: ").strip()

                if opcion == "1":
                    self.subir_programas_nacionales(usuario)
                elif opcion == "2":
                    self.consultar_programas_nacionales(usuario)
                elif opcion == "3":
                    print("\nSesión cerrada.")
                    break
                else:
                    print("\nOpción no válida.")

    def subir_programas_nacionales(self, usuario):
        carga_programas.cargar_programa_nivel_nacional(usuario)

    def consultar_programas_nacionales(self, usuario):
        consultar_programas_por_centro()
    def menu_aseguramiento(self, usuario):
        while True:
            print(
                "\n----- Menu Aseguramiento de la calidad ---\n"
                "1) Consultar programas por centro y fechas RC\n"
                "2) Añadir registro calificado\n"
                "3) Evaluaciones (Iniciar / Subir evidencias y asignar cargos)\n"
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

    def cargar_programa_nacional(self, usuario):
        from direccion_general.cargar_programas import cargar_programa_nivel_nacional
        cargar_programa_nivel_nacional(usuario)

    def consultar_programas(self, usuario):
        consultar_programas_por_centro()

    def anadir_registro_calificado(self, usuario):
        print("\n--- Registro Calificado (Cálculo Automático) ---")
        codigo = sobras.pedir_campo("Código del registro calificado: ")
        while True:
            texto_fecha = sobras.pedir_campo("Fecha de inicio (AAAA-MM-DD): ")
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
        while True:
            print(
                "\n--- Gestión de Autoevaluación y Evidencias ---\n"
                "1) Iniciar autoevaluación\n"
                "2) Subir evidencia documental y asignar cargos (mín. 4)\n"
                "3) Ver evidencias registradas en esta sesión\n"
                "4) Volver"
            )
            op = input("Elige una opción: ").strip()
            if op == "1":
                self.autoevaluacion_activa = iniciar_autoevaluacion(usuario)
            elif op == "2":
                registrar_evidencia_documental(self.evidencias_sesion)
            elif op == "3":
                if not self.evidencias_sesion:
                    print("\nAún no hay evidencias registradas.")
                else:
                    for i, ev in enumerate(self.evidencias_sesion, start=1):
                        print(f"{i}. [{ev['codigo']}] {ev['pregunta']} | Archivo: {ev['archivo']} | Cargos: {len(ev['cargos_asignados'])}")
            elif op == "4":
                break
            else:
                print("\nOpción no válida.")

    def evaluadores(self, usuario):
        from autoevaluacion.reportes import mostrar_reporte_calificaciones
        mostrar_reporte_calificaciones(self.evidencias_sesion)

    def ver_evaluaciones_asignadas(self, usuario):
        from evaluacion.valoracion import gestionar_valoraciones_evaluador
        gestionar_valoraciones_evaluador(usuario, self.evidencias_sesion)