# Límites y ética del reconocimiento de emociones

> Sección para el informe comparativo. El objetivo 4 de la actividad pide
> *"desarrollar criterio crítico sobre las IAs"*. Comparar cuatro interfaces
> bonitas no es criterio crítico; preguntarse si la tecnología hace lo que dice
> hacer, sí.
>
> Esto no contradice al material de apoyo: lo completa. La guía presenta el
> modelo de las siete emociones de Ekman como base de trabajo, que es
> perfectamente razonable para aprender visión computacional. Lo que sigue es lo
> que hay que saber antes de usar esa tecnología fuera del aula.

---

## 1. La app no detecta emociones. Detecta expresiones faciales.

Es la distinción que más se pierde. DeepFace clasifica la **configuración
muscular visible del rostro** en una de siete categorías. No accede al estado
interno de nadie.

Una persona puede:
- sonreír por cortesía sin sentir alegría,
- tener el ceño fruncido por la luz del sol y no por enojo,
- sentir una emoción intensa sin mover un músculo de la cara.

Cuando la app dice **"Feliz, 92,4 %"**, lo correcto es leerlo como *"esta cara se
parece un 92,4 % a las caras que el modelo aprendió a etiquetar como felices"*.
El decimal proyecta una precisión que el sistema no tiene.

## 2. Las "siete emociones universales" son un marco discutido

La actividad se apoya en el trabajo de Paul Ekman, que propuso que un pequeño
conjunto de emociones básicas se expresa de forma universal en el rostro. Es una
teoría influyente y perfectamente válida como punto de partida didáctico.

Pero la revisión más citada de la última década —Barrett y colegas (2019),
*Emotional Expressions Reconsidered*, en *Psychological Science in the Public
Interest*— analizó más de mil estudios y concluyó que la evidencia **no sostiene**
que se pueda inferir con fiabilidad el estado emocional de una persona a partir
de sus movimientos faciales, porque esa relación varía según la cultura, el
contexto y la persona.

Un informe que menciona esto demuestra que leyó más allá del material entregado.

## 3. De dónde vienen los datos, y por qué eso importa

El modelo de emociones de DeepFace se entrenó principalmente con datasets como
**FER-2013**: imágenes pequeñas, en escala de grises, con expresiones en buena
parte **actuadas**, no espontáneas.

Consecuencias directas, verificables con las fotos de prueba de esta actividad:

- Acierta mucho mejor con **expresiones exageradas** que con las sutiles.
- Rinde peor con rostros **de perfil, mal iluminados o parcialmente tapados**.
- La distribución de las etiquetas está **desbalanceada**: hay muchísimos
  ejemplos de *feliz* y muy pocos de *disgusto*, así que el modelo tiende a
  usar unas categorías mucho más que otras.

## 4. Sesgo demográfico

Los datasets de reconocimiento facial han estado históricamente desbalanceados en
tono de piel, edad y género. El trabajo *Gender Shades* (Buolamwini y Gebru,
2018) mostró tasas de error muy dispares entre grupos demográficos en sistemas
comerciales de clasificación facial.

Para este proyecto, la consecuencia práctica es concreta: **cinco fotos no
alcanzan para afirmar nada sobre la precisión del modelo**, y menos sobre su
equidad. Los resultados del informe describen ocho imágenes, no una población.

## 5. Marco legal: esto ya está regulado

El **Reglamento de Inteligencia Artificial de la Unión Europea** (AI Act, 2024)
clasifica los sistemas de reconocimiento de emociones como de riesgo elevado y
**prohíbe su uso en el lugar de trabajo y en centros educativos**, salvo
excepciones muy acotadas de seguridad o salud.

O sea: la tecnología que estamos aprendiendo a usar en un ejercicio de clase
sería ilegal desplegarla para evaluar a estudiantes o a empleados en la UE. Es
justo el tipo de dato que separa un informe técnico de un informe con criterio.

## 6. Qué se puede afirmar honestamente en este informe

**Sí se puede afirmar:**
- Cuál de las cuatro apps tiene mejor código, mejor interfaz y mejor manejo de
  errores, con evidencia.
- Que las cuatro dan **el mismo resultado de clasificación** cuando el código es
  correcto, porque usan el mismo modelo.
- Que las diferencias entre apps están en la **ingeniería y el diseño**, no en la
  precisión.

**No se puede afirmar:**
- Que una IA "detecta emociones mejor" que otra. Ninguna entrenó nada: las cuatro
  llaman a DeepFace.
- Que el modelo tiene tal porcentaje de precisión, a partir de cinco fotos.
- Que el sistema sabe cómo se siente una persona.

## 7. Frase de cierre sugerida para el informe

> La comparación no midió cuatro inteligencias artificiales detectando
> emociones: midió cuatro formas de escribir el mismo programa alrededor del
> mismo modelo. Lo que cambió fue la ingeniería, la interfaz y el cuidado; lo que
> no cambió —ni podía cambiar— fue lo que DeepFace es capaz de ver, que son
> expresiones faciales, no emociones.

---

## Referencias

- Barrett, L. F., Adolphs, R., Marsella, S., Martinez, A. M., & Pollak, S. D.
  (2019). *Emotional Expressions Reconsidered: Challenges to Inferring Emotion
  From Human Facial Movements.* Psychological Science in the Public Interest,
  20(1), 1–68.
- Buolamwini, J., & Gebru, T. (2018). *Gender Shades: Intersectional Accuracy
  Disparities in Commercial Gender Classification.* Proceedings of Machine
  Learning Research, 81, 1–15.
- Ekman, P. (1992). *An Argument for Basic Emotions.* Cognition and Emotion,
  6(3–4), 169–200.
- Parlamento Europeo y Consejo (2024). *Reglamento (UE) 2024/1689 sobre
  inteligencia artificial*, arts. 5 y anexo III.
- Serengil, S. I. *DeepFace* — https://github.com/serengil/deepface
