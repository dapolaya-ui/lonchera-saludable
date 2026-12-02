"""Menú de consola. Cada opción es un objeto Opcion con su título y su acción."""
import funcional as fn
import modelos
import vistas
from servicio import SinAlimentosSeguros


class SalirDelPrograma(Exception):
    """Se lanza cuando se cierra la entrada de datos (Ctrl+D)."""


class Opcion:
    def __init__(self, titulo, accion):
        self.titulo = titulo
        self.accion = accion

    def ejecutar(self):
        return self.accion()


class MenuConsola:
    def __init__(self, servicio, leer=input, escribir=print, archivo="lonchera.txt"):
        self.servicio = servicio
        self.leer, self.escribir, self.archivo = leer, escribir, archivo
        self.escolar = None             # escolar registrado
        self.ultimo_resultado = None    # texto de la última pantalla de resultado
        self.opciones = {
            "1": Opcion("Registrar o cambiar escolar", self.registrar),
            "2": Opcion("Sugerirme una lonchera", self.sugerir),
            "3": Opcion("Revisar mi propia lonchera", self.revisar),
            "4": Opcion("Ver el menú de la semana", self.semana),
            "5": Opcion("Consejos importantes para padres", self.consejos),
            "6": Opcion("Guardar el último resultado", self.guardar),
            "7": Opcion("Ayuda", self.ayuda),
        }

    def decir(self, texto=""):
        self.escribir(texto)

    def preguntar(self, texto):
        try:
            return self.leer(texto).strip()
        except EOFError:
            raise SalirDelPrograma from None

    def ejecutar(self):
        try:
            while True:
                lista = [(n, o.titulo) for n, o in self.opciones.items()] + [("0", "Salir")]
                self.decir("\n" + vistas.menu_principal(self.escolar, lista))
                eleccion = self.preguntar(" Elige una opción (0 a 7): ")
                if eleccion == "0":
                    break
                opcion = self.opciones.get(eleccion)
                if opcion:
                    opcion.ejecutar()
                else:
                    self.decir(" [!] Esa opción no existe. Elige un número de 0 a 7.")
        except (SalirDelPrograma, KeyboardInterrupt):
            self.decir()
        self.decir(" ¡Hasta luego! Buen provecho.")

    # ---- registro del escolar
    def registrar(self):
        self.decir("\n--- Registrar escolar (paso 1 de 3) ---")
        nombre = self.preguntar("¿Cómo se llama? (Enter para 'Aceptar'): ")
        self.decir("\n--- Paso 2 de 3 ---")
        edad = self._pedir_edad()
        if edad is None:
            return
        self.decir("\n--- Paso 3 de 3 ---")
        self.decir(f"Alergias posibles: {', '.join(modelos.ALERGENOS_VALIDOS)}")
        alergias = self._pedir_alergias()
        if alergias is None:
            return
        self.escolar = self.servicio.registrar_escolar(nombre, edad, alergias)
        evitar = f"Evitaremos: {', '.join(alergias)}." if alergias else "Sin alergias registradas."
        self.decir(f"\n [OK] Listo: {self.escolar.nombre}, {self.escolar.edad} años "
                   f"(grupo {self.escolar.grupo_edad().etiqueta}). {evitar}")

    def _pedir_edad(self):
        while True:
            texto = self.preguntar(f"¿Cuántos años tiene? (de {modelos.EDAD_MINIMA} a "
                                   f"{modelos.EDAD_MAXIMA}, 0 para volver): ")
            if texto == "0":
                return None
            try:
                return modelos.validar_edad(texto)
            except ValueError as error:
                self.decir(f" [!] {error} Inténtalo de nuevo.")

    def _pedir_alergias(self):
        while True:
            texto = self.preguntar("Escribe las que correspondan separadas por coma "
                                   "(Enter si no tiene, 0 para volver): ")
            if texto == "0":
                return None
            try:
                return modelos.normalizar_alergias(texto.split(","))
            except ValueError as error:
                self.decir(f" [!] {error}")

    def _requiere_escolar(self):
        """Si todavía no hay escolar, lleva al registro."""
        if self.escolar is None:
            self.decir(" [!] Primero cuéntanos quién usará la lonchera. Vamos al registro.")
            self.registrar()
        return self.escolar is not None

    def _mostrar(self, texto):
        self.ultimo_resultado = texto
        self.decir("\n" + texto)
        self.decir("  Siguiente paso: 6 = guardar | 4 = menú de la semana | 0 = volver")

    # ---- loncheras
    def sugerir(self):
        if not self._requiere_escolar():
            return
        dia = self._pedir_dia()
        if dia is None:
            return
        try:
            lonchera, evaluacion = self.servicio.sugerir(self.escolar, dia)
        except SinAlimentosSeguros as error:
            self.decir(f" [!] {error}")
            return
        titulo = f"LONCHERA SUGERIDA PARA {self.escolar.nombre.upper()}  (día {dia})"
        self._mostrar(vistas.pantalla_lonchera(titulo, lonchera.alimentos, evaluacion))

    def _pedir_dia(self):
        while True:
            texto = self.preguntar("¿Para qué día de la semana? (1 a 5, 0 para volver): ")
            if texto == "0":
                return None
            if texto in ("1", "2", "3", "4", "5"):
                return int(texto)
            self.decir(" [!] Elige un día del 1 al 5 (0 para volver).")

    def revisar(self):
        """El usuario elige los alimentos de su lonchera y el programa la evalúa."""
        if not self._requiere_escolar():
            return
        seguros = self.servicio.alimentos_seguros(self.escolar)
        ordenados = tuple(a for g in modelos.GRUPOS_ALIMENTO for a in fn.por_grupo(seguros, g))
        self.decir("\nAlimentos seguros para " + self.escolar.nombre + ":")
        self.decir(vistas.lista_numerada(ordenados))
        elegidos = self._pedir_alimentos(ordenados)
        if elegidos is None:
            return
        evaluacion = self.servicio.evaluar(self.escolar, elegidos)
        titulo = f"REVISIÓN DE LA LONCHERA DE {self.escolar.nombre.upper()}"
        self._mostrar(vistas.pantalla_lonchera(titulo, elegidos, evaluacion))

    def _pedir_alimentos(self, ordenados):
        while True:
            texto = self.preguntar("\nEscribe los números que quieres, separados por coma "
                                   "(ejemplo: 3,9,14,22; 0 para volver): ")
            if texto == "0":
                return None
            partes = [p for p in texto.replace(" ", ",").split(",") if p]
            if not partes:
                self.decir(" [!] Elige al menos un alimento para poder revisar tu lonchera.")
                continue
            try:
                numeros = [int(p) for p in partes]
            except ValueError:
                self.decir(" [!] Escribe solo números de la lista, separados por coma.")
                continue
            malos = [n for n in numeros if not 1 <= n <= len(ordenados)]
            if malos:
                self.decir(f" [!] El número {malos[0]} no está en la lista. "
                           f"Usa los números que ves en pantalla (1 a {len(ordenados)}).")
                continue
            sin_repetir = list(dict.fromkeys(numeros))
            return tuple(ordenados[n - 1] for n in sin_repetir)

    def semana(self):
        if not self._requiere_escolar():
            return
        try:
            dias = self.servicio.menu_semanal(self.escolar)
        except SinAlimentosSeguros as error:
            self.decir(f" [!] {error}")
            return
        self._mostrar(vistas.pantalla_menu_semanal(self.escolar, dias))

    # ---- otras opciones
    def consejos(self):
        self.decir("\n" + vistas.consejos())

    def guardar(self):
        if not self.ultimo_resultado:
            self.decir(" [!] Todavía no hay un resultado. Prueba primero la opción 2 o la 3.")
            return
        try:
            with open(self.archivo, "w", encoding="utf-8") as f:
                f.write(self.ultimo_resultado + "\n")
        except OSError:
            self.decir(" [!] No pudimos guardar el archivo. Revisa que la carpeta permita escribir.")
            return
        self.decir(f" [OK] Resultado guardado en {self.archivo}")

    def ayuda(self):
        self.decir("\n" + vistas.ayuda())
