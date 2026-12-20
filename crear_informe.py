from pathlib import Path
import json,hashlib
import pandas as pd
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
B=Path(__file__).resolve().parent
import os
T=Path(os.environ.get('CARATULA_DOCX',str(B/'caratula.docx')))
r=json.loads((B/'resultados/resumen.json').read_text(encoding='utf-8'))
m=pd.read_csv(B/'resultados/metricas_modelos.csv',index_col=0)
c=pd.read_csv(B/'resultados/base_vs_optimizado.csv',index_col=0)
doc=Document(T)
(B/'tmp/artifact.md').write_text(f'Referencia: {T}\nSHA256: {hashlib.sha256(T.read_bytes()).hexdigest()}\nUna página A4; logotipo FIE superior izquierdo y escudo central. Se conservan geometría, espaciado, párrafos y estilos de la portada. Cambios exclusivos de texto en tema y asignatura. Carrera Software, paralelo 1, autor Dennis Uquillas, Riobamba y 2026 proceden de la plantilla. Inspección: portada_original.pdf y cover.png. Cuerpo nuevo negro, cinco páginas con secciones temáticas.\n',encoding='utf-8')
for p in doc.paragraphs:
    for run in p.runs:
        if 'Creación de recurso educativo interactivo h5p' in run.text: run.text=run.text.replace('Creación de recurso educativo interactivo h5p','Aprendizaje Supervisado')
        if 'Entornos Virtuales de Aprendizaje' in run.text: run.text=run.text.replace('Entornos Virtuales de Aprendizaje','Base de Conocimiento')
doc.save(B/'tmp/portada_adaptada.docx')
s=doc.add_section(WD_SECTION_START.NEW_PAGE)
s.top_margin=Inches(.55);s.bottom_margin=Inches(.5);s.left_margin=Inches(.6);s.right_margin=Inches(.6)
s.header.is_linked_to_previous=False;s.footer.is_linked_to_previous=False
for container in [s.header,s.footer]:
    for p in container.paragraphs:p.clear()
footer=s.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
rr=footer.add_run('Dennis Uquillas  |  Aprendizaje Supervisado');rr.font.size=Pt(8);rr.font.color.rgb=RGBColor(0,0,0)
def para(text,size=10,bold=False):
    p=doc.add_paragraph();p.paragraph_format.space_after=Pt(5);p.paragraph_format.line_spacing=1.06
    run=p.add_run(text);run.font.name='Calibri';run.font.size=Pt(max(size,10.5));run.font.bold=bold;run.font.color.rgb=RGBColor(0,0,0)
    return p
def title(t):
    p=para(t,15,True);p.paragraph_format.keep_with_next=True
def image(name,width=6.8):
    p=doc.add_paragraph();p.paragraph_format.space_after=Pt(3);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(B/'graficos'/f'{name}.png'),width=Inches(width))
def imgs(names,width):
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(2)
    for x in names:p.add_run().add_picture(str(B/'graficos'/f'{x}.png'),width=Inches(width))
def table(headers,rows,size=9):
    t=doc.add_table(rows=1,cols=len(headers));t.autofit=True
    for cell,text in zip(t.rows[0].cells,headers):cell.text=str(text)
    for row in rows:
        for cell,text in zip(t.add_row().cells,row):cell.text=str(text)
    for i,row in enumerate(t.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(2)
                for rr in p.runs:rr.font.name='Calibri';rr.font.size=Pt(size);rr.font.bold=i==0;rr.font.color.rgb=RGBColor(0,0,0)
    return t
def metrics(df):table(['Modelo','Accuracy','Precisión','Recall','F1','AUC'],[[i]+[f'{x:.3f}' for x in row] for i,row in df.iterrows()])
def page():doc.add_page_break()
title('1. Dataset y metodología')
para('Se simularon 600 empleados y 10 predictores disponibles antes del horizonte objetivo de seis meses. Renuncia vale 1 si el empleado se va y 0 si permanece. No se usaron datos personales reales. Semilla 42, generador NumPy y comprobaciones automáticas de rangos y ausencia de nulos.')
para('Coherencia. Edad 22–60; antigüedad 0–min(20, edad–18). Nivel auxiliar junior/intermedio/senior según antigüedad <4, 4–9 o ≥10 años. Salario base USD 800/1500/2500, con variación ±15 %. Más proyectos generan más horas extra. Solo hay ascenso con ≥2 años; su probabilidad crece con el desempeño. La satisfacción aumenta con ascenso y capacitación y disminuye con horas extra.')
para('La renuncia se extrae de Bernoulli(p), con p = 1/(1 + exp(−z)). Se usa z = −1 + 0.95(3−satisfacción) + 0.08(extra−8) + 0.018(distancia−30) + 0.65(1−ascenso) − 0.15(capacitaciones) − 0.00025(salario−1500). Son supuestos de simulación. El ruido impide convertir estas reglas en etiquetas deterministas.',9)
para('Partición estratificada 80/20 (480/120), random_state=42. Los tres modelos usan Pipeline(StandardScaler, clasificador). Se selecciona por F1 medio de cinco folds estratificados en entrenamiento. Se optimiza con esos mismos folds y se evalúan los modelos en prueba con umbral 0.5. No hay ajuste del scaler con prueba ni selección por sus resultados.',9)
stats=pd.read_csv(B/'resultados/estadisticas.csv',index_col=0)
short=['Edad','Antigüedad','Salario USD','Horas extra','Satisfacción','Proyectos','Distancia km','Evaluación','Capacitación','Ascenso','Renuncia']
table(['Variable','Media','DE','Mín','P25','P50','P75','Máx'],[[label]+[f'{row[x]:.2f}' for x in ['mean','std','min','25%','50%','75%','max']] for label,(_,row) in zip(short,stats.iterrows())],8)
image('distribucion_boxplots',6.8)
para('Permanecen 437 (72.83 %) y renuncian 163 (27.17 %). Se conserva la prevalencia, se estratifica y se evalúan F1/Recall; la búsqueda considera ponderar clases. Mediana de satisfacción 4 frente a 3; los salarios medianos son similares (USD 1605.07 y 1612.49). La dispersión salarial limita la separación por esta variable sola.',9)
page();title('2. Relaciones exploratorias')
image('correlaciones',6.8)
para('Las tres correlaciones de Pearson más fuertes con renuncia, ordenadas por valor absoluto, son satisfacción laboral (−0.466), horas extra (0.268) y ascenso reciente (−0.237). Las direcciones coinciden con los supuestos de generación. Correlación no demuestra causalidad ni reproduce efectos observados en una empresa real.')
para('La relación entre proyectos y horas extra y entre antigüedad y salario proviene del diseño del simulador. Los árboles pueden repartir su importancia entre predictores relacionados. Las estadísticas completas y los datos de cada gráfico están disponibles en resultados/ y en el notebook.')
para('La probabilidad y el nivel auxiliar de puesto se usan únicamente para generar datos. No ingresan como predictores al entrenamiento. Ningún dato recoge información posterior a la renuncia.')
page();title('3. Comparación de clasificadores')
metrics(m)
para('Resultados del mismo conjunto de prueba, con renuncia como clase positiva. Gradient Boosting obtiene el mayor F1 de prueba entre los modelos base (0.480). Se conserva la selección previa por entrenamiento: Logística F1 CV 0.581 ± 0.077, Random Forest 0.538 ± 0.080 y Gradient Boosting 0.480 ± 0.025. Elegir otra vez por prueba sesgaría la evaluación.',9)
image('roc',5.1)
imgs(['confusion_Logistica','confusion_RandomForest','confusion_GradientBoosting'],2.23)
para('Las matrices usan filas reales y columnas predichas, en orden permanece/renuncia. La Logística base detecta 9 de 33 renuncias; Random Forest 11 y Gradient Boosting 12. Las curvas ROC consideran todos los umbrales. El AUC mayor de Logística (0.836) no implica mejor F1 con el umbral fijo 0.5.',9)
page();title('4. Optimización y fundamentos técnicos')
para('Se probaron 16 combinaciones y 80 ajustes CV de Logística: C ∈ {0.01, 0.1, 1, 10}; class_weight ∈ {None, balanced}; tol ∈ {0.0001, 0.001}. C controla inversamente la regularización y tol la convergencia. Mejor combinación: C=0.1, class_weight=balanced, tol=0.0001. F1 CV optimizado 0.627; el promedio base fue 0.581 con DE poblacional 0.077 entre folds. La CV usada para seleccionar hiperparámetros tiene optimismo de selección.')
metrics(c)
image('confusion_optimizado',3.05)
para('1. ¿Por qué estandarizar? zⱼ=(xⱼ−μⱼ)/σⱼ equilibra escalas y mejora el condicionamiento de la optimización logística. En la pérdida regularizada, penalizar ||β||² con variables en diferentes unidades impone penalizaciones desiguales para efectos comparables. Un árbol divide por xⱼ≤t; una transformación lineal creciente conserva orden y particiones, por eso Random Forest no necesita escalar. Se escala aquí para cumplir una preparación uniforme.',9)
para('2. ¿Cómo afecta el balance? Predecir siempre permanencia lograría 72.83 % de Accuracy en todo el dataset y 72.50 % en prueba, con Recall y F1 de renuncia iguales a cero. Por eso priorizo F1 y reviso Recall y Precisión conjuntamente. La ponderación balanced se calcula solo dentro de entrenamiento y aumenta el peso de la clase minoritaria.',9)
para(f'3. ¿Qué significa AUC? El modelo optimizado alcanza {c.loc["Optimizado","AUC"]:.3f}. Interpreta la capacidad de ordenar a una renuncia por encima de una permanencia elegidas al azar, con empates ponderados. No equivale a un {100*c.loc["Optimizado","AUC"]:.1f} % de aciertos ni a una probabilidad individual calibrada. En RRHH permitiría estudiar una priorización de contactos voluntarios, previa validación con datos reales. El 0.85 de la consigna es ilustrativo.',9)
page();title('5. Interpretación y recomendación')
imgs(['importancia_RandomForest','importancia_GradientBoosting'],3.4)
para('4. ¿Qué variable domina Random Forest? Satisfacción laboral tiene importancia 0.1995, seguida de distancia y horas extra. Es coherente con el fuerte efecto de satisfacción en el generador. La importancia por impureza no mide causalidad y puede favorecer variables con muchos valores distintos o repartir señal entre variables correlacionadas.',9)
para('5. ¿Precisión o Recall? Precisión=VP/(VP+FP) mide cuántas alertas se confirman; Recall=VP/(VP+FN) mide cuántas renuncias detectamos. Priorizaría Recall para una oferta voluntaria de apoyo con bajo costo, revisando capacidad y precisión. Optimizado: 24 VP, 17 FP, 9 FN y 70 VN. Los falsos positivos consumen recursos y pueden estigmatizar; los negativos pierden oportunidades de retención. Nunca usaría estas alertas para sanciones.',9)
sens=r['sensibilidad'];winner=max(sens,key=lambda k:sens[k]['amplitud'])
para(f'6. ¿Mejoró significativamente? F1 de prueba pasó de 0.367 a 0.649; Recall de 0.273 a 0.727; Accuracy de 0.742 a 0.783. Precisión subió de 0.563 a 0.585 y AUC bajó de 0.836 a 0.831. Son diferencias descriptivas de una partición, sin prueba estadística de significancia. En la comparación marginal de F1 CV, {winner.replace("modelo__","")} presenta la mayor amplitud ({sens[winner]["amplitud"]:.3f}). Promediar combinaciones no aísla causalidad ni interacciones. La tolerancia tuvo un efecto mínimo en esta búsqueda.',9)
para('Recomendación. Como demostración académica elijo Logística optimizada: el modelo base fue seleccionado en entrenamiento y balanced mejora la detección sin aumentar la complejidad del predictor. El modelo identifica patrones introducidos por el simulador; no acredita valor predictivo real en empleados. Antes de un piloto harían falta datos longitudinales consentidos, separación temporal, calibración, revisión de equidad y costos, y evaluación independiente del umbral.',10)
para('Enlaces de entrega',12,True)
para('Video demostrativo: [PEGAR AQUÍ EL ENLACE AL VIDEO]',10)
para('Código fuente: https://github.com/trabajos-design/aprendizaje-supervisado-renuncia-dennis-uquillas',10)
para('Material reproducible. analisis.py, aprendizaje_supervisado.ipynb, dataset_renuncia.csv y resultados/. Cada gráfico y métrica se calcula a partir de la semilla 42. Bibliotecas usadas y versiones en requirements.txt. Consigna académica de Base de Conocimiento, Isaac Torres. Carátula proporcionada por el estudiante.',8)
doc.save(B/'informe.docx')

# Guion en primera persona, con los valores obtenidos en la ejecución.
script='''GUION DE VIDEO · DENNIS UQUILLAS · DURACIÓN OBJETIVO 4:45–5:00
Mantener el rostro visible durante toda la grabación. No leer las indicaciones entre corchetes. Abrir el notebook ya ejecutado y ampliar gráficos para que se lean.

00:00–00:30 · Presentación
[Mostrar título y celda de código 2.]
Soy Dennis Uquillas. Construí un dataset sintético de 600 empleados para estudiar la renuncia en los próximos seis meses. Incluí diez características laborales. La antigüedad respeta la edad y el salario depende de un nivel de puesto. La satisfacción baja, las horas extra y la falta de ascenso elevan la probabilidad de renuncia. Estos resultados demuestran un procedimiento; todavía no validan un sistema para empleados reales.

00:30–01:00 · Distribución y boxplots
[Mostrar salida gráfica de celda 3, distribución y boxplots.]
Hay 437 permanencias y 163 renuncias: cerca de 73 y 27 por ciento. Es un desbalance moderado. Los salarios medianos son parecidos, alrededor de 1605 y 1612 dólares. La satisfacción mediana baja de cuatro a tres entre quienes renuncian. Por eso el salario solo separa poco, mientras que satisfacción muestra una señal más clara.

01:00–01:30 · Correlaciones
[Ampliar heatmap de celda 3 y señalar la fila Renuncia.]
Las tres relaciones más fuertes con renuncia son satisfacción, menos 0.466; horas extra, 0.268; y ascenso, menos 0.237. Son coherentes con mis reglas. También existen variables relacionadas entre sí, como antigüedad y salario. Estas correlaciones describen los datos generados y no prueban causalidad.

01:30–02:00 · Importancias y comparación
[Mostrar importancias de celda 7 y tabla de celda 5.]
En Random Forest, satisfacción es la variable más importante, con aproximadamente 0.1995. En Gradient Boosting comparo el reparto que muestra su gráfico. La importancia puede repartirse entre variables correlacionadas. Entre los modelos base, Gradient Boosting tiene el mayor F1 de prueba, 0.480. Sin embargo, seleccioné Logística por su mejor F1 en validación cruzada de entrenamiento: 0.581, evitando escoger por los resultados de prueba.

02:00–02:30 · Pregunta 1, curva ROC
[Ejecutar celda de código 6; señalar las curvas y leyenda.]
Aquí el AUC de Logística base es 0.836, frente a 0.791 de Random Forest y 0.801 de Gradient Boosting. Cuando una curva está más arriba a la misma tasa de falsos positivos, detecta más renuncias. Las curvas pueden cruzarse: el AUC compara el área global y no garantiza superioridad en cada umbral. La mayor área de Logística no implica mayor F1 al umbral de 0.5.

02:30–03:00 · Pregunta 2, StandardScaler
[Señalar celda de código 4: Pipeline, StandardScaler y cross_val_score.]
En este Pipeline está StandardScaler. Calcula media y desviación únicamente en entrenamiento, y transforma prueba con esos valores. Durante la validación cruzada se vuelve a ajustar dentro de cada fold. Así no anticipo información del grupo evaluado. Es especialmente útil para la regularización de Logística; los árboles conservan el orden de los valores y no requieren estrictamente este escalado.

03:00–03:30 · Pregunta 3, matriz de confusión
[Mostrar confusion_optimizado, salida de celda 8. Señalar filas reales y columnas predichas.]
En Logística optimizada, arriba a la izquierda hay 70 permanencias correctamente identificadas. Arriba a la derecha, 17 personas que permanecen generan falsas alertas. Abajo a la izquierda, nueve renuncias pasan inadvertidas. Abajo a la derecha, 24 renuncias se identifican correctamente. Así detecto 24 de 33 renuncias, un Recall de 0.727, con Precisión de 0.585.

03:30–04:00 · Pregunta 4, Accuracy del 95 por ciento
[Mostrar tabla final de celda 8 y distribución de celda 3.]
Un 95 por ciento de Accuracy no bastaría para confiar. Podría ocultar una clase minoritaria mal detectada, fuga de información o datos poco representativos. Aquí predecir siempre permanencia ya obtiene 72.5 por ciento en prueba y no identifica ninguna renuncia. Mi optimizado logra Accuracy de 0.783, F1 de 0.649 y AUC de 0.831. Necesito evaluar todas esas métricas y los costos de los errores.

04:00–05:00 · Conclusión
[Señalar parámetros, tabla base versus optimizado y medias CV en celda 8.]
Probé 16 combinaciones con cinco folds, ochenta ajustes. Varié C, ponderación de clases y tolerancia. La mejor combinación fue C igual a 0.1, balanced y tolerancia 0.0001. El F1 de validación pasó de 0.581 a 0.627. En prueba, el F1 pasó de 0.367 a 0.649 y detecté 24 renuncias en lugar de nueve. A cambio, las falsas alertas subieron de siete a diecisiete y el AUC bajó ligeramente. No afirmo significancia estadística con una sola partición. Recomiendo Logística optimizada para esta demostración por su equilibrio y sencillez. Antes de utilizarla en una empresa, comprobaría datos reales, calibración, equidad y costos, y usaría las alertas para ofrecer apoyo voluntario. Mi notebook conserva las métricas, gráficos y reglas necesarias para reproducir el trabajo.
'''
(B/'guion_video.txt').write_text(script,encoding='utf-8')
gd=Document()
for text in script.split('\n\n'):
    p=gd.add_paragraph(text)
    for rr in p.runs:rr.font.size=Pt(11);rr.font.color.rgb=RGBColor(0,0,0)
gd.save(B/'guion_video.docx')
print('Informe y guion creados')
