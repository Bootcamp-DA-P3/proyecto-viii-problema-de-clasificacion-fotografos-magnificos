# Guion breve de defensa

## Para negocio

Preparar una sesión no depende de una sola cifra: hay que coordinar duración, looks, cambios, estudio, maquillaje, localización y atardecer. La calculadora suma los servicios y calcula el importe con reglas visibles. El clasificador añade una segunda lectura: indica si la propuesta parece viable en el horario o si conviene revisarla antes de enviar el presupuesto.

## Para el equipo técnico

La unidad de análisis es una configuración sintética. Se generan 10.000 combinaciones controladas. La etiqueta se obtiene del planificador del prototipo (`valid`): no procede de reservas ni de un juicio retrospectivo sobre clientes. Se hace EDA, split estratificado 70/15/15, se comparan regresión logística, árbol de decisión y Random Forest, y este último se ajusta con GridSearchCV de cinco folds. Se selecciona por F1 macro en CV y se reserva una prueba final.

El árbol ofrece F1 macro CV 0,964 y una brecha de accuracy train/validación de 2,53 puntos. En prueba obtuvo F1 macro 0,978. Estos resultados son buenos para reproducir las reglas simuladas, pero no prueban desempeño con datos reales. Por eso el motor exacto conserva la última palabra y el precio no lo predice el modelo.

## Demostración

Abro el notebook para mostrar cómo se generan y exploran los escenarios, cómo se comparan los modelos y cómo se reserva el conjunto de prueba. Después enseño la calculadora ejecutándose localmente: el motor calcula el precio y el clasificador orienta sobre la viabilidad del horario. La demo pública enlazada en el README es una versión anterior y no contiene esa salida ML.


## Demostración

Abro el notebook para mostrar cómo se generan y exploran los escenarios, cómo se comparan los modelos y cómo se reserva el conjunto de prueba. Después enseño la calculadora ejecutándose localmente: el motor calcula el precio y el clasificador orienta sobre la viabilidad del horario. La demo pública enlazada en el README es una versión anterior y no contiene esa salida ML.
