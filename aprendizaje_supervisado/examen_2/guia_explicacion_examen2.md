# Guía para entender el Examen 2 (regresión)

Escrita para quien empieza en machine learning. Acompaña al notebook `Calderon_Andre_Examen_Modulo2.ipynb`.

## 1. ¿Cuál era el problema?

Tenemos una red eléctrica simulada con 4 nodos (1 productor y 3 consumidores). Cada fila del CSV es una observación con 12 datos de entrada y 1 resultado:

| Columnas | Qué son |
|---|---|
| `tau1`–`tau4` | Tiempo que tarda cada nodo en reaccionar a un cambio |
| `p1`–`p4` | Potencia generada (positiva) o consumida (negativa) |
| `g1`–`g4` | Qué tanto reacciona cada nodo a los cambios de precio |
| **`stab`** | **Lo que queremos predecir**: el margen de estabilidad. Negativo = estable, positivo = inestable |

Como `stab` es un **número continuo** (no una categoría como "sí/no"), esto es un problema de **regresión**. Si fuera una categoría, sería clasificación.

**Idea central del aprendizaje supervisado:** le enseñamos al modelo con ejemplos donde ya conocemos la respuesta (`stab`), para que después pueda estimarla en filas nuevas.

## 2. El flujo que seguí, paso a paso

### Paso 0 — Librerías y versiones
Es una buena práctica anotar con qué versiones se hizo el trabajo, para que otra persona pueda reproducirlo.

### Paso 1 — EDA (análisis exploratorio de datos)
Antes de modelar hay que mirar los datos: ¿hay valores faltantes? ¿duplicados? ¿valores raros (atípicos)? ¿qué variables se relacionan con `stab`?

Lo que encontré:
- Datos limpios, sin faltantes ni duplicados.
- `p1` es la suma de las otras tres `p` con signo contrario. Esto se llama **multicolinealidad**: una columna no aporta información nueva porque se puede calcular con otras. Hace inestables los coeficientes de un modelo lineal.
- Las correlaciones con `stab` son bajas (≈ 0.28 las mejores). Una correlación baja *lineal* sugiere que la relación probablemente es **no lineal**. Esto anticipa que el modelo lineal quedará corto.

### Paso 2 — Preprocesamiento
- **Escalar** (`StandardScaler`): poner todas las variables en una escala comparable (media 0, desviación 1). Los modelos que usan distancias o penalizaciones (SVR, Ridge, Lasso) se confunden si una variable va de 0 a 1000 y otra de 0 a 1.
- **`Pipeline`**: encadena escalado + modelo en un solo objeto. Es importante porque, en validación cruzada, evita la **fuga de datos** (*data leakage*): que información de los datos de validación se cuele en el entrenamiento y haga ver mejor al modelo de lo que realmente es.

### Paso 3 — Validación cruzada (5 pliegues)
Si entrenas y evalúas con los mismos datos, el modelo puede "memorizar" y verse perfecto sin serlo (**sobreajuste**). La validación cruzada de 5 pliegues funciona así:

1. Se parten las 8 000 filas en 5 grupos.
2. Se entrena con 4 grupos y se evalúa con el que quedó fuera.
3. Se repite 5 veces, rotando el grupo de evaluación.
4. Se reporta la **media** (qué tan bien rinde) y la **desviación estándar** (qué tan estable es).

### Paso 4 — Los cinco modelos

| Modelo | Idea en una frase |
|---|---|
| **Regresión lineal** | Traza la mejor "recta" (en 12 dimensiones). Es la línea base. |
| **Polinomial** | Añade términos al cuadrado, al cubo y productos entre variables, para captar curvas. Probé grado 2 y 3. |
| **Polinomial + Ridge/Lasso** | Igual, pero con una penalización que castiga coeficientes grandes. Reduce el sobreajuste. Ridge encoge los coeficientes; Lasso puede llevar algunos a cero. |
| **SVR** (máquina de soporte vectorial) | Con el kernel RBF mide qué tan "parecidos" son dos puntos y ajusta una curva suave. Hiperparámetros: `C` (cuánto castiga errores), `epsilon` (margen de tolerancia), `gamma` (qué tan local es la influencia de cada punto). |
| **Árbol de decisión** | Hace preguntas del tipo "¿`tau2` > 5?" y divide los datos hasta llegar a hojas con un valor. Sin límites memoriza; por eso se limita con `min_samples_leaf`. |

**Hiperparámetros:** son ajustes que tú eliges *antes* de entrenar (grado, alpha, C…). Con **`GridSearchCV`** el programa prueba todas las combinaciones de una lista y se queda con la mejor según la validación cruzada.

### Paso 5 — Métricas

- **RMSE**: el error típico en las mismas unidades de `stab`. Menor es mejor. Es la métrica principal del examen.
- **MAE**: el error absoluto promedio. Menos sensible a errores grandes.
- **R²**: qué proporción de la variación de `stab` explica el modelo. 1 es perfecto; 0 es igual que predecir siempre el promedio.

## 3. Resultados (validación cruzada)

| Modelo | RMSE | R² |
|---|---|---|
| Lineal | 0.0221 | 0.64 |
| Polinomial grado 3 | 0.0087 | 0.944 |
| Polinomial + Ridge | 0.0087 | 0.944 |
| **SVR (RBF)** | **0.0076** | **0.958** |
| Árbol | 0.0184 | 0.75 |

## 4. Cómo interpretarlos

- **El lineal es el peor:** confirma lo que sugería el EDA, que la relación no es lineal.
- **Polinomial grado 3 mejora mucho** al lineal: hay curvaturas e interacciones entre variables.
- **Ridge empata con el polinomial simple:** con 8 000 filas hay suficientes datos para que el sobreajuste sea poco, así que la regularización casi no aporta. Eso también es un resultado válido.
- **El SVR gana**, con la menor desviación entre pliegues.
- **El árbol queda atrás:** un solo árbol aproxima mal una superficie suave.
- Los resultados del hold-out interno (otro 20 % apartado) son casi iguales a los de la validación cruzada, lo que indica que **no hay sobreajuste**.

## 5. Lo que falta

El archivo `electrical_grid_stability_test.csv` no estaba en la carpeta. Es el conjunto de prueba final (2 000 filas que el modelo nunca vio). Cópialo junto al notebook y ejecuta *Restart & Run All*: se generará `predicciones_test.csv`.

## 6. Glosario rápido

- **Regresión:** predecir un número.
- **Sobreajuste:** el modelo memoriza el entrenamiento y falla con datos nuevos.
- **Hiperparámetro:** ajuste que defines tú antes de entrenar.
- **Validación cruzada:** evaluar rotando qué parte de los datos se deja fuera.
- **Fuga de datos:** que información de evaluación se filtre al entrenamiento.
- **Multicolinealidad:** variables que se pueden calcular unas de otras.
- **Regularización:** penalizar modelos demasiado complejos.

## 7. Qué estudiar para dominarlo

1. Qué es el sobreajuste y el compromiso sesgo-varianza.
2. Por qué se separa entrenamiento, validación y prueba.
3. Qué hace cada hiperparámetro (prueba cambiando valores en el notebook y mira qué pasa).
4. La documentación de scikit-learn: `Pipeline`, `GridSearchCV`, `Ridge`, `SVR`.
