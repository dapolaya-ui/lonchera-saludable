"""Reglas para evaluar una lonchera.

Se trabaja con hechos (por ejemplo ("falta", "regulador")) y reglas del tipo
"si se cumplen estos hechos, entonces se deduce este otro". El motor aplica las reglas
una y otra vez hasta que no aparece ningún hecho nuevo; así una regla puede apoyarse en
lo que dedujo otra.

Los textos que empiezan con '?' son variables: se enlazan con el valor del hecho que coincide.
Los hechos "falta" y "sin" los calcula antes el servicio.
"""
from collections import namedtuple

# premisas   : hechos que deben existir (pueden tener variables)
# condicion  : comparación extra sobre las variables
# conclusion : hecho nuevo que se deduce
# mensaje    : texto para los padres (o None)
# descripcion: frase corta que explica por qué la lonchera cumple (o None)
Regla = namedtuple("Regla", "id premisas condicion conclusion mensaje descripcion", defaults=(None,))
Resultado = namedtuple("Resultado", "regla conclusion premisas mensaje descripcion")

SIEMPRE = lambda enlaces: True
TEXTO_ALERGENO = {"mani": "maní", "lacteos": "lácteos"}   # para mostrarlos con tilde


# ---- motor
def es_variable(termino):
    return isinstance(termino, str) and termino.startswith("?")


def unificar(patron, hecho, enlaces):
    """Devuelve los enlaces de variables si el patrón coincide con el hecho; si no, None."""
    if len(patron) != len(hecho):
        return None
    nuevos = dict(enlaces)
    for del_patron, del_hecho in zip(patron, hecho):
        if es_variable(del_patron):
            if del_patron in nuevos and nuevos[del_patron] != del_hecho:
                return None
            nuevos[del_patron] = del_hecho
        elif del_patron != del_hecho:
            return None
    return nuevos


def resolver(premisas, hechos, enlaces):
    """Busca todos los enlaces que cumplen todas las premisas"""
    if not premisas:
        yield enlaces
        return
    primera, resto = premisas[0], premisas[1:]
    for hecho in tuple(hechos):
        nuevos = unificar(primera, hecho, enlaces)
        if nuevos is not None:
            yield from resolver(resto, hechos, nuevos)


def instanciar(plantilla, enlaces):
    return tuple(enlaces.get(t, t) if es_variable(t) else t for t in plantilla)


def inferir(hechos_iniciales, reglas=None):
    """Aplica las reglas hasta que no se deduzca nada nuevo. Devuelve (hechos, resultados)"""
    reglas = REGLAS if reglas is None else reglas
    hechos = list(hechos_iniciales)
    resultados = []
    hubo_cambios = True
    while hubo_cambios:
        hubo_cambios = False
        for regla in reglas:
            for enlaces in list(resolver(list(regla.premisas), hechos, {})):
                if not regla.condicion(enlaces):
                    continue
                conclusion = instanciar(regla.conclusion, enlaces)
                if conclusion in hechos:
                    continue
                hechos.append(conclusion)
                usadas = tuple(instanciar(p, enlaces) for p in regla.premisas)
                texto = regla.mensaje(enlaces) if regla.mensaje else None
                sencillo = regla.descripcion(enlaces) if regla.descripcion else None
                resultados.append(Resultado(regla.id, conclusion, usadas, texto, sencillo))
                hubo_cambios = True
    return tuple(hechos), tuple(resultados)


# ---- reglas
REGLAS = (
    Regla("R1", [("tiene", "energetico"), ("tiene", "constructor"), ("tiene", "regulador")],
          SIEMPRE, ("estado", "balanceada"), None,
          lambda e: "Incluye energía, proteína y fruta o verdura: está balanceada."),
    Regla("R2", [("falta", "energetico")], SIEMPRE, ("sugerencia", "energia"),
          lambda e: "Falta energía: agrega pan integral, camote o quinua."),
    Regla("R3", [("falta", "constructor")], SIEMPRE, ("sugerencia", "proteina"),
          lambda e: "Falta proteína: agrega huevo, pollo, lentejas o queso."),
    Regla("R4", [("falta", "regulador")], SIEMPRE, ("sugerencia", "fruta_verdura"),
          lambda e: "Falta una fruta o verdura."),
    Regla("R5", [("kcal", "bajo")], SIEMPRE, ("sugerencia", "mas_calorias"),
          lambda e: "Tiene pocas calorías para su edad: agrega una porción."),
    Regla("R6", [("kcal", "alto")], SIEMPRE, ("sugerencia", "menos_calorias"),
          lambda e: "Tiene demasiadas calorías para su edad: reduce las porciones."),
    Regla("R7", [("kcal", "adecuada")], SIEMPRE, ("estado", "kcal_ok"), None,
          lambda e: "Sus calorías están dentro de lo recomendado para la edad."),
    Regla("R8", [("alto_azucar", "?alimento")], SIEMPRE, ("alerta_azucar", "?alimento"),
          lambda e: f"«{e['?alimento']}» tiene mucha azúcar: cámbialo por agua o refresco sin azúcar."),
    Regla("R9", [("conflicto", "alergia", "?alergeno", "?alimento")], SIEMPRE,
          ("alerta_alergia", "?alergeno", "?alimento"),
          lambda e: f"ALERTA: «{e['?alimento']}» contiene {TEXTO_ALERGENO.get(e['?alergeno'], e['?alergeno'])} "
                    f"y el escolar es alérgico. Retíralo."),
    Regla("R10", [("conflicto", "alergia", "?alergeno", "?alimento")], SIEMPRE,
          ("semaforo", "rojo"), None),
    Regla("R11", [("edad", "preescolar"), ("riesgo_atragantamiento", "?alimento")], SIEMPRE,
          ("alerta_atragantamiento", "?alimento"),
          lambda e: f"A esta edad, pica o ralla «{e['?alimento']}» (riesgo de atragantamiento) o cámbialo."),
    Regla("R12", [("edad", "adolescente"), ("falta", "fuente_hierro")], SIEMPRE,
          ("sugerencia", "hierro"),
          lambda e: "A esta edad conviene una fuente de hierro: agrega lentejas, habas o pollo."),
    Regla("R13", [("estado", "balanceada"), ("estado", "kcal_ok"),
                  ("sin", "azucar"), ("sin", "conflicto_alergia")],
          SIEMPRE, ("estado", "lonchera_ideal"), None,
          lambda e: "Es segura para sus alergias y no tiene azúcar de más."),
    Regla("R14", [("estado", "lonchera_ideal")], SIEMPRE, ("semaforo", "verde"), None),
    Regla("R15", [("estado", "lonchera_ideal")], SIEMPRE, ("resultado", "ideal"),
          lambda e: "LONCHERA IDEAL: balanceada, con calorías adecuadas y segura."),
)


# ---- resultados
def semaforo(resultados):
    """Rojo si hay una alergia, verde si la lonchera es ideal y amarillo en los demás casos."""
    deducidos = {r.conclusion for r in resultados}
    if ("semaforo", "rojo") in deducidos:
        return "rojo"
    return "verde" if ("semaforo", "verde") in deducidos else "amarillo"


def mensajes(resultados):
    """Textos para los padres. Las alertas de alergia van primero."""
    textos = [r.mensaje for r in resultados if r.mensaje]
    return tuple(sorted(textos, key=lambda t: not t.startswith("ALERTA")))


def razones(resultados):
    return tuple(r.descripcion for r in resultados if r.descripcion)
