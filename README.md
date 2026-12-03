# Proyecto VIII · Problema de clasificación

**Calculadora para revisión del profesor:** [Abrir Fotógrafos Magníficos](https://fotografos-magnificos-demo.divinepheasant2.chatgpt.site/)

> La demo pública enlazada corresponde a una versión anterior de la calculadora y todavía no muestra el clasificador de esta entrega. El notebook, los resultados y la aplicación local incluidos aquí sí corresponden al Proyecto VIII.

**Caso aplicado:** clasificación de viabilidad temporal para sesiones fotográficas.  
**Autor:** Eddy Santana Batista  
**Modalidad:** Trabajo individual  
**Producto:** «Fotógrafos Magníficos»  
**Módulo:** Machine Learning supervisado · Factoría F5  
**Datos:** escenarios sintéticos reproducibles; no se usan clientes ni reservas reales.

## Resumen

El proyecto estudia cómo advertir si una combinación de servicios fotográficos cabe en el horario previsto o necesita ajustes. El modelo clasifica cada escenario como **Viable** o **Requiere ajuste**. El precio lo sigue calculando el motor determinista de la aplicación; el modelo no predice precios ni reemplaza esa comprobación.

La entrega reconstruye de forma académica la aplicación de clasificación al prototipo existente. No atribuye ventas, reservas, respuestas de clientes ni métricas a entrevistas. Las etiquetas del dataset se generan con las reglas de planificación del simulador y, por tanto, no miden resultados de sesiones reales.

## Contenido de la entrega

- `notebooks/proyecto_8_clasificacion.ipynb`: EDA, comparación, validación y explicación del modelo.
- `data/dataset_clasificacion_sintetico.csv`: 10.000 escenarios reproducibles.
- `scripts/`: generación de datos y evaluación de modelos.
- `ml/` y `models/`: transformación de variables y clasificador integrado.
- `outputs/`: métricas, tablas y visualizaciones.
- `calculadora/`: prototipo local con cálculo determinista y clasificación orientativa.
- `presentaciones/`: presentación de negocio y presentación técnica.
- `docs/`: alcance, definición de clases, procedencia, criterios y guion de defensa.

Se comparan regresión logística, árbol de decisión y Random Forest. El Random Forest se ajusta mediante validación cruzada estratificada de cinco particiones. La selección se hace con F1 macro en entrenamiento; la prueba final queda reservada. La brecha de accuracy entre entrenamiento y validación del árbol seleccionado es de **2,67 puntos porcentuales**, menor que el límite de 5 pp definido para esta práctica. En la prueba final obtuvo accuracy **0,981** y F1 macro **0,9805**.

Guía rápida adicional: [`docs/guia_entrega_proyecto_viii.md`](docs/guia_entrega_proyecto_viii.md).

## Descargar y ejecutar en Windows con VS Code

1. Descarga el ZIP de esta entrega y extráelo en una carpeta fácil de localizar, por ejemplo `Documentos\Proyecto_VIII_Problema_de_clasificacion`.
2. En VS Code, selecciona **Archivo → Abrir carpeta…** y abre esa carpeta extraída. Comprueba que ves aquí `README.md`, `calculadora`, `data`, `ml`, `notebooks` y `scripts`.
3. Abre **Terminal → Nuevo terminal**. Asegúrate de que PowerShell está situado en la carpeta raíz del proyecto.
4. Copia y ejecuta estos comandos, uno por uno:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/generar_dataset_clasificacion.py
.\.venv\Scripts\python.exe scripts/entrenar_clasificador.py
.\.venv\Scripts\python.exe calculadora/app.py
```

5. Cuando aparezca `http://127.0.0.1:8765`, abre esa dirección en el navegador. Para recorrer el análisis, abre `notebooks/proyecto_8_clasificacion.ipynb` y selecciona el intérprete Python de `.venv`.

Si `py` no se reconoce, usa `python` en el primer comando. No pegues el texto del prompt `PS C:\...>`; ese texto solo identifica la carpeta actual. Cada comando comienza después del símbolo `>`.

## Repositorio y entrega académica

**Repositorio individual de entrega:** [Proyecto VIII · Problema de clasificación](https://github.com/EddySantanaBootcamp3/proyecto-viii-problema-de-clasificacion-fotografos-magnificos).

El repositorio de referencia del ejercicio es [DA-project-classification](https://github.com/Factoria-F5-madrid/DA-project-classification); no es el repositorio de entrega.

La entrega es individual. En el aula, presenta la URL del [repositorio del Proyecto VIII](https://github.com/EddySantanaBootcamp3/proyecto-viii-problema-de-clasificacion-fotografos-magnificos) y adjunta las presentaciones que solicite el profesor.

## Límites de la demo

La demo web pública sirve para que el profesor revise la calculadora, pero no se ha actualizado con el clasificador de este paquete. Para ver la clasificación integrada, ejecuta la aplicación local con los pasos anteriores. La predicción es orientativa; si discrepa, prevalece la verificación exacta del motor de horarios.

El dataset es sintético y sus etiquetas se derivan de las mismas reglas que se estudian. Las métricas demuestran que el flujo reproduce esas reglas en escenarios reservados, no que prediga la aceptación de precios ni la viabilidad de sesiones reales. Para medir utilidad real se necesitarían observaciones autorizadas y etiquetas independientes.
