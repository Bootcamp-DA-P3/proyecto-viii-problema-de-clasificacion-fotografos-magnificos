-- Ejemplo didáctico para cargar data/dataset_sintetico.csv en SQLite.
-- Esta tabla contiene configuraciones ficticias; no es una tabla de reservas.
CREATE TABLE IF NOT EXISTS configuracion_sintetica (
    id_caso TEXT PRIMARY KEY,
    paquete_referencia TEXT NOT NULL,
    horas INTEGER NOT NULL CHECK (horas BETWEEN 1 AND 8),
    looks INTEGER NOT NULL CHECK (looks > 0),
    fotos_editadas INTEGER NOT NULL CHECK (fotos_editadas >= 0),
    horas_estudio INTEGER NOT NULL CHECK (horas_estudio >= 0)
);

-- KPI 1: tamaño, casos únicos y nulos en una variable operativa clave.
SELECT
    COUNT(*) AS configuraciones,
    COUNT(DISTINCT id_caso) AS ids_unicos,
    SUM(CASE WHEN horas IS NULL THEN 1 ELSE 0 END) AS nulos_horas
FROM configuracion_sintetica;

-- KPI 2: volumen de configuraciones y carga media por duración.
SELECT
    horas,
    COUNT(*) AS numero_configuraciones,
    ROUND(AVG(looks), 2) AS looks_medios,
    ROUND(AVG(fotos_editadas), 2) AS fotos_editadas_medias,
    ROUND(AVG(horas_estudio), 2) AS horas_estudio_medias
FROM configuracion_sintetica
GROUP BY horas
ORDER BY horas;

-- Control de posibles duplicados en la unidad de análisis.
SELECT horas, looks, fotos_editadas, horas_estudio, COUNT(*) AS repeticiones
FROM configuracion_sintetica
GROUP BY horas, looks, fotos_editadas, horas_estudio
HAVING COUNT(*) > 1;

-- Relación operativa real de la app (no forma parte del dataset analítico):
-- booking.id es la clave primaria; booking.idem evita crear dos reservas para
-- el mismo intento; paid registra el estado de la garantía; stripe conserva
-- el identificador de sesión externa. El payload JSON no se agrega al modelo.
