from datetime import date, timedelta

class Habito():
    """Representa un hábito que el usuario quiere trackear."""

    def __init__(self, nombre):
        self.nombre = nombre.lower().strip()
        self.creado = date.today().isoformat()
        self.checks = []

    def marcar_hoy(self):
        """Marca el hábito como hecho hoy, Retorna False si ya estaba marcado."""
        hoy = date.today().isoformat()

        if hoy in self.checks:
            return False
        
        self.checks.append(hoy)
        return True
    
    def hecho_hoy(self):
        """Retorna True si el hábito ya fue marcado hoy."""
        return date.today().isoformat() in self.checks
    
    def streak(self):
        """Calcula los días consecutivos hasta hoy."""
        if not self.checks: 
            return 0
        
        fechas = sorted(
            [date.fromisoformat(c) for c in self.checks],
            reverse=True,
        )

        hoy = date.today()
        ayer = hoy - timedelta(days=1)
        mas_reciente = fechas[0]

        if mas_reciente == hoy:
            esperado = hoy
        elif mas_reciente == ayer:
            esperado = ayer
        else:
            return 0 
        
        streak = 0
        for fecha in fechas:
            if fecha == esperado:
                streak = streak + 1
                esperado = esperado - timedelta(days=1)
            else:
                break
        
        return streak
    
class Usuario:
    """Representa un usuario y la colección de hábitos que está trackeando."""

    def __init__(self, user_id, nombre='Anonimo'):
        self.user_id = str(user_id)
        self.nombre = nombre
        self.habitos = {}

    def agregar_habito(self, nombre):
        """Crea un nuevo habito y lo agrega al usuario."""
        nombre_limpio = nombre.lower().strip()

        if not nombre_limpio:
            raise ValueError("El nombre del hábito no puede estar vacio.")
        
        if nombre_limpio in self.habitos:
            raise ValueError("El hábito " + nombre_limpio + " ya existe.")
        
        habito = Habito(nombre_limpio)

        self.habitos[nombre_limpio] = habito
        return habito
    
    def eliminar_habito(self, nombre):
        """Elimina un hábito por nombre. Retorna True/False."""
        nombre_limpio = nombre.lower().strip()

        if nombre_limpio not in self.habitos:
            return False
        
        del self.habitos[nombre_limpio]
        return True
    
    def check(self, nombre):
        """Marca un hábito como hecho hoy. Retorna un mensaje"""
        nombre_limpio = nombre.lower().strip()

        if nombre_limpio not in self.habitos:
            raise KeyError("No tienes el habito " + nombre_limpio)
        
        habito = self.habitos[nombre_limpio]

        if habito.marcar_hoy():
            return (
               "Marcado " + nombre_limpio + ". "
               + "Streak actual: " + str(habito.streak()) + " días"
            )
        
        return "Ya habías marcado " + nombre_limpio + " hoy"