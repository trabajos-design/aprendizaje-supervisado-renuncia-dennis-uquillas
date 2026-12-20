# Aprendizaje Supervisado — Dennis Uquillas

Proyecto académico completo sobre renuncia en seis meses con 600 registros sintéticos. El dataset no representa empleados reales. No usar para decisiones de contratación, sanción o despido.

## Archivos

- `aprendizaje_supervisado.ipynb`: ocho celdas de código, ejecutadas con sus salidas y gráficos.
- `analisis.py`: análisis equivalente y reproducible de inicio a fin.
- `dataset_renuncia.csv`: dataset UTF-8 con 600 filas y 11 columnas.
- `informe.pdf`: seis páginas, primera página tomada de la plantilla proporcionada.
- `informe.docx`: informe editable, con la misma portada.
- `guion_video.txt`, `guion_video.docx`, `guion_video.pdf`: texto hablado y acciones para grabación.
- `graficos/`: nueve imágenes de EDA, ROC, cuatro matrices e importancias.
- `resultados/`: estadísticas, métricas, cada ajuste de búsqueda, importancias y resumen JSON.
- `requirements.txt`: versiones del entorno usado; `requirements_analisis.txt`: paquetes mínimos.
- `crear_notebook.py`: ejecuta secciones del script, almacena salidas reales y gráficos en el notebook.
- `crear_informe.py`: generador local del informe y guion. Requiere una carátula propia en caratula.docx o indicar su ruta mediante la variable de entorno CARATULA_DOCX.

## Ejecución en Python o Jupyter

Python 3.12. Desde esta carpeta:

```bash
python -m pip install -r requirements_analisis.txt
python analisis.py
```

Para el notebook, instalar además `jupyter`, abrir `aprendizaje_supervisado.ipynb` y elegir Reiniciar kernel y ejecutar todas. Las ocho celdas deben ejecutarse en orden. La celda 6 se puede repetir durante el video después de completar las anteriores. El directorio activo recibe los archivos cuando se utiliza el notebook; el script escribe junto a `analisis.py`.

## Google Colab

1. Abrir https://colab.research.google.com/ y seleccionar Archivo > Subir notebook.
2. Subir `aprendizaje_supervisado.ipynb`.
3. Si falta una dependencia, agregar al principio `%pip install numpy pandas scikit-learn matplotlib seaborn` y reiniciar el entorno si se solicita.
4. Ejecutar todas las celdas. El CSV se genera automáticamente, no necesita descargarse de Internet.
5. Guardar una copia en Drive y compartir con el docente usando una cuenta autorizada. Copiar el enlace real para el informe. Las versiones exactas del entorno local están en requirements.txt; versiones distintas pueden cambiar ligeramente los números.

## Publicar en GitHub

1. Crear un repositorio desde https://github.com/new con una cuenta propia.
2. Subir notebook, script, dataset, requirements, README, gráficos y resultados. No subir el entorno virtual ni archivos personales.
3. Revisar que los archivos se abran y que el docente tenga acceso. Copiar la URL real del repositorio.
4. En `informe.docx`, reemplazar el campo de Código fuente con el enlace de GitHub o Colab. Exportar a PDF y confirmar que conserve seis páginas.

## Diseño experimental

Se estratifica con 80/20 y random_state=42. El mejor modelo se selecciona exclusivamente por F1 de validación cruzada en entrenamiento. La Logística base gana esa selección aunque Gradient Boosting tiene mayor F1 en la prueba entre los modelos base. Se muestran ambas observaciones sin volver a seleccionar por prueba. StandardScaler está dentro de cada Pipeline y se reajusta en cada fold. Se prueban 16 combinaciones de C, class_weight y tol (80 ajustes), por F1. Se calcula sensibilidad marginal de parámetros, incluyendo None como categoría; esto no es un experimento causal. La desviación estándar de los cinco F1 se calcula con ddof=0, y no representa un intervalo de confianza. No se realizaron pruebas de significancia. Umbral fijo 0.5. La simulación logística favorece una estructura compatible con Logística.

La recuperación de renuncias mejora al ponderar clases, a costa de más falsas alertas. Debe comprobarse generalización temporal, calibración, equidad y utilidad con datos consentidos antes de cualquier uso real. Correlaciones e importancias describen la simulación.

## Entrega pendiente del estudiante

1. Grabar el video de 4–5 minutos con rostro visible todo el tiempo, siguiendo el guion y practicando el ritmo antes de grabar. Las marcas son aproximadas.
2. Publicar el video y el código, reemplazar ambos marcadores en el DOCX con enlaces reales y exportar otra vez el PDF. Revisar los permisos de acceso y la paginación. El proyecto no se ha publicado automáticamente y no se inventó ningún enlace.

La carátula conserva los logotipos y composición originales. Se cambió el tema a Aprendizaje Supervisado y la asignatura a Base de Conocimiento usando la consigna. Se conservaron carrera, paralelo, autor, ciudad y año de la plantilla. El cuerpo utiliza texto negro y gráficos de color claro para conservar contraste.

## Repositorio publicado

https://github.com/trabajos-design/aprendizaje-supervisado-renuncia-dennis-uquillas

El enlace del código ya está incorporado al informe. Solo falta añadir el enlace real del video después de grabarlo.
