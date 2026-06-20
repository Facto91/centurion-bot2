# Centurión Cerramientos — Bot de gestión de vacaciones

Simulador en consola de un chatbot que automatiza el proceso de
solicitud de vacaciones de los empleados, desarrollado como Trabajo
Práctico Integrador de la cátedra Organización Empresarial (Tecnicatura
Universitaria en Programación a Distancia - UTN).

El bot reproduce, paso a paso, la lógica definida en el diagrama BPMN
2.0 del proceso (carriles Usuario / Sistema-Bot, dos compuertas de
decisión y tres desenlaces posibles: Aprobada, Pendiente de aprobación
o Rechazada).

## Estructura del proyecto

```
centurion_bot/
├── main.py      # Punto de entrada: bucle de conversación en consola
├── bot.py       # Lógica conversacional, validaciones y reglas de negocio
├── estados.py   # Definición de la máquina de estados
├── db.py        # Acceso a la base de datos SQLite (persistencia)
└── README.md
```

## Requisitos

- Python 3.10 o superior (no requiere librerías externas; usa `sqlite3`
  de la librería estándar).

## Instalación y ejecución

```bash
git clone <url-del-repositorio>
cd centurion_bot
python3 main.py
```

Al ejecutarlo por primera vez se crea automáticamente el archivo
`centurion_vacaciones.db` con la tabla de empleados precargada con
datos de prueba:

| Legajo | Nombre         | Antigüedad | Saldo inicial |
|--------|----------------|------------|----------------|
| 101    | Marcos Funes   | 3 años     | 14 días        |
| 102    | Lucía Beltrán  | 7 años     | 21 días        |
| 103    | Hugo Paredes   | 12 años    | 28 días        |
| 104    | Romina Ibarra  | 1 año      | 14 días        |

## Comandos disponibles durante la conversación

- `/ayuda` — muestra el flujo esperado y los comandos disponibles.
- `/salir` — termina la conversación en cualquier momento.

## Flujo de la conversación

1. El bot pide el número de legajo.
2. Pide la fecha de inicio de las vacaciones (formato `AAAA-MM-DD`).
3. Pide la cantidad de días solicitados.
4. El bot aplica las reglas de negocio y responde con el resultado:
   - **Rechazada**, si los días solicitados superan el saldo disponible.
   - **Pendiente de aprobación**, si la solicitud supera los 5 días
     corridos (se simula la notificación al supervisor).
   - **Aprobada automáticamente**, si no supera los 5 días y hay saldo
     suficiente (se descuenta el saldo al instante).

## Manejo de errores (camino infeliz)

El bot valida cada entrada del usuario y, ante un dato inválido,
permite reintentar hasta 3 veces antes de simular la derivación a un
representante de RRHH. Casos cubiertos: legajo no numérico o
inexistente, fecha con formato incorrecto o pasada, cantidad de días
no numérica, igual a cero o fuera de un rango razonable.

## Reiniciar la base de datos

Para volver a un estado limpio de pruebas, simplemente borrar el
archivo `centurion_vacaciones.db` antes de ejecutar `main.py`
nuevamente.
