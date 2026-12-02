"""
Proyecto Python y MySQL de consola:
- Abrir asistente
- Login o registro
- Si elegimos registro, creará un usuario en la base de datos
- Si elegimos login, identifica al usuario y nos pregunta:
  crear nota, mostrar notas, borrar notas
"""
import sys

from usuarios import acciones

print("""
Acciones disponibles:
    - registro
    - login
    - salir
""")

hazel = acciones.Acciones()
accion = input("¿Qué quieres hacer?: ")

if accion == "registro":
    hazel.registro()
    

elif accion == "login":
    hazel.login()

elif accion == "salir":
    print("\nSaliendo del programa...")
    sys.exit(0)
   