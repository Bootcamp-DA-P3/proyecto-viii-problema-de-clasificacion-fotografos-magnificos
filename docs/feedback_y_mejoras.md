# Mejoras aplicadas para la entrega del Proyecto VIII

| Requisito de claridad y reproducibilidad | Evidencia en esta entrega |
|---|---|
| Formular la pregunta de negocio como clasificación | Clases `Viable` / `Requiere ajuste`; el precio no es la variable objetivo. |
| Distinguir datos sintéticos y reales | Procedencia, diccionario y README explican la generación de 10.000 escenarios sintéticos. |
| Mostrar controles de calidad y EDA | El notebook comprueba nulos, duplicados, distribución, rangos y relaciones entre variables. |
| Comparar modelos con métricas adecuadas | Accuracy, precision, recall, F1 macro, ROC-AUC, matriz de confusión y curva ROC. |
| Revisar sobreajuste | Diferencia absoluta train-validación de 2,53 pp para el árbol elegido. |
| Facilitar reproducción | Generador con semilla fija, script de evaluación y resultados en `outputs/`. |
| Proteger los datos operativos | La base SQLite de prueba no se consulta para entrenar; no hay contactos en el CSV. |
| Hacer visible la autoría y los límites | `CONTRIBUCION.md`, procedencia e informe técnico. |
| Separar esta entrega de Proyecto IX | Esta carpeta de entrega contiene solo el Proyecto VIII y no incluye el anexo de clustering. |

Esta tabla describe el contenido preparado; no afirma que exista evaluación académica o subida a GitHub ya completada.
