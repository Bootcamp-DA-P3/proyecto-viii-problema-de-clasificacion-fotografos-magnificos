# Matriz de requisitos · Proyecto VIII · Problema de clasificación

| Requisito | Estado | Evidencia o pendiente |
|---|---|---|
| Dataset para clasificación | Preparado | 10.000 escenarios sintéticos; dos clases; generador reproducible con semilla fija. |
| EDA y visualizaciones | Preparado | Notebook y figuras de distribución, variables, correlación, matriz de confusión y curva ROC. |
| Modelo de clasificación funcional | Preparado en código | Árbol integrado en la respuesta `/quote`; el precio sigue bajo reglas deterministas. |
| Brecha de sobreajuste inferior a 5 pp | Cumple en la simulación | Accuracy train-validación: 2,53 pp para el árbol seleccionado. |
| Comparación, CV y búsqueda de hiperparámetros | Preparado | Regresión logística, árbol y Random Forest; GridSearchCV de cinco folds para el Random Forest. |
| Informe técnico y análisis de errores | Preparado | Métricas, matriz de confusión, curva ROC e importancia de variables. |
| Presentaciones | Preparadas | PDFs de negocio y técnica en `presentaciones/`. |
| Datos reales/feedback para reentrenar | Pendiente y fuera de alcance | Requiere consentimiento y etiquetas confirmadas por el profesional; no se guardan etiquetas de usuarios. |
| Repositorio propio VIII en organización y envío al aula | Pendiente | Crear/subir a `Bootcamp-DA-P3`, verificar acceso docente y entregar esa URL. No usar la URL de P9. |
| Integrantes y enlace de equipo/Trello | Pendiente de datos del grupo | Completar con nombres y enlace reales, si el aula lo solicita. |
| Despliegue público actualizado, Docker y pruebas unitarias | No incluidos | No se presentan como funciones terminadas. La demo pública del README es anterior al clasificador. |
