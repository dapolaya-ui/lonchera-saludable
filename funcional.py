"""Funciones puras para filtrar alimentos, calcular calorías y armar loncheras.

Ninguna función modifica sus datos"""
from functools import reduce, partial
from itertools import product
from zlib import crc32

NOMBRE_AGUA = "Agua pura"
GRUPOS_BASE = ("energetico", "constructor", "regulador")


# ---- filtros y consultas
def filtrar_seguros(alimentos, alergias):
    """Quita los alimentos que contienen alguna de las alergias"""
    alergias = frozenset(alergias)
    return tuple(filter(lambda a: not (frozenset(a.alergenos) & alergias), alimentos))


def por_grupo(alimentos, grupo):
    return tuple(sorted(filter(lambda a: a.grupo == grupo, alimentos), key=lambda a: a.nombre))


def grupos_presentes(alimentos):
    return frozenset(map(lambda a: a.grupo, alimentos))


def grupos_faltantes(alimentos):
    presentes = grupos_presentes(alimentos)
    return tuple(filter(lambda g: g not in presentes, GRUPOS_BASE))


def alergenos_en(alimentos, alergias):
    """Pares (alergia, alimento) cuando un alimento contiene una alergia del escolar"""
    alergias = frozenset(alergias)
    return tuple((al, a.nombre) for a in alimentos for al in a.alergenos if al in alergias)


def hay_alergeno(alimentos, alergias):
    return len(alergenos_en(alimentos, alergias)) > 0


def con_azucar(alimentos):
    return tuple(filter(lambda a: a.alto_azucar, alimentos))


def con_riesgo_atragantamiento(alimentos):
    return tuple(filter(lambda a: a.riesgo_atragantamiento, alimentos))


def hay_fuente_hierro(alimentos):
    return any(map(lambda a: a.fuente_hierro, alimentos))


# ---- calorías
def total_kcal(alimentos):
    return reduce(lambda acumulado, a: acumulado + a.kcal, alimentos, 0)


def estado_kcal(kcal, rango):
    minimo, maximo = rango
    return "bajo" if kcal < minimo else "alto" if kcal > maximo else "adecuada"


def en_rango(loncheras, rango):
    return tuple(filter(lambda l: estado_kcal(total_kcal(l), rango) == "adecuada", loncheras))


# ---- armado de loncheras
def combinaciones(alimentos):
    """Todas las loncheras posibles: un alimento de cada grupo base más agua."""
    por = partial(por_grupo, alimentos)
    agua = tuple(filter(lambda a: a.nombre == NOMBRE_AGUA, alimentos))
    return tuple(tuple(c) + agua for c in product(por("energetico"), por("constructor"), por("regulador")))


def puntaje_por_edad(alimentos, nombre_grupo_edad):
    """Preescolar: se evita el riesgo de atragantamiento. Adolescente: se prefiere el hierro."""
    if nombre_grupo_edad == "preescolar":
        return -1 if con_riesgo_atragantamiento(alimentos) else 0
    if nombre_grupo_edad == "adolescente":
        return 1 if hay_fuente_hierro(alimentos) else 0
    return 0


def mejores_por_edad(loncheras, nombre_grupo_edad):
    if not loncheras:
        return ()
    puntajes = tuple(map(lambda l: puntaje_por_edad(l, nombre_grupo_edad), loncheras))
    mejor = max(puntajes)
    return tuple(l for l, p in zip(loncheras, puntajes) if p == mejor)


def clave_estable(lonchera):
    """Número fijo para cada lonchera, para ordenar sin usar azar y repetir los resultados."""
    return crc32("|".join(a.nombre for a in lonchera).encode("utf-8"))


def ordenar_estable(loncheras):
    return tuple(sorted(loncheras, key=clave_estable))


def distancia_al_centro(lonchera, rango):
    return abs(total_kcal(lonchera) - sum(rango) / 2)


def mas_cercanas_al_centro(loncheras, rango, cantidad=5):
    ordenadas = sorted(loncheras, key=lambda l: (distancia_al_centro(l, rango), clave_estable(l)))
    return tuple(ordenadas[:cantidad])


def elegir_por_dia(opciones, dia):
    """Elige una opción según el día (1, 2, 3...) y vuelve a empezar si se acaban."""
    return opciones[(dia - 1) % len(opciones)] if opciones else None
