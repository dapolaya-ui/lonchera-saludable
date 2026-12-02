"""Clases del problema: escolar, grupo de edad, alimento, lonchera y evaluación."""
import unicodedata
from dataclasses import dataclass

EDAD_MINIMA, EDAD_MAXIMA = 4, 16
ALERGENOS_VALIDOS = ("gluten", "huevo", "lacteos", "mani")
GRUPOS_BASE = ("energetico", "constructor", "regulador")
GRUPOS_ALIMENTO = GRUPOS_BASE + ("bebida",)

# Según el Minsa, la lonchera aporta entre el 10 % y el 15 % de la energía del día.
PORCENTAJE_LONCHERA_MIN, PORCENTAJE_LONCHERA_MAX = 0.10, 0.15

MENSAJE_EDAD = f"La edad debe ser un número entero entre {EDAD_MINIMA} y {EDAD_MAXIMA}."


def validar_edad(valor):
    """Devuelve la edad como entero entre 4 y 16 o lanza ValueError."""
    try:
        edad = int(str(valor).strip())
    except ValueError:
        raise ValueError(MENSAJE_EDAD) from None
    if not EDAD_MINIMA <= edad <= EDAD_MAXIMA:
        raise ValueError(MENSAJE_EDAD)
    return edad


def _sin_acentos(texto):
    descompuesto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in descompuesto if unicodedata.category(c) != "Mn")


def normalizar_alergias(textos):
    """Devuelve las alergias como tupla sin repetidos. Acepta mayúsculas y tildes."""
    resultado = []
    for texto in textos:
        limpio = _sin_acentos(str(texto)).strip().lower()
        if not limpio or limpio in ("ninguna", "ninguno", "no"):
            continue
        if limpio not in ALERGENOS_VALIDOS:
            raise ValueError(f"No reconocemos '{str(texto).strip()}'. "
                             f"Opciones: {', '.join(ALERGENOS_VALIDOS)}.")
        if limpio not in resultado:
            resultado.append(limpio)
    return tuple(resultado)


@dataclass(frozen=True)
class GrupoEdad:
    """Grupo de edad. kcal_dia es la energía diaria aproximada que se usa de referencia."""
    nombre: str
    etiqueta: str
    edad_min: int
    edad_max: int
    kcal_dia: int

    @property
    def kcal_min(self):
        return round(self.kcal_dia * PORCENTAJE_LONCHERA_MIN)

    @property
    def kcal_max(self):
        return round(self.kcal_dia * PORCENTAJE_LONCHERA_MAX)

    @property
    def rango(self):
        return (self.kcal_min, self.kcal_max)

    @staticmethod
    def desde_edad(edad):
        edad = validar_edad(edad)
        return next(g for g in GRUPOS_EDAD if g.edad_min <= edad <= g.edad_max)


GRUPOS_EDAD = (
    GrupoEdad("preescolar", "de 4 a 5 años", 4, 5, 1500),
    GrupoEdad("inicial", "de 6 a 8 años", 6, 8, 1800),
    GrupoEdad("medio", "de 9 a 12 años", 9, 12, 2100),
    GrupoEdad("adolescente", "de 13 a 16 años", 13, 16, 2500),
)


@dataclass(frozen=True)
class Escolar:
    nombre: str
    edad: int
    alergias: tuple = ()

    def __post_init__(self):
        # La clase es inmutable, por eso se usa object.__setattr__ para dejar los datos limpios.
        object.__setattr__(self, "edad", validar_edad(self.edad))
        object.__setattr__(self, "nombre", (self.nombre or "").strip() or "Escolar")
        object.__setattr__(self, "alergias", normalizar_alergias(self.alergias))

    @classmethod
    def crear(cls, nombre, edad, alergias=()):
        return cls(nombre, edad, tuple(alergias))

    def grupo_edad(self):
        return GrupoEdad.desde_edad(self.edad)


@dataclass(frozen=True)
class Alimento:
    nombre: str
    grupo: str                          # energetico, constructor, regulador o bebida
    kcal: int                           # calorías por porción (aproximadas)
    alergenos: tuple = ()
    alto_azucar: bool = False
    riesgo_atragantamiento: bool = False
    fuente_hierro: bool = False


@dataclass(frozen=True)
class Lonchera:
    alimentos: tuple

    @property
    def kcal_total(self):
        return sum(a.kcal for a in self.alimentos)


@dataclass(frozen=True)
class Evaluacion:
    semaforo: str                       # verde, amarillo o rojo
    kcal: int
    rango: tuple                        # (mínimo, máximo) de calorías del grupo de edad
    mensajes: tuple                     # recomendaciones para los padres
    razones: tuple                      # por qué la lonchera es ideal (frases cortas)
    reglas: tuple                       # reglas que se aplicaron
