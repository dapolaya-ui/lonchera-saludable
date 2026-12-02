
# Lonchera saludable (4 a 16 años)

Programa de consola en Python para madres, padres y cuidadores. Sugiere y revisa loncheras para escolares de 4 a 16 años según su edad y sus alergias, y muestra un semáforo con recomendaciones claras y consejos de alimentación.


## Cómo ejecutarlo

Necesita Python 3.9 o superior. No hay que instalar paquetes.

```bash
python main.py            # menú para padres de familia
python main.py --demo     # ejemplos sin pedir datos
```

## Cómo se usa

Se empieza por la opción 1 del menú (nombre, edad de 4 a 16 y alergias). Después se puede pedir una lonchera sugerida (2), revisar una propia (3), ver el menú de la semana (4), leer los consejos (5), guardar el último resultado (6) o ver la ayuda (7). Escribir 0 en una pregunta permite volver.

El semáforo resume el resultado: verde si la lonchera es ideal, amarillo si se puede mejorar y rojo si hay un alimento al que el escolar es alérgico.

## Archivos

- `main.py`: punto de entrada y modo demostración.
- `menu.py`: menú de consola.
- `vistas.py`: pantallas y textos.
- `servicio.py`: une el catálogo, los cálculos y las reglas.
- `estrategias.py`: formas de armar la lonchera.
- `modelos.py`: escolar, grupo de edad, alimento, lonchera y evaluación.
- `catalogo.py`: catálogo de 24 alimentos.
- `funcional.py`: funciones puras para filtrar, sumar calorías y combinar alimentos (paradigma funcional).
- `logica.py`: hechos y reglas para evaluar la lonchera (paradigma lógico).

## Calorías de la lonchera

Según el Minsa, la lonchera cubre entre el 10 % y el 15 % de la energía del día. Se usa una energía diaria aproximada: 1500 kcal de 4 a 5 años, 1800 kcal de 6 a 8, 2100 kcal de 9 a 12 y 2500 kcal de 13 a 16. Esas cifras y las calorías de cada alimento son aproximadas y se pueden cambiar en `modelos.py` y `catalogo.py`.

El programa solo considera cuatro alergias (gluten, huevo, lácteos y maní) y no reemplaza la consulta con un profesional de la salud.


