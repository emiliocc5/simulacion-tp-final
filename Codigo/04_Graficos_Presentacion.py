"""04 | Gráficos de la presentación.

Genera las imágenes de la presentación a partir de los CSV de `Datos` y `Resultados_Liquidez`.
Ejecutar después de 01, 02 y 03 (la jornada ilustrativa sale de la sección 7 del notebook 03).

Cada figura tiene el tamaño exacto (en pulgadas) del marco que ocupa en la diapositiva, de modo que
los tamaños de fuente en puntos coinciden con los del resto de la presentación.

Uso:
    python Codigo/04_Graficos_Presentacion.py
Variables de entorno opcionales:
    TP_LIQUIDEZ_ROOT  raíz del proyecto (por defecto, la carpeta que contiene `Codigo`)
    TP_FUENTES        carpeta con archivos .ttf adicionales (por ejemplo Carlito, métrica de Calibri)
"""

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter, MultipleLocator
from scipy import stats

ROOT = Path(os.environ.get("TP_LIQUIDEZ_ROOT", Path(__file__).resolve().parent.parent))
DATOS = ROOT / "Datos"
PROC = DATOS / "procesados_liquidez"
RES = ROOT / "Resultados_Liquidez"
SALIDA = ROOT / "Presentacion" / "graficos"
DPI = 250

VERDE = "#00897A"
NARANJA = "#E8702A"
GRIS_OSCURO = "#4C5B58"
GRIS_CLARO = "#9DAAA7"
FONDO_CLARO = "#EAF2F0"
TITULO = "#12302D"
TEXTO = "#52635F"
GRILLA = "#D9DEDD"
MENOS = "−"

ELEGIDA = "sens_LF_alto"
CENTRAL = "central"
REFERENCIA = "referencia_sin_fondeo"


def configurar_estilo():
    carpeta = os.environ.get("TP_FUENTES")
    if carpeta:
        for archivo in Path(carpeta).glob("*.ttf"):
            font_manager.fontManager.addfont(str(archivo))
    disponibles = {fuente.name for fuente in font_manager.fontManager.ttflist}
    plt.rcParams.update(
        {
            "font.family": next(f for f in ["Calibri", "Carlito", "DejaVu Sans"] if f in disponibles),
            "font.size": 14,
            "axes.edgecolor": GRILLA,
            "axes.labelcolor": TEXTO,
            "axes.labelsize": 14,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.axisbelow": True,
            "grid.color": GRILLA,
            "grid.linewidth": 1,
            "xtick.color": TEXTO,
            "ytick.color": TEXTO,
            "xtick.labelsize": 14,
            "ytick.labelsize": 14,
            "ytick.left": False,
            "legend.frameon": False,
            "legend.fontsize": 14,
            "savefig.transparent": True,
        }
    )


def coma(valor, decimales=0):
    texto = f"{abs(valor):,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return (MENOS if valor < 0 else "") + texto


def formato(decimales=0, sufijo="", prefijo=""):
    return FuncFormatter(lambda v, _: f"{prefijo}{coma(v, decimales)}{sufijo}")


def guardar(fig, nombre):
    SALIDA.mkdir(parents=True, exist_ok=True)
    fig.savefig(SALIDA / nombre, dpi=DPI)
    plt.close(fig)
    print("Generado", SALIDA / nombre)


def eje_horario(ax):
    ax.set_xlim(0, 720)
    ax.set_xticks(range(0, 721, 120))
    ax.set_xticklabels([f"{8 + m // 60} h" for m in range(0, 721, 120)])


def traza_ilustrativa():
    traza = pd.read_csv(RES / "traza_ilustrativa_v2.csv")
    return {nombre: grupo.reset_index(drop=True) for nombre, grupo in traza.groupby("escenario")}


def escalon(traza, columna, inicial):
    """Serie escalonada en millones desde la apertura (T=0, valor inicial) hasta el cierre."""
    t = np.concatenate([[0.0], traza["T"].to_numpy(), [720.0]])
    v = traza[columna].to_numpy() / 1e6
    return t, np.concatenate([[inicial / 1e6], v, [v[-1]]])


def liquidez_inicial(nombre):
    config = json.loads((RES / "configuracion_v2.json").read_text(encoding="utf-8"))
    return config["escenarios"][nombre]["LI"]


def portada(trazas):
    t, saldo = escalon(trazas[ELEGIDA], "SL", liquidez_inicial(ELEGIDA))
    fig = plt.figure(figsize=(13.33, 2.95))
    ax = fig.add_axes([0, 0.04, 1, 0.92])
    ax.step(t, saldo, where="post", color=VERDE, linewidth=3.2)
    ax.set_xlim(0, 720)
    rango = saldo.max() - saldo.min()
    ax.set_ylim(saldo.min() - 0.05 * rango, saldo.max() + 0.05 * rango)
    ax.axis("off")
    guardar(fig, "d01_portada.png")


def jornada_real():
    mov = pd.read_csv(DATOS / "movimientos.csv", parse_dates=["fecha_hora"])
    dia = mov[mov.jornada.eq(36)].sort_values("fecha_hora")
    minutos = (dia.fecha_hora - dia.fecha_hora.dt.normalize()).dt.total_seconds() / 60 - 480
    neto = np.where(dia.tipo_movimiento.eq("INGRESO"), 1, -1) * dia.monto_ars / 1e6
    t = np.concatenate([[0.0], minutos.to_numpy(), [720.0]])
    acumulado = np.concatenate([[0.0], np.cumsum(neto), [np.sum(neto)]])

    fig = plt.figure(figsize=(12.10, 5.45))
    ax = fig.add_axes([0.08, 0.1, 0.78, 0.86])
    ax.step(t, acumulado, where="post", color=VERDE, linewidth=3)
    eje_horario(ax)
    ax.set_ylim(-950, 400)
    ax.set_yticks(range(-800, 401, 200))
    ax.yaxis.set_major_formatter(formato())
    ax.set_ylabel("Millones de ARS")
    i_min = int(np.argmin(acumulado))
    ax.scatter([t[i_min]], [acumulado[i_min]], s=160, color=NARANJA, zorder=3, edgecolor="white", linewidth=2)
    ax.annotate(f"Faltan\n${coma(-acumulado[i_min])} M", (t[i_min], acumulado[i_min]), xytext=(0, -18),
                textcoords="offset points", ha="center", va="top", fontsize=22, fontweight="bold", color=TITULO)
    ax.scatter([720], [acumulado[-1]], s=160, color=VERDE, zorder=3, edgecolor="white", linewidth=2, clip_on=False)
    ax.annotate(f"Cierra en\n+${coma(acumulado[-1])} M", (720, acumulado[-1]), xytext=(14, 0),
                textcoords="offset points", ha="left", va="center", fontsize=22, fontweight="bold", color=TITULO,
                annotation_clip=False)
    guardar(fig, "d02_jornada_36.png")


def costos_por_saldo():
    piloto = pd.read_csv(RES / "resumen_piloto_v2.csv").set_index("escenario")
    casos = [("sens_LI_baja", "$250 M"), (CENTRAL, "$400 M"), ("sens_LI_alta", "$500 M")]
    co = np.array([piloto.loc[c, "CO"] for c, _ in casos]) / 1e6
    cf = np.array([piloto.loc[c, "CF"] for c, _ in casos]) / 1e6

    fig = plt.figure(figsize=(8.10, 5.45))
    ax = fig.add_axes([0.11, 0.17, 0.87, 0.71])
    x = np.arange(len(casos))
    ax.bar(x, co, width=0.62, color=VERDE, label="Costo de oportunidad (saldo inmovilizado)")
    ax.bar(x, cf, width=0.62, bottom=co, color=NARANJA, label="Costo de financiamiento (deuda)")
    for i in x:
        ax.text(i, co[i] / 2, coma(co[i], 2), ha="center", va="center", color="white", fontsize=18, fontweight="bold")
        ax.text(i, co[i] + cf[i] / 2, coma(cf[i], 2), ha="center", va="center", color=TITULO, fontsize=18,
                fontweight="bold")
    ax.set_xticks(x, [etiqueta for _, etiqueta in casos], fontsize=18)
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel("Saldo inicial")
    ax.set_ylim(0, 4)
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.yaxis.set_major_formatter(formato())
    ax.set_ylabel("Millones de ARS por mes")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=13, handlelength=1, columnspacing=1.2)
    guardar(fig, "d03_costos_por_saldo.png")


def cdf_fdp(modelo, x):
    familia, p = modelo["familia"], modelo["parametros"]
    if familia == "mezcla_lognormal":
        return sum(w * stats.norm.cdf((np.log(x) - m) / s) for w, m, s in zip(p["pesos"], p["mu"], p["sigma"]))
    distribucion = {"exponencial": stats.expon, "gamma": stats.gamma, "lognormal": stats.lognorm,
                    "weibull": stats.weibull_min}[familia]
    return distribucion.cdf(x, *p)


def ajuste_egresos():
    parametros = json.loads((PROC / "v2" / "parametros_fdp_v2.json").read_text(encoding="utf-8"))
    mov = pd.read_csv(PROC / "movimientos_procesados.csv")
    prueba = mov[mov.particion.eq("prueba") & mov.tipo_movimiento.eq("EGRESO")]
    centros = np.arange(0.3, 2.71, 0.2)  # log10 de millones de ARS
    bordes = np.concatenate([centros - 0.1, [centros[-1] + 0.1]])
    log_montos = np.clip(np.log10(prueba.monto_ars / 1e6), bordes[0], bordes[-1] - 1e-9)
    observados, _ = np.histogram(log_montos, bins=bordes)
    esperados = np.zeros(len(centros))
    for franja, grupo in prueba.groupby("franja"):
        cdf = cdf_fdp(parametros["fdp"][f"ME_{franja}"], 10 ** bordes * 1e6)
        cdf[0], cdf[-1] = 0.0, 1.0  # los extremos acumulan las colas, como el histograma
        esperados += len(grupo) * np.diff(cdf)

    fig = plt.figure(figsize=(8.00, 4.90))
    ax = fig.add_axes([0.1, 0.17, 0.88, 0.73])
    x = np.arange(len(centros))
    ax.bar(x, observados, width=0.6, color=GRIS_CLARO, label=f"Egresos observados (prueba, n = {len(prueba)})")
    ax.plot(x, esperados, color=VERDE, linewidth=3.5, label="Esperado según las FDP")
    ax.set_xticks(x, [coma(10 ** c) for c in centros])
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel("Monto del egreso (millones de ARS, escala logarítmica)")
    ax.set_ylabel("Cantidad de pagos")
    ax.yaxis.set_major_locator(MultipleLocator(40))
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=13, handlelength=1.4)
    guardar(fig, "d05_ajuste_egresos.png")

    montos = np.sort(prueba.monto_ars.to_numpy())[::-1]
    cantidad = int(np.ceil(0.05 * len(montos)))
    participacion = montos[:cantidad].sum() / montos.sum()
    fig = plt.figure(figsize=(3.60, 4.90))
    ax = fig.add_axes([0.04, 0.27, 0.92, 0.7])
    ax.bar([0, 1], [1, 1], width=0.72, color=FONDO_CLARO)
    ax.bar([0, 1], [cantidad / len(montos), participacion], width=0.72, color=NARANJA)
    ax.set_ylim(0, 1)
    ax.set_xlim(-0.5, 1.5)
    ax.axis("off")
    for i, texto in enumerate([f"{coma(100 * cantidad / len(montos))}% de\nlos pagos",
                                f"{coma(100 * participacion)}% del\ndinero"]):
        ax.text(i, -0.04, texto, ha="center", va="top", fontsize=22, fontweight="bold", color=TITULO,
                transform=ax.transData)
    guardar(fig, "d05_egresos_grandes.png")
    print(f"  Top 5% de egresos de prueba ({cantidad} de {len(montos)}): {participacion:.1%} del monto")


FILAS_EVENTOS = [("llegada", VERDE), ("vencimiento", NARANJA), ("fondeo", NARANJA), ("franja", GRIS_OSCURO),
                 ("revision", GRIS_OSCURO), ("cierre", GRIS_OSCURO)]


def linea_de_eventos(trazas):
    traza = trazas[ELEGIDA]
    # Filas alineadas con los rótulos de la diapositiva: centros a 0,445 + 0,795·k pulgadas del borde superior.
    alto = 5.30
    centro_fila = lambda k: 1 - (0.445 + 0.7955 * k) / alto
    paso = centro_fila(0) - centro_fila(1)
    abajo = centro_fila(5) - paso / 2
    fig = plt.figure(figsize=(8.20, alto))
    ax = fig.add_axes([0.035, abajo, 0.93, 6 * paso])
    for k, (evento, color) in enumerate(FILAS_EVENTOS):
        tiempos = traza.loc[traza.evento.eq(evento), "T"]
        ax.scatter(tiempos, np.full(len(tiempos), 6 - k), s=150, color=color, edgecolor="white", linewidth=1.2,
                   zorder=3, clip_on=False)
    eje_horario(ax)
    ax.set_ylim(0.5, 6.5)
    ax.set_yticks([])
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="x", length=0)
    guardar(fig, "d07_linea_de_eventos.png")


def con_y_sin_fondeo(trazas):
    config = json.loads((RES / "configuracion_v2.json").read_text(encoding="utf-8"))
    reserva = config["escenarios"][ELEGIDA]["RM"] / 1e6
    for nombre, archivo, con_deuda in [(REFERENCIA, "d08_sin_fondeo.png", False),
                                       (ELEGIDA, "d08_politica_elegida.png", True)]:
        fig = plt.figure(figsize=(5.75, 4.20))
        ax = fig.add_axes([0.15, 0.2, 0.82, 0.76])
        t, saldo = escalon(trazas[nombre], "SL", liquidez_inicial(nombre))
        ax.step(t, saldo, where="post", color=VERDE, linewidth=2.6, label="Saldo")
        if con_deuda:
            t, deuda = escalon(trazas[nombre], "FU", 0.0)
            ax.step(t, deuda, where="post", color=NARANJA, linewidth=2.6, label="Deuda de fondeo")
            ax.axhline(reserva, color=GRIS_OSCURO, linestyle=(0, (5, 3)), linewidth=1.8, label="Reserva mínima")
        eje_horario(ax)
        ax.set_ylim(0, 800)
        ax.yaxis.set_major_locator(MultipleLocator(200))
        ax.yaxis.set_major_formatter(formato())
        ax.set_ylabel("Millones de ARS")
        ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.1), ncol=3, fontsize=13, handlelength=1.4,
                  columnspacing=1)
        guardar(fig, archivo)


def seleccion_piloto():
    piloto = pd.read_csv(RES / "resumen_piloto_v2.csv").set_index("escenario")
    config = json.loads((RES / "configuracion_v2.json").read_text(encoding="utf-8"))
    escala = piloto.drop(index=REFERENCIA)
    limite = piloto.PI.min() + config["tolerancia_PI"]
    admisible = escala.PI.le(limite)

    fig = plt.figure(figsize=(12.10, 4.35))
    ax = fig.add_axes([0.075, 0.17, 0.91, 0.8])
    ax.axvspan(0, limite, color=FONDO_CLARO, zorder=0)
    ax.text(0.04, 3.47, "Zona admisible", ha="left", va="top", fontsize=16, color=TEXTO)
    ax.scatter(escala.PI[~admisible], escala.CT[~admisible] / 1e6, s=170, color=GRIS_CLARO, edgecolor="white",
               linewidth=1.2, zorder=2)
    otros = admisible & ~escala.index.isin([ELEGIDA])
    ax.scatter(escala.PI[otros], escala.CT[otros] / 1e6, s=170, color=GRIS_OSCURO, edgecolor="white", linewidth=1.2,
               zorder=2)
    elegido = escala.loc[ELEGIDA]
    ax.scatter([elegido.PI], [elegido.CT / 1e6], s=480, color=VERDE, edgecolor="white", linewidth=2, zorder=3)
    ax.annotate("Elegida", (elegido.PI, elegido.CT / 1e6), xytext=(0, -20), textcoords="offset points", ha="center",
                va="top", fontsize=18, fontweight="bold", color=TITULO)
    ax.set_xlim(0, 3)
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.xaxis.set_major_formatter(formato(1))
    ax.set_xlabel("Pagos fuera de plazo (%)")
    ax.set_ylim(2.4, 3.5)
    ax.set_yticks(np.arange(2.5, 3.51, 0.25))
    ax.yaxis.set_major_formatter(formato(2))
    ax.set_ylabel("Costo total (M ARS/mes)")
    ax.tick_params(axis="x", length=0)
    guardar(fig, "d09_seleccion_piloto.png")


def confirmacion():
    conf = pd.read_csv(RES / "resumen_confirmacion_v2.csv").set_index("escenario")
    fig = plt.figure(figsize=(5.80, 4.90))
    ax = fig.add_axes([0.13, 0.17, 0.85, 0.8])
    casos = [(REFERENCIA, "Sin fondeo", GRIS_OSCURO), (CENTRAL, "Tope $600 M\n(central)", GRIS_CLARO),
             (ELEGIDA, "Tope $800 M\n(elegida)", VERDE)]
    valores = [conf.loc[c, "PI"] for c, _, _ in casos]
    ax.bar(range(3), valores, width=0.62, color=[color for *_, color in casos])
    for i, valor in enumerate(valores):
        ax.text(i, valor + 0.25, f"{coma(valor, 2)}%", ha="center", va="bottom", fontsize=22, fontweight="bold",
                color=TITULO)
    ax.set_xticks(range(3), [etiqueta for _, etiqueta, _ in casos])
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 14)
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_formatter(formato(sufijo="%"))
    guardar(fig, "d10_pagos_fuera_de_plazo.png")

    variacion = {v: conf.loc[ELEGIDA, v] / conf.loc[CENTRAL, v] - 1 for v in ["PI", "MFP", "CT"]}
    fig = plt.figure(figsize=(5.70, 4.90))
    ax = fig.add_axes([0.15, 0.17, 0.83, 0.8])
    etiquetas = ["Pagos\natrasados", "Monto fuera\nde plazo", "Costo\ntotal"]
    valores = [100 * variacion[v] for v in ["PI", "MFP", "CT"]]
    ax.bar(range(3), valores, width=0.62, color=[VERDE if v < 0 else NARANJA for v in valores])
    ax.axhline(0, color=TEXTO, linewidth=1.2)
    for i, valor in enumerate(valores):
        signo = "+" if valor > 0 else ""
        ax.text(i, 4, f"{signo}{coma(valor, 1)}%", ha="center", va="bottom", fontsize=22, fontweight="bold",
                color=TITULO)
    ax.set_xticks(range(3), etiquetas)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.set_ylim(-60, 14)
    ax.yaxis.set_major_locator(MultipleLocator(20))
    ax.yaxis.set_major_formatter(formato(sufijo="%"))
    guardar(fig, "d10_elegida_vs_central.png")


def estres():
    datos = pd.read_csv(RES / "estres_colas_v2.csv")
    medias = datos.groupby(["estres", "escenario"]).PI.mean().unstack()
    casos = [("base", "Condición normal"), ("DF_extremo", "Demoras extremas"), ("ME_extremo", "Egresos extremos"),
             ("ambos", "Ambos")]
    series = [(REFERENCIA, "Sin fondeo", GRIS_OSCURO), (CENTRAL, "Central", GRIS_CLARO), (ELEGIDA, "Elegida", VERDE)]
    fig = plt.figure(figsize=(12.10, 5.45))
    ax = fig.add_axes([0.07, 0.11, 0.92, 0.79])
    ancho = 0.26
    for j, (escenario, etiqueta, color) in enumerate(series):
        valores = [medias.loc[caso, escenario] for caso, _ in casos]
        posiciones = np.arange(len(casos)) + (j - 1) * ancho
        ax.bar(posiciones, valores, width=ancho * 0.92, color=color, label=etiqueta)
        for x, valor in zip(posiciones, valores):
            ax.text(x, valor + 0.3, f"{coma(valor, 1)}%", ha="center", va="bottom", fontsize=16, fontweight="bold",
                    color=TITULO)
    ax.set_xticks(range(len(casos)), [etiqueta for _, etiqueta in casos], fontsize=18)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 20)
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_formatter(formato(sufijo="%"))
    ax.set_ylabel("Pagos fuera de plazo")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=15, handlelength=1)
    guardar(fig, "d11_estres.png")


def main():
    configurar_estilo()
    trazas = traza_ilustrativa()
    portada(trazas)
    jornada_real()
    costos_por_saldo()
    ajuste_egresos()
    linea_de_eventos(trazas)
    con_y_sin_fondeo(trazas)
    seleccion_piloto()
    confirmacion()
    estres()


if __name__ == "__main__":
    main()
