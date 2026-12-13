# Impacto de los Atrasos Logísticos en la Satisfacción del Cliente (Olist)

**Big Idea:** Cumplir con la fecha prometida de entrega es el factor operativo más determinante de la reputación en el marketplace: un atraso reduce en promedio **1,73 estrellas** la calificación del cliente (de 4,29 a 2,56) y concentra su mayor riesgo en despachos interestatales hacia el Noreste de Brasil, liderados por Alagoas (23,9 % de atraso).

🔗 **Página publicada (actualizada automáticamente):** https://constanzalaramedina.github.io/pi-logistica-olist/

---

## 2. Estado del Pipeline

![Pipeline](https://github.com/constanzalaramedina/pi-logistica-olist/actions/workflows/pipeline.yml/badge.svg)

---

## 3. Audiencia y Decisión

- **Audiencia:** Gerencia de Operaciones Logísticas, Líderes de Transporte y Servicio al Cliente (CX) de un marketplace de comercio electrónico.
- **Decisión que apoya:** Identificar las rutas interestatales y categorías de productos críticas donde renegociar contratos y tiempos de tránsito (SLA) con operadores logísticos (3PL), ajustar promesas de entrega o implementar centros de consolidación regional (*cross-docking*) para reducir la tasa de atrasos.

---

## 4. Cómo Reproducir

El proyecto está configurado para ejecutarse tanto en **GitHub Codespaces** como en entorno local con **Python 3.12**:

1. **Clonar el repositorio e instalar dependencias:**
   ```bash
   git clone [https://github.com/constanzalaramedina/pi-logistica-olist.git](https://github.com/constanzalaramedina/pi-logistica-olist.git)
   cd pi-logistica-olist
   python3 -m venv .venv
   source .venv/bin/activate  # En Windows: .venv\Scripts\activate
   pip install -r requirements.txt