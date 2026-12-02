"""Lonchera saludable para escolares de 4 a 16 años.

  
"""
import sys

import vistas
from catalogo import RepositorioEnMemoria
from estrategias import EstrategiaPorRotacion
from menu import MenuConsola
from servicio import ServicioLonchera


def crear_servicio():
    return ServicioLonchera(RepositorioEnMemoria(), EstrategiaPorRotacion())


def demostracion(servicio, escribir=print):
    """Ejemplos con datos ya cargados."""
    repo = servicio.repositorio
    nombres = lambda *ns: tuple(repo.por_nombre(n) for n in ns)

    def caso(titulo, escolar, alimentos):
        evaluacion = servicio.evaluar(escolar, alimentos)
        escribir("\n" + vistas.pantalla_lonchera(titulo, alimentos, evaluacion))

    luis = servicio.registrar_escolar("Luis", 8, ["mani"])
    escribir(vistas.resumen_escolar(luis))
    lonchera, evaluacion = servicio.sugerir(luis, 1)
    escribir("\n" + vistas.pantalla_lonchera("1) LONCHERA SUGERIDA PARA LUIS (día 1)",
                                             lonchera.alimentos, evaluacion))
    caso("2) LONCHERA IDEAL ARMADA A MANO", luis, nombres(
        "Camote sancochado", "Huevo sancochado", "Manzana pequeña", "Agua pura"))
    caso("3) FALTA FRUTA Y HAY BEBIDA AZUCARADA", luis, nombres(
        "Pan integral (1 unidad)", "Queso fresco", "Refresco envasado azucarado"))
    caso("4) ALERGIA (se fuerza un alimento con maní)", luis, nombres(
        "Pan integral (1 unidad)", "Maní tostado (puñado)", "Mandarina", "Agua pura"))
    pequena = servicio.registrar_escolar("Ana", 4)
    caso("5) 4 AÑOS CON UN ALIMENTO DE RIESGO", pequena, nombres(
        "Camote sancochado", "Huevo sancochado", "Uvas (1 taza)", "Agua pura"))
    joven = servicio.registrar_escolar("Marco", 14)
    caso("6) ADOLESCENTE SIN FUENTE DE HIERRO", joven, nombres(
        "Pan integral grande (2 rebanadas)", "Queso fresco", "Plátano de seda", "Agua pura"))
    todas = servicio.registrar_escolar("Sofía", 10, ["gluten", "huevo", "lacteos", "mani"])
    escribir("\n" + vistas.pantalla_menu_semanal(todas, servicio.menu_semanal(todas)))
    escribir("   (Sofía, 10 años, con las 4 alergias a la vez)")


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    if hasattr(sys.stdout, "reconfigure"):      # evita problemas con las tildes en Windows
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    servicio = crear_servicio()
    if "--demo" in argumentos:
        demostracion(servicio)
    else:
        MenuConsola(servicio).ejecutar()


if __name__ == "__main__":
    main()
