# Cuento ilustrado

1. Escribe de 12 a 16 páginas, con 15 a 45 palabras cada una. Usa la estructura de `guion.md`, con más espacio para diálogos.
2. Arma las ilustraciones con los mismos personajes. Lo más directo: una escena por página con `motor.py`, sin `texto`, guardada como PNG:
```python
s=cuadro([(pagina,1)],.5); s.write_to_png('salida/pagina_03.png')
```
Para imprimir, usa `M.iniciar('salida/trazos.json',2400,1800)`. Es 4:3, cómodo para leer y para A4 apaisado con margen.
3. Reserva en cada ilustración una zona lisa para el texto. Que no caigan lluvia, estrellas ni trazos detrás de las letras.
4. Monta el libro donde el texto siga editable: el tipo de artefacto Slides si está disponible, con la imagen a página completa y el texto encima. Si pidieron un archivo, usa el formato que nombraron.
5. Texto de 40 px o más sobre una página de 1440x1080. Andika sirve bien para quienes aprenden a leer.
6. Mira todas las páginas montadas antes de entregar: la tipografía real puede ocupar más que la de prueba.

La última página muestra el dibujo original digitalizado.
