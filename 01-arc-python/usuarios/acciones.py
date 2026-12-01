import usuarios.usuario as modelo

class Acciones:

    def registro(self):
        print("\nOk vamos a registrarte en el sistema!!")
        nombre = input("¿Cuál es tu nombre?: ")
        apellidos = input("¿Cuáles son tus apellidos?: ")
        email = input("Introduce tu email: ")
        password = input("Introduce tu contraseña: ")

        usuario = modelo.Usuario(nombre, apellidos, email, password)
        registro = usuario.registrar()

        if registro[0] >= 1:
            print(f"\nPerfecto {registro[1].nombre} te has registrado con el email {registro[1].email}")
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