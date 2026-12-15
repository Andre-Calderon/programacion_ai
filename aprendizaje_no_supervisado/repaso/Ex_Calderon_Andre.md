# Examen final — Aprendizaje No Supervisado

**Calderón, Andre** · Maestría en Inteligencia Artificial, FMAT · 14 de diciembre de 2026

---

## Parte I. Verdadero o falso

**1. Falso.** Aunque no haya etiquetas, el resultado depende de decisiones mías: la escala de las variables, la distancia, el algoritmo, el número de grupos y los hiperparámetros. Con otras decisiones salen otras particiones igual de "válidas" [[13](#ref-13), [14](#ref-14), [15](#ref-15)].

**2. Verdadero.** La distancia coseno es $1-\dfrac{x\cdot y}{\|x\|\|y\|}$. Si $x\to cx$ con $c>0$, la constante sale del numerador y del denominador y se cancela, así que solo importa la dirección [[13](#ref-13)].

**3. Falso.** Cada paso de Lloyd no aumenta la inercia y esta está acotada por abajo, así que el algoritmo **converge**, pero a un **mínimo local** que depende de la inicialización. Por eso se usa k-means++ y varios reinicios [[1](#ref-1), [13](#ref-13), [17](#ref-17)].

**4. Verdadero.** Si las covarianzas son $\sigma^2 I$ iguales, las responsabilidades del paso E se vuelven $0/1$ cuando $\sigma^2\to0$: cada punto va al centro más cercano. El paso M queda como el promedio de los puntos asignados, que es k-medias [[14](#ref-14), [15](#ref-15)].

**5. Verdadero.** Ward une los dos grupos $A$ y $B$ que minimizan $\Delta(A,B)=\frac{n_An_B}{n_A+n_B}\|\bar x_A-\bar x_B\|^2$, que es el aumento de la suma de cuadrados dentro de los grupos [[2](#ref-2), [13](#ref-13)].

**6. Falso.** DBSCAN sí encuentra formas arbitrarias, pero usa un solo $\varepsilon$ y un solo `min_samples`, es decir, **una sola densidad**. Si los grupos tienen densidades muy distintas, un $\varepsilon$ pequeño deja los grupos dispersos como ruido y uno grande junta los densos [[3](#ref-3), [7](#ref-7)].

**7. Verdadero.** Se toman los eigenvectores del laplaciano asociados a los $k$ eigenvalores más pequeños (el eigenvalor 0 corresponde a las componentes conexas) y con ellos se forma la nueva representación donde se corre k-medias.

**8. Verdadero.** El ARI está corregido por azar: vale 1 con acuerdo perfecto y su valor esperado es 0 con asignaciones aleatorias. Cerca de 0 significa que no es mejor que el azar (incluso puede ser negativo).

**9. Falso.** La PCA no es invariante a la escala. Sin estandarizar se diagonaliza la covarianza y las variables de mayor varianza dominan; estandarizadas, se diagonaliza la correlación, y los eigenvectores en general cambian [[13](#ref-13)].

**10. Falso.** Con el truco del kernel solo se calcula la matriz $K_{ij}=k(x_i,x_j)$. Las proyecciones salen de los eigenvectores de $K$ centrada, sin calcular $\phi(x)$, que puede tener dimensión infinita.

**11. Verdadero.** Con distancias euclidianas, la matriz de Gram doblemente centrada $B=-\tfrac12 J D^{(2)} J$ es $X_cX_c^\top$. Su eigendescomposición da las coordenadas $U\Lambda^{1/2}$, que son los puntajes de la PCA, salvo rotaciones y reflexiones [[13](#ref-13)].

**12. Falso.** ICA solo es identificable si **a lo más una** fuente es gaussiana. Una gaussiana es invariante a rotaciones, así que con dos o más no se puede distinguir la mezcla de su versión rotada [[16](#ref-16)].

---

## Parte II. Respuesta breve

**1. Maldición de la dimensionalidad.** Es el conjunto de problemas que aparecen cuando $d$ crece: el volumen del espacio crece exponencialmente y con $n$ fijo los datos quedan muy dispersos. Dos consecuencias para agrupar: **(1)** las distancias se concentran, es decir, el contraste entre el vecino más cercano y el más lejano tiende a 0 y la distancia euclidiana deja de distinguir "cerca" de "lejos"; eso daña a k-medias, al jerárquico y a DBSCAN. **(2)** Hay muchas variables irrelevantes o redundantes que meten ruido en la distancia, y los métodos basados en densidad (DBSCAN) no encuentran vecindades con suficientes puntos. Por eso conviene estandarizar, quitar variables y reducir dimensión (PCA) antes de agrupar [[13](#ref-13), [14](#ref-14), [15](#ref-15)].

**2. k-medias y k-means++.** La función objetivo es la inercia
$$J(C,\mu)=\sum_{i=1}^{n}\|x_i-\mu_{c(i)}\|^2=\sum_{k=1}^{K}\sum_{x_i\in C_k}\|x_i-\mu_k\|^2.$$
El paso de **asignación** manda cada punto a su centro más cercano: con los centros fijos, esto minimiza $J$ punto por punto, así que no puede aumentar. El paso de **actualización** pone cada centro en la media de su grupo: con las asignaciones fijas, la media es el $\mu_k$ que minimiza la suma de cuadrados, así que tampoco aumenta. Como $J\ge0$ y hay un número finito de particiones, el algoritmo converge, pero a un mínimo local. **k-means++** elige el primer centro al azar y cada centro siguiente con probabilidad proporcional a $D(x)^2$ (distancia al centro más cercano ya elegido), lo que dispersa los centros iniciales y garantiza una solución $O(\log K)$-competitiva en esperanza [[17](#ref-17)].

**3. Enlaces.** Distancia entre grupos $A$ y $B$: **simple**, $\min_{a\in A,b\in B}d(a,b)$; **completo**, $\max_{a,b}d(a,b)$; **promedio**, $\frac1{|A||B|}\sum_{a,b}d(a,b)$. El **simple** liga con un solo par cercano, así que sigue "cadenas" y detecta formas alargadas o no convexas, pero es sensible al ruido (efecto de encadenamiento). El **completo** exige que todo el grupo esté cerca, por lo que favorece grupos **compactos y de diámetro parecido**, y es sensible a atípicos. El **promedio** es un punto medio: favorece grupos más o menos compactos, con menos sensibilidad al ruido que los otros dos [[2](#ref-2), [13](#ref-13)].

**4. EM para mezcla de gaussianas.** El modelo es $p(x)=\sum_k\pi_k\,\mathcal N(x\mid\mu_k,\Sigma_k)$. **Paso E:** con los parámetros actuales se calcula la responsabilidad $\gamma_{ik}=\dfrac{\pi_k\mathcal N(x_i\mid\mu_k,\Sigma_k)}{\sum_j\pi_j\mathcal N(x_i\mid\mu_j,\Sigma_j)}$, la probabilidad de que $x_i$ venga del componente $k$. **Paso M:** se actualiza con esas responsabilidades como pesos: $N_k=\sum_i\gamma_{ik}$, $\mu_k=\frac1{N_k}\sum_i\gamma_{ik}x_i$, $\Sigma_k=\frac1{N_k}\sum_i\gamma_{ik}(x_i-\mu_k)(x_i-\mu_k)^\top$ y $\pi_k=N_k/n$. Cada iteración no disminuye la verosimilitud. Una **asignación suave** reparte cada punto entre los componentes con probabilidades $\gamma_{ik}\in[0,1]$ que suman 1; k-medias hace una asignación **dura** (0 o 1) y además supone grupos esféricos del mismo tamaño [[6](#ref-6), [14](#ref-14), [15](#ref-15)].

**5. Tipos de covarianza y selección.** Con $K$ componentes y $d$ variables, los parámetros de covarianza son: **full**, $K\,d(d+1)/2$ (cada componente con su matriz completa); **tied**, $d(d+1)/2$ (una matriz compartida); **diag**, $K\,d$ (ejes alineados con las variables); **spherical**, $K$ (una varianza por componente). A esto se suman $Kd$ de medias y $K-1$ de pesos. Total $p$. Se ajusta cada combinación (tipo, $K$) y se calcula $\text{BIC}=-2\ln\hat L+p\ln n$ o $\text{AIC}=-2\ln\hat L+2p$, y se elige la de **menor** valor. Ambos premian el ajuste y penalizan la complejidad; BIC penaliza más cuando $n$ es grande, así que tiende a modelos más sencillos [[14](#ref-14), [15](#ref-15)].

**6. DBSCAN.** Un punto es **núcleo** si en su vecindad de radio $\varepsilon$ hay al menos `min_samples` puntos (contándose él). Un punto **frontera** no es núcleo pero está en la vecindad de uno. El **ruido** no es ninguno de los dos. Los grupos son las componentes de núcleos conectados por densidad más sus fronteras. $\varepsilon$ fija la escala de la vecindad (muy chico: casi todo es ruido; muy grande: todo se junta) y `min_samples` el umbral de densidad (mayor valor, más ruido y grupos más robustos). La limitación es que **una sola densidad global** no sirve cuando los grupos tienen densidades distintas. **HDBSCAN** construye la jerarquía para todos los valores de $\varepsilon$ y se queda con los grupos más estables, así que maneja densidades variables y casi no necesita $\varepsilon$ [[3](#ref-3), [7](#ref-7)].

**7. Agrupamiento espectral.** Se construye un grafo de similitud con pesos $W_{ij}$ (por ejemplo, kernel gaussiano o $k$ vecinos) y su laplaciano $L=D-W$ (o el normalizado). Se calculan los $k$ eigenvectores con los eigenvalores más pequeños, se arma la matriz $n\times k$ con ellos como columnas y se corre k-medias sobre sus filas. La idea es que relajar el problema de corte mínimo normalizado lleva a estos eigenvectores. Separa grupos **no convexos** porque lo que cuenta es la **conectividad** del grafo (puntos conectados por cadenas de vecinos quedan juntos) y no la cercanía al centroide; en la nueva representación esos grupos pasan a ser nubes compactas que k-medias sí puede separar [[8](#ref-8)].

**8. Silueta y validación.** Para la observación $i$, $a(i)$ es la distancia media a los demás puntos de su grupo y $b(i)$ la menor distancia media a los puntos de otro grupo; $s(i)=\dfrac{b(i)-a(i)}{\max\{a(i),b(i)\}}\in[-1,1]$. Cerca de 1, bien asignado; cerca de 0, en la frontera; **negativo** significa $b<a$: el punto está en promedio más cerca de otro grupo, así que probablemente está **mal asignado**. Los **índices internos** usan solo los datos y la partición (silueta, Calinski-Harabasz, Davies-Bouldin); los **externos** comparan con una partición de referencia (ARI, NMI). La **estabilidad por remuestreo** repite el agrupamiento en submuestras o bootstrap y compara las particiones (por ejemplo, con ARI): si la estructura persiste, es menos probable que sea un artefacto del muestreo o de la inicialización [[9](#ref-9)].

**9. SVD y PCA.** Si $X_c=U\Sigma V^\top$ es la matriz centrada, entonces $S=\frac1{n-1}X_c^\top X_c=V\frac{\Sigma^2}{n-1}V^\top$. Es decir, las columnas de $V$ son los eigenvectores de la covarianza (direcciones principales), los eigenvalores son $\lambda_j=\sigma_j^2/(n-1)$ y los puntajes son $X_cV=U\Sigma$. La SVD se prefiere porque **no forma $X_c^\top X_c$**, que eleva al cuadrado el número de condición y pierde precisión en los valores pequeños; además funciona bien cuando $d>n$ y existen versiones truncadas y aleatorizadas más rápidas [[13](#ref-13)].

**10. PCA probabilístico y análisis factorial.** Ambos son modelos de variable latente: $x=Wz+\mu+\varepsilon$, con $z\sim\mathcal N(0,I_q)$. En **PCA probabilístico**, $\varepsilon\sim\mathcal N(0,\sigma^2I)$ (ruido **isotrópico**, misma varianza en todas las direcciones) y $\text{Cov}(x)=WW^\top+\sigma^2I$. En **análisis factorial**, $\varepsilon\sim\mathcal N(0,\Psi)$ con $\Psi$ **diagonal** (ruido con varianza distinta por variable) y $\text{Cov}(x)=WW^\top+\Psi$. En PPCA, $\hat\sigma^2$ es el promedio de los eigenvalores descartados y cuando $\sigma^2\to0$ se recupera la PCA clásica. Ventajas de la formulación probabilística: tiene **verosimilitud**, lo que permite comparar modelos (AIC/BIC) y elegir $q$; se puede ajustar con EM con **datos faltantes**; es un modelo generativo (se pueden simular datos); y se puede extender a mezclas o a priors [[12](#ref-12), [14](#ref-14), [15](#ref-15)].

---

## Parte III. Desarrollo

### 1. Análisis de componentes principales

**(a) Máxima varianza.** Con los datos centrados y covarianza $S=\frac1{n}\sum_i x_ix_i^\top$ (simétrica y semidefinida positiva), la varianza de la proyección sobre $w$ es $\frac1n\sum_i(w^\top x_i)^2=w^\top Sw$. El problema es
$$\max_{w}\; w^\top Sw\quad\text{sujeto a}\quad w^\top w=1.$$
El lagrangiano es $\mathcal L(w,\lambda)=w^\top Sw-\lambda(w^\top w-1)$. Derivando e igualando a cero, $\nabla_w\mathcal L=2Sw-2\lambda w=0$, es decir, $Sw=\lambda w$: $w$ es un **eigenvector** de $S$. Al sustituir, $w^\top Sw=\lambda\,w^\top w=\lambda$, o sea que la varianza proyectada **es el eigenvalor**. Para maximizarla hay que elegir el eigenvector del **eigenvalor más grande** $\lambda_1$; los demás eigenvectores dan menos varianza (son puntos críticos que no son máximos). Las siguientes componentes se obtienen igual, agregando la restricción de ortogonalidad con las anteriores, y dan los eigenvectores de $\lambda_2\ge\lambda_3\ge\cdots$ [[4](#ref-4), [13](#ref-13)].

**(b) Equivalencia con el error de reconstrucción.** Sea $W_q$ con columnas ortonormales y $\hat x=W_qW_q^\top x$ la reconstrucción. Como $\hat x$ y $x-\hat x$ son ortogonales, por Pitágoras $\|x\|^2=\|W_q^\top x\|^2+\|x-\hat x\|^2$. Promediando sobre los datos: $\operatorname{tr}(S)=\underbrace{\text{varianza proyectada}}_{\text{retenida}}+\underbrace{\text{error medio de reconstrucción}}_{\text{perdido}}$. Como la varianza total $\operatorname{tr}(S)$ **no depende de $W_q$**, subir un término baja el otro: maximizar la varianza proyectada es minimizar el error. El error mínimo es la suma de los eigenvalores descartados, $\sum_{j>q}\lambda_j$ [[13](#ref-13)].

**(c) Número de componentes y estandarización.** **Criterio 1, varianza explicada acumulada:** se toma el menor $q$ con $\sum_{j\le q}\lambda_j/\sum_j\lambda_j$ por encima de un umbral (por ejemplo, 90 a 95 %). *Limitación:* el umbral es arbitrario y mucha varianza puede ser ruido, o venir solo de una variable con escala grande. **Criterio 2, gráfico de sedimentación (codo):** se busca dónde los eigenvalores dejan de caer rápido. *Limitación:* es subjetivo y a veces no hay codo claro. (Otros: regla de Kaiser, análisis paralelo, validación cruzada.) **Estandarizar** conviene cuando las variables tienen **unidades o escalas distintas**, porque si no la de mayor varianza domina las primeras componentes sin que eso implique más información; con estandarizar se trabaja con la matriz de correlación. Si todas están en las mismas unidades y las diferencias de varianza son informativas, se puede dejar sin estandarizar [[4](#ref-4), [13](#ref-13)].

### 2. Métodos no lineales

**(a) Qué conserva cada método.**
- **PCA con kernel:** conserva la **varianza en un espacio de características** $\phi(x)$ de dimensión alta, donde estructuras no lineales pueden volverse lineales. Se hace PCA lineal en ese espacio sin calcular $\phi$: se centra la matriz de kernel, $\tilde K=HKH$, se toman sus eigenvectores $\alpha_k$ (normalizados con $\lambda_k$) y la proyección de $x$ es $\sum_i\alpha_{ki}\,k(x_i,x)$ [[11](#ref-11)].
- **Isomap:** conserva las **distancias geodésicas** a lo largo de la variedad. Construye un grafo de $k$ vecinos (o de radio $\varepsilon$), aproxima la distancia geodésica con los **caminos más cortos** en el grafo (Dijkstra/Floyd) y aplica **MDS clásico** a esa matriz de distancias [[10](#ref-10)].
- **t-SNE:** conserva las **vecindades locales**. En alta dimensión define probabilidades de vecindad $p_{j|i}\propto\exp(-\|x_i-x_j\|^2/2\sigma_i^2)$ (simetrizadas a $p_{ij}$), en baja dimensión usa una **t de Student** con 1 grado de libertad, $q_{ij}\propto(1+\|y_i-y_j\|^2)^{-1}$, y mueve los puntos $y_i$ por descenso de gradiente para minimizar $\text{KL}(P\|Q)$ [[5](#ref-5)].

**(b) Perplejidad.** Es $\text{Perp}(P_i)=2^{H(P_i)}$ y se interpreta como el **número efectivo de vecinos** de cada punto; determina el $\sigma_i$ de cada uno. Con valores **bajos** (5 a 10) se resalta la estructura muy local y pueden aparecer muchos grupos pequeños o fragmentados; con valores **altos** (30 a 50 o más) entra más estructura global y los grupos pequeños pueden mezclarse. Por eso hay que probar varios valores [[5](#ref-5)].

**(c) Interpretación y puntos nuevos.** **Tamaños y distancias:** $\sigma_i$ se adapta a la densidad local, así que las zonas densas se "expanden" y las dispersas se "comprimen", y el tamaño de un grupo en la proyección no refleja su tamaño real. La cola pesada de la t repele los puntos no vecinos, y como $\text{KL}(P\|Q)$ casi no penaliza que puntos lejanos queden cerca en el mapa, la **distancia entre grupos** y su posición relativa no tienen significado y cambian con la inicialización y la perplejidad. **Puntos nuevos:** t-SNE no aprende una función $f(x)\to y$; solo optimiza las posiciones de **los puntos de ese conjunto**, con un problema no convexo y estocástico. Para proyectar una observación nueva habría que volver a correr todo, y el mapa cambiaría. Por eso no sirve como paso previo reutilizable (a diferencia de la PCA, que sí tiene una proyección explícita).

### 3. Elegir y validar un agrupamiento

**(a) Preparación.** **(1)** **Estandarizar** (z-score), porque las variables están en escalas distintas y las distancias euclidianas quedarían dominadas por las de mayor escala. **(2)** Revisar **faltantes, duplicados y atípicos**, que distorsionan a k-medias y a los enlaces; decidir si se quitan, se imputan o se dejan (HDBSCAN los tolera). **(3)** Revisar variables **muy correlacionadas o derivadas**: si cuatro variables miden lo mismo, ese aspecto pesa cuatro veces; puedo quitar algunas o usar PCA. **(4)** Transformar variables muy sesgadas (por ejemplo, log) si afectan la distancia. **(5)** Explorar con histogramas, dispersión por pares y una proyección (PCA) para tener una idea de la estructura. Todo esto sin usar etiquetas, porque no las hay [[13](#ref-13), [14](#ref-14), [15](#ref-15)].

**(b) Comparación y qué observar.**

| | **k-medias** | **Mezcla de gaussianas** | **HDBSCAN** |
|---|---|---|---|
| Forma de los grupos | Convexos, esféricos, de tamaño parecido | Elipsoides (según el tipo de covarianza), tamaños y orientaciones distintos | Arbitraria, con densidades variables |
| Puntos que no pertenecen a ningún grupo | No hay: todos se asignan (y los atípicos jalan los centros) | Todos se asignan, aunque con probabilidad baja; no hay ruido explícito | Los etiqueta como **ruido** (−1) |
| Asignación | Dura | Suave | Dura (con ruido) |

Preferiría **k-medias** si en las proyecciones y los histogramas veo nubes compactas y redondas, de tamaño parecido, sin atípicos. Preferiría una **mezcla gaussiana** si los grupos parecen elípticos, correlacionados, con tamaños distintos o traslapados, y si me sirve tener probabilidades (y elegir con BIC). Preferiría **HDBSCAN** si veo formas no convexas (alargadas, curvas), densidades distintas, o puntos dispersos que claramente no pertenecen a ningún grupo; también si no tengo una buena idea de $k$ [[3](#ref-3), [7](#ref-7), [14](#ref-14), [15](#ref-15)].

**(c) Validación sin etiquetas y sus límites.** Validaría con: **(1)** índices **internos** (silueta, Calinski-Harabasz, Davies-Bouldin; BIC en la mezcla) para comparar $k$ y algoritmos; **(2)** **estabilidad** por remuestreo y por cambio de semilla, comparando particiones con ARI; **(3)** **sensibilidad** a la escala, a la distancia y a los hiperparámetros; **(4)** **interpretación**: perfilar cada grupo en las variables originales y ver si tiene sentido en el dominio; y **(5)** inspección visual en una proyección (con cuidado en t-SNE). Ningún índice interno garantiza que los grupos sean "los verdaderos" porque cada uno **codifica su propia definición de un buen grupo** (compactos y separados, por ejemplo) y favorece los algoritmos que optimizan algo parecido; no hay una verdad contra la cual comparar; los mismos datos pueden tener varias particiones válidas a distintas escalas o con distintos criterios; y los algoritmos entregan una partición aun cuando no haya estructura real (k-medias en datos uniformes da silueta positiva). Un índice dice qué tan bien se cumple un criterio, no si ese criterio es el correcto.

---

## Referencias

**Videos usados para repasar**

- <a id="ref-1"></a>[1] StatQuest with Josh Starmer, "StatQuest: K-means clustering", YouTube. <https://www.youtube.com/watch?v=4b5d3muPQmA>
- <a id="ref-2"></a>[2] StatQuest with Josh Starmer, "StatQuest: Hierarchical Clustering", YouTube. <https://www.youtube.com/watch?v=7xHsRkOdVwo>
- <a id="ref-3"></a>[3] StatQuest with Josh Starmer, "Clustering with DBSCAN, Clearly Explained!!!", YouTube. <https://www.youtube.com/watch?v=RDZUdRSDOok>
- <a id="ref-4"></a>[4] StatQuest with Josh Starmer, "StatQuest: Principal Component Analysis (PCA), Step-by-Step", YouTube. <https://www.youtube.com/watch?v=FgakZw6K1QQ>
- <a id="ref-5"></a>[5] StatQuest with Josh Starmer, "StatQuest: t-SNE, Clearly Explained", YouTube. <https://www.youtube.com/watch?v=NEaUSP4YerM>
- <a id="ref-6"></a>[6] "Gaussian Mixture Models (GMM) & EM Algorithm Explained Visually", YouTube. <https://www.youtube.com/watch?v=46PE5cCnIK8>
- <a id="ref-7"></a>[7] "HDBSCAN vs DBSCAN in Python: Cluster Variable-Density Data", YouTube. <https://www.youtube.com/watch?v=v6EVV6GknQs>
- <a id="ref-8"></a>[8] "Graph Laplacian-6: Spectral Clustering", YouTube. <https://www.youtube.com/watch?v=4BMsbMQ0zNg>
- <a id="ref-9"></a>[9] "What Is Silhouette Score? Visually Explained", YouTube. <https://www.youtube.com/watch?v=mWdxGajUiS8>
- <a id="ref-10"></a>[10] "Multidimensional Scaling (MDS) and Isomap", curso de la Universidad de Waterloo, YouTube. <https://m.youtube.com/watch?v=iYwW9XdWPZw>
- <a id="ref-11"></a>[11] "12.3 Kernel PCA - Pattern Recognition and Machine Learning", YouTube. <https://www.youtube.com/watch?v=ekbNG3eQLz0>
- <a id="ref-12"></a>[12] "Probabilistic PCA: factor analysis", YouTube. <https://www.youtube.com/watch?v=dkYPn4TpFx0>

**Bibliografía del curso**

- <a id="ref-13"></a>[13] James, G., Witten, D., Hastie, T., Tibshirani, R. y Taylor, J. (2023). *An Introduction to Statistical Learning: With Applications in Python*. Springer. (Cap. 12)
- <a id="ref-14"></a>[14] Bishop, C. M. (2006). *Pattern Recognition and Machine Learning*. Springer. (Caps. 9 y 12)
- <a id="ref-15"></a>[15] Murphy, K. P. (2022). *Probabilistic Machine Learning: An Introduction*. MIT Press. (Caps. 20 y 21)

**Otras fuentes**

- <a id="ref-16"></a>[16] "Independent Component Analysis (ICA)", Towards Data Science. <https://towardsdatascience.com/independent-component-analysis-ica-a3eba0ccec35/>
- <a id="ref-17"></a>[17] Arthur, D. y Vassilvitskii, S. (2007). "k-means++: the advantages of careful seeding", *SODA*.
