"""Servicio que usa el menú: junta el catálogo, los cálculos y las reglas."""
import funcional as fn
import logica as lg
from modelos import Escolar, Evaluacion, Lonchera, GRUPOS_BASE

DIAS_MENU = 5


class SinAlimentosSeguros(ValueError):
    """No hay alimentos seguros suficientes para armar una lonchera."""


class ServicioLonchera:
    def __init__(self, repositorio, estrategia):
        self.repositorio = repositorio
        self.estrategia = estrategia

    def registrar_escolar(self, nombre, edad, alergias=()):
        """Crea el escolar. Lanza ValueError si la edad o una alergia no son válidas"""
        return Escolar.crear(nombre, edad, alergias)

    def alimentos_seguros(self, escolar):
        return self.repositorio.seguros_para(escolar)

    def sugerir(self, escolar, dia=1):
        """Arma una lonchera segura para el escolar y la evalúa. Devuelve (Lonchera, Evaluacion)"""
        alimentos = self.estrategia.armar(self.alimentos_seguros(escolar), escolar.grupo_edad(), dia)
        if not alimentos:
            raise SinAlimentosSeguros(
                "No hay alimentos seguros suficientes para armar la lonchera. "
                "Te recomendamos consultar a un profesional de la salud.")
        return Lonchera(tuple(alimentos)), self.evaluar(escolar, alimentos)

    def evaluar(self, escolar, alimentos):
        """Evalúa una lonchera: calcula las calorías y aplica las reglas."""
        alimentos = tuple(alimentos)
        _, resultados = lg.inferir(self.hechos_de(escolar, alimentos))
        return Evaluacion(
            semaforo=lg.semaforo(resultados),
            kcal=fn.total_kcal(alimentos),
            rango=escolar.grupo_edad().rango,
            mensajes=lg.mensajes(resultados),
            razones=lg.razones(resultados),
            reglas=tuple(r.regla for r in resultados))

    def menu_semanal(self, escolar):
        """Una lonchera por día, de lunes a viernes, con su evaluación."""
        return tuple(map(lambda d: (d,) + self.sugerir(escolar, d), range(1, DIAS_MENU + 1)))

    def hechos_de(self, escolar, alimentos):
        """Convierte la lonchera en hechos para las reglas."""
        grupo = escolar.grupo_edad()
        presentes = fn.grupos_presentes(alimentos)
        hechos = [("edad", grupo.nombre)]
        hechos += [("tiene", g) for g in GRUPOS_BASE if g in presentes]
        hechos += [("falta", g) for g in fn.grupos_faltantes(alimentos)]
        hechos.append(("kcal", fn.estado_kcal(fn.total_kcal(alimentos), grupo.rango)))

        hechos += [("alto_azucar", a.nombre) for a in fn.con_azucar(alimentos)] or [("sin", "azucar")]

        conflictos = fn.alergenos_en(alimentos, escolar.alergias)
        hechos += [("conflicto", "alergia", alergeno, nombre) for alergeno, nombre in conflictos] \
            or [("sin", "conflicto_alergia")]

        hechos += [("riesgo_atragantamiento", a.nombre) for a in fn.con_riesgo_atragantamiento(alimentos)]
        if not fn.hay_fuente_hierro(alimentos):
            hechos.append(("falta", "fuente_hierro"))
        return hechos
