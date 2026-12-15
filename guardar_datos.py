"""Valida las cifras que envía Power Automate (IE_19) y escribe data.json.
Uso: python guardar_datos.py  (lee el JSON de la variable de entorno CARGA)
Rechaza todo lo que no sea exactamente el formato esperado: así nunca se publica por error un dato que no sea agregado
(por ejemplo, un nombre de empresa en una columna nueva)."""
import json, os, re, sys
from datetime import datetime

CAMPOS_NUM = ("Empresas", "Participantes", "Propuestas", "Estudiantes", "CasosExito")
CAMPOS = {"Periodo", "Programa", *CAMPOS_NUM}
# Seguimiento por convocatoria (15/12/2026): solo fechas y conteos, nunca nombres
CONV_FECHAS = ("Apertura", "Cierre", "FinProyectos")
CONV_NUM = ("Cupo", "Validacion", "ValidacionCCB", "EsperaProfesor", "ConProfesor", "Reuniones", "Sistematizacion",
            "Finalizadas", "NoContinuan", "Participantes", "Propuestas", "Estudiantes", "CasosExito")
CONV_CAMPOS = {"Periodo", "Situacion", *CONV_FECHAS, *CONV_NUM}


def fallar(msg):
    print("ERROR: " + msg)
    sys.exit(1)


def entero(v, donde):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 100000:
        fallar(f"{donde} debe ser un entero entre 0 y 100000")
    return v


def validar_convocatorias(convs):
    if isinstance(convs, str):
        convs = json.loads(convs)
    if not isinstance(convs, list) or len(convs) > 200:
        fallar("'convocatorias' debe ser una lista de hasta 200 elementos")
    limpias = {}
    for i, c in enumerate(convs):
        if not isinstance(c, dict) or set(c) != CONV_CAMPOS:
            fallar(f"convocatoria {i}: campos distintos de {sorted(CONV_CAMPOS)}")
        if not re.fullmatch(r"\d{4}-[12]", str(c["Periodo"])) or c["Periodo"] in limpias:
            fallar(f"convocatoria {i}: periodo inválido o repetido")
        if c["Situacion"] not in ("En curso", "Finalizada"):
            fallar(f"convocatoria {i}: situación inválida")
        fila = {"Periodo": c["Periodo"], "Situacion": c["Situacion"]}
        for k in CONV_FECHAS:
            if not re.fullmatch(r"(\d{4}-\d{2}-\d{2})?", str(c[k])):
                fallar(f"convocatoria {i}: {k} debe ser una fecha AAAA-MM-DD o estar vacía")
            fila[k] = c[k]
        for k in CONV_NUM:
            fila[k] = entero(c[k], f"convocatoria {i}: {k}")
        limpias[fila["Periodo"]] = fila
    return [limpias[k] for k in sorted(limpias)]


def validar(carga):
    if not isinstance(carga, dict) or set(carga) - {"actualizado", "filas", "convocatorias"}:
        fallar("la carga solo puede tener 'actualizado', 'filas' y 'convocatorias'")
    filas = carga.get("filas")
    if isinstance(filas, str):  # Power Automate puede mandar el arreglo como texto
        filas = json.loads(filas)
    if not isinstance(filas, list) or not 1 <= len(filas) <= 2000:
        fallar("'filas' debe ser una lista con 1 a 2000 elementos")
    try:
        actualizado = datetime.fromisoformat(str(carga.get("actualizado", "")).replace("Z", "+00:00")).isoformat()
    except ValueError:
        fallar("'actualizado' no es una fecha ISO")
    limpias, claves = [], set()
    for i, f in enumerate(filas):
        if not isinstance(f, dict) or set(f) != CAMPOS:
            fallar(f"fila {i}: campos distintos de {sorted(CAMPOS)}")
        if not re.fullmatch(r"\d{4}-[12]", str(f["Periodo"])):
            fallar(f"fila {i}: periodo inválido")
        prog = str(f["Programa"]).strip()
        if not prog or len(prog) > 80 or re.search(r"[<>{}@]|\d{6,}", prog):
            fallar(f"fila {i}: programa inválido")
        fila = {"Periodo": f["Periodo"], "Programa": prog}
        for k in CAMPOS_NUM:
            fila[k] = entero(f[k], f"fila {i}: {k}")
        clave = (fila["Periodo"], prog)
        if clave in claves:
            fallar(f"fila {i}: periodo y programa repetidos")
        claves.add(clave)
        limpias.append(fila)
    limpias.sort(key=lambda f: (f["Periodo"], f["Programa"]))
    return {"actualizado": actualizado, "filas": limpias,
            "convocatorias": validar_convocatorias(carga.get("convocatorias", []))}


if __name__ == "__main__":
    datos = validar(json.loads(os.environ["CARGA"]))
    with open("data.json", "w", encoding="utf-8", newline="\n") as s:
        json.dump(datos, s, ensure_ascii=False, indent=1)
        s.write("\n")
    print(f"ok: {len(datos['filas'])} filas, {len(datos['convocatorias'])} convocatorias, actualizado {datos['actualizado']}")
