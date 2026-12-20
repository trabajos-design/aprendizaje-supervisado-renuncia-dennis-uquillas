from pathlib import Path
import nbformat as nb
import io, contextlib, warnings, base64
B=Path(__file__).resolve().parent
source=(B/'analisis.py').read_text(encoding='utf-8')
book=nb.v4.new_notebook();book.metadata.kernelspec={'display_name':'Python 3','language':'python','name':'python3'}
book.cells.append(nb.v4.new_markdown_cell('# Predicción de renuncia laboral\nDennis Uquillas. Dataset sintético. Ejecutar todas las celdas en orden. Si faltan paquetes, instalar `numpy pandas scikit-learn matplotlib seaborn`. La selección y GridSearch utilizan solo entrenamiento. Los resultados no permiten decisiones sobre personas reales.'))
ctx={'__file__':str(B/'analisis.py'),'__name__':'__main__'}
figs={3:['distribucion_boxplots','correlaciones'],6:['roc'],7:['confusion_Logistica','confusion_RandomForest','confusion_GradientBoosting','importancia_RandomForest','importancia_GradientBoosting'],8:['confusion_optimizado']}
for i,part in enumerate(source.split('# %% ')[1:],1):
    title,code=part.split('\n',1)
    book.cells.append(nb.v4.new_markdown_cell('## '+title))
    if i in figs:
        code+='\n# Visualización en Jupyter o Colab\nfrom IPython.display import display, Image\n'
        code+='\n'.join(f"display(Image(filename=str(BASE/'graficos/{name}.png')))" for name in figs[i])+'\n'
    cell=nb.v4.new_code_cell(code);out=io.StringIO()
    # Ejecutar exactamente las instrucciones de análisis; las imágenes se adjuntan abajo.
    run=code.split('# Visualización en Jupyter o Colab')[0]
    with contextlib.redirect_stdout(out), warnings.catch_warnings():
        warnings.simplefilter('ignore',FutureWarning)
        exec(compile(run,f'celda_{i}','exec'),ctx)
    cell.execution_count=i
    cell.outputs=[nb.v4.new_output('stream',name='stdout',text=out.getvalue())] if out.getvalue() else []
    for name in figs.get(i,[]):
        cell.outputs.append(nb.v4.new_output('display_data',data={'image/png':base64.b64encode((B/f'graficos/{name}.png').read_bytes()).decode(),'text/plain':name},metadata={}))
    book.cells.append(cell)
    print('Celda ejecutada',i,flush=True)
nb.validate(book);nb.write(book,B/'aprendizaje_supervisado.ipynb')
print('Notebook completo, sin errores')
