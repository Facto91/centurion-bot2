"""
bot.py
Lógica conversacional del chatbot. Cada función procesa la entrada del
usuario para UN paso de la máquina de estados, valida el formato
(camino infeliz) y devuelve un mensaje de respuesta más, si corresponde,
el siguiente estado.

La correspondencia con el diagrama BPMN es directa:
- Gateway 1 (¿Saldo suficiente?)  -> función evaluar_solicitud()
- Gateway 2 (¿Supera 5 días?)     -> función evaluar_solicitud()
"""

from datetime import datetime

import db
import estados


def procesar_legajo(texto, sesion):
    """
    Paso 1 (carril Usuario): valida que el legajo ingresado sea numérico
    y corresponda a un empleado existente.
    Camino infeliz: texto no numérico, o legajo inexistente.
    """
    texto = texto.strip()

    if not texto.isdigit():
        reintentos_agotados = sesion.sumar_reintento()
        if reintentos_agotados:
            return (
                "No pude validar tu legajo después de varios intentos. "
                "Te derivo con un representante de RRHH para continuar manualmente.",
                estados.FINALIZADO,
            )
        return (
            "Eso no parece un número de legajo válido. Ingresá solo números, "
            "por ejemplo: 101",
            estados.ESPERANDO_LEGAJO,
        )

    legajo = int(texto)
    empleado = db.obtener_empleado(legajo)

    if empleado is None:
        reintentos_agotados = sesion.sumar_reintento()
        if reintentos_agotados:
            return (
                "No encuentro ese legajo en la base de datos después de varios "
                "intentos. Te derivo con RRHH para verificar tu situación.",
                estados.FINALIZADO,
            )
        return (
            f"No encontré el legajo {legajo} en nuestra base. ¿Podés verificarlo "
            "y volver a intentar?",
            estados.ESPERANDO_LEGAJO,
        )

    sesion.legajo = legajo
    sesion.reset_reintentos()
    return (
        f"¡Hola {empleado['nombre']}! Tu saldo actual es de {empleado['saldo_dias']} "
        "días. ¿Desde qué fecha querés iniciar tus vacaciones? (formato AAAA-MM-DD)",
        estados.ESPERANDO_FECHA,
    )


def procesar_fecha(texto, sesion):
    """
    Paso 2 (carril Usuario): valida formato de fecha y que no sea pasada.
    Camino infeliz: formato incorrecto, fecha inexistente o fecha pasada.
    """
    texto = texto.strip()

    try:
        fecha = datetime.strptime(texto, "%Y-%m-%d")
    except ValueError:
        reintentos_agotados = sesion.sumar_reintento()
        if reintentos_agotados:
            return (
                "Varios intentos con formato inválido. Te derivo con RRHH para "
                "completar la solicitud por otro medio.",
                estados.FINALIZADO,
            )
        return (
            "Esa fecha no tiene un formato válido. Usá AAAA-MM-DD, por ejemplo: "
            "2026-07-15",
            estados.ESPERANDO_FECHA,
        )

    if fecha.date() < datetime.now().date():
        reintentos_agotados = sesion.sumar_reintento()
        if reintentos_agotados:
            return (
                "Seguís ingresando fechas pasadas. Te derivo con RRHH para "
                "continuar.",
                estados.FINALIZADO,
            )
        return (
            "Esa fecha ya pasó. Ingresá una fecha de inicio futura.",
            estados.ESPERANDO_FECHA,
        )

    sesion.fecha_inicio = texto
    sesion.reset_reintentos()
    return (
        "Perfecto. ¿Cuántos días querés solicitar?",
        estados.ESPERANDO_DIAS,
    )


def procesar_dias(texto, sesion):
    """
    Paso 3 (carril Usuario): valida que la cantidad de días sea un
    número entero positivo y razonable.
    Camino infeliz: texto no numérico, cero, negativo o un valor absurdo.
    """
    texto = texto.strip()

    if not texto.isdigit():
        reintentos_agotados = sesion.sumar_reintento()
        if reintentos_agotados:
            return (
                "No logro interpretar la cantidad de días. Te derivo con RRHH.",
                estados.FINALIZADO,
            )
        return (
            "Necesito un número de días, por ejemplo: 5",
            estados.ESPERANDO_DIAS,
        )

    dias = int(texto)

    if dias <= 0 or dias > 60:
        reintentos_agotados = sesion.sumar_reintento()
        if reintentos_agotados:
            return (
                "La cantidad de días ingresada no es válida tras varios "
                "intentos. Te derivo con RRHH.",
                estados.FINALIZADO,
            )
        return (
            "La cantidad de días debe ser mayor a 0 y menor a 60. Probá de "
            "nuevo.",
            estados.ESPERANDO_DIAS,
        )

    sesion.dias_solicitados = dias
    sesion.reset_reintentos()
    return evaluar_solicitud(sesion)


def evaluar_solicitud(sesion):
    """
    Carril Sistema/Bot: aplica las dos compuertas (gateways) del BPMN.

    Gateway 1: ¿saldo suficiente?
    Gateway 2: ¿supera el límite de días sin aprobación?

    Registra la solicitud en la base de datos con su estado final y
    devuelve el mensaje de cierre para el usuario.
    """
    empleado = db.obtener_empleado(sesion.legajo)
    dias = sesion.dias_solicitados

    # Gateway 1
    if dias > empleado["saldo_dias"]:
        db.registrar_solicitud(
            sesion.legajo, sesion.fecha_inicio, dias,
            requiere_aprobacion=False, estado="Rechazada",
        )
        mensaje = (
            f"No podemos aprobar tu solicitud: pediste {dias} días pero tu "
            f"saldo disponible es de {empleado['saldo_dias']} días. Podés "
            "reformular la solicitud con menos días o consultar con RRHH."
        )
        return mensaje, estados.FINALIZADO

    # Gateway 2
    requiere_aprobacion = dias > estados.LIMITE_DIAS_SIN_APROBACION

    if requiere_aprobacion:
        db.registrar_solicitud(
            sesion.legajo, sesion.fecha_inicio, dias,
            requiere_aprobacion=True, estado="Pendiente",
        )
        mensaje = (
            f"Tu solicitud de {dias} días desde {sesion.fecha_inicio} supera "
            f"los {estados.LIMITE_DIAS_SIN_APROBACION} días corridos, así que "
            "queda pendiente de aprobación de tu supervisor (notificación "
            "simulada enviada). Te avisaremos cuando se resuelva."
        )
    else:
        nuevo_saldo = empleado["saldo_dias"] - dias
        db.actualizar_saldo(sesion.legajo, nuevo_saldo)
        db.registrar_solicitud(
            sesion.legajo, sesion.fecha_inicio, dias,
            requiere_aprobacion=False, estado="Aprobada",
        )
        mensaje = (
            f"¡Listo! Tu solicitud de {dias} días desde {sesion.fecha_inicio} "
            f"fue aprobada automáticamente. Tu nuevo saldo es de {nuevo_saldo} "
            "días."
        )

    return mensaje, estados.FINALIZADO
