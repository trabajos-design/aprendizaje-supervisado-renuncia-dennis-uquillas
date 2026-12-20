# %% 1. Bibliotecas y reproducibilidad
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
cm_light=LinearSegmentedColormap.from_list("azul_claro",["#f8fafc","#a7c7df"])
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, roc_curve, confusion_matrix, ConfusionMatrixDisplay
BASE = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
for folder in ['graficos', 'resultados']:
    (BASE / folder).mkdir(exist_ok=True)
sns.set_theme(style='whitegrid', rc={'text.color':'black','axes.labelcolor':'black','xtick.color':'black','ytick.color':'black'})
rng = np.random.default_rng(42)
def guardar(nombre):
    plt.tight_layout()
    plt.savefig(BASE/'graficos'/f'{nombre}.png', dpi=180, bbox_inches='tight')
    plt.close()

# %% 2. Dataset simulado, reglas explícitas y controles
n = 600
edad = rng.integers(22,61,n)
antig = np.array([rng.integers(0,min(20,int(e)-18)+1) for e in edad])
# Nivel auxiliar 1 junior, 2 intermedio, 3 senior. No se entrega como predictor.
nivel = np.clip(1+(antig>=4).astype(int)+(antig>=10).astype(int),1,3)
salario = np.round(np.array([800,1500,2500])[nivel-1] * rng.uniform(.85,1.15,n),2)
proyectos = rng.integers(1,11,n)
extra = np.clip(np.round(1.5*proyectos+rng.normal(0,3,n)),0,20).astype(int)
distancia = np.round(rng.uniform(1,80,n),1)
evaluacion = np.round(rng.beta(5,2,n),3)
capacitaciones = rng.integers(0,6,n)
ascenso = ((antig>=2)&(rng.random(n)<(.15+.35*evaluacion))).astype(int)
satisfaccion = np.clip(np.round(3.7-.07*extra+.45*ascenso+.1*capacitaciones+rng.normal(0,.9,n)),1,5).astype(int)
# Bernoulli con probabilidad logística: relaciones plausibles asumidas, no estimaciones empíricas.
z = -1.0+.95*(3-satisfaccion)+.08*(extra-8)+.018*(distancia-30)+.65*(1-ascenso)-.15*capacitaciones-.00025*(salario-1500)
prob = 1/(1+np.exp(-z))
y = rng.binomial(1,prob)
df = pd.DataFrame({'edad':edad,'años_en_empresa':antig,'salario_mensual':salario,'horas_extra_semana':extra,'satisfaccion_laboral':satisfaccion,'num_proyectos_año':proyectos,'distancia_casa_trabajo_km':distancia,'ultima_evaluacion_desempeño':evaluacion,'capacitaciones_recibidas':capacitaciones,'tiene_ascenso_ultimos_2_años':ascenso,'renuncia':y})
limites = {'edad':(22,60),'años_en_empresa':(0,20),'horas_extra_semana':(0,20),'satisfaccion_laboral':(1,5),'num_proyectos_año':(1,10),'distancia_casa_trabajo_km':(1,80),'ultima_evaluacion_desempeño':(0,1),'capacitaciones_recibidas':(0,5),'tiene_ascenso_ultimos_2_años':(0,1),'renuncia':(0,1)}
assert all(df[c].between(a,b).all() for c,(a,b) in limites.items())
assert (antig<=edad-18).all() and min(np.bincount(y))>=50
assert not df.isna().any().any() and (salario>0).all()
df.to_csv(BASE/'dataset_renuncia.csv',index=False,encoding='utf-8-sig')
pd.DataFrame({'nivel':nivel,'salario':salario}).groupby('nivel').agg(['min','max','mean']).to_csv(BASE/'resultados/coherencia_salarios.csv')
print('Registros y clases:',len(df),df.renuncia.value_counts().to_dict())

# %% 3. Estadísticas descriptivas y EDA
df.describe().T.to_csv(BASE/'resultados/estadisticas.csv',encoding='utf-8-sig')
print(df.describe().T.to_string())
corr = df.corr()
top = corr.renuncia.drop('renuncia').sort_values(key=abs,ascending=False).head(3)
print('Tres correlaciones de mayor magnitud:',top.to_dict())
labels=['Edad','Antigüedad','Salario','H. extra','Satisfacción','Proyectos','Distancia','Evaluación','Capacitación','Ascenso','Renuncia']
plt.figure(figsize=(10,8)); sns.heatmap(corr,annot=True,fmt='.2f',cmap=sns.diverging_palette(240,15,s=55,l=75,as_cmap=True),center=0,xticklabels=labels,yticklabels=labels,annot_kws={'fontsize':8,'color':'black'},vmin=-1,vmax=1); guardar('correlaciones')
fig,axs=plt.subplots(1,3,figsize=(12,3.6))
sns.countplot(data=df,x='renuncia',ax=axs[0],color='#7da9b9'); axs[0].set_title('Distribución de clases'); axs[0].set_ylabel('Empleados')
sns.boxplot(data=df,x='renuncia',y='salario_mensual',ax=axs[1],color='#afc6d1'); axs[1].set_ylabel('Salario mensual (USD)')
sns.boxplot(data=df,x='renuncia',y='satisfaccion_laboral',ax=axs[2],color='#afc6d1'); axs[2].set_ylabel('Satisfacción (1-5)')
for ax in axs: ax.set_xlabel('Renuncia (0 = permanece, 1 = renuncia)')
guardar('distribucion_boxplots')

# %% 4. Partición y pipelines sin fuga de información
X = df.drop(columns='renuncia'); y=df.renuncia
Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
cv = StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
estimadores={'Logistica':LogisticRegression(max_iter=2000,random_state=42),'RandomForest':RandomForestClassifier(n_estimators=150,random_state=42,n_jobs=1),'GradientBoosting':GradientBoostingClassifier(random_state=42)}
# El scaler se ajusta exclusivamente en cada entrenamiento, incluido cada fold.
modelos={k:Pipeline([('scaler',StandardScaler()),('modelo',m)]) for k,m in estimadores.items()}
# Selección por F1 CV SOLO en train. La prueba queda fuera de selección y búsqueda.
scores={k:cross_val_score(m,Xtr,ytr,cv=cv,scoring='f1',n_jobs=1) for k,m in modelos.items()}
seleccion=pd.DataFrame({k:{'F1_media':s.mean(),'F1_std':s.std(ddof=0)} for k,s in scores.items()}).T
seleccion.to_csv(BASE/'resultados/seleccion_cv.csv')
mejor=seleccion.F1_media.idxmax()
print('Selección CV entrenamiento:',seleccion.to_string(), '\nElegido:',mejor)

# %% 5. Entrenamiento y métricas de prueba
def metricas(m):
    pred=m.predict(Xte); p=m.predict_proba(Xte)[:,1]
    return {'Accuracy':accuracy_score(yte,pred),'Precision':precision_score(yte,pred,zero_division=0),'Recall':recall_score(yte,pred),'F1':f1_score(yte,pred),'AUC':roc_auc_score(yte,p)}
for m in modelos.values(): m.fit(Xtr,ytr)
tabla=pd.DataFrame({k:metricas(m) for k,m in modelos.items()}).T
tabla.to_csv(BASE/'resultados/metricas_modelos.csv')
print(tabla.to_string())

# %% 6. Curva ROC conjunta (ejecutar esta celda en el video)
plt.figure(figsize=(6,4))
for k,m in modelos.items():
    fpr,tpr,_=roc_curve(yte,m.predict_proba(Xte)[:,1]); plt.plot(fpr,tpr,label=f'{k} AUC={tabla.loc[k,"AUC"]:.3f}')
plt.plot([0,1],[0,1],'--',color='gray'); plt.xlabel('Tasa de falsos positivos'); plt.ylabel('Tasa de verdaderos positivos'); plt.legend(fontsize=8); guardar('roc')

# %% 7. Matrices de confusión e importancias
matrices={}
for k,m in modelos.items():
    cm=confusion_matrix(yte,m.predict(Xte),labels=[0,1]); matrices[k]=cm.tolist()
    disp=ConfusionMatrixDisplay(cm,display_labels=['Permanece','Renuncia']); disp.plot(cmap=cm_light,colorbar=False,ax=plt.subplots(figsize=(3.5,3))[1],text_kw={'fontsize':14}); disp.ax_.grid(False); disp.ax_.set(xlabel='Predicción',ylabel='Real',title=k)
    for t in disp.text_.ravel(): t.set_color('black')
    guardar('confusion_'+k)
for k in ['RandomForest','GradientBoosting']:
    imp=pd.Series(modelos[k].named_steps['modelo'].feature_importances_,index=X.columns).sort_values()
    imp.to_csv(BASE/f'resultados/importancia_{k}.csv')
    plt.figure(figsize=(5.2,3.8)); imp.rename(index=dict(zip(X.columns,labels[:-1]))).plot.barh(color='#779ead'); plt.xlabel('Importancia por reducción de impureza'); plt.title(k); guardar('importancia_'+k)

# %% 8. Optimización de tres hiperparámetros sobre train
grillas={'Logistica':{'modelo__C':[.01,.1,1,10],'modelo__class_weight':[None,'balanced'],'modelo__tol':[1e-4,1e-3]},'RandomForest':{'modelo__n_estimators':[100,200],'modelo__max_depth':[None,5,10],'modelo__min_samples_leaf':[1,3,8]},'GradientBoosting':{'modelo__n_estimators':[60,100,160],'modelo__learning_rate':[.03,.1],'modelo__max_depth':[1,2,3]}}
busqueda=GridSearchCV(modelos[mejor],grillas[mejor],scoring='f1',cv=cv,n_jobs=1,return_train_score=True)
busqueda.fit(Xtr,ytr)
resultados_cv=pd.DataFrame(busqueda.cv_results_); resultados_cv.to_csv(BASE/'resultados/gridsearch.csv',index=False)
comparacion=pd.DataFrame({'Base':tabla.loc[mejor],'Optimizado':metricas(busqueda.best_estimator_)}).T
comparacion.to_csv(BASE/'resultados/base_vs_optimizado.csv')
cmopt=confusion_matrix(yte,busqueda.predict(Xte),labels=[0,1]); disp=ConfusionMatrixDisplay(cmopt,display_labels=['Permanece','Renuncia']);disp.plot(cmap=cm_light,colorbar=False,ax=plt.subplots(figsize=(3.5,3))[1],text_kw={'fontsize':14}); disp.ax_.grid(False);disp.ax_.set(xlabel='Predicción',ylabel='Real',title=mejor+' optimizado')
for t in disp.text_.ravel(): t.set_color('black')
guardar('confusion_optimizado')
# Sensibilidad descriptiva de CV, sin atribuir causalidad: promedios marginales.
sens={}
for p in grillas[mejor]:
    medias=resultados_cv.assign(valor=resultados_cv['param_'+p].fillna('None').astype(str)).groupby('valor').mean_test_score.mean()
    sens[p]={'medias':medias.to_dict(),'amplitud':float(medias.max()-medias.min())}
resumen={'n':n,'clases':df.renuncia.value_counts().to_dict(),'correlaciones':top.to_dict(),'mejor':mejor,'cv_media':float(scores[mejor].mean()),'cv_std':float(scores[mejor].std()),'cv_folds':scores[mejor].tolist(),'grid':grillas[mejor],'params':busqueda.best_params_,'cv_optimizado':float(busqueda.best_score_),'sensibilidad':sens,'matrices':matrices,'cm_optimizado':cmopt.tolist(),'rf_variable':pd.Series(modelos['RandomForest'].named_steps['modelo'].feature_importances_,index=X.columns).idxmax(),'medianas':df.groupby('renuncia')[['salario_mensual','satisfaccion_laboral']].median().to_dict()}
(BASE/'resultados/resumen.json').write_text(json.dumps(resumen,ensure_ascii=False,indent=2),encoding='utf-8')
print('Mejor combinación:',busqueda.best_params_);print(comparacion.to_string());print('F1 CV optimizado:',busqueda.best_score_)
