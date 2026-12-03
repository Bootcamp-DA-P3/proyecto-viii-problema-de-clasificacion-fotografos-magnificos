# Calculadora «Fotógrafos Magníficos»

La aplicación de prueba calcula el importe y el horario con reglas configuradas en `motor.py`. El Proyecto VIII añade a la respuesta de `/quote` una clasificación orientativa de viabilidad mediante un árbol de decisión entrenado con escenarios sintéticos.

La clase del modelo no sustituye `quote(...)["valid"]`. Si hay discrepancia, la interfaz indica que prevalece la comprobación exacta del horario. No se envían los datos de la calculadora a un servicio externo.

Desde la raíz del repositorio, instala `requirements.txt`, regenera el conjunto de datos y el modelo, y arranca `python calculadora/app.py`. Abre `http://127.0.0.1:8765`. Consulta el README principal para reproducir el análisis completo.

Las tarifas, derechos, agenda, firma, correo y pago de este prototipo son simulaciones. No se debe incorporar información personal real a los datos del proyecto.
