# Definición de clases y variables

## Unidad de análisis

Una fila representa un escenario sintético de sesión con un paquete de referencia y una personalización. No representa una persona, solicitud, venta o reserva.

## Variable objetivo

| Etiqueta | Regla de referencia |
|---|---|
| `Viable` | El motor `quote()` encuentra una planificación que respeta la duración, descansos, cambios y condición de playa del catálogo simulado. |
| `Requiere ajuste` | El motor `quote()` marca como no viable la combinación de recursos y horario. |

La clase no expresa si el cliente acepta el presupuesto ni si el fotógrafo finalmente realiza la sesión. La etiqueta reproduce la lógica determinista actualmente implementada.

## Predictores

| Campo | Descripción | Motivo |
|---|---|---|
| `horas_sesion` | Duración incluida en el paquete | Capacidad temporal disponible |
| `looks_totales` | Conjuntos previstos, incluidos y adicionales | Implica cambios y reparto del tiempo |
| `fotos_solicitadas` | Entregables editados solicitados | Característica del encargo; puede aportar poca señal para la viabilidad temporal actual |
| `horas_estudio` | Tiempo previsto de estudio | Recurso y restricción de localización |
| `maquillajes_totales` | Maquillajes incluidos y adicionales | Puede requerir cambios dentro de la jornada |
| `termina_en_playa` | Indicador de cierre en playa | Afecta al horario hacia atrás desde el atardecer |
| `dia_del_ano` | Día ordinal de la fecha elegida | Aproxima la variación estacional del atardecer |
| `dia_semana` | Día de la semana | Incluye la restricción del paquete Essential |

Se excluyen identificadores, nombre, correo, firma, permisos de imagen, pago, precio y cualquier campo personal. Las variables estacionales son calendáricas, no datos personales.

## Tratamiento y validación

El generador fija una semilla y llama al mismo motor usado por la aplicación para construir las etiquetas. Se separan entrenamiento, validación y prueba de forma estratificada (70/15/15). Las transformaciones de la regresión logística se ajustan en un `Pipeline`; la búsqueda del Random Forest se limita al conjunto de entrenamiento y usa cinco particiones estratificadas.
