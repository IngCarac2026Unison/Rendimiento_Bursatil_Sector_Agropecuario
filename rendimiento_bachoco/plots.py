"""Gráficas de la historia de datos: la tortilla partida por eslabón de la cadena del maíz."""

from pathlib import Path

from matplotlib.animation import FuncAnimation
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Patch,
    Polygon,
    Rectangle,
    Wedge,
)
import matplotlib.pyplot as plt
import numpy as np

from rendimiento_bachoco.config import FIGURES_DIR

# Paleta: maíz cocido, comal y tinta; un color por eslabón
FONDO = "#fbf6ea"
MAIZ = "#ecc97e"
MAIZ_BORDE = "#c99a4b"
TINTA = "#3b2f24"
TINTA_SUAVE = "#7a6a58"
ESLABONES = {
    "productor": ("#3f8f4f", "#16381c"),
    "mayorista": ("#c9913d", "#5a3a0c"),
    "tortilla": ("#c0392b", "#4a110b"),
}
ETIQUETAS = {
    "productor": "Productor",
    "mayorista": "Margen mayorista",
    "tortilla": "Tortillería y resto",
}


def guardar_figura(
    fig: Figure, nombre: str, carpeta: Path = FIGURES_DIR, svg: bool = False
) -> None:
    """Guarda la figura como PNG (200 dpi) y, opcionalmente, como SVG."""
    carpeta.mkdir(parents=True, exist_ok=True)
    fig.savefig(carpeta / f"{nombre}.png", dpi=200, bbox_inches="tight", facecolor=FONDO)
    if svg:
        fig.savefig(carpeta / f"{nombre}.svg", bbox_inches="tight", facecolor=FONDO)


def _borde_irregular(rng: np.random.Generator, n: int = 720) -> tuple[np.ndarray, np.ndarray]:
    """Ángulos (grados desde las 12, en sentido horario) y radios con un borde ligeramente irregular."""
    ang = np.linspace(0, 360, n, endpoint=False)
    t = np.radians(ang)
    r = np.ones(n)
    for k in (2, 3, 5, 8):
        r += rng.normal(0, 0.012 / k**0.3) * np.sin(k * t + rng.uniform(0, 2 * np.pi))
    return ang, r


def _manchas(
    rng: np.random.Generator, n: int = 70
) -> list[tuple[float, float, float, float, float]]:
    """Manchas tostadas de comal: (x, y, ancho, alto, ángulo)."""
    rad = 0.93 * np.sqrt(rng.uniform(0, 1, n))
    t = rng.uniform(0, 2 * np.pi, n)
    return [
        (
            r * np.cos(a),
            r * np.sin(a),
            rng.uniform(0.05, 0.17),
            rng.uniform(0.03, 0.10),
            rng.uniform(0, 180),
        )
        for r, a in zip(rad, t, strict=True)
    ]


def grafica_tortilla_cadena(
    anio: int,
    productor: float,
    mayorista: float,
    tortilla: float,
    ax: Axes | None = None,
    semilla: int = 7,
    escala: float = 1.0,
) -> Axes:
    """Tortilla partida en el precio por kilo del productor, el margen mayorista y el resto hasta la tortilla."""
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 5.2), facecolor=FONDO)
    rng = np.random.default_rng(semilla)
    ang, r = _borde_irregular(rng)
    manchas = _manchas(rng)
    ang_c, r_c = np.append(ang, 360.0), np.append(r, r[0])

    def punto(a: float) -> np.ndarray:
        rad = np.interp(a, ang_c, r_c)
        return np.array([np.sin(np.radians(a)), np.cos(np.radians(a))]) * rad

    tramos = {
        "productor": productor,
        "mayorista": mayorista - productor,
        "tortilla": tortilla - mayorista,
    }
    inicio = 0.0
    for clave, valor in tramos.items():
        fin = inicio + valor / tortilla * 360
        color, mancha = ESLABONES[clave]
        medio = np.radians((inicio + fin) / 2)
        direccion = np.array([np.sin(medio), np.cos(medio)])
        dentro = (ang > inicio) & (ang < fin)
        vertices = np.vstack(
            [
                [0, 0],
                punto(inicio),
                np.column_stack(
                    [
                        np.sin(np.radians(ang[dentro])) * r[dentro],
                        np.cos(np.radians(ang[dentro])) * r[dentro],
                    ]
                ),
                punto(fin),
            ]
        )
        delta = direccion * 0.05 * escala
        poligono = Polygon(
            vertices * escala + delta,
            closed=True,
            facecolor=color,
            edgecolor=FONDO,
            lw=2.4,
            joinstyle="round",
        )
        ax.add_patch(poligono)
        for mx, my, w, h, a in manchas:
            e = Ellipse(
                (mx * escala + delta[0], my * escala + delta[1]),
                w * escala,
                h * escala,
                angle=a,
                facecolor=mancha,
                alpha=0.3,
                lw=0,
            )
            ax.add_patch(e)
            e.set_clip_path(poligono)
        ancla = direccion * (1.16 * escala) + delta
        ax.text(
            ancla[0],
            ancla[1],
            f"{ETIQUETAS[clave]}\n${valor:.2f} · {valor / tortilla * 100:.0f} %",
            ha="left" if direccion[0] >= 0 else "right",
            va="bottom" if direccion[1] >= 0.2 else ("top" if direccion[1] <= -0.2 else "center"),
            fontsize=11,
            fontweight="bold",
            color=TINTA,
            linespacing=1.3,
        )
        inicio = fin

    ax.text(
        -2.4,
        1.5 * escala + 0.75,
        f"{anio}",
        ha="left",
        va="center",
        fontsize=22,
        fontweight="bold",
        color=TINTA,
    )
    ax.text(
        -2.4,
        1.5 * escala + 0.45,
        f"1 kg de tortilla = ${tortilla:.2f}",
        ha="left",
        va="center",
        fontsize=12,
        color=TINTA_SUAVE,
    )
    ax.set_xlim(-2.5, 2.7)
    ax.set_ylim(-1.3 * escala, 1.5 * escala + 1.0)
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def grafica_tortillas_cadena_comparadas(datos: dict[int, tuple[float, float, float]]) -> Figure:
    """Una tortilla por año con área proporcional al precio del kilo; datos: año a (productor, mayorista, tortilla)."""
    base = min(v[2] for v in datos.values())
    fig, axes = plt.subplots(1, len(datos), figsize=(6.4 * len(datos), 5.2), facecolor=FONDO)
    for ax, (anio, (p, m, t)) in zip(np.atleast_1d(axes), datos.items(), strict=True):
        grafica_tortilla_cadena(anio, p, m, t, ax=ax, escala=float(np.sqrt(t / base)))
    fig.text(
        0.5,
        0.02,
        "Precios por kilo, pesos corrientes. El área de la tortilla es proporcional a su precio.",
        ha="center",
        fontsize=10,
        color=TINTA_SUAVE,
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


def grafica_tortilla_cadena_barras(datos: dict[int, tuple[float, float, float]]) -> Figure:
    """Barras apiladas al 100 %: el kilo de tortilla de cada año partido por eslabón; datos: año a (productor, mayorista, tortilla)."""
    anios = list(datos)
    fig, ax = plt.subplots(figsize=(11, 2.0 + 1.3 * len(anios)), facecolor=FONDO)
    ax.set_facecolor(FONDO)
    alto = 0.52
    texto_claro = {"productor": "white", "mayorista": TINTA, "tortilla": "white"}
    bordes: list[list[float]] = []
    for i, anio in enumerate(anios):
        y = len(anios) - 1 - i
        p, m, t = datos[anio]
        tramos = {"productor": p, "mayorista": m - p, "tortilla": t - m}
        inicio = 0.0
        cortes = []
        for clave, valor in tramos.items():
            ancho = valor / t * 100
            ax.barh(
                y, ancho, left=inicio, height=alto, color=ESLABONES[clave][0],
                edgecolor=FONDO, lw=2.4, zorder=2,
            )
            ax.text(
                inicio + ancho / 2, y, f"${valor:.2f}\n{ancho:.0f} %", ha="center", va="center",
                fontsize=12, fontweight="bold", color=texto_claro[clave], linespacing=1.25, zorder=3,
            )
            inicio += ancho
            cortes.append(inicio)
        bordes.append(cortes[:-1])
        ax.text(-2.5, y + 0.09, f"{anio}", ha="right", va="bottom", fontsize=22,
                fontweight="bold", color=TINTA)
        ax.text(-2.5, y - 0.03, f"1 kg de tortilla = ${t:.2f}", ha="right", va="top",
                fontsize=12, color=TINTA_SUAVE)
    # Líneas que unen los cortes entre eslabones de un año al siguiente
    for i in range(len(anios) - 1):
        y_arriba = len(anios) - 1 - i - alto / 2
        for x0, x1 in zip(bordes[i], bordes[i + 1], strict=True):
            ax.plot([x0, x1], [y_arriba, y_arriba - 1 + alto], color=TINTA_SUAVE,
                    lw=1.2, ls=(0, (2, 2)), zorder=1)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.55, len(anios) - 0.45)
    ax.axis("off")
    fig.legend(
        handles=[Patch(color=ESLABONES[c][0], label=ETIQUETAS[c]) for c in ESLABONES],
        loc="upper center", ncol=3, frameon=False, fontsize=12,
        bbox_to_anchor=(0.6, 0.98), handlelength=1.4, labelcolor=TINTA,
    )
    fig.text(
        0.5, 0.03,
        "Precios por kilo, pesos corrientes. Cada barra es el 100 % del precio del kilo de tortilla de ese año.",
        ha="center", fontsize=10, color=TINTA_SUAVE,
    )
    fig.subplots_adjust(left=0.22, right=0.97, top=0.82, bottom=0.14)
    return fig


def grafica_tortilla_cadena_columnas(datos: dict[int, tuple[float, float, float]]) -> Figure:
    """Columnas apiladas al 100 %: versión vertical de grafica_tortilla_cadena_barras, con el productor abajo."""
    anios = list(datos)
    fig, ax = plt.subplots(figsize=(3.4 + 2.6 * len(anios), 8.2), facecolor=FONDO)
    ax.set_facecolor(FONDO)
    ancho_col = 0.56
    texto_claro = {"productor": "white", "mayorista": TINTA, "tortilla": "white"}
    bordes: list[list[float]] = []
    for x, anio in enumerate(anios):
        p, m, t = datos[anio]
        tramos = {"productor": p, "mayorista": m - p, "tortilla": t - m}
        inicio = 0.0
        cortes = []
        for clave, valor in tramos.items():
            alto = valor / t * 100
            ax.bar(
                x, alto, bottom=inicio, width=ancho_col, color=ESLABONES[clave][0],
                edgecolor=FONDO, lw=2.4, zorder=2,
            )
            ax.text(
                x, inicio + alto / 2, f"${valor:.2f}\n{alto:.0f} %", ha="center", va="center",
                fontsize=13, fontweight="bold", color=texto_claro[clave], linespacing=1.25, zorder=3,
            )
            inicio += alto
            cortes.append(inicio)
        bordes.append(cortes[:-1])
        ax.text(x, 111, f"{anio}", ha="center", va="bottom", fontsize=22,
                fontweight="bold", color=TINTA)
        ax.text(x, 103, f"1 kg de tortilla = ${t:.2f}", ha="center", va="bottom",
                fontsize=12, color=TINTA_SUAVE)
    # Líneas que unen los cortes entre eslabones de un año al siguiente
    for i in range(len(anios) - 1):
        for y0, y1 in zip(bordes[i], bordes[i + 1], strict=True):
            ax.plot([i + ancho_col / 2, i + 1 - ancho_col / 2], [y0, y1], color=TINTA_SUAVE,
                    lw=1.2, ls=(0, (2, 2)), zorder=1)
    ax.set_xlim(-0.5, len(anios) - 0.5)
    ax.set_ylim(0, 122)
    ax.axis("off")
    fig.legend(
        handles=[Patch(color=ESLABONES[c][0], label=ETIQUETAS[c]) for c in reversed(ESLABONES)],
        loc="center left", frameon=False, fontsize=12, bbox_to_anchor=(0.73, 0.45),
        handlelength=1.4, labelcolor=TINTA, labelspacing=1.2,
    )
    fig.text(
        0.5, 0.025,
        "Precios por kilo, pesos corrientes.\nCada columna es el 100 % del precio del kilo de tortilla de ese año.",
        ha="center", fontsize=10, color=TINTA_SUAVE, linespacing=1.4,
    )
    fig.subplots_adjust(left=0.03, right=0.72, top=0.97, bottom=0.09)
    return fig


AZUL_INTL = ("#1f4e79", "#1f4e79")


def _estilo_ejes(ax: Axes) -> None:
    ax.set_facecolor(FONDO)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(TINTA_SUAVE)
    ax.tick_params(colors=TINTA, labelsize=11)
    ax.grid(axis="y", color="#e3d9c3", lw=0.8)
    ax.set_axisbelow(True)


def grafica_parcela(anios: list[int], ingreso: list[float], costo: float) -> Figure:
    """Ingreso bruto por hectárea de riego frente al costo de producción, con la brecha marcada."""
    fig, ax = plt.subplots(figsize=(9, 5), facecolor=FONDO)
    _estilo_ejes(ax)
    x = np.arange(len(anios))
    ax.bar(x, ingreso, width=0.6, color=ESLABONES["productor"][0], zorder=2)
    ax.axhline(costo, color=TINTA, lw=2, ls=(0, (5, 3)), zorder=3)
    ax.text(
        -0.45,
        costo + 1200,
        f"Costo FIRA: ${costo:,.0f} por ha",
        color=TINTA,
        fontsize=11,
        fontweight="bold",
    )
    for xi, v in zip(x, ingreso, strict=True):
        ax.text(
            xi,
            v - 2200,
            f"{v / 1000:.0f} mil",
            ha="center",
            va="top",
            color="white",
            fontsize=10.5,
            fontweight="bold",
            zorder=4,
        )
    # Brecha del último año
    xf, vf = x[-1], ingreso[-1]
    ax.annotate(
        "",
        xy=(xf + 0.42, costo),
        xytext=(xf + 0.42, vf),
        arrowprops={"arrowstyle": "<->", "color": ESLABONES["tortilla"][0], "lw": 2},
    )
    ax.text(
        xf + 0.5,
        (costo + vf) / 2,
        f"Faltan\n${(costo - vf) / 1000:.1f} mil",
        color=ESLABONES["tortilla"][0],
        fontsize=11,
        fontweight="bold",
        va="center",
    )
    ax.set_xticks(x, [str(a) for a in anios])
    ax.set_xlim(-0.6, len(anios) + 0.3)
    ax.set_ylim(0, max(ingreso) * 1.12)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f} mil")
    ax.set_ylabel("Pesos por hectárea", color=TINTA_SUAVE)
    ax.set_title(
        "Ingreso bruto por hectárea de riego frente al costo",
        loc="left",
        color=TINTA,
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout()
    return fig


def grafica_abanico(serie: dict[str, list[float]], anios: list[int], base: int = 2020) -> Figure:
    """Precios por kilo indexados (base = 100): internacional, productor, mayorista y tortilla."""
    colores = {"internacional": AZUL_INTL[0], **{k: v[0] for k, v in ESLABONES.items()}}
    nombres = {
        "internacional": "Internacional (en pesos)",
        "productor": "Productor",
        "mayorista": "Mayorista",
        "tortilla": "Tortilla",
    }
    fig, ax = plt.subplots(figsize=(9.5, 5.2), facecolor=FONDO)
    _estilo_ejes(ax)
    i0 = anios.index(base)
    finales = {}
    for clave, valores in serie.items():
        idx = [v / valores[i0] * 100 for v in valores]
        ax.plot(
            anios,
            idx,
            color=colores[clave],
            lw=2.6,
            marker="o",
            ms=6,
            mec=FONDO,
            mew=1.5,
            zorder=3,
        )
        finales[clave] = idx[-1]
    # Etiquetas directas separadas para que no se encimen
    ys = {}
    for clave, y in sorted(finales.items(), key=lambda kv: kv[1]):
        ys[clave] = max(y, max(ys.values()) + 9) if ys else y
    for clave, y in finales.items():
        ax.text(
            anios[-1] + 0.15,
            ys[clave],
            f"{nombres[clave]} {y:.0f}",
            color=TINTA,
            fontsize=11,
            fontweight="bold",
            va="center",
        )
    ax.axhline(100, color=TINTA_SUAVE, lw=1, zorder=1)
    ax.set_xticks(anios)
    ax.set_xlim(anios[0] - 0.3, anios[-1] + 3.4)
    ax.set_ylabel(f"Índice ({base} = 100)", color=TINTA_SUAVE)
    ax.set_title(
        "El productor sigue al precio internacional; la tortilla no",
        loc="left",
        color=TINTA,
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout()
    return fig


ORO_GRANO = ("#e3b04b", "#a87a1f")
GRIS_GRANO = ("#bdb8ad", "#8a857a")
ROJO_MEXICO = "#b5362a"
OLOTE = "#dcc692"
HOJA_VERDE = ("#8aa653", "#5d7a36")
ALTO_MAZORCA = 1.5


def _ancho_mazorca(y: np.ndarray | float) -> np.ndarray | float:
    """Semiancho de la mazorca a la altura y: ancha al centro y afilada en las puntas."""
    t = np.clip(np.asarray(y, dtype=float) / ALTO_MAZORCA, 0.0, 1.0)
    return np.maximum(0.36 * np.sin(np.pi * t) ** 0.65, 0.04)


def _granos_mazorca() -> list[tuple[float, float]]:
    """Granos en filas, de la base a la punta; las filas angostas tienen menos granos."""
    granos = []
    for y in np.arange(0.07, ALTO_MAZORCA - 0.05, 0.075):
        w = float(_ancho_mazorca(y)) - 0.035
        n = int(2 * w / 0.1) + 1
        xs = np.linspace(-w, w, n) if n > 1 else np.array([0.0])
        granos += [(float(x), float(y)) for x in xs]
    return sorted(granos, key=lambda p: p[1])


def _hoja(ax: Axes, lado: int, altura: float, extension: float, colores: tuple) -> None:
    """Totomoxtle curva: nace de la base, se separa de la mazorca y termina en punta."""
    s = np.linspace(0, 1, 80)
    y = s * altura
    base = _ancho_mazorca(y)
    cierre = (1 - s) ** 0.6
    externo = lado * (base - 0.02 + (0.04 + extension * np.sin(np.pi * s * 0.9)) * cierre)
    interno = lado * (base - 0.02)
    xs = np.concatenate([externo, interno[::-1]])
    ys = np.concatenate([y, y[::-1]])
    ax.fill(xs, ys, facecolor=colores[0], edgecolor=colores[1], lw=0.8, zorder=0.5)


def _dibujar_mazorca(ax: Axes, pct: float, rng: np.random.Generator) -> None:
    """Mazorca con granos; los primeros desde la base son de producción nacional."""
    ys = np.linspace(0, ALTO_MAZORCA, 300)
    ancho = _ancho_mazorca(ys)
    ax.add_patch(
        Polygon(
            np.column_stack(
                [np.concatenate([-ancho, ancho[::-1]]), np.concatenate([ys, ys[::-1]])]
            ),
            closed=True,
            facecolor=OLOTE,
            edgecolor="none",
            zorder=1,
        )
    )
    granos = _granos_mazorca()
    n_oro = round(pct / 100 * len(granos))
    for k, (x, y) in enumerate(granos):
        color, borde = ORO_GRANO if k < n_oro else GRIS_GRANO
        ax.add_patch(
            Ellipse(
                (x + rng.normal(0, 0.003), y + rng.normal(0, 0.003)),
                0.095,
                0.072,
                angle=rng.normal(0, 5),
                facecolor=color,
                edgecolor=borde,
                lw=0.7,
                zorder=2,
            )
        )
    ax.add_patch(
        Polygon(
            [(-0.05, -0.12), (0.05, -0.12), (0.05, 0.02), (-0.05, 0.02)],
            closed=True,
            facecolor="#8c6d3f",
            edgecolor="none",
            zorder=0,
        )
    )
    for lado in (-1, 1):
        _hoja(ax, lado, 0.62, 0.13, HOJA_VERDE)
        _hoja(ax, lado, 0.4, 0.07, HOJA_VERDE)
    ax.set_xlim(-0.6, 0.6)
    ax.set_ylim(-0.4, 1.8)
    ax.set_aspect("equal")
    ax.axis("off")


def _animar_mazorca(
    datos: dict[int, float],
    retraso_ms: int = 400,
    duracion_s: float | None = None,
    semilla: int = 11,
) -> FuncAnimation:
    """Una mazorca animada: cada cuadro es un año y los granos dorados son su producción nacional (%).

    datos: año a autosuficiencia en %. Un cuadro por año, en orden cronológico.
    retraso_ms: tiempo que se muestra cada cuadro, en milisegundos.
    duracion_s: duración total de la animación en segundos; si se da, sustituye a retraso_ms
        y el retraso por cuadro pasa a ser duracion_s / número de años.
    Para guardarla: ``anim.save("mazorca.gif", writer="pillow")`` (los fps salen del retraso).
    """
    anios = sorted(datos)
    if duracion_s is not None:
        retraso_ms = round(duracion_s * 1000 / len(anios))
    rng = np.random.default_rng(semilla)
    fig, ax = plt.subplots(figsize=(5.2, 6.6), facecolor=FONDO)
    _dibujar_mazorca(ax, 0.0, rng)
    # Los granos son las únicas elipses de la mazorca y se agregan de la base a la punta
    granos = [p for p in ax.patches if isinstance(p, Ellipse)]
    texto_anio = ax.text(0, 1.66, "", ha="center", fontsize=24, fontweight="bold", color=TINTA)
    texto_pct = ax.text(
        0, -0.3, "", ha="center", fontsize=40, fontweight="bold", color=ORO_GRANO[1]
    )
    fig.legend(
        handles=[
            Patch(facecolor=ORO_GRANO[0], edgecolor=ORO_GRANO[1], label="Producción nacional"),
            Patch(facecolor=GRIS_GRANO[0], edgecolor=GRIS_GRANO[1], label="Importado"),
        ],
        loc="lower center",
        ncol=2,
        frameon=False,
        fontsize=13,
        labelcolor=TINTA,
        bbox_to_anchor=(0.5, 0.0),
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))

    def cuadro(i: int) -> list:
        anio = anios[i]
        pct = datos[anio]
        # Misma regla que _dibujar_mazorca; se acota a [0, 100] por si hay excedente exportable
        n_oro = round(min(max(pct, 0.0), 100.0) / 100 * len(granos))
        for k, grano in enumerate(granos):
            color, borde = ORO_GRANO if k < n_oro else GRIS_GRANO
            grano.set_facecolor(color)
            grano.set_edgecolor(borde)
        texto_anio.set_text(f"{anio}")
        texto_pct.set_text(f"{pct:.1f} %")
        return [*granos, texto_anio, texto_pct]

    return FuncAnimation(fig, cuadro, frames=len(anios), interval=retraso_ms, repeat=True)


def grafica_mazorca_comparada(datos: dict[int, float], semilla: int = 11) -> Figure:
    """Mazorcas por año: el dorado es producción nacional y el gris, lo importado (datos: año a autosuficiencia en %)."""
    rng = np.random.default_rng(semilla)
    fig, axes = plt.subplots(1, len(datos), figsize=(5.2 * len(datos), 6.6), facecolor=FONDO)
    for ax, (anio, pct) in zip(np.atleast_1d(axes), datos.items(), strict=True):
        _dibujar_mazorca(ax, pct, rng)
        ax.text(0, 1.66, f"{anio}", ha="center", fontsize=24, fontweight="bold", color=TINTA)
        ax.text(
            0,
            -0.3,
            f"{pct:.1f} %",
            ha="center",
            fontsize=40,
            fontweight="bold",
            color=ORO_GRANO[1],
        )
    fig.legend(
        handles=[
            Patch(facecolor=ORO_GRANO[0], edgecolor=ORO_GRANO[1], label="Producción nacional"),
            Patch(facecolor=GRIS_GRANO[0], edgecolor=GRIS_GRANO[1], label="Importado"),
        ],
        loc="lower center",
        ncol=2,
        frameon=False,
        fontsize=13,
        labelcolor=TINTA,
        bbox_to_anchor=(0.5, 0.0),
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return fig


def grafica_autosuficiencia_mexico(
    anios: list[int],
    aut: list[float],
    hitos: list[tuple[int, str, float, str]],
    choque: tuple[int, int] | None = None,
) -> Figure:
    """Autosuficiencia de maíz de México (%). Hitos: (año, texto, altura, alineación)."""
    fig, ax = plt.subplots(figsize=(10, 5.2), facecolor=FONDO)
    _estilo_ejes(ax)
    if choque is not None:
        ax.axvspan(choque[0], choque[1], color="#e6dccb", alpha=0.7, lw=0, zorder=0)
        ax.text(
            (choque[0] + choque[1]) / 2,
            6,
            "Choque de precios\n2020–2023",
            ha="center",
            fontsize=10,
            color=TINTA_SUAVE,
        )
    ax.axhline(100, color=TINTA_SUAVE, lw=1, ls="--", zorder=1)
    ax.plot(anios, aut, color=ROJO_MEXICO, lw=2.8, marker="o", ms=4, zorder=3)
    for anio, texto, altura, ha in hitos:
        ax.axvline(anio, color=TINTA_SUAVE, lw=0.9, ls=":", zorder=2)
        desfase = 0.35 if ha == "left" else -0.35
        ax.text(anio + desfase, altura, texto, ha=ha, va="top", fontsize=10, color=TINTA)
    for anio in (anios[0], anios[-1]):
        i = anios.index(anio)
        primero = anio == anios[0]
        ax.annotate(
            f"{aut[i]:.1f} %",
            xy=(anio, aut[i]),
            xytext=(12, -14) if primero else (0, 12),
            textcoords="offset points",
            ha="left" if primero else "center",
            fontsize=12,
            fontweight="bold",
            color=ROJO_MEXICO,
        )
    ax.set_ylim(0, 125)
    ax.set_xlim(anios[0] - 1, anios[-1] + 1)
    ax.set_ylabel("Autosuficiencia (%)", color=TINTA_SUAVE)
    ax.set_title(
        "México: el maíz producido frente al maíz consumido",
        loc="left",
        color=TINTA,
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout()
    return fig


def grafica_autosuficiencia_pares(
    etiquetas: list[str], valores: list[float], resaltado: str
) -> Figure:
    """Barras horizontales de autosuficiencia 2025 por par país-cultivo; la línea marca 100 %."""
    fig, ax = plt.subplots(figsize=(10, 7.2), facecolor=FONDO)
    _estilo_ejes(ax)
    colores = [ROJO_MEXICO if e == resaltado else "#b8ae98" for e in etiquetas]
    y = np.arange(len(etiquetas))
    barras = ax.barh(y, valores, color=colores, zorder=2)
    ax.bar_label(
        barras, labels=[f"{v:.1f} %" for v in valores], padding=4, fontsize=10, color=TINTA
    )
    ax.axvline(100, color=TINTA, lw=1.4, ls="--", zorder=3)
    ax.set_yticks(y, etiquetas)
    for lbl in ax.get_yticklabels():
        if lbl.get_text() == resaltado:
            lbl.set_color(ROJO_MEXICO)
            lbl.set_fontweight("bold")
    ax.set_xlim(0, max(valores) * 1.14)
    ax.grid(axis="x", color="#e3d9c3", lw=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Autosuficiencia en 2025 (%)", color=TINTA_SUAVE)
    ax.set_title(
        "Autosuficiencia en 2025 de 16 pares país-cultivo",
        loc="left",
        color=TINTA,
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout()
    return fig


def grafica_consumo_maiz_mexico(
    forraje: float, humano: float, prod: float, impo: float, resto: float, total: float
) -> Figure:
    """Aumento del consumo de maíz de México 1990–2025 (Mt): por uso y por fuente de cobertura."""
    fig, (ax_uso, ax_fuente) = plt.subplots(
        1, 2, figsize=(12, 4.6), facecolor=FONDO, gridspec_kw={"width_ratios": [1, 1]}
    )
    for ax, etiquetas, valores, colores in (
        (
            ax_uso,
            ["Forraje", "Humano e industrial"],
            [forraje, humano],
            ["#d98b7a", "#8fa89a"],
        ),
        (
            ax_fuente,
            ["Producción nacional", "Importaciones", "Existencias y exportaciones"],
            [prod, impo, resto],
            ["#3f8f4f", ROJO_MEXICO, "#b8ae98"],
        ),
    ):
        _estilo_ejes(ax)
        ax.grid(axis="x", color="#e3d9c3", lw=0.8)
        ax.grid(axis="y", visible=False)
        barras = ax.barh(etiquetas, valores, color=colores, zorder=2)
        ax.bar_label(
            barras,
            labels=[f"+{v:.1f} Mt ({v / total * 100:.0f} %)" for v in valores],
            padding=4,
            fontsize=11,
            color=TINTA,
            fontweight="bold",
        )
        ax.invert_yaxis()
        ax.set_xlim(0, total * 0.75 if ax is ax_uso else total * 0.92)
        ax.set_xlabel("Millones de toneladas", color=TINTA_SUAVE)
    ax_uso.set_title(
        f"Qué se consume: +{total:.1f} Mt", loc="left", color=TINTA, fontsize=13, fontweight="bold"
    )
    ax_fuente.set_title(
        "Con qué se cubre el aumento", loc="left", color=TINTA, fontsize=13, fontweight="bold"
    )
    fig.tight_layout()
    return fig


def grafica_plato_mexico(
    maiz_nacional: float, maiz_importado: float, resto_nacional: float, resto_importado: float
) -> Figure:
    """Kcal diarias de México por origen (nacional o importado), con el maíz destacado."""
    valores = [maiz_nacional, maiz_importado, resto_nacional, resto_importado]
    total = sum(valores)
    nombres = [
        "Maíz, nacional",
        "Maíz, importado",
        "Otros, nacional",
        "Otros, importado",
    ]
    colores = [ORO_GRANO[0], ROJO_MEXICO, "#c9c1ae", "#e8b3a9"]
    fig, ax = plt.subplots(figsize=(7.6, 6.2), facecolor=FONDO)
    ax.pie(
        valores,
        colors=colores,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.36, "edgecolor": FONDO, "linewidth": 2},
    )
    ax.text(0, 0.08, f"{total:,.0f}", ha="center", fontsize=28, fontweight="bold", color=TINTA)
    ax.text(0, -0.13, "kcal por persona al día", ha="center", fontsize=11, color=TINTA_SUAVE)
    ax.legend(
        handles=[
            Patch(facecolor=c, label=f"{n}: {v:,.0f} kcal ({v / total * 100:.1f} %)")
            for n, v, c in zip(nombres, valores, colores, strict=True)
        ],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=1,
        frameon=False,
        fontsize=12,
        labelcolor=TINTA,
    )
    ax.set_title(
        "El plato de México, 2023", loc="left", color=TINTA, fontsize=14, fontweight="bold"
    )
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    return fig


def grafica_autosuficiencia_calorica(
    etiquetas: list[str], valores: list[float], resaltado: str
) -> Figure:
    """Autosuficiencia calórica 2023 (acotada) por país; la línea marca 100 %. Japón va como nota."""
    fig, ax = plt.subplots(figsize=(10, 6.2), facecolor=FONDO)
    _estilo_ejes(ax)
    colores = [ROJO_MEXICO if e == resaltado else "#b8ae98" for e in etiquetas]
    y = np.arange(len(etiquetas))
    barras = ax.barh(y, valores, color=colores, zorder=2)
    ax.bar_label(
        barras, labels=[f"{v:.1f} %" for v in valores], padding=4, fontsize=10, color=TINTA
    )
    ax.axvline(100, color=TINTA, lw=1.4, ls="--", zorder=3)
    ax.set_yticks(y, etiquetas)
    for lbl in ax.get_yticklabels():
        if lbl.get_text() == resaltado:
            lbl.set_color(ROJO_MEXICO)
            lbl.set_fontweight("bold")
    ax.set_xlim(0, 118)
    ax.grid(axis="x", color="#e3d9c3", lw=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Autosuficiencia calórica en 2023 (%, acotada)", color=TINTA_SUAVE)
    ax.set_title(
        "Calorías que produce cada país frente a las que consume",
        loc="left",
        color=TINTA,
        fontsize=14,
        fontweight="bold",
    )
    fig.text(
        0.01,
        0.01,
        "Japón, nota aparte: ~38 % de autosuficiencia calórica según CSIS, con el método oficial "
        "japonés. No aparece en FAOSTAT, así que no está en la gráfica.",
        fontsize=9.5,
        color=TINTA_SUAVE,
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    return fig


# Historia 3: el maíz en tres cifras, el círculo del precio y a quién se vende el grano
GRIS_ICONO = "#e8e1d0"


def grafica_tres_cifras(
    plato_pct: float,
    superficie_pct: float,
    productores_millones: float,
    total_millones: float = 4.4,
) -> Figure:
    """Tres tarjetas con una cifra del maíz: energía de la dieta, superficie sembrada y unidades productoras."""
    fig = plt.figure(figsize=(12, 6), facecolor=FONDO)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 1.5)
    ax.axis("off")

    tarjetas = [
        (f"{plato_pct:.0f} %", "de la energía que comemos\nviene del maíz (2023)"),
        (f"{superficie_pct:.0f} %", "de la superficie sembrada del país\nes maíz grano (2025)"),
        (
            f"{productores_millones:.1f} millones",
            "de los 4.4 millones de\nunidades agrícolas siembran\nmaíz blanco (2022)",
        ),
    ]
    for i, (cifra, texto) in enumerate(tarjetas):
        x0 = i + 0.08
        ax.add_patch(
            FancyBboxPatch(
                (x0, 0.1),
                0.84,
                1.32,
                boxstyle="round,pad=0,rounding_size=0.06",
                facecolor="#fffdf7",
                edgecolor="#d8cdb9",
                lw=1.2,
            )
        )
        cx = x0 + 0.42
        if i == 0:
            ax.add_patch(Circle((cx, 1.12), 0.2, color=GRIS_ICONO))
            ax.add_patch(
                Wedge((cx, 1.12), 0.2, 90 - 360 * plato_pct / 100, 90, color=ORO_GRANO[0])
            )
        elif i == 1:
            paso, lado = 0.04, 0.034
            x_ini, y_ini = cx - 0.2, 0.92
            for k in range(100):
                fila, col = divmod(k, 10)
                color = ORO_GRANO[0] if k < round(superficie_pct) else GRIS_ICONO
                ax.add_patch(
                    Rectangle((x_ini + col * paso, y_ini + fila * paso), lado, lado, color=color)
                )
        else:
            puntos = 20
            paso = 0.08
            for k in range(puntos):
                fila, col = divmod(k, 5)
                color = (
                    ORO_GRANO[0]
                    if k < round(productores_millones / total_millones * puntos)
                    else GRIS_ICONO
                )
                ax.add_patch(
                    Circle((cx - 0.16 + col * paso, 0.97 + fila * paso), 0.03, color=color)
                )
        ax.text(
            cx,
            0.66,
            cifra,
            ha="center",
            va="center",
            fontsize=30,
            fontweight="bold",
            color=ORO_GRANO[1],
        )
        ax.text(
            cx, 0.36, texto, ha="center", va="center", fontsize=13, color=TINTA, linespacing=1.35
        )

    ax.text(
        0.08,
        1.47,
        "El maíz en tres cifras",
        ha="left",
        va="center",
        fontsize=15,
        fontweight="bold",
        color=TINTA,
    )
    return fig


def grafica_circulo_maiz(
    pasos: list[tuple[str, str]], centro: str | None = "Un ciclo\nque se repite"
) -> Figure:
    """Cinco pasos en círculo: cada caja es un eslabón y las flechas marcan el orden en que se encadenan.

    Con ``centro=None`` el centro del círculo queda vacío.
    """
    fig, ax = plt.subplots(figsize=(10, 9), facecolor=FONDO)
    ax.set_facecolor(FONDO)
    ax.set_xlim(-2.3, 2.3)
    ax.set_ylim(-1.8, 2.0)
    ax.set_aspect("equal")
    ax.axis("off")

    n = len(pasos)
    angulos = [90 - k * 360 / n for k in range(n)]
    titulos = []
    for k, (titulo, detalle) in enumerate(pasos):
        a = np.radians(angulos[k])
        x, y = 1.55 * np.cos(a), 1.55 * np.sin(a)
        ax.add_patch(
            FancyBboxPatch(
                (x - 0.66, y - 0.4),
                1.32,
                0.8,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor="#fffdf7",
                edgecolor="#c99a4b",
                lw=1.5,
                zorder=2,
            )
        )
        texto_titulo = ax.text(
            x,
            y + 0.2,
            titulo,
            ha="center",
            va="center",
            fontsize=13,
            fontweight="bold",
            color=TINTA,
            zorder=3,
        )
        titulos.append((texto_titulo, x, y))
        ax.text(
            x,
            y - 0.1,
            detalle,
            ha="center",
            va="center",
            fontsize=10.5,
            color=TINTA_SUAVE,
            linespacing=1.3,
            zorder=3,
        )

    for k in range(n):
        a0 = np.radians(angulos[k] - 20)
        a1 = np.radians(angulos[k] - 52)
        ax.add_patch(
            FancyArrowPatch(
                (np.cos(a0), np.sin(a0)),
                (np.cos(a1), np.sin(a1)),
                connectionstyle="arc3,rad=-0.3",
                arrowstyle="-|>",
                mutation_scale=24,
                color=TINTA_SUAVE,
                lw=2.2,
                zorder=1,
            )
        )
    if centro:
        ax.text(
            0,
            0,
            centro,
            ha="center",
            va="center",
            fontsize=14,
            color=TINTA,
            fontweight="bold",
        )
    fig.tight_layout()
    # Si un título no cabe en su caja (con margen), se reduce la letra hasta que quepa.
    renderer = fig.canvas.get_renderer()
    for texto_titulo, x, y in titulos:
        (x0, _), (x1, _) = ax.transData.transform([(x - 0.62, y), (x + 0.62, y)])
        while (
            texto_titulo.get_window_extent(renderer).width > x1 - x0
            and texto_titulo.get_fontsize() > 8
        ):
            texto_titulo.set_fontsize(texto_titulo.get_fontsize() - 0.5)
    return fig


def grafica_quien_compra(etiquetas: list[str], valores: list[float]) -> Figure:
    """Destino de las toneladas de maíz vendidas por el productor (Censo 2022), en barras horizontales."""
    fig, ax = plt.subplots(figsize=(10, 5.6), facecolor=FONDO)
    _estilo_ejes(ax)
    y = np.arange(len(etiquetas))
    colores = [ESLABONES["mayorista"][0] if i < 2 else "#b8ae98" for i in range(len(valores))]
    barras = ax.barh(y, valores, color=colores, zorder=2)
    ax.bar_label(
        barras,
        labels=[f"{v:.1f} %" for v in valores],
        padding=5,
        fontsize=12,
        color=TINTA,
        fontweight="bold",
    )
    ax.set_yticks(y, etiquetas)
    ax.invert_yaxis()
    ax.set_xlim(0, max(valores) * 1.18)
    ax.grid(axis="x", color="#e3d9c3", lw=0.8)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Porcentaje de las toneladas vendidas", color=TINTA_SUAVE)
    ax.set_title(
        "¿A quién le vende el productor su maíz?",
        loc="left",
        color=TINTA,
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout()
    return fig
