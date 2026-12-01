import usuarios.usuario as modelo

class Acciones:

    def registro(self):
    print("\nRegistro usuarios al sistema arc")
    nombre = input("¿Cuál es tu nombre?: ").strip()
    apellidos = input("¿Cuáles son tus apellidos?: ").strip()
    email = input("Introduce tu email: ").strip()
    password = input("Introduce tu contraseña: ").strip()

    roles = {
        "1": "aseg. Calidad",
        "01": "aseg. Calidad",
        "2": "evaluador",
        "02": "evaluador",
    }
    print("Introduce el código de tu rol: (01) aseg. Calidad o (02) evaluador")
    opcion_rol = input("Introduce tu rol: ").strip()
    rol = roles.get(opcion_rol)

    if not rol:
        print("\nRol no válido. Debes elegir 01 o 02.")
        return

    print(
        "Introduce el ID del cargo al que perteneces:\n"
        "01) Aseguramiento de Calidad\n"
        "02) Coordinador de bienestar\n"
        "03) Egresado\n"
        "04) Aprendiz\n"
        "05) Instructor\n"
        "06) Instructor SENOVA\n"
        "07) Subdirector"
    )

    try:
        idcargo_fk = int(input("Introduce el ID del cargo: ").strip())
    except ValueError:
        print("\nEl ID del cargo debe ser un número entero.")
        return

    if idcargo_fk not in range(1, 8):
        print("\nID de cargo fuera de rango (1 a 7).")
        return

    ficha = None
    if idcargo_fk in (3, 4, 5, 6):
        ficha = input("Introduce el número de ficha (o déjalo vacío si no aplica): ").strip() or None

    usuario = modelo.Usuario(nombre, apellidos, email, password, rol, idcargo_fk, ficha)
    resultado = usuario.registrar()

    if resultado and resultado[0] >= 1:
        print(f"\nPerfecto {resultado[1].nombre}, te has registrado con el email {resultado[1].email}")
    else:
        print("\nNo te has registrado correctamente!!")
        
    def login(self):
        print("\nVale!! Identifícate en el sistema...")

        try:
            email = input("Introduce tu email: ")
            password = input("Introduce tu contraseña: ")

            usuario = modelo.Usuario('', '', email, password)
            login = usuario.identificar()

            if email == login[3]:
                print(f"\nBienvenido {login[1]}, has ingresado correctamente en el sistema el {login[5]}")
                self.proximasAcciones(login)

        except Exception as e:
           # print(type(e))
            #print(type(e).__name__)
            print(f"\nLogin incorrecto!! Inténtalo más tarde")

    def proximasAcciones(self, usuario):
        pass