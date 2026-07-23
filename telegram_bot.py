import os
from dotenv import load_dotenv
from telegram.ext import (
    Application,
    CommandHandler
)

from storage import cargar_usuarios, guardar_usuarios
from models import Usuario

# Cargar variables del archivo .env al iniciar
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Cargar los usurios al iniciar el bot
usuarios = cargar_usuarios()

# Constante con texto de ayuda
TEXTO_AYUDA = (
    "/start - registrarse\n"
    "/agregar <nombre> - agregar un habito\n"
    "/marcar <nombre> - marcar como hecho hoy\n"
    "/hoy - ver estado de hoy\n"
    "/streaks - ver rachas actuales\n"
    "/listar - listar todos los habitos\n"
    "/eliminar <nombre> - eliminar un habito\n"
    "/stats - ver estadisticas generales\n"
    "/help - mostrar esta ayuda"
)

# Función auxiliar para reducir código repetido
def _verificar_usuarios(update):
    """
    Verifica que el usuario haya hecho /start
    """
    user_id = str(update.effective_user.id)
    return usuarios.get(user_id)

# Handlers de comandos
async def start(update, context):
    """Comando /start - registra usuario."""
    user_id = str(update.effective_user.id)
    nombre = update.effective_user.first_name

    if user_id not in usuarios:
        usuarios[user_id] = Usuario(user_id=user_id, nombre=nombre)
        guardar_usuarios(usuarios)
        saludo = "Hola " + nombre + "! Te registraste en mi base de datos."
    else:
        saludo = "Hola de nuevo " + nombre + "!"

    mensaje = saludo + "\n\nEstos son los comandos disponibles:\n" + TEXTO_AYUDA
    await update.message.reply_text(mensaje)

async def agregar(update, context):
    """Comando /agregar <nombre> - agrega un habito nuevo."""
    usuario = _verificar_usuarios(update)
    if usuario is None:
        await update.message.reply_text("Usa /start primero")
        return
    
    if not context.args:
        await update.message.reply_text("Uso /agregar <nombre del habito>")
        return
    
    nombre = " ".join(context.args)

    try:
        usuario.agregar_habito(nombre)
        guardar_usuarios(usuarios)
        await update.message.reply_text(
            "Listo. Habito " + nombre.lower() + " agregado"
        )
    except ValueError as error:
        await update.message.reply_text("Aviso: " + str(error))

async def marcar(update, context):
    """Comando /marcar <nombre> - marca un habito como hecho hoy."""
    usuario = _verificar_usuarios(update)
    if usuario is None:
        await update.message.reply_text("Usa /start primero")
        return
    
    if not context.args:
        await update.message.reply_text("Uso /marcar <nombre>")
        return

    nombre = " ".join(context.args)

    try:
        mensaje = usuario.check(nombre)
        guardar_usuarios(usuarios)
        await update.message.reply_text(mensaje)
    except KeyError as error:
        await update.message.reply_text("Aviso: " + str(error))

async def hoy(update, context):
    """Comando /hoy - muestra el estado de hoy."""
    usuario = _verificar_usuarios(update)
    if usuario is None:
        await update.message.reply_text("Usa /start primero")
        return
    
    if not usuario.habitos:
        await update.message.reply_text("No tienes habitos registrados.")
        return
    
    lineas = ["Habitos de hoy:"]
    for nombre, habito in usuario.habitos.items():
        if habito.hecho_hoy():
            estado = "[X]"
        else:
            estado = "[ ]"
        lineas.append(" " + estado + " " + nombre)

    await update.message.reply_text("\n".join(lineas))

async def streaks(update, context):
    """Comando /streaks - muestra las rachas actuales."""
    usuario = _verificar_usuarios(update)
    if usuario is None:
        await update.message.reply_text("Usa /start primero")
        return

    if not usuario.habitos:
        await update.message.reply_text("No tienes habitos registrados.")
        return

    lineas = ["Streaks actuales:"]
    for nombre, habito in usuario.habitos.items():
        lineas.append(" " + nombre + ": " + str(habito.streak()) + " dias")

    await update.message.reply_text("\n".join(lineas))

async def listar(update, context):
    """Comando /listar - muestra todos los habitos con detalle."""
    usuario = _verificar_usuarios(update)
    if usuario is None:
        await update.message.reply_text("Usa /start primero")
        return

    if not usuario.habitos:
        await update.message.reply_text("No tienes habitos registrados.")
        return

    lineas = ["Todos tus habitos:"]
    for nombre, habito in usuario.habitos.items():
        total = len(habito.checks)
        lineas.append(
            " - " + nombre +
            " (creado: " + habito.creado + ", " +
            "total checks: " + str(total) + ")"
        )

    await update.message.reply_text("\n".join(lineas))

async def eliminar(update, context):
    """Comando /eliminar <nombre> - elimina un habito."""
    usuario = _verificar_usuarios(update)
    if usuario is None:
        await update.message.reply_text("Usa /start primero")
        return

    if not context.args:
        await update.message.reply_text("Uso: /eliminar <nombre>")
        return

    nombre = " ".join(context.args)

    if usuario.eliminar_habito(nombre):
        guardar_usuarios(usuarios)
        await update.message.reply_text("Listo. Habito " + nombre.lower() + " eliminado")
    else:
        await update.message.reply_text("Aviso: no se encontro ese habito")

async def stats(update, context):
    """Comando /stats - muestra estadisticas del usuario."""
    usuario = _verificar_usuarios(update)
    if usuario is None:
        await update.message.reply_text("Usa /start primero")
        return
    
    if not usuario.habitos:
        await update.message.reply_text("No tienes habitos registrados todavía")
        return
    
    # Inicializar contadores
    total = len(usuario.habitos)
    hechos_hoy = 0
    total_checks = 0
    mejor_nombre = ""
    mejor_streak = 0

    for nombre, habito in usuario.habitos.items():
        # Contar los que están hechos hoy
        if habito.hecho_hoy():
            hechos_hoy = hechos_hoy + 1

        # Sumar el total de checks de este habito
        total_checks = total_checks + len(habito.checks)

        # Comparar la racha actual con la mejor encontrada
        streak_actual = habito.streak()
        if streak_actual > mejor_streak:
            mejor_streak = streak_actual
            mejor_nombre = nombre

    # Caso especial ningún habito tiene racha > 0
    if mejor_streak == 0:
        linea_racha = " Mejor racha: ninguno aun"
    else:
        linea_racha = (
            " Mejor racha: " + mejor_nombre +
            " (" + str(mejor_streak) + " dias)"
        )
        
    # Mensaje final
    mensaje = (
        " Tus estadisticas:\n\n " + 
        " Total de habitos: " + str(total) + "\n " +
        " Marcados hoy: " + str(hechos_hoy) + " / " + str(total) + "\n" +
        linea_racha + "\n" + 
        " Total de checks: " + str(total_checks)
    )

    await update.message.reply_text(mensaje)

async def help_command(update, context):
    """Comando /help - muestra los comandos disponibles."""
    mensaje = "Comandos disponibles:\n" + TEXTO_AYUDA
    await update.message.reply_text(mensaje)

def main():
    """Inicializa el bot."""
    if not TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN no esta configurado en .env")
        return
    
    app = Application.builder().token(TOKEN).build()

    # Registrar los handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("agregar", agregar))
    app.add_handler(CommandHandler("marcar", marcar))
    app.add_handler(CommandHandler("hoy", hoy))
    app.add_handler(CommandHandler("streaks", streaks))
    app.add_handler(CommandHandler("listar", listar))
    app.add_handler(CommandHandler("eliminar", eliminar))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("help", help_command))

    print("Bot iniciado. Presiona Ctrl+C para detener.")
    app.run_polling()

if __name__ == "__main__":
    main()