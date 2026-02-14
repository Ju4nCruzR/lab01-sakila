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
    <title>Sakila - Análisis de Negocio</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 24px; background: #f9f9f9; }
      h1 { color: #2c3e50; }
      .box { 
        border: 1px solid #ddd; 
        padding: 20px; 
        margin-bottom: 20px; 
        border-radius: 8px; 
        background: white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
      }
      .box h2 { margin-top: 0; color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 8px; }
      button { 
        padding: 10px 20px; 
        background: #3498db; 
        color: white; 
        border: none; 
        border-radius: 4px; 
        cursor: pointer;
        font-size: 14px;
      }
      button:hover { background: #2980b9; }
      table { border-collapse: collapse; width: 100%; margin-top: 16px; }
      th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
      th { background: #ecf0f1; font-weight: bold; }
      tr:nth-child(even) { background: #f8f9fa; }
      .muted { color: #7f8c8d; font-size: 14px; }
      .count { 
        display: inline-block; 
        background: #e74c3c; 
        color: white; 
        padding: 4px 10px; 
        border-radius: 12px; 
        font-size: 13px;
        margin-left: 8px;
      }
      .metric { 
        display: inline-block;
        background: #2ecc71;
        color: white;
        padding: 6px 12px;
        border-radius: 4px;
        margin: 8px 0;
        font-weight: bold;
      }
    </style>
  </head>

  <body>
    <h1>📊 Sakila - Análisis de Negocio</h1>
    <p class="muted">Consultas de análisis implementadas con SQLAlchemy ORM</p>

    <!-- Consulta 1: Top películas por categoría -->
    <div class="box">
      <h2>🎬 Películas Más Alquiladas por Categoría</h2>
      <p class="muted">Identifica la película más popular dentro de cada categoría del catálogo</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="top_films"/>
        <button type="submit">Ver Resultados</button>
      </form>

      {% if view == "top_films" %}
      <p class="metric">{{ top_films|length }} categorías analizadas</p>
      <table>
        <tr>
          <th>Categoría</th>
          <th>Película</th>
          <th>Alquileres</th>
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
      <h2>💰 Clientes con Gasto Superior al Promedio</h2>
      <p class="muted">Clientes cuyo gasto total supera el promedio global</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="high_spenders"/>
        <button type="submit">Ver Resultados</button>
      </form>

      {% if view == "high_spenders" %}
      <p class="metric">
        Promedio global: ${{ high_spenders[0].average_spent if high_spenders else '0.00' }}
        <span class="count">{{ high_spenders|length }} clientes sobre el promedio</span>
      </p>
      <table>
        <tr>
          <th>ID</th>
          <th>Cliente</th>
          <th>Email</th>
          <th>Gasto Total</th>
          <th>Diferencia vs Promedio</th>
        </tr>
        {% for r in high_spenders[:20] %}
        <tr>
          <td>{{ r.customer_id }}</td>
          <td>{{ r.customer_name }}</td>
          <td>{{ r.email }}</td>
          <td><strong>${{ r.total_spent }}</strong></td>
          <td style="color: #27ae60;">+${{ r.difference }}</td>
        </tr>
        {% endfor %}
      </table>
      {% if high_spenders|length > 20 %}
      <p class="muted">Mostrando top 20 de {{ high_spenders|length }} clientes</p>
      {% endif %}
      {% endif %}
    </div>

    <!-- Consulta 3: Películas sobre promedio de categoría -->
    <div class="box">
      <h2>📈 Películas sobre el Promedio de su Categoría</h2>
      <p class="muted">Películas cuyo desempeño supera el promedio de alquileres de su género</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="above_avg"/>
        <label>Categoría:</label>
        <select name="category">
          <option value="">(todas)</option>
          {% for cat in categories %}
          <option value="{{ cat }}" {% if cat == selected_category %}selected{% endif %}>
            {{ cat }}
          </option>
          {% endfor %}
        </select>
        <button type="submit">Filtrar</button>
      </form>

      {% if view == "above_avg" %}
      <p class="metric">{{ filtered_films|length }} películas sobre el promedio</p>
      <table>
        <tr>
          <th>Categoría</th>
          <th>Película</th>
          <th>Alquileres</th>
          <th>Promedio Categoría</th>
          <th>Diferencia</th>
        </tr>
        {% for r in filtered_films[:30] %}
        <tr>
          <td>{{ r.category }}</td>
          <td>{{ r.title }}</td>
          <td><strong>{{ r.rental_count }}</strong></td>
          <td>{{ r.category_avg }}</td>
          <td style="color: #27ae60;">+{{ r.difference }}</td>
        </tr>
        {% endfor %}
      </table>
      {% if filtered_films|length > 30 %}
      <p class="muted">Mostrando top 30 de {{ filtered_films|length }} películas</p>
      {% endif %}
      {% endif %}
    </div>

    <!-- Consulta 4: Clientes con churn -->
    <div class="box">
      <h2>⚠️ Clientes con Churn Detectado</h2>
      <p class="muted">Clientes activos en mayo-junio 2005 que no volvieron en febrero 2006</p>
      
      <form method="get" action="/">
        <input type="hidden" name="view" value="churned"/>
        <button type="submit">Ver Resultados</button>
      </form>

      {% if view == "churned" %}
      <p class="metric">
        <span class="count">{{ churned_customers|length }} clientes perdidos</span>
      </p>
      <table>
        <tr>
          <th>ID</th>
          <th>Cliente</th>
          <th>Email</th>
          <th>Estado</th>
          <th>Alquileres Iniciales</th>
          <th>Último Alquiler</th>
        </tr>
        {% for r in churned_customers[:20] %}
        <tr>
          <td>{{ r.customer_id }}</td>
          <td>{{ r.customer_name }}</td>
          <td>{{ r.email }}</td>
          <td>{{ '✅ Activo' if r.active == 1 else '❌ Inactivo' }}</td>
          <td>{{ r.first_period_rentals }}</td>
          <td>{{ r.last_rental_date.strftime('%Y-%m-%d') if r.last_rental_date else 'N/A' }}</td>
        </tr>
        {% endfor %}
      </table>
      {% if churned_customers|length > 20 %}
      <p class="muted">Mostrando 20 de {{ churned_customers|length }} clientes con churn</p>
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
        # Variables para el template
        top_films = []
        high_spenders = []
        above_avg_films = []
        filtered_films = []
        churned_customers = []
        categories = []
        
        # Ejecutar consultas según la vista seleccionada
        if view == "top_films":
            top_films = get_top_films_per_category(session)
        
        elif view == "high_spenders":
            high_spenders = get_high_spending_customers(session)
        
        elif view == "above_avg":
            above_avg_films = get_films_above_category_average(session)
            
            # Extraer categorías únicas para el filtro
            categories = sorted(set(r.category for r in above_avg_films))
            
            # Filtrar por categoría si se seleccionó una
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
        # Verificar conexión ejecutando una consulta simple
        session.execute("SELECT 1")
        session.close()
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}, 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)



    