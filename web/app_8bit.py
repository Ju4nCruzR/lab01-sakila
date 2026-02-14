import os
from flask import Flask, request, render_template_string
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from queries import (
    get_top_films_per_category,
    get_high_spending_customers,
    get_films_above_category_average,
    get_churned_customers
)

# Configuración de base de datos
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:1234@localhost:5432/sakila"
)
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)
Session = sessionmaker(bind=engine)

app = Flask(__name__)

HTML = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8"/>
    <title>🎬 SAKILA FILMS 🎬</title>
    <link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet">
    <style>
      * { image-rendering: pixelated; box-sizing: border-box; }
      
      body { 
        font-family: 'Press Start 2P', cursive; 
        margin: 0;
        padding: 20px;
        background: #010440;
        background-image: 
          repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,.2) 2px, rgba(0,0,0,.2) 4px);
        color: #fff;
        min-height: 100vh;
      }
      
      h1 { 
        color: #ffd700;
        text-align: center;
        font-size: 26px;
        text-shadow: 
          4px 4px 0px #003d82,
          -2px -2px 0px #ffed4e,
          6px 6px 0px rgba(0,0,0,0.5);
        margin: 20px 0 10px 0;
        letter-spacing: 3px;
        animation: blink 2s infinite;
      }
      
      @keyframes blink {
        0%, 49%, 100% { opacity: 1; }
        50%, 99% { opacity: 0.9; }
      }
      
      .muted { 
        color: #6b9bd1; 
        font-size: 8px; 
        text-align: center;
        margin-bottom: 30px;
        line-height: 16px;
      }
      
      .box { 
        border: 4px solid #003d82;
        padding: 20px; 
        margin-bottom: 20px; 
        background: linear-gradient(135deg, #1e5799 0%, #2989d8 50%, #1e5799 100%);
        box-shadow: 8px 8px 0px rgba(0,0,0,0.5);
        position: relative;
      }
      
      .box::before {
        content: '';
        position: absolute;
        top: -4px;
        left: -4px;
        right: -4px;
        bottom: -4px;
        border: 2px solid #ffd700;
        pointer-events: none;
      }
      
      .box h2 { 
        margin-top: 0; 
        color: #ffd700;
        font-size: 12px;
        padding-bottom: 10px;
        border-bottom: 3px solid #ffd700;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: 2px 2px 0px rgba(0,0,0,0.5);
      }
      
      .box p {
        font-size: 7px;
        line-height: 14px;
        color: #c7e3ff;
      }
      
      button { 
        padding: 12px 24px; 
        background: #ffd700;
        color: #010440;
        border: 4px solid #b8860b;
        border-radius: 0;
        cursor: pointer;
        font-family: 'Press Start 2P', cursive;
        font-size: 9px;
        box-shadow: 4px 4px 0px rgba(0,0,0,0.5);
        transition: all 0.1s;
        text-transform: uppercase;
        margin: 10px 0;
        font-weight: bold;
      }
      
      button:hover { 
        background: #ffed4e;
        transform: translate(2px, 2px);
        box-shadow: 2px 2px 0px rgba(0,0,0,0.5);
      }
      
      button:active {
        background: #daa520;
        transform: translate(4px, 4px);
        box-shadow: none;
      }
      
      select {
        padding: 8px;
        background: #fff;
        border: 3px solid #003d82;
        font-family: 'Press Start 2P', cursive;
        font-size: 7px;
        margin: 10px;
        cursor: pointer;
        color: #010440;
      }
      
      label {
        font-size: 8px;
        color: #ffd700;
        margin-right: 5px;
      }
      
      table { 
        border-collapse: collapse; 
        width: 100%; 
        margin-top: 20px;
        border: 4px solid #003d82;
        background: #fff;
        font-size: 7px;
      }
      
      th, td { 
        border: 2px solid #003d82;
        padding: 8px;
        text-align: left;
        color: #010440;
      }
      
      th { 
        background: linear-gradient(180deg, #003d82 0%, #001f47 100%);
        color: #ffd700;
        font-weight: normal;
        text-transform: uppercase;
        font-size: 7px;
      }
      
      tr:nth-child(even) { 
        background: #f0f8ff;
      }
      
      tr:nth-child(odd) { 
        background: #fff;
      }
      
      .count { 
        display: inline-block; 
        background: #dc143c;
        color: #fff;
        padding: 6px 12px; 
        border: 3px solid #8b0000;
        font-size: 7px;
        margin-left: 10px;
        box-shadow: 3px 3px 0px rgba(0,0,0,0.3);
      }
      
      .metric { 
        display: inline-block;
        background: #003d82;
        color: #ffd700;
        padding: 8px 16px;
        border: 3px solid #001f47;
        margin: 10px 0;
        font-size: 7px;
        font-weight: bold;
        box-shadow: 4px 4px 0px rgba(0,0,0,0.3);
      }
      
      strong {
        color: #dc143c;
        font-weight: normal;
      }
      
      td[style*="color: #008000"] {
        color: #228b22 !important;
        font-weight: bold;
      }
      
      /* Mobile responsive */
      @media (max-width: 768px) {
        body { padding: 10px; }
        h1 { font-size: 14px; }
        .box { padding: 15px; }
        .box h2 { font-size: 9px; }
        button { font-size: 7px; padding: 8px 16px; }
        table { font-size: 6px; }
        th, td { padding: 6px; }
      }
    </style>
  </head>

  <body>
    <h1>🎬 SAKILA FILMS 🎬</h1>
    <p class="muted">[ SISTEMA DE ANÁLISIS BLOCKBUSTER ]<br>SQLALCHEMY ORM</p>

    <!-- Consulta 1: Top películas por categoría -->
    <div class="box">
      <h2>▶ PELÍCULAS MÁS ALQUILADAS POR CATEGORÍA</h2>
      <p class="muted">LA PELÍCULA MÁS POPULAR DE CADA GÉNERO</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="top_films"/>
        <button type="submit">► CARGAR DATOS</button>
      </form>

      {% if view == "top_films" %}
      <p class="metric">CATEGORÍAS: {{ top_films|length }}</p>
      <table>
        <tr>
          <th>CATEGORÍA</th>
          <th>PELÍCULA</th>
          <th>ALQUILERES</th>
        </tr>
        {% for r in top_films %}
        <tr>
          <td>{{ r.category }}</td>
          <td>{{ r.title }}</td>
          <td><strong>{{ r.rental_count }}</strong></td>
        </tr>
        {% endfor %}
      </table>
      {% endif %}
    </div>

    <!-- Consulta 2: Clientes de alto valor -->
    <div class="box">
      <h2>$ CLIENTES DE ALTO VALOR</h2>
      <p class="muted">GASTO SUPERIOR AL PROMEDIO GLOBAL</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="high_spenders"/>
        <button type="submit">► CARGAR DATOS</button>
      </form>

      {% if view == "high_spenders" %}
      <p class="metric">
        PROMEDIO: ${{ high_spenders[0].average_spent if high_spenders else '0.00' }}
        <span class="count">{{ high_spenders|length }} VIP</span>
      </p>
      <table>
        <tr>
          <th>ID</th>
          <th>CLIENTE</th>
          <th>EMAIL</th>
          <th>TOTAL $</th>
          <th>DIFERENCIA $</th>
        </tr>
        {% for r in high_spenders[:20] %}
        <tr>
          <td>{{ r.customer_id }}</td>
          <td>{{ r.customer_name }}</td>
          <td>{{ r.email }}</td>
          <td><strong>${{ r.total_spent }}</strong></td>
          <td style="color: #228b22;">+${{ r.difference }}</td>
        </tr>
        {% endfor %}
      </table>
      {% if high_spenders|length > 20 %}
      <p class="muted">MOSTRANDO TOP 20 DE {{ high_spenders|length }}</p>
      {% endif %}
      {% endif %}
    </div>

    <!-- Consulta 3: Películas sobre promedio de categoría -->
    <div class="box">
      <h2>↑ PELÍCULAS SOBRE EL PROMEDIO</h2>
      <p class="muted">RENDIMIENTO SUPERIOR A SU CATEGORÍA</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="above_avg"/>
        <label>CATEGORÍA:</label>
        <select name="category">
          <option value="">(TODAS)</option>
          {% for cat in categories %}
          <option value="{{ cat }}" {% if cat == selected_category %}selected{% endif %}>
            {{ cat }}
          </option>
          {% endfor %}
        </select>
        <button type="submit">► FILTRAR</button>
      </form>

      {% if view == "above_avg" %}
      <p class="metric">PELÍCULAS: {{ filtered_films|length }}</p>
      <table>
        <tr>
          <th>CATEGORÍA</th>
          <th>PELÍCULA</th>
          <th>ALQUILERES</th>
          <th>PROMEDIO</th>
          <th>DIFERENCIA</th>
        </tr>
        {% for r in filtered_films[:30] %}
        <tr>
          <td>{{ r.category }}</td>
          <td>{{ r.title }}</td>
          <td><strong>{{ r.rental_count }}</strong></td>
          <td>{{ r.category_avg }}</td>
          <td style="color: #228b22;">+{{ r.difference }}</td>
        </tr>
        {% endfor %}
      </table>
      {% if filtered_films|length > 30 %}
      <p class="muted">MOSTRANDO 30 DE {{ filtered_films|length }}</p>
      {% endif %}
      {% endif %}
    </div>

    <!-- Consulta 4: Clientes con churn -->
    <div class="box">
      <h2>! ALERTA DE ABANDONO</h2>
      <p class="muted">ACTIVOS MAY-JUN 2005, PERDIDOS FEB 2006</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="churned"/>
        <button type="submit">► CARGAR DATOS</button>
      </form>

      {% if view == "churned" %}
      <p class="metric">
        <span class="count">{{ churned_customers|length }} PERDIDOS</span>
      </p>
      <table>
        <tr>
          <th>ID</th>
          <th>CLIENTE</th>
          <th>EMAIL</th>
          <th>ESTADO</th>
          <th>ALQUILERES</th>
          <th>ÚLTIMO ALQUILER</th>
        </tr>
        {% for r in churned_customers[:20] %}
        <tr>
          <td>{{ r.customer_id }}</td>
          <td>{{ r.customer_name }}</td>
          <td>{{ r.email }}</td>
          <td>{{ '✓' if r.active == 1 else '✗' }}</td>
          <td>{{ r.first_period_rentals }}</td>
          <td>{{ r.last_rental_date.strftime('%Y-%m-%d') if r.last_rental_date else 'N/A' }}</td>
        </tr>
        {% endfor %}
      </table>
      {% if churned_customers|length > 20 %}
      <p class="muted">MOSTRANDO 20 DE {{ churned_customers|length }}</p>
      {% endif %}
      {% endif %}
    </div>

  </body>
</html>
"""

@app.get("/")
def index():
    view = request.args.get("view", "")
    selected_category = request.args.get("category", "")
    
    session = Session()
    
    try:
        top_films = []
        high_spenders = []
        above_avg_films = []
        filtered_films = []
        churned_customers = []
        categories = []
        
        if view == "top_films":
            top_films = get_top_films_per_category(session)
        
        elif view == "high_spenders":
            high_spenders = get_high_spending_customers(session)
        
        elif view == "above_avg":
            above_avg_films = get_films_above_category_average(session)
            categories = sorted(set(r.category for r in above_avg_films))
            
            if selected_category:
                filtered_films = [r for r in above_avg_films if r.category == selected_category]
            else:
                filtered_films = above_avg_films
        
        elif view == "churned":
            churned_customers = get_churned_customers(session)
        
        return render_template_string(
            HTML,
            view=view,
            top_films=top_films,
            high_spenders=high_spenders,
            filtered_films=filtered_films,
            churned_customers=churned_customers,
            categories=categories,
            selected_category=selected_category
        )
    
    finally:
        session.close()


@app.get("/health")
def health():
    """Endpoint de healthcheck para verificar conectividad con la base de datos"""
    try:
        session = Session()
        session.execute("SELECT 1")
        session.close()
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}, 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)