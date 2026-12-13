import logging
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px

matplotlib.use("Agg")
logger = logging.getLogger(__name__)


def generar_figuras(df: pd.DataFrame, salida_dir: Path) -> dict[str, str]:
    """Genera 3 figuras estáticas PNG y 1 interactiva HTML, devolviendo metadatos y títulos dinámicos."""
    salida_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CCCCCC"

    # --- FIGURA 1: COMPARACIÓN ---
    resumen_estado = df.groupby("estado_entrega")["review_score"].mean()
    nota_atiempo = float(resumen_estado.get("A tiempo", 0.0))
    nota_atrasado = float(resumen_estado.get("Atrasado", 0.0))
    caida = nota_atiempo - nota_atrasado

    fig1, ax1 = plt.subplots(figsize=(8, 4.5), dpi=150)
    categorias = ["A tiempo", "Atrasado"]
    valores = [nota_atiempo, nota_atrasado]
    colores = ["#0072B2", "#D55E00"]

    bars = ax1.bar(categorias, valores, color=colores, width=0.48)
    ax1.set_ylim(0, 5.5)
    ax1.set_ylabel("Puntaje promedio de reseña (1 a 5)")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for bar in bars:
        h = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.12,
            f"{h:.2f}",
            ha="center",
            fontweight="bold",
            fontsize=11,
        )

    titulo_1 = f"Los atrasos reducen en {caida:.2f} estrellas la satisfacción del cliente"
    ax1.set_title(titulo_1, loc="left", fontsize=12, fontweight="bold", pad=14)
    plt.figtext(
        0.01,
        -0.02,
        "Fuente: Dataset abierto Olist (CC BY-NC-SA 4.0) · Órdenes entregadas.",
        fontsize=8,
        color="#555555",
    )
    plt.tight_layout()
    fig1.savefig(salida_dir / "fig1_satisfaccion.png", bbox_inches="tight")
    plt.close(fig1)

    # --- FIGURA 2: TENDENCIA TEMPORAL ---
    df_temp = df.copy()
    df_temp["mes"] = df_temp["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    serie = (
        df_temp.groupby("mes")
        .agg(
            ordenes=("order_id", "count"),
            tasa_atraso=("estado_entrega", lambda s: (s == "Atrasado").mean() * 100),
        )
        .reset_index()
    )
    serie_filtrada = serie[serie["ordenes"] > 500]
    if serie_filtrada.empty:
        serie_filtrada = serie

    peor_mes = serie_filtrada.loc[serie_filtrada["tasa_atraso"].idxmax()]

    fig2, ax2 = plt.subplots(figsize=(9, 4.5), dpi=150)
    ax2.plot(
        serie_filtrada["mes"],
        serie_filtrada["tasa_atraso"],
        color="#7F7F7F",
        linewidth=2,
        marker="o",
    )
    ax2.scatter([peor_mes["mes"]], [peor_mes["tasa_atraso"]], color="#D55E00", s=90, zorder=5)
    ax2.annotate(
        f"Máximo: {peor_mes['tasa_atraso']:.1f}%",
        xy=(peor_mes["mes"], peor_mes["tasa_atraso"]),
        xytext=(10, 8),
        textcoords="offset points",
        color="#D55E00",
        fontweight="bold",
    )
    ax2.set_ylabel("Porcentaje de pedidos atrasados (%)")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    titulo_2 = (
        f"La tasa de atraso alcanzó un máximo de {peor_mes['tasa_atraso']:.1f}% "
        f"en {peor_mes['mes'].strftime('%Y-%m')}"
    )
    ax2.set_title(titulo_2, loc="left", fontsize=12, fontweight="bold", pad=14)
    plt.figtext(
        0.01,
        -0.02,
        "Fuente: Dataset abierto Olist · Evolución mensual de incumplimiento de plazos.",
        fontsize=8,
        color="#555555",
    )
    plt.tight_layout()
    fig2.savefig(salida_dir / "fig2_tendencia.png", bbox_inches="tight")
    plt.close(fig2)

    # --- FIGURA 3: TERRITORIAL POR ESTADO ---
    estados = (
        df.groupby("customer_state")
        .agg(
            ordenes=("order_id", "count"),
            tasa_atraso=("estado_entrega", lambda s: (s == "Atrasado").mean() * 100),
        )
        .reset_index()
    )
    estados_top = estados[estados["ordenes"] >= 300]
    if estados_top.empty:
        estados_top = estados
    estados_top = estados_top.sort_values("tasa_atraso", ascending=True).tail(10)
    peor_estado = estados_top.iloc[-1]

    fig3, ax3 = plt.subplots(figsize=(8.5, 5), dpi=150)
    colores_est = [
        "#D55E00" if st == peor_estado["customer_state"] else "#999999"
        for st in estados_top["customer_state"]
    ]
    ax3.barh(estados_top["customer_state"], estados_top["tasa_atraso"], color=colores_est)
    ax3.set_xlabel("Tasa de entregas atrasadas (%)")
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    titulo_3 = (
        f"{peor_estado['customer_state']} lidera los atrasos con "
        f"{peor_estado['tasa_atraso']:.1f}% de pedidos fuera de plazo"
    )
    ax3.set_title(titulo_3, loc="left", fontsize=12, fontweight="bold", pad=14)
    plt.figtext(
        0.01,
        -0.02,
        "Fuente: Dataset abierto Olist · Top 10 estados con mayor tasa de atraso.",
        fontsize=8,
        color="#555555",
    )
    plt.tight_layout()
    fig3.savefig(salida_dir / "fig3_territorial.png", bbox_inches="tight")
    plt.close(fig3)

    # --- FIGURA 4: INTERACTIVA (Plotly) ---
    cat_df = df.groupby("categoria", as_index=False).agg(
        ordenes=("order_id", "count"),
        tasa_atraso=("estado_entrega", lambda s: (s == "Atrasado").mean() * 100),
        flete_promedio=("total_flete", "mean"),
        puntaje_promedio=("review_score", "mean"),
    )
    cat_filtrada = cat_df[cat_df["ordenes"] >= 500]
    if cat_filtrada.empty:
        cat_filtrada = cat_df

    fig4 = px.scatter(
        cat_filtrada,
        x="flete_promedio",
        y="tasa_atraso",
        size="ordenes",
        color="puntaje_promedio",
        hover_name="categoria",
        color_continuous_scale="Cividis",
        labels={
            "flete_promedio": "Costo promedio de flete (BRL)",
            "tasa_atraso": "Tasa de atraso (%)",
            "puntaje_promedio": "Reseña promedio",
            "ordenes": "Total órdenes",
        },
        title="Relación entre flete, tasa de atraso y satisfacción por categoría de producto",
    )
    fig4.add_annotation(
        text="Fuente: Dataset abierto Olist (CC BY-NC-SA 4.0) · Categorías con >= 500 órdenes.",
        xref="paper", yref="paper", x=0, y=-0.16, showarrow=False,
        font=dict(size=11, color="#555555")
    )
    fig4.write_html(salida_dir / "fig4_interactiva.html", include_plotlyjs="cdn")

    logger.info("Figuras generadas exitosamente en %s", salida_dir)

    return {
        "titulo_1": titulo_1,
        "titulo_2": titulo_2,
        "titulo_3": titulo_3,
        "caida_estrellas": f"{caida:.2f}",
        "peor_estado": str(peor_estado["customer_state"]),
        "peor_estado_pct": f"{peor_estado['tasa_atraso']:.1f}%",
        "tasa_atraso_global": f"{(df['estado_entrega'] == 'Atrasado').mean() * 100:.1f}%",
    }