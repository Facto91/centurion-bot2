"""
estados.py
Define la Máquina de Estados del chatbot: en qué paso de la conversación
se encuentra cada usuario.

En un bot real (Telegram, WhatsApp) cada usuario tiene su propio id de
chat y su propia sesión corriendo en paralelo. En este simulador de
consola las conversaciones son secuenciales (una por vez), pero el
diccionario SESIONES está pensado para soportar múltiples legajos en
simultáneo, tal como lo haría el bot real.
"""

# --- Estados posibles de la conversación ---
ESPERANDO_LEGAJO = "ESPERANDO_LEGAJO"
ESPERANDO_FECHA = "ESPERANDO_FECHA"
ESPERANDO_DIAS = "ESPERANDO_DIAS"
PROCESANDO = "PROCESANDO"
FINALIZADO = "FINALIZADO"

# Cantidad máxima de reintentos permitidos ante una entrada inválida
# antes de derivar al usuario a un canal humano (RRHH).
MAX_REINTENTOS = 3

# Días corridos a partir de los cuales una solicitud requiere
# aprobación del supervisor (regla de negocio del Gateway 2 del BPMN).
LIMITE_DIAS_SIN_APROBACION = 5


class SesionUsuario:
    """
    Representa el estado de la conversación de un usuario puntual.
    Guarda en qué paso está y los datos que va completando, simulando
    la 'memoria' que tendría el bot real durante el intercambio.
    """

    def __init__(self):
        self.estado = ESPERANDO_LEGAJO
        self.legajo = None
        self.fecha_inicio = None
        self.dias_solicitados = None
        self.reintentos = 0

    def reset_reintentos(self):
        self.reintentos = 0

    def sumar_reintento(self):
        self.reintentos += 1
        return self.reintentos >= MAX_REINTENTOS


# Diccionario global de sesiones activas: { legajo_o_id_temporal: SesionUsuario }
# Se documenta como simulación de múltiples conversaciones concurrentes,
# aunque en este programa de consola se use de a una por vez.
SESIONES = {}
