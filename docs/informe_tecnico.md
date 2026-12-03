# Informe técnico · Clasificación de viabilidad

## Objetivo y alcance

Se construyó una clasificación binaria para orientar la revisión de la planificación de una sesión: **Viable** o **Requiere ajuste**. El precio se calcula por reglas en `calculadora/motor.py`; no es la variable objetivo. La etiqueta de referencia es `quote(...)["valid"]`, por lo que este trabajo demuestra un flujo supervisado reproducible sobre escenarios sintéticos, no resultados reales de clientes.

## Datos y evaluación

El dataset contiene **10.000 escenarios sintéticos**: 6.060 viables (60,6 %) y 3.940 que requieren ajuste (39,4 %). No presenta nulos y registra 8 combinaciones duplicadas entre predictores. Se estratificó la separación en 70 % entrenamiento, 15 % validación y 15 % prueba final. La búsqueda de Random Forest usa `GridSearchCV`, F1 macro y validación cruzada estratificada de cinco particiones, solo sobre entrenamiento.

## Comparación

La selección se hizo por F1 macro medio en validación cruzada. El árbol de decisión obtuvo **0,965**; Random Forest ajustado, **0,892**; regresión logística, **0,821**. Por ese criterio se seleccionó el árbol. Random Forest se conserva como alternativa ensemble ajustada.

| Modelo | Accuracy entrenamiento | Accuracy validación | Diferencia absoluta | F1 macro CV |
|---|---:|---:|---:|---:|
| Árbol de decisión | 1,000 | 0,973 | 2,67 pp | 0,965 |
| Random Forest ajustado | 0,906 | 0,890 | 1,57 pp | 0,892 |
| Regresión logística | 0,827 | 0,829 | 0,23 pp | 0,821 |

La diferencia de accuracy entre entrenamiento y validación del modelo seleccionado es **2,67 puntos porcentuales**, menor al umbral de 5 pp del enunciado. La prueba final no se usó para seleccionar el modelo.

## Prueba final

Sobre las 1.500 filas reservadas para prueba, el árbol obtuvo accuracy **0,9813**, precision macro **0,9797**, recall macro **0,9813**, F1 macro **0,9805** y ROC-AUC **0,9813**.

| Etiqueta real | Predicción requiere ajuste | Predicción viable |
|---|---:|---:|
| Requiere ajuste | 580 | 11 |
| Viable | 17 | 892 |

El modelo confundió 11 escenarios que requerían ajuste con viables y 17 viables con escenarios que debían revisarse. En una aplicación real, ambos tipos necesitan validarse con el profesional; el prototipo muestra cualquier discrepancia y da prioridad a la comprobación exacta del motor.

## Variables

La importancia del árbol fue mayor para `looks_totales` (0,338), `horas_sesion` (0,188), `maquillajes_totales` (0,152), `horas_estudio` (0,123) y `termina_en_playa` (0,095). `dia_del_ano` (0,051) y `fotos_solicitadas` (0,050) aportaron menos a la viabilidad temporal actual; `dia_semana` tuvo una importancia baja (0,004). La importancia refleja el diseño de las reglas sintéticas; no es una relación causal ni prueba impacto sobre sesiones reales.

## Conclusión

El proyecto cubre el ciclo de un modelo de clasificación: definición de clases, generación trazable de ejemplos, EDA, comparación, validación cruzada, ajuste, control de brecha, métricas, análisis de errores e integración en una aplicación local. La alta puntuación demuestra que el modelo reproduce en buena medida un conjunto de reglas que ya conoce el sistema. Para evaluar utilidad predictiva fuera del simulador se necesitan etiquetas reales, autorizadas y no generadas por esas mismas reglas.

Las tablas y figuras reproducibles están en `outputs/`; los datos pueden regenerarse con los scripts del README.
