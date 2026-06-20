"""
main.py
Punto de entrada del simulador de chatbot de gestión de vacaciones de
Centurión Cerramientos.

Ejecutar con: python main.py

Comandos disponibles durante la conversación:
  /ayuda   -> muestra los comandos y el flujo esperado
  /salir   -> termina la conversación en cualquier momento
"""

import db
import bot
import estados


AYUDA = """
Comandos disponibles:
  /ayuda  -> muestra esta ayuda
  /salir  -> termina la conversación

Flujo esperado:
  1) Ingresá tu número de legajo (ej: 101)
  2) Ingresá la fecha de inicio de tus vacaciones (AAAA-MM-DD)
  3) Ingresá la cantidad de días que querés solicitar
  El bot te va a informar si tu solicitud queda Aprobada, Pendiente de
  aprobación, o Rechazada, según tu saldo disponible y la cantidad de
  días pedidos.
"""


def main():
    db.init_db()
    sesion = estados.SesionUsuario()

    print("=" * 60)
    print(" Centurión Cerramientos - Bot de gestión de vacaciones")
    print("=" * 60)
    print("Escribí /ayuda para ver los comandos disponibles.\n")
    print("Bot: Para empezar, decime tu número de legajo.")

    while sesion.estado != estados.FINALIZADO:
        entrada = input("Vos: ").strip()

        if entrada.lower() == "/salir":
            print("Bot: Conversación finalizada por el usuario. ¡Hasta luego!")
            return

        if entrada.lower() == "/ayuda":
            print(AYUDA)
            continue

        if sesion.estado == estados.ESPERANDO_LEGAJO:
            mensaje, siguiente_estado = bot.procesar_legajo(entrada, sesion)
        elif sesion.estado == estados.ESPERANDO_FECHA:
            mensaje, siguiente_estado = bot.procesar_fecha(entrada, sesion)
        elif sesion.estado == estados.ESPERANDO_DIAS:
            mensaje, siguiente_estado = bot.procesar_dias(entrada, sesion)
        else:
            mensaje, siguiente_estado = (
                "Ocurrió un error inesperado en la conversación.",
                estados.FINALIZADO,
            )

        print(f"Bot: {mensaje}")
        sesion.estado = siguiente_estado

    print("\n--- Fin de la conversación ---")


if __name__ == "__main__":
    main()
