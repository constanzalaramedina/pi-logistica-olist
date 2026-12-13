import pandas as pd

from src.datos import limpiar_y_transformar, obtener_perfil_calidad


def _crear_tablas_dummy() -> dict[str, pd.DataFrame]:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3", "o4"],
            "customer_id": ["c1", "c2", "c3", "c4"],
            "order_status": ["delivered", "delivered", "canceled", "delivered"],
            "order_purchase_timestamp": [
                "2026-01-01 10:00:00",
                "2026-01-01 10:00:00",
                "2026-01-01 10:00:00",
                "2026-01-01 10:00:00",
            ],
            "order_delivered_customer_date": [
                "2026-01-05 10:00:00",
                "2026-01-15 10:00:00",
                "2026-01-05 10:00:00",
                "2026-08-01 10:00:00",
            ],
            "order_estimated_delivery_date": [
                "2026-01-10 10:00:00",
                "2026-01-10 10:00:00",
                "2026-01-10 10:00:00",
                "2026-01-10 10:00:00",
            ],
        }
    )
    items = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "product_id": ["p1", "p2"],
            "price": [100.0, 200.0],
            "freight_value": [15.0, 30.0],
        }
    )
    customers = pd.DataFrame(
        {
            "customer_id": ["c1", "c2"],
            "customer_state": ["SP", "BA"],
            "customer_city": ["sao paulo", "salvador"],
        }
    )
    reviews = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "review_score": [5, 1],
        }
    )
    products = pd.DataFrame(
        {
            "product_id": ["p1", "p2"],
            "product_category_name": ["cama_mesa_banho", "beleza_saude"],
        }
    )
    translation = pd.DataFrame(
        {
            "product_category_name": ["cama_mesa_banho", "beleza_saude"],
            "product_category_name_english": ["bed_bath_table", "health_beauty"],
        }
    )
    return {
        "orders": orders,
        "items": items,
        "customers": customers,
        "reviews": reviews,
        "products": products,
        "translation": translation,
    }


def test_filtra_solo_ordenes_entregadas_y_sin_atipicos():
    tablas = _crear_tablas_dummy()
    df = limpiar_y_transformar(tablas)
    assert len(df) == 2
    assert set(df["order_id"]) == {"o1", "o2"}


def test_clasificacion_estado_entrega():
    tablas = _crear_tablas_dummy()
    df = limpiar_y_transformar(tablas).set_index("order_id")
    assert df.loc["o1", "estado_entrega"] == "A tiempo"
    assert df.loc["o2", "estado_entrega"] == "Atrasado"


def test_perfil_calidad_calcula_cobertura():
    tablas = _crear_tablas_dummy()
    perfil = obtener_perfil_calidad(tablas)
    assert perfil["total_ordenes"] == 4
    assert perfil["ordenes_entregadas"] == 3
    assert perfil["pct_cobertura_entregadas"] == 75.0


def test_agregacion_items_y_categorias():
    tablas = _crear_tablas_dummy()
    df = limpiar_y_transformar(tablas).set_index("order_id")
    assert df.loc["o1", "total_precio"] == 100.0
    assert df.loc["o1", "total_flete"] == 15.0
    assert df.loc["o1", "categoria"] == "bed_bath_table"
    assert df.loc["o2", "categoria"] == "health_beauty"
