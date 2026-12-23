"""
Visualizador OpenSees — piloto v2.
Backend: FastAPI + tu OpenSees compilado (import opensees).
Correr:  cd ~/opensees-ejemplos/visualizador && uvicorn server:app --reload
Abrir:   http://127.0.0.1:8000

Modelo: pórtico 2D de concreto, elástico lineal.
  - Secciones por elemento (override desde el frontend).
  - Base empotrada o sobre resortes de suelo (zapatas aisladas, fórmulas de semiespacio elástico).
  - Carga lateral estática: viento (perfil de potencia) o sismo estático (coeficiente Cs).
  - Análisis modal y análisis dinámico con el registro de Tabas 1978.
"""
import math
import sys
import threading
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path.home() / "opensees-install" / "bin"))
import opensees as ops  # noqa: E402  (tu compilación)
from fastapi import FastAPI, HTTPException  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

app = FastAPI(title="Visualizador OpenSees (piloto v2)")
_lock = threading.Lock()  # OpenSees tiene un único modelo global: un análisis a la vez

g = 9.81
REGISTRO = [float(v) for v in (Path(__file__).parent / "tabasFN.txt").read_text().split()]
DT_REG = 0.02  # s, aceleraciones en g
TAG_SUELO = 10000  # tags de nodos de terreno y resortes (no chocan con la estructura)

# Propiedades típicas: G = rho * Vs^2 [kPa], q_adm [kPa]
SUELOS = {
    "rigido": dict(nombre="Empotrado (sin suelo)", G=None, nu=0.30, qadm=None, color="#d0d5dd"),
    "roca": dict(nombre="Roca (Vs≈760 m/s)", G=1.2e6, nu=0.25, qadm=1000.0, color="#98a2b3"),
    "firme": dict(nombre="Suelo firme / grava densa (Vs≈400 m/s)", G=3.2e5, nu=0.30, qadm=300.0, color="#c4a77d"),
    "medio": dict(nombre="Arena media / arcilla firme (Vs≈250 m/s)", G=1.2e5, nu=0.35, qadm=150.0, color="#d9b98b"),
    "blando": dict(nombre="Arcilla blanda (Vs≈130 m/s)", G=3.0e4, nu=0.45, qadm=60.0, color="#a3b18a"),
}
TERRENOS = {"abierto": 0.14, "suburbano": 0.22, "urbano": 0.33}  # exponente alfa del perfil de viento


class Seccion(BaseModel):
    b: float = Field(gt=0, le=3)
    h: float = Field(gt=0, le=3)


class Edificio(BaseModel):
    # Geometría
    pisos: int = Field(4, ge=1, le=20)
    vanos: int = Field(3, ge=1, le=10)
    L: float = Field(6.0, gt=0, le=20, description="luz de vano [m]")
    H: float = Field(3.0, gt=0, le=10, description="altura de pisos típicos [m]")
    H1: float = Field(3.5, gt=0, le=10, description="altura del primer piso [m]")
    # Material y secciones
    fc: float = Field(28.0, ge=10, le=80, description="resistencia del concreto f'c [MPa]")
    col: Seccion = Seccion(b=0.40, h=0.40)
    vig: Seccion = Seccion(b=0.30, h=0.50)
    secciones: dict[int, Seccion] = Field(default_factory=dict, description="sección por id de elemento")
    # Cargas
    w: float = Field(25.0, ge=0, le=200, description="carga gravitatoria en vigas [kN/m]")
    lateral: Literal["viento", "sismo", "ninguna"] = "viento"
    viento_v: float = Field(35.0, ge=0, le=90, description="velocidad básica del viento [m/s]")
    terreno: Literal["abierto", "suburbano", "urbano"] = "suburbano"
    ancho: float = Field(6.0, gt=0, le=40, description="ancho tributario de fachada [m]")
    cs: float = Field(0.15, ge=0, le=1.5, description="coeficiente sísmico estático")
    # Suelo y cimientos
    suelo: Literal["rigido", "roca", "firme", "medio", "blando"] = "medio"
    zap_B: float = Field(2.0, ge=0.5, le=10, description="ancho de zapata en el plano del pórtico [m]")
    zap_L: float = Field(2.0, ge=0.5, le=10, description="largo de zapata perpendicular al pórtico [m]")
    # Dinámica
    modos: int = Field(3, ge=0, le=10)
    sismo: bool = True
    sismo_factor: float = Field(0.3, gt=0, le=3)
    sismo_dur: float = Field(20.0, gt=0, le=50)
    amort: float = Field(0.05, ge=0, le=0.3)


def momento_max(f, w, L):
    """|M| máximo a lo largo de un elemento con carga uniforme w (local y)."""
    Ni, Vi, Mi = f[0], f[1], f[2]
    M = lambda x: -Mi + Vi * x + w * x * x / 2  # noqa: E731
    cand = [0.0, L]
    if w:
        x0 = -Vi / w
        if 0 < x0 < L:
            cand.append(x0)
    return max(abs(M(x)) for x in cand)


def construir(p: Edificio):
    """Arma el modelo en OpenSees. Devuelve diccionarios de nodos, elementos y datos auxiliares."""
    ops.wipe()
    ops.model("basic", "-ndm", 2, "-ndf", 3)

    ys = [0.0] + [p.H1 + k * p.H for k in range(p.pisos)]  # cota de cada nivel
    nodos = {}
    tag = 1
    for j, y in enumerate(ys):
        for i in range(p.vanos + 1):
            ops.node(tag, i * p.L, y)
            nodos[(i, j)] = tag
            tag += 1
    base = [nodos[(i, 0)] for i in range(p.vanos + 1)]

    # --- Apoyos: empotrado o resortes de suelo bajo cada zapata ---
    s = SUELOS[p.suelo]
    resortes = None
    if s["G"] is None:
        for n in base:
            ops.fix(n, 1, 1, 1)
    else:
        G, nu, B, Lz = s["G"], s["nu"], p.zap_B, p.zap_L
        r0 = math.sqrt(B * Lz / math.pi)                    # radio equivalente por área
        rr = (4 * (Lz * B ** 3 / 12) / math.pi) ** 0.25     # radio equivalente por inercia (balanceo en el plano)
        kv = 4 * G * r0 / (1 - nu)
        kh = 8 * G * r0 / (2 - nu)
        kr = 8 * G * rr ** 3 / (3 * (1 - nu))
        resortes = dict(kv=kv, kh=kh, kr=kr)
        ops.uniaxialMaterial("Elastic", 101, kh)
        ops.uniaxialMaterial("Elastic", 102, kv)
        ops.uniaxialMaterial("Elastic", 103, kr)
        for n in base:
            x, y = ops.nodeCoord(n)
            ops.node(TAG_SUELO + n, x, y)
            ops.fix(TAG_SUELO + n, 1, 1, 1)
            ops.element("zeroLength", TAG_SUELO + n, TAG_SUELO + n, n, "-mat", 101, 102, 103, "-dir", 1, 2, 3)

    # --- Masas (para modal y sismo): carga gravitatoria / g en los nudos de piso ---
    for j in range(1, p.pisos + 1):
        for i in range(p.vanos + 1):
            trib = p.L / 2 if i in (0, p.vanos) else p.L
            m = (p.w or 20.0) * trib / g
            ops.mass(nodos[(i, j)], m, m, 0.0)

    # --- Elementos ---
    E = 4700 * math.sqrt(p.fc) * 1000  # kPa (ACI 318)
    ops.geomTransf("Linear", 1)
    elems = []
    e = 1

    def agregar(ni, nj, tipo, piso, por_defecto):
        nonlocal e
        sec = p.secciones.get(e, por_defecto)
        A, I = sec.b * sec.h, sec.b * sec.h ** 3 / 12
        ops.element("elasticBeamColumn", e, ni, nj, A, E, I, 1)
        elems.append(dict(id=e, i=ni, j=nj, tipo=tipo, piso=piso, b=sec.b, h=sec.h,
                          A=A, S=sec.b * sec.h ** 2 / 6, EI=E * I,
                          w=-p.w if tipo == "viga" else 0.0, editado=e in p.secciones))
        e += 1

    for j in range(p.pisos):
        for i in range(p.vanos + 1):
            agregar(nodos[(i, j)], nodos[(i, j + 1)], "columna", j + 1, p.col)
    for j in range(1, p.pisos + 1):
        for i in range(p.vanos):
            agregar(nodos[(i, j)], nodos[(i + 1, j)], "viga", j, p.vig)

    return dict(ys=ys, nodos=nodos, base=base, elems=elems, E=E, resortes=resortes)


def cargas_laterales(p: Edificio, ys):
    """Fuerza lateral por nivel [kN], aplicada en el nudo de barlovento (izquierda)."""
    F = []
    if p.lateral == "viento":
        alfa = TERRENOS[p.terreno]
        for j in range(1, p.pisos + 1):
            arriba = (ys[j + 1] - ys[j]) / 2 if j < p.pisos else 0.0
            trib = (ys[j] - ys[j - 1]) / 2 + arriba
            q = 0.613 * p.viento_v ** 2 * (max(ys[j], 5.0) / 10) ** (2 * alfa) / 1000  # kPa
            F.append(dict(piso=j, y=ys[j], F=q * 1.3 * p.ancho * trib, q=q))       # Cp barlovento+sotavento = 1.3
    elif p.lateral == "sismo":
        Wp = (p.w or 20.0) * p.L * p.vanos                    # peso por piso [kN]
        V = p.cs * Wp * p.pisos
        suma = sum(Wp * ys[j] for j in range(1, p.pisos + 1))
        for j in range(1, p.pisos + 1):
            F.append(dict(piso=j, y=ys[j], F=V * Wp * ys[j] / suma))
    return F


def analizar(p: Edificio) -> dict:
    m = construir(p)
    nodos, base, elems, ys = m["nodos"], m["base"], m["elems"], m["ys"]
    estructura = sorted(nodos.values())
    s = SUELOS[p.suelo]

    # --- Modal ---
    n_modos = max(2, min(max(p.modos, 2), p.pisos * 2))
    lam = ops.eigen("-fullGenLapack", n_modos)
    omegas = [math.sqrt(l) for l in lam]
    modos = [dict(n=k, T=2 * math.pi / math.sqrt(l),
                  forma={n: ops.nodeEigenvector(n, k) for n in estructura})
             for k, l in enumerate(lam[:p.modos], start=1)]

    # --- Estático: gravedad + lateral ---
    lat = cargas_laterales(p, ys)
    ops.timeSeries("Linear", 1)
    ops.pattern("Plain", 1, 1)
    for c in lat:
        ops.load(nodos[(0, c["piso"])], c["F"], 0.0, 0.0)
    for el in elems:
        if el["tipo"] == "viga" and p.w:
            ops.eleLoad("-ele", el["id"], "-type", "-beamUniform", -p.w)
    ops.system("BandGeneral")
    ops.numberer("RCM")
    ops.constraints("Plain")
    ops.integrator("LoadControl", 1.0)
    ops.algorithm("Linear")
    ops.analysis("Static")
    if ops.analyze(1) != 0:
        raise RuntimeError("El análisis estático no convergió")
    ops.reactions()

    nodos_out = []
    for n in estructura:
        x, y = ops.nodeCoord(n)
        nodos_out.append(dict(id=n, x=x, y=y, u=ops.nodeDisp(n), apoyo=(n in base)))

    sigma_adm = 0.45 * p.fc * 1000  # kPa, esfuerzo admisible simplificado en compresión por flexión
    for el in elems:
        f = ops.eleResponse(el["id"], "localForce")
        L = math.dist(ops.nodeCoord(el["i"]), ops.nodeCoord(el["j"]))
        el["f"] = f
        el["sigma"] = abs(f[0]) / el["A"] + momento_max(f, el["w"], L) / el["S"]
        el["util"] = el["sigma"] / sigma_adm

    # --- Zapatas: reacciones, presiones y movimientos ---
    zapatas = []
    for n in base:
        rx, ry, mz = ops.nodeReaction(TAG_SUELO + n if m["resortes"] else n)
        A, Sz = p.zap_B * p.zap_L, p.zap_L * p.zap_B ** 2 / 6
        qmax, qmin = ry / A + abs(mz) / Sz, ry / A - abs(mz) / Sz
        u = ops.nodeDisp(n)
        zapatas.append(dict(nodo=n, x=ops.nodeCoord(n)[0], V=-rx, N=ry, M=mz, qmax=qmax, qmin=qmin,
                            asentamiento_mm=-1000 * u[1], giro=u[2],
                            cumple=(s["qadm"] is None or qmax <= s["qadm"])))

    derivas = [(ops.nodeDisp(nodos[(0, j)], 1) - ops.nodeDisp(nodos[(0, j - 1)], 1)) / (ys[j] - ys[j - 1])
               for j in range(1, p.pisos + 1)]
    techo = nodos[(0, p.pisos)]
    resumen = dict(
        desp_techo_mm=1000 * ops.nodeDisp(techo, 1),
        deriva_max=max(map(abs, derivas)),
        deriva_lim={"viento": 1 / 400, "sismo": 0.007}.get(p.lateral),
        derivas=derivas,
        corte_basal=sum(c["F"] for c in lat),
        peso=sum(z["N"] for z in zapatas),
        q_max=max(z["qmax"] for z in zapatas),
        q_adm=s["qadm"],
        util_max=max(el["util"] for el in elems),
        T1=modos[0]["T"] if modos else 2 * math.pi / omegas[0],
        E_MPa=m["E"] / 1000,
        resortes=m["resortes"],
    )

    sismo = analisis_sismico(p, m, estructura, omegas) if p.sismo else None

    return dict(nodos=nodos_out, elementos=elems, zapatas=zapatas, cargas=lat, modos=modos, sismo=sismo,
                resumen=resumen, suelo=dict(clave=p.suelo, **s), zap=dict(B=p.zap_B, L=p.zap_L),
                lateral=p.lateral)


def analisis_sismico(p: Edificio, m: dict, estructura: list, omegas: list, cuadros_por_seg: int = 25) -> dict:
    """Historia en el tiempo: gravedad constante + registro de Tabas en la base (dirección X)."""
    nodos, base, elems = m["nodos"], m["base"], m["elems"]
    techo = nodos[(0, p.pisos)]
    apoyos = [TAG_SUELO + n for n in base] if m["resortes"] else base

    # 1) Estado inicial + solo gravedad (sin la carga lateral estática)
    ops.wipeAnalysis()
    ops.remove("loadPattern", 1)
    ops.reset()
    ops.timeSeries("Linear", 10)
    ops.pattern("Plain", 10, 10)
    for el in elems:
        if el["tipo"] == "viga" and p.w:
            ops.eleLoad("-ele", el["id"], "-type", "-beamUniform", -p.w)
    ops.system("BandGeneral")
    ops.numberer("RCM")
    ops.constraints("Plain")
    ops.integrator("LoadControl", 1.0)
    ops.algorithm("Linear")
    ops.analysis("Static")
    ops.analyze(1)
    ops.loadConst("-time", 0.0)
    ops.wipeAnalysis()

    # 2) Amortiguamiento de Rayleigh (modos 1 y 2) y excitación en la base
    w1, w2 = omegas[0], omegas[1]
    ops.rayleigh(p.amort * 2 * w1 * w2 / (w1 + w2), 0.0, 0.0, p.amort * 2 / (w1 + w2))
    n_pasos = min(len(REGISTRO), int(round(p.sismo_dur / DT_REG)))
    ops.timeSeries("Path", 2, "-dt", DT_REG, "-values", *REGISTRO[:n_pasos], "-factor", g * p.sismo_factor)
    ops.pattern("UniformExcitation", 2, 1, "-accel", 2)

    ops.system("BandGeneral")
    ops.numberer("RCM")
    ops.constraints("Plain")
    ops.integrator("Newmark", 0.5, 0.25)
    ops.algorithm("Linear")
    ops.analysis("Transient")

    cada = max(1, int(round(1 / (cuadros_por_seg * DT_REG))))
    cuadros, t, u_techo, v_base, acc = [], [], [], [], []
    for k in range(n_pasos):
        if ops.analyze(1, DT_REG) != 0:
            raise RuntimeError(f"El análisis dinámico falló en t = {k * DT_REG:.2f} s")
        if k % cada == 0:
            ops.reactions("-dynamic")
            t.append(round(ops.getTime(), 4))
            cuadros.append([[round(c, 7) for c in ops.nodeDisp(n)] for n in estructura])
            u_techo.append(1000 * ops.nodeDisp(techo, 1))
            v_base.append(-sum(ops.nodeReaction(n, 1) for n in apoyos))
            acc.append(REGISTRO[k] * p.sismo_factor)

    return dict(nodos=estructura, dt=cada * DT_REG, t=t, cuadros=cuadros,
                u_techo_mm=u_techo, corte_basal=v_base, acc_g=acc,
                max_u_techo_mm=max(map(abs, u_techo)), max_corte=max(map(abs, v_base)),
                pga_g=max(abs(a) for a in REGISTRO[:n_pasos]) * p.sismo_factor,
                registro="Tabas, Irán 1978 (componente FN)")


@app.post("/api/analizar")
def api_analizar(p: Edificio):
    with _lock:
        try:
            return analizar(p)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/opciones")
def api_opciones():
    return dict(suelos={k: v["nombre"] for k, v in SUELOS.items()}, terrenos=list(TERRENOS))


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "index.html")
