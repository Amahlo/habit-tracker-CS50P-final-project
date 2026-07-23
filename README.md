# Habit Tracker — CS50P Final Project

#### Video Demo: <PENDIENTE — agregar link de YouTube aquí>

---

## 🇪🇸 Español

### Descripción

**Habit Tracker** es una aplicación para registrar y trackear hábitos diarios, accesible principalmente a través de un **bot de Telegram**, con un modo de línea de comandos (CLI) que sirvió como primera versión funcional del proyecto.

El usuario puede crear hábitos personalizados, marcarlos como completados cada día, y consultar su racha de días consecutivos (*streak*), su historial completo, y estadísticas generales — todo desde una conversación de Telegram, sin necesidad de instalar nada en su propio dispositivo.

El proyecto nació como un ejercicio de aprendizaje de Python desde cero: empezó como un script de consola simple, y evolucionó hacia una arquitectura con capas separadas que permitió, más adelante, construir una segunda interfaz (el bot de Telegram) **reutilizando exactamente la misma lógica de negocio**, sin duplicar código.

### Cómo funciona

El corazón del proyecto son dos clases en `models.py`:

- **`Habito`**: representa un hábito individual. Normaliza su propio nombre (minúsculas, sin espacios extra) para evitar que el mismo hábito se registre dos veces con distinto formato (por ejemplo, "Correr" y "correr "). Guarda sus fechas de creación y de marcado en formato ISO (`YYYY-MM-DD`), lo cual simplifica enormemente la serialización a JSON y el cálculo de rachas. El cálculo de `streak()` recorre las fechas ordenadas de más reciente a más antigua, y verifica que sean consecutivas a partir de hoy o ayer (permitiendo que la racha no se "rompa" si aún no has marcado el hábito hoy, pero sí se rompe si dejaste pasar más de un día).

- **`Usuario`**: representa a una persona y su colección de hábitos, guardados en un diccionario donde la llave es el nombre ya normalizado del hábito. Esto garantiza que buscar, marcar o eliminar un hábito sea una operación directa (`O(1)`), sin necesidad de recorrer listas. El `user_id` se normaliza siempre a `string` en el constructor — una decisión clave, ya que el CLI usa un identificador de texto fijo, mientras que Telegram entrega el `chat_id` como número entero; normalizar en un solo punto (el constructor) evita bugs de comparación `int` vs `str` en cualquier parte del código que use esta clase.

La persistencia (`storage.py`) convierte estos objetos a diccionarios simples y los guarda en un archivo JSON (`data/usuarios.json`), reconstruyéndolos al cargar. Este módulo no sabe nada de cómo se usan los datos — solo sabe leer y escribir.

Las interfaces (`app.py` para consola, `telegram_bot.py` para Telegram) son las únicas partes del proyecto que saben cómo interactuar con el usuario. Ninguna de las dos contiene lógica de negocio propia: ambas llaman a los mismos métodos de `Usuario` y `Habito`, y capturan las mismas excepciones (`ValueError`, `KeyError`) para mostrar mensajes de error legibles en lugar de un traceback técnico.

### ¿Por qué JSON y no una base de datos?

Para el volumen de datos y usuarios de este proyecto, un archivo JSON es más que suficiente: es simple de leer, depurar y versionar, y no añade dependencias externas. La migración a una base de datos (por ejemplo SQLite) tendría sentido si el proyecto creciera a tener cientos de usuarios activos simultáneamente (por el riesgo de condiciones de carrera al escribir el archivo completo en cada operación) o si se necesitaran consultas complejas (por ejemplo, "todos los usuarios con racha mayor a 7 días"). Por ahora, ninguno de esos escenarios aplica, así que se prefirió la solución más simple que resuelve el problema real.

### Estructura del proyecto

```
habit_tracker/
├── models.py           # Clases Habito y Usuario — lógica de negocio pura
├── storage.py           # Serialización/deserialización a JSON
├── telegram_bot.py       # Interfaz principal: bot de Telegram
├── app.py                # Interfaz CLI (primera versión, usada durante el aprendizaje)
├── data/
│   └── usuarios.json    # Se crea automáticamente, no se versiona (contiene datos reales)
├── .env                  # Token del bot de Telegram (no se versiona)
├── pyproject.toml
├── uv.lock
└── README.md
```

### Comandos del bot de Telegram

| Comando | Descripción |
|---|---|
| `/start` | Registra al usuario (o lo saluda si ya existe) y muestra la lista de comandos |
| `/agregar <nombre>` | Crea un nuevo hábito |
| `/marcar <nombre>` | Marca un hábito como hecho hoy |
| `/hoy` | Muestra qué hábitos ya se marcaron hoy |
| `/streaks` | Muestra la racha actual de cada hábito |
| `/listar` | Muestra todos los hábitos con su fecha de creación y total de checks |
| `/eliminar <nombre>` | Elimina un hábito |
| `/stats` | Muestra estadísticas generales: total de hábitos, marcados hoy, mejor racha, checks históricos |
| `/help` | Muestra la lista de comandos |

### Instalación y ejecución

Este proyecto usa [`uv`](https://docs.astral.sh/uv/) como gestor de dependencias y entornos virtuales.

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/Amahlo/habit-tracker-CS50P-final-project.git
   cd habit-tracker-CS50P-final-project
   ```

2. **Instalar las dependencias** (uv crea el entorno virtual automáticamente):
   ```bash
   uv sync
   ```

3. **Crear un bot en Telegram** hablando con [@BotFather](https://t.me/BotFather) y obtener el token que te entrega.

4. **Crear un archivo `.env`** en la raíz del proyecto con el siguiente contenido:
   ```
   TELEGRAM_BOT_TOKEN=tu_token_aqui
   ```

5. **Ejecutar el bot:**
   ```bash
   uv run telegram_bot.py
   ```
   El bot quedará escuchando mensajes. Búscalo en Telegram por su username y envíale `/start`.

6. **(Opcional) Ejecutar la versión de consola:**
   ```bash
   uv run app.py
   ```

### Mejoras futuras

- Agregar métodos `to_dict()` / `from_dict()` a las clases `Habito` y `Usuario`, para centralizar la lógica de serialización que hoy vive parcialmente en `storage.py`.
- Definir `__repr__` en ambas clases para una representación más legible al depurar en consola.
- Agregar recordatorios automáticos (usando `JobQueue` de `python-telegram-bot`) para notificar al usuario si no ha marcado un hábito antes de cierta hora.
- Migrar a una base de datos (SQLite) si el número de usuarios concurrentes lo justifica.
- Desplegar el bot en un servidor (en vez de correrlo localmente) para que esté disponible 24/7.

---

## 🇬🇧 English

### Description

**Habit Tracker** is an application for creating and tracking daily habits, accessed primarily through a **Telegram bot**, with a command-line (CLI) mode that served as the project's first working version.

Users can create custom habits, mark them as completed each day, and check their current streak, full history, and general statistics — all from a Telegram conversation, with nothing to install on their own device.

This project started as a from-scratch Python learning exercise: it began as a simple console script and evolved into a layered architecture that later allowed a second interface (the Telegram bot) to be built **reusing the exact same business logic**, without duplicating any code.

### How it works

The core of the project is two classes in `models.py`:

- **`Habito`** (Habit): represents a single habit. It normalizes its own name (lowercase, no extra whitespace) to prevent the same habit from being registered twice with a different format (e.g., "Run" vs "run "). It stores its creation and check-in dates in ISO format (`YYYY-MM-DD`), which greatly simplifies JSON serialization and streak calculation. The `streak()` method sorts dates from most recent to oldest and checks that they are consecutive starting from today or yesterday (so the streak isn't "broken" if you simply haven't checked in yet today, but is broken if more than one day was skipped).

- **`Usuario`** (User): represents a person and their collection of habits, stored in a dictionary keyed by the already-normalized habit name. This guarantees that finding, checking, or deleting a habit is a direct (`O(1)`) operation, with no need to loop through lists. `user_id` is always normalized to a `string` in the constructor — a key decision, since the CLI uses a fixed text identifier while Telegram provides `chat_id` as an integer; normalizing at a single point (the constructor) avoids `int` vs `str` comparison bugs anywhere else in the code that uses this class.

The persistence layer (`storage.py`) converts these objects into plain dictionaries and saves them to a JSON file (`data/usuarios.json`), rebuilding them on load. This module knows nothing about how the data is used — it only knows how to read and write.

The interfaces (`app.py` for the console, `telegram_bot.py` for Telegram) are the only parts of the project that know how to interact with the user. Neither contains its own business logic: both call the same `Usuario` and `Habito` methods, and catch the same exceptions (`ValueError`, `KeyError`) to display readable error messages instead of a technical traceback.

### Why JSON instead of a database?

For the data and user volume of this project, a JSON file is more than sufficient: it's simple to read, debug, and version, and adds no external dependencies. Migrating to a database (e.g., SQLite) would make sense if the project grew to have hundreds of concurrent active users (due to the risk of race conditions when rewriting the entire file on every operation) or if complex queries were needed (e.g., "all users with a streak longer than 7 days"). For now, neither scenario applies, so the simplest solution that solves the actual problem was chosen.

### Project structure

```
habit_tracker/
├── models.py           # Habito and Usuario classes — pure business logic
├── storage.py           # JSON serialization/deserialization
├── telegram_bot.py       # Main interface: Telegram bot
├── app.py                # CLI interface (first version, used during learning)
├── data/
│   └── usuarios.json    # Auto-created, not versioned (contains real data)
├── .env                  # Telegram bot token (not versioned)
├── pyproject.toml
├── uv.lock
└── README.md
```

### Telegram bot commands

| Command | Description |
|---|---|
| `/start` | Registers the user (or greets them if they already exist) and shows the command list |
| `/agregar <name>` | Creates a new habit |
| `/marcar <name>` | Marks a habit as done today |
| `/hoy` | Shows which habits have been checked today |
| `/streaks` | Shows the current streak for each habit |
| `/listar` | Lists all habits with creation date and total check-ins |
| `/eliminar <name>` | Deletes a habit |
| `/stats` | Shows overall statistics: total habits, checked today, best streak, historical check-ins |
| `/help` | Shows the command list |

### Installation and usage

This project uses [`uv`](https://docs.astral.sh/uv/) as its dependency and virtual environment manager.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Amahlo/habit-tracker-CS50P-final-project.git
   cd habit-tracker-CS50P-final-project
   ```

2. **Install dependencies** (uv creates the virtual environment automatically):
   ```bash
   uv sync
   ```

3. **Create a Telegram bot** by talking to [@BotFather](https://t.me/BotFather) and get the token it gives you.

4. **Create a `.env` file** in the project root with the following content:
   ```
   TELEGRAM_BOT_TOKEN=your_token_here
   ```

5. **Run the bot:**
   ```bash
   uv run telegram_bot.py
   ```
   The bot will start listening for messages. Find it on Telegram by its username and send it `/start`.

6. **(Optional) Run the console version:**
   ```bash
   uv run app.py
   ```

### Future improvements

- Add `to_dict()` / `from_dict()` methods to the `Habito` and `Usuario` classes, to centralize serialization logic that currently lives partly in `storage.py`.
- Define `__repr__` on both classes for a more readable representation when debugging in the console.
- Add automatic reminders (using `python-telegram-bot`'s `JobQueue`) to notify users if they haven't checked a habit by a certain time.
- Migrate to a database (SQLite) if the number of concurrent users justifies it.
- Deploy the bot to a server (instead of running it locally) so it's available 24/7.