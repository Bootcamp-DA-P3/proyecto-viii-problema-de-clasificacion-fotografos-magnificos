# Procedencia y reconstrucción del caso

## Qué estaba implementado

El prototipo «Fotógrafos Magníficos» ya contenía un catálogo simulado, un motor determinista de precios y tiempos, y una interfaz para personalizar una sesión. La base de esta entrega es el prototipo de calculadora; el trabajo académico aquí presentado añade el flujo supervisado de clasificación de viabilidad.

## Cómo se organiza ahora como Proyecto VIII

Esta entrega presenta retrospectivamente la secuencia analítica que permite aplicar clasificación al producto:

1. Se define la necesidad: anticipar si los recursos solicitados caben en la jornada.
2. Se identifican variables que ya usa el planificador: horas, looks, fotografías, estudio, maquillaje, playa y fecha.
3. Se generan escenarios reproducibles con el catálogo de prueba.
4. El planificador actual asigna una etiqueta de referencia (`Viable` o `Requiere ajuste`).
5. Se exploran los datos, se comparan modelos y se integra el mejor modelo en el flujo local de la aplicación.

La secuencia es una **reconstrucción académica**, no una afirmación de que el modelo se entrenó antes de crear la calculadora.

## Conocimiento profesional

Según el responsable del proyecto, se realizaron entrevistas prolongadas con un profesional del ámbito fotográfico. Ese conocimiento ayudó a definir servicios, tiempos, restricciones y combinaciones que debía contemplar la calculadora. En esta carpeta no se publican transcripciones ni datos que permitan identificar a la persona. Tampoco se atribuyen a las entrevistas cifras exactas, respuestas, muestras o fechas que no estén documentadas aquí. Las 10.000 etiquetas de clasificación se generan aparte mediante el motor de reglas; no son transcripciones ni respuestas de entrevista.

## Fuentes externas y licencias

Las tablas de referencia de precios se conservan en `data/` como fuentes externas independientes; pertenecen a fotografía de EE. UU., con unidades y mercados distintos. No son las etiquetas del clasificador ni una base de precios de Málaga. El modelo de licencia de Adobe Stock es una referencia del diseño comercial de la calculadora y no se trata como fuente de datos de entrenamiento.
