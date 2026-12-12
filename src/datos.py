import logging
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests

logger = logging.getLogger(__name__)

DEFAULT_URL = "https://github.com/constanzalaramedina/pi-logistica-olist/releases/download/v0.1.0/olist_raw.zip"


def descargar_datos(url: str = DEFAULT_URL, cache_dir: Path = Path("data/cache")) -> Path:
    """Descarga el archivo ZIP de Olist con manejo de caché y fallas."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    zip_path = cache_dir / "olist_raw.zip"
    extract_dir = cache_dir / "raw"

    if extract_dir.exists() and any(extract_dir.glob("*.csv")):
        logger.info("Usando datos en caché desde %s", extract_dir)
        return extract_dir

    if not zip_path.exists():
        logger.info("Descargando dataset desde %s...", url)
        try:
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            zip_path.write_bytes(resp.content)
            logger.info("Descarga completada (%d bytes)", len(resp.content))
        except requests.RequestException as exc:
            logger.error("Error al descargar el dataset: %s", exc)
            raise RuntimeError(f"No se pudo descargar el dataset desde {url}") from exc

    logger.info("Extrayendo archivos en %s...", extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.namelist():
            if member.endswith(".csv"):
                filename = Path(member).name
                (extract_dir / filename).write_bytes(zf.read(member))

    return extract_dir


def cargar_tablas(raw_dir: Path) -> dict[str, pd.DataFrame]:
    """Carga los CSV requeridos desde el directorio extraído."""
    archivos = {
        "orders": "olist_orders_dataset.csv",
        "items": "olist_order_items_dataset.csv",
        "customers": "olist_customers_dataset.csv",
        "reviews": "olist_order_reviews_dataset.csv",
        "products": "olist_products_dataset.csv",
        "translation": "product_category_name_translation.csv",
    }
    tablas = {}
    for clave, nombre in archivos.items():
        ruta = raw_dir / nombre
        if not ruta.exists():
            raise FileNotFoundError(f"Archivo faltante en dataset: {ruta}")
        tablas[clave] = pd.read_csv(ruta)
    return tablas


def obtener_perfil_calidad(tablas: dict[str, pd.DataFrame]) -> dict[str, int | float]:
    """Calcula métricas de cobertura y limpieza inicial para el reporte."""
    orders = tablas["orders"]
    total_ordenes = len(orders)
    entregadas = int((orders["order_status"] == "delivered").sum())
    nulos_entrega = int(orders["order_delivered_customer_date"].isna().sum())
    return {
        "total_ordenes": total_ordenes,
        "ordenes_entregadas": entregadas,
        "nulos_fecha_entrega": nulos_entrega,
        "pct_cobertura_entregadas": round((entregadas / total_ordenes) * 100, 1),
    }


def limpiar_y_transformar(tablas: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Limpia, cruza y calcula indicadores logísticos por orden."""
    orders = tablas["orders"]
    items = tablas["items"]
    customers = tablas["customers"]
    reviews = tablas["reviews"]
    products = tablas["products"]
    translation = tablas["translation"]

    df = orders[orders["order_status"] == "delivered"].copy()

    cols_fecha = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in cols_fecha:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df = df.dropna(subset=["order_delivered_customer_date", "order_estimated_delivery_date"])

    df["dias_entrega_real"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400

    df["dias_diferencia_estimada"] = (
        df["order_delivered_customer_date"] - df["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400

    df = df[(df["dias_entrega_real"] > 0) & (df["dias_entrega_real"] <= 120)]
    df["estado_entrega"] = np.where(df["dias_diferencia_estimada"] > 0, "Atrasado", "A tiempo")

    reviews_agg = reviews.groupby("order_id", as_index=False)["review_score"].mean()

    items_prod = items.merge(
        products[["product_id", "product_category_name"]], on="product_id", how="left"
    ).merge(translation, on="product_category_name", how="left")

    items_agg = items_prod.groupby("order_id", as_index=False).agg(
        total_precio=("price", "sum"),
        total_flete=("freight_value", "sum"),
        categoria=("product_category_name_english", "first"),
    )

    df_final = (
        df.merge(
            customers[["customer_id", "customer_state", "customer_city"]],
            on="customer_id",
            how="left",
        )
        .merge(reviews_agg, on="order_id", how="left")
        .merge(items_agg, on="order_id", how="left")
    )
    return df_final