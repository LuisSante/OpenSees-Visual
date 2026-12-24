"""Estudio paramétrico de la tesis: genera los CSV de Tesis/data con el mismo código del software.

Uso (desde la carpeta backend):  uv run python ../Tesis/scripts/estudio_parametrico.py
"""

import csv
import math
import time
from dataclasses import replace
from pathlib import Path

from opensees_visual.api.dependencies import get_records, get_solver
from opensees_visual.domain.builders import FrameBuilder
from opensees_visual.domain.loads import StoryForce
from opensees_visual.domain.soil import SOILS
from opensees_visual.schemas.requests import AnalysisRequest
from opensees_visual.schemas.requests3d import Analysis3DRequest
from opensees_visual.services import analysis_service as svc2d
from opensees_visual.services import mappers
from opensees_visual.services.analysis3d_service import Analysis3DService
from opensees_visual.services.analysis_service import AnalysisService

OUT = Path(__file__).resolve().parent.parent / "data"
SOLVER, RECORDS = get_solver(), get_records()
S2D, S3D = AnalysisService(SOLVER, RECORDS), Analysis3DService(SOLVER, RECORDS)
NO_TH = {"enabled": False}


def write(name: str, rows: list[dict]) -> None:
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    print(f"  {name}: {len(rows)} filas")


def run2d(body: dict):
    body = {"dynamics": {"time_history": NO_TH}} | body
    return S2D.analyze(AnalysisRequest.model_validate(body))


def run3d(body: dict):
    return S3D.analyze(Analysis3DRequest.model_validate({"time_history": NO_TH} | body))


def verificacion_portico() -> None:
    """Pórtico de un piso y un vano empotrado: rigidez y periodo frente a la solución analítica
    k = 24·E·Ic/h³ · (12ρ + 1)/(12ρ + 4), con ρ = (Ib/L)/(2·Ic/h) (Chopra, 2014, ec. 1.3.5)."""
    rows = []
    for span, beam_h in [(4.0, 0.40), (6.0, 0.60), (8.0, 0.80), (6.0, 0.30)]:
        req = AnalysisRequest.model_validate(
            {
                "geometry": {"stories": 1, "bays": 1, "span": span, "story_height": 3.0, "first_story_height": 3.0},
                "sections": {"column": {"b": 0.4, "h": 0.4}, "beam": {"b": 0.3, "h": beam_h}},
                "foundation": {"soil": "rigid"},
            }
        )
        spec = mappers.to_building_spec(req)
        frame = FrameBuilder().build(spec)
        E = spec.concrete.elastic_modulus_kpa
        Ic, Ib, h = spec.column_section.inertia, spec.beam_section.inertia, 3.0
        rho = (Ib / span) / (2 * Ic / h)
        k_an = 24 * E * Ic / h**3 * (12 * rho + 1) / (12 * rho + 4)
        F = 100.0
        static = SOLVER.run_static(frame, None, [StoryForce(1, h, F)])
        top = [static.displacements[frame.node_at(a, 1).id][0] for a in (0, 1)]
        k_num = F / (sum(top) / 2)
        mass = sum(m.mass for m in frame.masses)
        T_an = 2 * math.pi * math.sqrt(mass / k_an)
        T_num = SOLVER.run_modal(frame, None, 1).modes[0].period
        rows.append(
            dict(
                L=span, hv=beam_h, rho=rho, k_analitica=k_an, k_opensees=k_num, error_k=k_num / k_an - 1,
                T_analitico=T_an, T_opensees=T_num, error_T=T_num / T_an - 1,
            )
        )
    write("verificacion_portico.csv", rows)


def verificacion_e030() -> None:
    """Cálculo manual del estático equivalente para el edificio por defecto frente al software."""
    r = run2d({})
    sx = r.seismic
    P = (4.0 + 0.25 * 2.0) * 5.0 * 18 * 4
    C = 2.5 if sx.T < 0.6 else 2.5 * 0.6 / sx.T
    V = 0.45 * 1.0 * C * 1.05 / 8 * P
    write(
        "verificacion_e030.csv",
        [dict(T=sx.T, P_manual=P, P_software=sx.weight, C_manual=C, C_software=sx.C, V_manual=V, V_software=sx.base_shear,
              Fi=";".join(f"{f.force:.2f}" for f in r.static.story_forces), reaccion=sum(f.shear for f in r.static.footings))],
    )


def barrido_suelos() -> None:
    """Edificio por defecto sobre cada suelo; con ISE (resortes) y empotrado con el mismo perfil S."""
    rows = []
    for key, soil in SOILS.items():
        r = run2d({"foundation": {"soil": key}})
        fixed = SOILS["rigid"]
        original = svc2d.get_soil
        svc2d.get_soil = lambda k, s=soil, f=fixed: replace(s, shear_modulus_kpa=None) if k == s.key else original(k)
        try:
            rf = run2d({"foundation": {"soil": key}})
        finally:
            svc2d.get_soil = original
        sx, sp = r.seismic, r.seismic.spectral
        rows.append(
            dict(
                suelo=key, perfil=soil.profile, G=soil.shear_modulus_kpa or 0.0,
                S=sx.S, TP=sx.TP, T_ise=sx.T, T_empotrado=rf.seismic.T, C=sx.C,
                V_estatico=sx.base_shear, V_dinamico=sp.base_shear, deriva_ise=sp.max_drift,
                deriva_empotrado=rf.seismic.spectral.max_drift, techo_ise=sp.displacements_mm[-1],
                techo_empotrado=rf.seismic.spectral.displacements_mm[-1], q_max=r.summary.max_bearing_pressure,
                q_adm=soil.allowable_bearing_kpa or 0.0,
            )
        )
    write("barrido_suelos.csv", rows)


def barrido_altura() -> None:
    rows = []
    for n in range(2, 13):
        for soil in ("rigid", "medium"):
            t0 = time.perf_counter()
            r = run2d({"geometry": {"stories": n}, "foundation": {"soil": soil}})
            dt = time.perf_counter() - t0
            sx, sp = r.seismic, r.seismic.spectral
            rows.append(
                dict(
                    pisos=n, suelo=soil, hn=sx.height, T_modal=sx.T, T_empirico=sx.empirical_period,
                    V_estatico=sx.base_shear, V_dinamico=sp.base_shear, razon=sp.base_shear / sx.base_shear,
                    escala=sp.scale_factor, modos=sp.modes_used, masa=sp.mass_ratio, deriva=sp.max_drift,
                    estatico_permitido=int(sx.static_allowed), tiempo=dt,
                )
            )
    write("barrido_altura.csv", rows)


def barrido_excentricidad() -> None:
    rows = []
    for e in [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]:
        r = run3d({"loads": {"mass_eccentricity": e}})
        sx = r.seismic
        rows.append(
            dict(
                e=e, razon_torsion=r.summary.torsion_ratio, Ip=sx.Ip, R=sx.R, V=sx.base_shear,
                deriva=r.summary.max_drift, factor=r.summary.drift_factor,
                estado=next(c.status for c in r.checks if c.key == "torsion"),
            )
        )
    write("barrido_excentricidad.csv", rows)


def barrido_piso_blando() -> None:
    rows = []
    for h1 in [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]:
        r = run2d({"geometry": {"first_story_height": h1}})
        sx = r.seismic
        k = sx.story_stiffness
        rows.append(
            dict(
                h1=h1, K1_K2=k[0] / k[1], K1_prom=k[0] / (sum(k[1:4]) / 3), Ia=sx.Ia, R=sx.R,
                V=sx.base_shear, deriva=sx.spectral.max_drift, T=sx.T,
            )
        )
    write("barrido_piso_blando.csv", rows)


def tiempo_historia() -> None:
    rows = []
    for soil in ("rigid", "stiff", "medium"):
        r = S2D.analyze(AnalysisRequest.model_validate({"foundation": {"soil": soil}}))
        sx, th = r.seismic, r.time_history
        elastic = sx.spectral.displacements_mm[-1] / 0.75  # Δinel = 0.75·R·Δ(R) → Δelástico = Δinel/0.75
        rows.append(
            dict(
                suelo=soil, T=sx.T, escala=th.record_scale, Sa_objetivo=th.target_sa, pga=th.pga,
                techo_th=th.max_roof_displacement_mm, techo_espectral_elastico=elastic,
                techo_inelastico=sx.spectral.displacements_mm[-1], V_th=th.max_base_shear, V_espectral_R1=sx.spectral.base_shear * sx.R,
            )
        )
    write("tiempo_historia.csv", rows)


def rendimiento() -> None:
    rows = []
    for n in (4, 8, 12):
        for dim in ("2D", "3D"):
            for th in (False, True):
                t0 = time.perf_counter()
                if dim == "2D":
                    S2D.analyze(AnalysisRequest.model_validate({"geometry": {"stories": n}, "dynamics": {"time_history": {"enabled": th}}}))
                else:
                    S3D.analyze(Analysis3DRequest.model_validate({"geometry": {"stories": n}, "time_history": {"enabled": th}}))
                rows.append(dict(pisos=n, modelo=dim, tiempo_historia=int(th), segundos=time.perf_counter() - t0))
    write("rendimiento.csv", rows)


if __name__ == "__main__":
    for step in (verificacion_portico, verificacion_e030, barrido_suelos, barrido_altura, barrido_excentricidad,
                 barrido_piso_blando, tiempo_historia, rendimiento):
        print(step.__name__)
        step()
