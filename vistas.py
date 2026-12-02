"""Pantallas y textos del programa. Las funciones devuelven texto, no imprimen."""

ANCHO = 47
ETIQUETAS = {"energetico": "Energía", "constructor": "Proteína",
             "regulador": "Fruta/verdura", "bebida": "Bebida"}
ORDEN_GRUPOS = ("energetico", "constructor", "regulador", "bebida")
SEMAFORO = {"verde": ("[VERDE]", "Lonchera ideal"),
            "amarillo": ("[AMARILLO]", "Se puede mejorar"),
            "rojo": ("[ROJO]", "Atención con las alergias")}
DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes")
AVISO_SALUD = "Esta orientación no reemplaza la consulta con un profesional de la salud."


def _linea(caracter="="):
    return caracter * ANCHO


def resumen_escolar(escolar):
    alergias = ", ".join(escolar.alergias) if escolar.alergias else "ninguna"
    return f"Escolar: {escolar.nombre}, {escolar.edad} años  |  Alergias: {alergias}"


def menu_principal(escolar, opciones):
    """opciones: lista de (número, título)."""
    estado = resumen_escolar(escolar) if escolar else "Escolar: (aún sin registrar)"
    lineas = [_linea(), "   LONCHERA SALUDABLE  -  de 4 a 16 años", _linea(), f" {estado}", _linea("-")]
    lineas += [f"  {n}. {titulo}" for n, titulo in opciones]
    lineas.append(_linea("-"))
    return "\n".join(lineas)


def lista_numerada(alimentos):
    """Alimentos numerados desde 1, con un título por grupo."""
    lineas, anterior = [], None
    for numero, a in enumerate(alimentos, 1):
        if a.grupo != anterior:
            lineas.append(f"\n {ETIQUETAS[a.grupo].upper()}")
            anterior = a.grupo
        lineas.append(f"  {numero:>2}. {a.nombre:<36}{a.kcal:>4} calorías")
    return "\n".join(lineas)


def _lineas_alimentos(alimentos):
    ordenados = sorted(alimentos, key=lambda a: ORDEN_GRUPOS.index(a.grupo))
    return [f"  {ETIQUETAS[a.grupo]:<14}{a.nombre:<34}{a.kcal:>4} calorías" for a in ordenados]


def _aviso(mensaje):
    marca = "[OK]" if mensaje.startswith("LONCHERA IDEAL") else "[!]"
    return f"  {marca} {mensaje}"


def pantalla_lonchera(titulo, alimentos, evaluacion):
    marca, descripcion = SEMAFORO[evaluacion.semaforo]
    minimo, maximo = evaluacion.rango
    lineas = [_linea(), f" {titulo}", _linea()] + _lineas_alimentos(alimentos) + [
        _linea("-"),
        f"  Total: {evaluacion.kcal} calorías   (recomendado: {minimo} a {maximo})", "",
        f"  SEMÁFORO: {marca}  {descripcion}"]
    lineas += [_aviso(m) for m in evaluacion.mensajes]
    if evaluacion.razones:
        lineas += ["", "  ¿Por qué este resultado?"] + [f"   - {r}" for r in evaluacion.razones]
    lineas += [_linea("-"), f"  {AVISO_SALUD}"]
    return "\n".join(lineas)


def pantalla_menu_semanal(escolar, dias):
    """dias: tuplas (número de día, Lonchera, Evaluacion)."""
    lineas = [_linea(), f" MENÚ DE LA SEMANA PARA {escolar.nombre.upper()}", _linea()]
    for numero, lonchera, ev in dias:
        nombres = ", ".join(a.nombre.split(" (")[0] for a in lonchera.alimentos)
        lineas.append(f" {DIAS[numero - 1]:<10}{SEMAFORO[ev.semaforo][0]:<11}{ev.kcal} cal")
        lineas.append(f"   {nombres}")
    lineas += [_linea("-"), f"  {AVISO_SALUD}"]
    return "\n".join(lineas)


def ayuda():
    return "\n".join([
        _linea(), " AYUDA", _linea(),
        " Este programa te ayuda a preparar loncheras saludables para",
        " escolares de 4 a 16 años, según su edad y sus alergias.",
        " 1. Registra al escolar (nombre, edad y alergias).",
        " 2. Pide una lonchera sugerida, o revisa la tuya con la opción 3.",
        " 3. El SEMÁFORO resume el resultado: [VERDE] ideal, [AMARILLO]",
        "    se puede mejorar, [ROJO] hay un alimento con alergia.",
        " 4. Las calorías son aproximadas. La opción 5 tiene consejos.",
        f" {AVISO_SALUD}",
        " Escribe 0 en cualquier pregunta para volver.",
        _linea("-")])


def consejos():
    """Consejos para padres, basados en recomendaciones del Minsa, el INS y UNICEF."""
    return "\n".join([
        _linea(), " CONSEJOS IMPORTANTES PARA PADRES", _linea(),
        " * La lonchera es un complemento: aporta del 10 % al 15 % de la",
        "   energía del día y no reemplaza el desayuno ni el almuerzo.",
        " * Debe tener tres tipos de alimentos más una bebida: energía",
        "   (pan integral, camote), proteína (huevo, pollo, menestras) y",
        "   fruta o verdura. El agua pura es la mejor bebida.",
        " * Evita productos con octógonos y ultraprocesados: tienen mucha",
        "   azúcar, sodio y grasas. Las bebidas azucaradas no hidratan.",
        " * Lee las etiquetas si hay alergias y avisa al colegio.",
        " * Menores de 5 años: pica las uvas y la zanahoria, y evita el",
        "   maní entero (riesgo de atragantamiento).",
        " * Adolescentes: lentejas, habas y carnes ayudan a prevenir la",
        "   anemia, que afecta a más del 20 % en el Perú.",
        " * Prepárenla juntos: así aprenden a elegir bien.",
        _linea("-"), f" {AVISO_SALUD}"])
