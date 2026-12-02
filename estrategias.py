"""Formas de armar la lonchera. El servicio usa la que reciba, no importta cuql sea"""
from abc import ABC, abstractmethod

import funcional as fn


class EstrategiaArmado(ABC):
    @abstractmethod
    def armar(self, alimentos_seguros, grupo_edad, dia):
        """Devuelve los alimentos de la lonchera o None si no se puede armar"""


class EstrategiaPorRotacion(EstrategiaArmado):
    """Elige entre las loncheras que estan en el rango de calorías y cumplen lo que se
    recomienda para la edad. Cambia de lonchera según el día"""

    def armar(self, alimentos_seguros, grupo_edad, dia):
        todas = fn.combinaciones(alimentos_seguros)
        base = fn.en_rango(todas, grupo_edad.rango) or fn.mas_cercanas_al_centro(todas, grupo_edad.rango)
        mejores = fn.mejores_por_edad(base, grupo_edad.nombre)
        return fn.elegir_por_dia(fn.ordenar_estable(mejores), dia)


class EstrategiaMejorAjuste(EstrategiaArmado):
    """Elige entre las 5 loncheras con calorías más cercanas al centro del rango"""

    def armar(self, alimentos_seguros, grupo_edad, dia):
        todas = fn.combinaciones(alimentos_seguros)
        cercanas = fn.mas_cercanas_al_centro(todas, grupo_edad.rango, 5)
        return fn.elegir_por_dia(cercanas, dia)
