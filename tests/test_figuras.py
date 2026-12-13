from pathlib import Path

from src.datos import limpiar_y_transformar
from src.figuras import generar_figuras
from tests.test_datos import _crear_tablas_dummy


def test_generar_figuras_crea_archivos_y_titulos(tmp_path: Path):
    tablas = _crear_tablas_dummy()
    df = limpiar_y_transformar(tablas)
    meta = generar_figuras(df, tmp_path)

    assert (tmp_path / "fig1_satisfaccion.png").exists()
    assert (tmp_path / "fig2_tendencia.png").exists()
    assert (tmp_path / "fig3_territorial.png").exists()
    assert (tmp_path / "fig4_interactiva.html").exists()
    assert "estrellas" in meta["titulo_1"]
    assert "%" in meta["titulo_3"]
