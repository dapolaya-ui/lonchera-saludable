"""Catalogo de alimentos y repositorio.

Las calorías son aproximadas y corresponden a una porcion."""
from abc import ABC, abstractmethod

import funcional as fn
from modelos import Alimento

# Alimento(nombre, grupo, kcal, alergenos, alto_azucar, riesgo_atragantamiento, fuente_hierro)
ALIMENTOS = (
    # Energía
    Alimento("Pan integral (1 unidad)", "energetico", 120, ("gluten",)),
    Alimento("Pan integral grande (2 rebanadas)", "energetico", 190, ("gluten",)),
    Alimento("Camote sancochado", "energetico", 115),
    Alimento("Choclo sancochado", "energetico", 110),
    Alimento("Quinua cocida (1/2 taza)", "energetico", 110),
    Alimento("Galleta de avena casera", "energetico", 110, ("gluten",)),
    # Proteina
    Alimento("Huevo sancochado", "constructor", 78, ("huevo",)),
    Alimento("Queso fresco", "constructor", 80, ("lacteos",)),
    Alimento("Maní tostado (puñado)", "constructor", 160, ("mani",), riesgo_atragantamiento=True),
    Alimento("Pollo deshilachado", "constructor", 90, fuente_hierro=True),
    Alimento("Yogur natural", "constructor", 100, ("lacteos",)),
    Alimento("Lentejas cocidas (1/2 taza)", "constructor", 115, fuente_hierro=True),
    Alimento("Habas sancochadas", "constructor", 90, fuente_hierro=True),
    # Frutas y verduras
    Alimento("Mandarina", "regulador", 47),
    Alimento("Plátano de seda", "regulador", 90),
    Alimento("Manzana pequeña", "regulador", 70),
    Alimento("Zanahoria en tiras", "regulador", 25, riesgo_atragantamiento=True),
    Alimento("Papaya picada", "regulador", 55),
    Alimento("Uvas (1 taza)", "regulador", 60, riesgo_atragantamiento=True),
    Alimento("Naranja", "regulador", 60),
    Alimento("Pepino en rodajas", "regulador", 15),
    # Bebidas
    Alimento("Agua pura", "bebida", 0),
    Alimento("Refresco de maracuyá sin azúcar", "bebida", 20),
    Alimento("Refresco envasado azucarado", "bebida", 110, alto_azucar=True),
)


class RepositorioAlimentos(ABC):
    """Fuente de alimentos"""

    @abstractmethod
    def todos(self):
        """devuelve una tupla con todos los alimentos"""

    def seguros_para(self, escolar):
        """alimentos que no contienen ninguna alergia del escolar"""
        return fn.filtrar_seguros(self.todos(), escolar.alergias)

    def por_nombre(self, nombre):
        return next((a for a in self.todos() if a.nombre == nombre), None)


class RepositorioEnMemoria(RepositorioAlimentos):
    def __init__(self, alimentos=ALIMENTOS):
        self._alimentos = tuple(alimentos)

    def todos(self):
        return self._alimentos
