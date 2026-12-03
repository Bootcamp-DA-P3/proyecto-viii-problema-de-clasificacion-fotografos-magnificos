# Matriz de requisitos · Proyecto VIII · Problema de clasificación

| Requisito | Estado | Evidencia o pendiente |
|---|---|---|
| Dataset para clasificación | Preparado | 10.000 escenarios sintéticos; dos clases; generador reproducible con semilla fija. |
| EDA y visualizaciones | Preparado | Notebook y figuras de distribución, variables, correlación, matriz de confusión y curva ROC. |
| Modelo de clasificación funcional | Preparado en código | Árbol integrado en la respuesta `/quote`; el precio sigue bajo reglas deterministas. |
| Brecha de sobreajuste inferior a 5 pp | Cumple en la simulación | Accuracy train-validación: 2,67 pp para el árbol seleccionado; accuracy de prueba: 0,9813. |
| Comparación, CV y búsqueda de hiperparámetros | Preparado | Regresión logística, árbol y Random Forest; GridSearchCV de cinco folds para el Random Forest. |
| Informe técnico y análisis de errores | Preparado | Métricas, matriz de confusión, curva ROC e importancia de variables. |
| Modalidad de entrega | Individual | Autor: Eddy Santana Batista. |
| Presentaciones | Preparadas | PDFs de negocio y técnica en `presentaciones/`. |
| Datos reales/feedback para reentrenar | Pendiente y fuera de alcance | Requiere consentimiento y etiquetas confirmadas por el profesional; no se guardan etiquetas de usuarios. |
| Repositorio individual VIII y envío al aula | Publicado | Repositorio público: [https://github.com/EddySantanaBootcamp3/proyecto-viii-problema-de-clasificacion-fotografos-magnificos](https://github.com/EddySantanaBootcamp3/proyecto-viii-problema-de-clasificacion-fotografos-magnificos); entregar esta URL en el aula. |
| Despliegue público actualizado, Docker y pruebas unitarias | No incluidos | No se presentan como funciones terminadas. La demo pública del README es anterior al clasificador. |
