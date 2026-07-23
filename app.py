from storage import cargar_usuarios, guardar_usuarios
from models import Usuario

USUARIO_LOCAL = "local"

def mostrar_menu():
    print("")
    print("========================================")
    print(" HABIT TRACKER")
    print("========================================")
    print("1. Agregar hábito")
    print("2. Marcar hábito de hoy")
    print("3. Ver hábito de hoy")
    print("4. Ver streaks")
    print("5. Listar todos los hábitos")
    print("6. Eliminar hábito")
    print("0. Salir")

def obtener_usuarios(usuarios):
    """Si es la primera vez, pide el nombre y crea el usuario."""
    if USUARIO_LOCAL not in usuarios:
        nombre = input("Hola, ¿Cómo te llamas? ").strip()

        if not nombre:
            nombre = "Anonimo"
        
        usuarios[USUARIO_LOCAL] = Usuario(USUARIO_LOCAL, nombre)

    return usuarios[USUARIO_LOCAL]

def comando_agregar(usuario):
    nombre = input("Nombre del hábito: ").strip().lower()
    if not nombre:
        print("Aviso: el nombre no puede estar vacio")
        return
    
    try:
        usuario.agregar_habito(nombre)
        print("Listo. Hábito " + nombre.lower() + " agregado")
    except ValueError as error:
        print("Aviso: " + str(error))

def comando_check(usuario):
    if not usuario.habitos:
        print("Aviso: no tienes hábitos. Agrea uno primero")
        return
    
    nombre = input("¿Cuál marcaste? ").strip()
    if not nombre:
        print("Aviso: nombre vacio")
        return
    
    try:
        mensaje = usuario.check(nombre)
        print(mensaje)
    except KeyError as error: 
        print("Aviso: " + str(error))

def comando_hoy(usuario):
    if not usuario.habitos:
        print("No tienes hábitos registrados aún.")
        return
    print("")
    print("Hábitos de hoy (" + usuario.nombre + "): ")
    for nombre, habito in usuario.habitos.items():
        estado = "[X]" if habito.hecho_hoy() else "[ ]"
        print(" " + estado + " " + nombre)

def comando_streak(usuario):
    if not usuario.habitos:
        print("No tienes hábitos registrados aún.")
        return
    
    print("")
    print("Streaks actuales:")
    for nombre, habito in usuario.habitos.items():
        print(" " + nombre + ": " + str(habito.streak()) + " dias")

def comando_listar(usuario):
    if not usuario.habitos:
        print("No tienes hábitos registrados aún.")
        return
    
    print("")
    print("Todos tus hábitos:")
    for nombre, habito in usuario.habitos.items():
        total = len(habito.checks)
        print(
            " - " + nombre +
            "(creado: " + habito.creado + ", " + 
            "total checks: " + str(total) + ")"
        )

def comando_eliminar(usuario):
    if not usuario.habitos:
        print("No tienes hábitos para eliminar.")
        return
    
    nombre = input("¿Cúal eliminar? ").strip()
    if not nombre:
        print("Aviso: nombre vacío")
        return
    if usuario.eliminar_habito(nombre):
        print("Listo. Hábito " + nombre.lower() + " eliminado")
    else:
        print("Aviso: no se encontró ese hábito")

def main():
    usuarios = cargar_usuarios()
    usuario = obtener_usuarios(usuarios)

    while True:
        mostrar_menu()
        opcion = input("Opción: ").strip()

        if opcion == "1":
            comando_agregar(usuario)
        elif opcion == "2":
            comando_check(usuario)
        elif opcion == "3":
            comando_hoy(usuario)
        elif opcion == "4":
            comando_streak(usuario)
        elif opcion == "5":
            comando_listar(usuario)
        elif opcion == "6":
            comando_eliminar(usuario)
        elif opcion == "0":
            guardar_usuarios(usuarios)
            print("Hasta mañana.")
            break
        else:
            print("Aviso: opción inválida")

        guardar_usuarios(usuarios)
    
if __name__ == "__main__":
    main()