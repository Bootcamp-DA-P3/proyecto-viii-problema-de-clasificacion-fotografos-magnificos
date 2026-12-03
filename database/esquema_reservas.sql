-- Esquema observado en la aplicación de simulación (SQLite).
-- No contiene registros de clientes en este repositorio.
CREATE TABLE IF NOT EXISTS booking (
    id TEXT PRIMARY KEY,       -- identificador de reserva
    idem TEXT UNIQUE,          -- clave de idempotencia para evitar duplicados
    payload TEXT,              -- JSON con configuración y persona de prueba
    created TEXT,              -- fecha de creación
    paid INTEGER DEFAULT 0,    -- estado de pago de la garantía
    stripe TEXT,               -- identificador de sesión de pago, si se usa
    sent INTEGER DEFAULT 0     -- estado del envío de correo
);

-- El entrenamiento del Proyecto VIII usa escenarios sintéticos y no consulta booking.payload.
-- No se incorporan contactos, firmas, pagos ni datos personales al modelo.
