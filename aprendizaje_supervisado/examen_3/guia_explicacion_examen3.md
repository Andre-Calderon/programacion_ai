# Guía para entender el Examen 3 (datos desbalanceados)

Acompaña al notebook `Calderon_Andre_Examen_Modulo3.ipynb`.

## 1. ¿Cuál era el problema?

Datos simulados de 12 sensores de un componente industrial. Hay que predecir `falla`: 1 si el componente falla en las próximas 24 horas, 0 si no. Solo ≈ 3 % son fallas.

Es **clasificación binaria desbalanceada**. El reto no es entrenar el modelo, sino **evaluarlo bien** cuando casi todo es de una sola clase.

## 2. Por qué la exactitud engaña

Si 97 de cada 100 componentes no fallan, un modelo que siempre dice "no falla" acierta 97 % sin servir para nada. En el notebook, el modelo base tiene 96.6 % de exactitud pero detecta solo 3 de las 40 fallas de la prueba.

Por eso se usan otras métricas:

| Métrica | Idea |
|---|---|
| **MCC** | Correlación entre lo predicho y lo real. Va de -1 a 1; 0 es azar. Solo es alto si el modelo acierta en **las dos clases**. |
| **Kappa de Cohen** | Cuánto acierta el modelo **por encima del azar**. |
| **Recall** | De las fallas reales, cuántas detecté. |
| **Precisión** | De las alarmas que di, cuántas eran fallas reales. |

## 3. El flujo del notebook

1. **Datos:** se genera con el código del examen (`make_classification`, semilla 42) y se parte 80/20 **estratificado**: ambos conjuntos conservan el 3 % de fallas.
2. **Modelo base:** Regresión Logística con `StandardScaler`, sin tratar el desbalance.
3. **Cuatro estrategias**, todas con la misma Regresión Logística:
   - **Sobremuestreo:** duplica al azar filas de la clase rara.
   - **Submuestreo:** descarta al azar filas de la clase común.
   - **SMOTE:** crea filas nuevas sintéticas de la clase rara, interpolando entre vecinas.
   - **`class_weight="balanced"`:** no toca los datos; hace que un error en la clase rara cuente mucho más.
4. **Comparación:** validación cruzada estratificada de 5 capas con MCC, y luego una sola evaluación en la prueba.
5. **Calibración:** se corrigen las probabilidades del mejor modelo.

## 4. Lo más importante: el remuestreo va dentro del Pipeline

Si remuestreas **antes** de la validación cruzada, copias o vecinos sintéticos de una fila acaban en el entrenamiento y en la validación. El modelo "ya vio" esas filas y el resultado sale inflado (fuga de datos). Con el `Pipeline` de `imblearn`, el remuestreo se aplica solo a la parte de entrenamiento de cada capa.

## 5. Resultados

| Estrategia | MCC en CV | MCC en prueba | Recall en prueba |
|---|---|---|---|
| Modelo base | 0.140 ± 0.076 | 0.169 | 0.075 |
| Sobremuestreo | 0.224 ± 0.029 | 0.257 | 0.825 |
| Submuestreo | 0.227 ± 0.029 | 0.245 | 0.825 |
| SMOTE | 0.223 ± 0.029 | 0.260 | 0.800 |
| `class_weight` | **0.228 ± 0.029** | 0.247 | 0.800 |

- Las cuatro estrategias mejoran claramente al modelo base, sobre todo en recall.
- Entre ellas hay un **empate**: la diferencia (≈ 0.005) es mucho menor que la desviación (≈ 0.03).
- La prueba solo tiene 40 fallas, así que sus diferencias pequeñas son ruido. La elección se hace con la validación cruzada, no con la prueba.
- Se recomienda `class_weight="balanced"`: mayor MCC en CV y la opción más simple.
- El precio de detectar más fallas es la precisión baja (≈ 0.11): muchas falsas alarmas.

## 6. Calibración

Una probabilidad está **calibrada** si, de los casos donde dice 20 %, ocurren cerca del 20 %.

- Con `class_weight`, el modelo predice una probabilidad media de 0.32 cuando la real es 0.033. Sirve para clasificar, pero sus probabilidades no son reales.
- `CalibratedClassifierCV` (sigmoid o isotonic) las corrige. El **Brier score** (error cuadrático de las probabilidades, menor es mejor) baja de 0.155 a ≈ 0.027.
- El **diagrama de confiabilidad** compara la probabilidad predicha con la fracción real: lo ideal es la diagonal.

## 7. Glosario rápido

- **Desbalance:** una clase mucho más rara que la otra.
- **Estratificado:** que cada partición conserve la proporción de clases.
- **SMOTE:** sobremuestreo con filas sintéticas.
- **Fuga de datos:** que información de validación o prueba se filtre al entrenamiento.
- **Calibración:** que las probabilidades coincidan con las frecuencias reales.
- **Brier score:** error cuadrático medio de las probabilidades.

## 8. Qué estudiar

1. Matriz de confusión: TP, FP, FN, TN, y qué métrica sale de cada una.
2. Por qué MCC y kappa corrigen por el azar y la exactitud no.
3. Qué cambia en el entrenamiento con cada estrategia, y sus ventajas y riesgos.
4. Qué es el umbral de decisión (0.5 por defecto) y cómo cambiarlo cambia precisión y recall.
