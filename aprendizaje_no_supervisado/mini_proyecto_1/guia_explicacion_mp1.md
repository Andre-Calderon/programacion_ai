# Guía para entender el Miniproyecto 1 (agrupamiento)

Escrita para quien empieza en aprendizaje no supervisado. Acompaña al notebook `MP1_Calderon_Andre.ipynb`. Se amplía con cada paso.

## 0. La idea de fondo

**Agrupamiento (clustering):** separar datos en grupos parecidos entre sí **sin que nadie diga cuáles son los grupos correctos**. Es **aprendizaje no supervisado**: no hay una respuesta que aprender (como `stab` en el Examen 2 o `falla` en el Examen 3). El algoritmo solo busca estructura.

**Los datos (Seeds):** 210 granos de trigo de tres variedades (Kama, Rosa, Canadian; 70 de cada una), con 7 medidas geométricas: área, perímetro, compacidad, largo, ancho, asimetría y largo del surco.

**Regla importante:** la `variedad` es la respuesta real, pero **no se usa** para preparar los datos, elegir parámetros ni ajustar modelos. Solo se usa al final (validación externa) para comprobar si los grupos que encontró el algoritmo coinciden con las variedades. Si se usara antes, esa comprobación no valdría.

**Los cinco métodos a comparar:** k-medias, jerárquico aglomerativo, mezclas gaussianas (GMM), DBSCAN y HDBSCAN.

## 1. Paso 1: explorar los datos

| Término | Qué es | Para qué sirve |
|---|---|---|
| **Media y desviación estándar** | La media es el valor típico; la desviación dice cuánto se alejan los valores de ella. | Ver el tamaño y la dispersión de cada medida. |
| **Cuartiles** | Valores que dejan el 25 %, 50 % y 75 % de los datos por debajo (el 50 % es la mediana). | Ver cómo se reparten los datos y notar valores raros. |
| **Histograma** | Barras que cuentan cuántos granos caen en cada rango. | Ver la forma de cada variable. Dos picos (bimodal) sugieren que se mezclan dos grupos. |
| **Correlación** | Número de -1 a 1: si dos variables suben y bajan juntas (1), no se relacionan (0) o una sube y la otra baja (-1). | Detectar variables que dicen casi lo mismo. |
| **Dispersión por pares** | Una nube de puntos por cada par de variables. | Ver a ojo zonas separadas y qué forma tiene la relación. |
| **Variable derivada** | Una variable que se calcula con otras. | La compacidad sale de C = 4πA/P², así que no es información totalmente nueva; aun así resume la **forma** y no el tamaño. |

**Qué se encontró**
- Área, perímetro, largo y ancho miden en el fondo el **tamaño** del grano (correlaciones de 0.95 a 0.99).
- La asimetría casi no se relaciona con las demás.
- El largo del surco es **bimodal** y en sus pares se ven dos nubes separadas, aunque las nubes se tocan en el centro.
- Los dos primeros componentes principales explican ≈ 89 % de la información.

## 2. Paso 2: escalar

**Distancia:** casi todos los algoritmos deciden "qué tan parecidos son dos granos" calculando la **distancia** entre ellos, como la distancia en línea recta entre dos puntos, pero con 7 coordenadas.

**El problema:** el área va de 10 a 21 y la compacidad de 0.81 a 0.92. Una diferencia de "2 unidades" es enorme para la compacidad y normal para el área. Como la distancia suma diferencias, **las variables con números grandes mandan solo por su unidad**. Sin escalar, el área, la asimetría y el perímetro aportan ≈ 96 % de la distancia y la compacidad ≈ 0 %.

**Estandarizar (`StandardScaler`):** a cada variable se le resta su media y se divide entre su desviación, así que queda con media 0 y desviación 1 y todas pesan igual.

**Qué se usó para comprobar el efecto**

| Término | Qué es |
|---|---|
| **k-medias** | Elige k puntos centrales (centroides), asigna cada grano al más cercano y repite hasta estabilizarse. Hay que decirle cuántos grupos (k) quieres. |
| **Ward (jerárquico)** | Empieza con cada grano como un grupo y junta los dos grupos más parecidos, uno a uno, hasta formar un árbol. Después se corta donde se quiera. |
| **Silueta** | Para cada grano mide qué tan cerca está de su propio grupo frente al grupo vecino. Va de -1 a 1; cerca de 1 es un grupo bien definido y cerca de 0 es un grupo que se traslapa. |
| **ARI** | Compara dos formas de agrupar y dice cuánto coinciden: 1 es idénticas y 0 es como el azar. |
| **PCA** | Como no se pueden dibujar 7 dimensiones, busca las dos direcciones que guardan más información y proyecta ahí los datos para verlos en una gráfica de 2 ejes. Solo sirve para **mirar**: el agrupamiento no se hace en ese plano. |

**Resultado:** al escalar, la silueta mejora un poco (k-medias 0.383 → 0.401, Ward 0.366 → 0.393) y los grupos quedan más parejos. El ARI entre la agrupación sin escalar y la escalada es ≈ 0.80 (k-medias) y ≈ 0.68 (Ward): cambia, pero no del todo. **Decisión:** trabajar con datos estandarizados.

## 3. Paso 3: número de grupos

Es el problema central del agrupamiento: **nadie dice cuántos grupos hay**. Se prueban varios valores de k y se miden con criterios:

- **Método del codo:** la inercia (qué tan juntos están los granos dentro de su grupo) siempre baja al subir k; se busca el "codo" donde deja de mejorar mucho.
- **Silueta:** se elige el k donde es más alta.
- **Davies-Bouldin:** mide qué tan parecidos son los grupos entre sí. Menor es mejor.
- **Calinski-Harabasz:** compara la separación entre grupos con la dispersión dentro de cada uno. Mayor es mejor.
- **BIC de GMM:** GMM ajusta una mezcla de campanas; el BIC premia el buen ajuste y castiga la complejidad. Menor es mejor.
- **Dendrograma:** el árbol de Ward; los saltos largos indican dónde cortar.

Los criterios no siempre coinciden; hay que discutirlo y justificar la elección de k.

**Resultados (k de 2 a 8, datos estandarizados)**

| Criterio | k que indica |
|---|---|
| Codo | 3 (la inercia cae ≈ 228 al pasar de 2 a 3 y después solo ≈ 59, 45...) |
| Silueta | 2 (0.47; con k=3 es 0.40) |
| Davies-Bouldin | 2 (0.80; con k=3 es 0.93) |
| Calinski-Harabasz | 2 (256), con k=3 casi igual (250) |
| BIC de GMM (covarianza completa) | 4 (-104), con k=3 en -70 |
| Dendrograma (Ward) | 2 o 3 (dos saltos grandes al final) |

**Por qué no coinciden:** la silueta y Davies-Bouldin premian grupos muy separados. Si dos grupos vecinos se tocan, unirlos hace que lo que queda se vea más limpio, y por eso prefieren k = 2. El BIC tolera más complejidad, y por eso llega a 4.

**Decisión: k = 3**, como compromiso: el codo es nítido en 3, los índices que prefieren 2 pierden poco con 3, el BIC mejora mucho de 2 a 3 y el dendrograma tiene un segundo salto que justifica un grupo más. Más adelante se prueba también con k = 2 y k = 4 para ver cuánto depende el resultado de esta elección.

**Términos nuevos**
- **Inercia:** suma de las distancias al cuadrado entre cada grano y el centro de su grupo. Menor es más compacto, pero siempre baja al subir k.
- **BIC:** mide qué tan bien ajusta un modelo, pero castiga que sea complicado. Se usa para no elegir un modelo con demasiados grupos.
- **Dendrograma:** el árbol del jerárquico. La altura de cada unión es qué tan distintos eran los grupos que se juntaron; un salto grande significa que se unieron grupos muy diferentes.

## 4. Paso 4: aplicar los cinco métodos (con k = 3)

| Método | Idea | Supuesto / qué necesita | Parámetros que se eligieron |
|---|---|---|---|
| **k-medias** | Coloca k centros y asigna cada grano al más cercano; repite hasta estabilizarse. | Grupos compactos, redondos y de tamaño parecido. Hay que dar k. | k = 3; `n_init=20` (20 intentos con centros iniciales distintos, para no quedarse con un mal resultado). |
| **Jerárquico aglomerativo** | Empieza con cada grano como grupo y va uniendo los más parecidos. Se obtiene un árbol (dendrograma) y se corta donde se quiera. | Depende del **enlace** (cómo se mide la distancia entre grupos). | Ward, completo, promedio y simple, cortando en 3 grupos. |
| **GMM** (mezclas gaussianas) | Supone que cada grupo es una "campana" en 7 dimensiones y calcula la probabilidad de que cada grano venga de cada campana. | Grupos con forma de elipse. Hay que elegir la **forma** (covarianza). | `full`, `tied`, `diag`, `spherical`; el BIC eligió `full`. |
| **DBSCAN** | Los grupos son zonas **densas** de puntos; lo que queda en zonas poco densas es **ruido**. | Zonas densas separadas por huecos. Dos parámetros: `eps` (radio) y `min_samples` (vecinos mínimos). | `min_samples=5`; `eps` con la gráfica de k-distancia. |
| **HDBSCAN** | Como DBSCAN pero revisa muchas escalas de densidad a la vez y se queda con los grupos más estables. | Zonas densas. Parámetro: `min_cluster_size`. | 5. |

**Los cuatro enlaces**
- **Ward:** une los grupos que menos aumentan la dispersión interna. Da grupos compactos y parejos.
- **Completo:** mide por los dos puntos más lejanos de cada grupo.
- **Promedio:** promedia todas las distancias entre pares.
- **Simple:** mide por los dos puntos más cercanos. Si los grupos se tocan, **encadena** puntos y forma un grupo gigante.

**Los cuatro tipos de covarianza (la forma de las campanas)**
- `spherical`: esferas. `diag`: elipses alineadas con los ejes. `tied`: elipses con la misma forma y orientación para todos los grupos. `full`: cada grupo con su propia forma.
- Más flexible = más parámetros = más riesgo de ajustar ruido, sobre todo con pocos datos (aquí solo 210).

**Cómo se eligió `eps` en DBSCAN:** se calcula, para cada punto, la distancia a su 5.º vecino más cercano y se ordenan. El "codo" de la curva separa puntos en zonas densas de puntos aislados. Resultado: `eps = 1.10` da **un solo grupo**, y con 0.8 salen tres grupos pero con 28 % de ruido. Conclusión: los grupos de Seeds **se tocan**, no hay huecos, y DBSCAN no está hecho para eso.

**Ruido:** puntos que DBSCAN o HDBSCAN no asignan a ningún grupo (etiqueta -1).

## 5. Paso 5: validación interna y estabilidad

**Validación interna:** juzgar los grupos usando solo los datos, sin la respuesta real.

| Índice | Mide | Mejor |
|---|---|---|
| Silueta | Qué tan cerca está cada punto de su grupo frente al vecino. | Mayor |
| Davies-Bouldin | Cuánto se parecen los grupos entre sí. | Menor |
| Calinski-Harabasz | Separación entre grupos frente a dispersión dentro de ellos. | Mayor |

**Ruido en los índices:** estos índices necesitan que todos los puntos tengan grupo, así que se calculan sin los puntos de ruido. Eso favorece a DBSCAN y HDBSCAN (descartan justo los puntos difíciles), por eso hay que leerlos junto con su % de ruido.

**Ojo con un solo índice:** el enlace simple tiene un Davies-Bouldin "bueno" (0.902) pero su silueta es -0.006 y sus grupos son de 3, 1 y 206 granos. Se leen varios índices a la vez y se miran los tamaños.

**Estabilidad por remuestreo:** se repite 50 veces: tomar el 80 % de los granos al azar, agrupar y comparar con la agrupación de referencia (ARI). Si el método da casi lo mismo cada vez, es estable.

| Método | ARI medio |
|---|---|
| k-medias | 0.911 |
| GMM full | 0.902 |
| GMM tied | 0.856 |
| Ward | 0.761 |
| Enlace completo | 0.754 |
| DBSCAN (eps=1.1) | 0.741 |
| Enlace simple | 0.684 |
| DBSCAN (eps=0.8) | 0.609 |
| HDBSCAN | 0.587 |
| Enlace promedio | 0.563 |

## 6. Paso 6: validación externa

**Validación externa:** comparar los grupos con la respuesta real (la variedad), que solo se usa aquí.

- **ARI:** coincidencia con la variedad corregida por el azar (1 es perfecta, 0 es azar).
- **NMI:** cuánta información sobre la variedad da conocer el grupo (0 a 1).
- **Tabla de contingencia:** filas = variedad real, columnas = grupo encontrado. Lo ideal es que cada fila tenga casi todos sus granos en una sola columna.

| Método | ARI | NMI |
|---|---|---|
| **GMM tied** | **0.890** | **0.857** |
| Ward | 0.797 | 0.750 |
| k-medias | 0.773 | 0.728 |
| GMM full | 0.723 | 0.725 |
| Enlace completo | 0.686 | 0.701 |
| Enlace promedio | 0.686 | 0.649 |
| DBSCAN (eps=0.8) | 0.273 | 0.403 |
| HDBSCAN | 0.210 | 0.351 |
| Enlace simple | 0.000 | 0.020 |
| DBSCAN (eps=1.1) | -0.001 | 0.003 |

La contingencia de GMM tied muestra 8 granos mal agrupados de 210: Rosa queda perfecta y los errores son entre Kama y Canadian.

**Interno vs externo: ¿por qué no coinciden?**
- La silueta, Davies-Bouldin y Calinski-Harabasz premian grupos compactos y separados, y favorecen a **k-medias**.
- El BIC prefiere **GMM full**.
- El ARI y NMI prefieren **GMM tied**.
- k-medias optimiza grupos esféricos, que es lo que miden esos índices, pero los grupos reales son alargados. `full` tiene 171 parámetros para 210 puntos y sobreajusta las formas. `tied` impone una forma común, que es lo que mejor se parece a la realidad.
- DBSCAN y HDBSCAN se ven bien en los índices internos solo porque descartan el ruido.

**Sensibilidad a k (sección 6.1):** la silueta siempre baja al subir k (k-medias: 0.466, 0.401 y 0.328 para k = 2, 3 y 4), pero el acuerdo con las variedades es máximo en k = 3. La silueta por sí sola habría dicho k = 2.

## 7. Paso 7: interpretar los grupos (GMM tied, ordenados por área)

- **Grupo 0 (69 granos): pequeños, menos redondeados y más asimétricos.** Área 11.8, compacidad 0.848, asimetría 4.74.
- **Grupo 1 (70 granos): medianos, redondeados, simétricos, surco corto.** Área 14.3, compacidad 0.881, asimetría 2.76, surco 5.08.
- **Grupo 2 (71 granos): grandes, largos y anchos, surco largo.** Área 18.3, surco 6.02.

**Qué variables separan más:** las de tamaño (área, perímetro, ancho, largo del surco, largo), con η² entre 0.77 y 0.85. La compacidad (0.47) y la asimetría (0.29) separan menos en general, pero son las que distinguen el grupo 0 del 1, que tienen tamaños parecidos.

**η² (eta cuadrado):** qué fracción de la variación de una variable se explica por el grupo. Cerca de 1 es que el grupo casi determina el valor.

Al compararlos con la sección 6: grupo 0 = Canadian, grupo 1 = Kama, grupo 2 = Rosa.

## 8. Paso 8: conclusiones

- **Recomendado: GMM con covarianza `tied` y k = 3.** Mejor coincidencia con la variedad (ARI 0.890), índices internos casi tan buenos como k-medias, sin ruido, estable (0.856) y con grupos del mismo tamaño.
- **Salvedad:** con solo los índices internos y la estabilidad se habría elegido **k-medias**, y el BIC prefería `full`. `tied` se apoya en la validación externa, que en un problema real no existiría.
- **Por qué rinde cada método:** k-medias supone grupos esféricos; Ward favorece grupos compactos y parejos; el enlace simple encadena y falla; GMM `tied` supone elipses de igual forma; DBSCAN y HDBSCAN necesitan zonas densas separadas por huecos, y aquí los grupos se tocan.
- **Limitaciones:** solo 210 granos; k = 3 se eligió por compromiso; el ruido se trata como un grupo en la validación externa; con más tiempo se probaría OPTICS, agrupamiento espectral y otras transformaciones de las variables.

## 9. Glosario rápido

- **No supervisado:** aprendizaje sin una respuesta conocida que predecir.
- **Distancia:** medida de qué tan parecidos son dos datos.
- **Centroide:** punto central de un grupo.
- **Estandarizar:** dejar las variables con media 0 y desviación 1.
- **Silueta:** qué tan bien definido está cada grupo.
- **ARI / NMI:** coincidencia entre dos agrupaciones.
- **PCA:** reducir a pocos ejes para poder visualizar.
- **Bimodal:** con dos picos.
- **Inercia:** suma de distancias al cuadrado de cada punto a su centroide.
- **BIC:** ajuste de un modelo penalizando su complejidad (menor es mejor).
- **Covarianza:** forma y orientación de una "campana" gaussiana.
- **Ruido:** puntos que no pertenecen a ningún grupo.
- **Enlace:** forma de medir la distancia entre dos grupos.
- **Dendrograma:** árbol de uniones del jerárquico.
- **Encadenamiento:** el enlace simple une puntos de uno en uno y forma un grupo enorme.
- **Estabilidad:** que el resultado casi no cambie al quitar datos.
