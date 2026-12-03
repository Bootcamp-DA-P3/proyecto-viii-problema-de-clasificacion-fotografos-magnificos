# REVOLUTION / Magnific
Simulador de reservas de retrato individual en Málaga. Utiliza datos ficticios. El catálogo reproduce la propuesta de seis paquetes de la tarde del 24 de noviembre. Todos los importes de la interfaz son precios finales de simulación, con IVA incluido.

## Ver el diseño
Abre Vista-previa.html en tu navegador para comparar los seis paquetes en las pestañas Exteriores y Con estudio. Funciona sin instalación.

## Abrir en Windows
Extrae el ZIP completo. Con Python 3.10 o posterior instalado, abre Iniciar-Windows.bat. La primera ejecución descarga ReportLab. Mantén abierta la ventana mientras pruebas. Dirección local: http://127.0.0.1:8765.

En macOS o Linux, abre una terminal dentro de la carpeta y ejecuta:
```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Probar el recorrido
Selecciona un paquete, personaliza los extras y prueba el límite de presupuesto. La calculadora quita primero extras y después reduce el paquete. Mantiene las preferencias de licencia y privacidad. Una combinación inviable impide continuar. Introduce datos ficticios, confirma expresamente tus preferencias, lee el acuerdo y firma con el mismo nombre. Desde la reserva puedes abrir el PDF, descargar el correo completo, probar un rechazo y repetir con un pago aprobado. Actualizar la página recupera el estado. La carpeta ejemplo contiene una muestra con datos ficticios.

## Decisiones de esta simulación
Los looks extra cuestan precio base dividido entre looks incluidos. Los recargos propuestos para modalidad privada y licencia personalizada son 15 % y 20 % del precio base. Las opciones económicas iniciales incluyen portafolio y licencia compartida. La autorización individual requiere una acción expresa en el paso de consentimiento. Los usos por terceros e IA requieren un acuerdo posterior. Los horarios son orientativos. Essential propone fecha de martes a jueves. La fecha no verifica disponibilidad real. La firma nominal registra la versión del acuerdo y la hora UTC.

## Pasarela y correo
La opción predeterminada simula el resultado sin pedir tarjetas. Para Stripe Checkout de prueba, configura STRIPE_TEST_KEY con tu clave secreta de pruebas antes de iniciar. Al volver desde Stripe, el servidor verifica importe, moneda, referencia y estado directamente en Stripe. La simulación local guarda la reserva en SQLite. El PDF y el correo se regeneran desde la configuración aceptada. La dirección privada de la reserva permite consultarla a quien tenga el enlace.

Con SMTP_HOST, SMTP_PORT (465), SMTP_USER, SMTP_PASSWORD y SMTP_FROM se intenta el envío automático por SMTP con TLS al crear la reserva. El modo sin SMTP deja el correo descargable en formato EML con el PDF adjunto. Un fallo de entrega mantiene disponible la reserva. PUBLIC_BASE_URL establece la dirección de los enlaces del correo y de retorno desde Stripe. Los enlaces locales funcionan únicamente mientras el servidor está activo en ese ordenador.

## Alcance
El servidor se inicia en localhost. La prueba no cobra dinero ni bloquea fechas reales. Una explotación pública requiere identidad y condiciones definitivas del negocio, validación de tarifas y licencias, agenda, alojamiento HTTPS y gestión operativa de datos, cobros, cancelaciones y entrega. El contrato de prueba no otorga exclusividad ni cesión definitiva. No introduzcas credenciales en el código o en el ZIP.
