"""
CONSULTAS DE NEGOCIO - IMPLEMENTACIÓN SQLALCHEMY ORM
Funciones para ejecutar las 4 consultas de análisis sobre la base de datos Sakila.
"""

from sqlalchemy import func, extract
from sqlalchemy.sql.expression import literal_column
from model import (
    Film, Category, FilmCategory, Inventory, Rental,
    Customer, Payment
)


def get_top_films_per_category(session):
    """
    Consulta 1: Películas con más alquileres por categoría.
    
    Identifica la película más alquilada dentro de cada categoría
    utilizando ROW_NUMBER() para rankear por número de alquileres.
    
    Args:
        session: Sesión SQLAlchemy activa
        
    Returns:
        List[tuple]: (categoría, título, número_de_alquileres)
    """
    # Subconsulta: contar alquileres por película y categoría
    rental_counts = (
        session.query(
            Film.film_id,
            Film.title,
            Category.name.label('category'),
            func.count(Rental.rental_id).label('rental_count'),
            func.row_number().over(
                partition_by=Category.category_id,
                order_by=func.count(Rental.rental_id).desc()
            ).label('rank_in_category')
        )
        .join(FilmCategory, Film.film_id == FilmCategory.film_id)
        .join(Category, FilmCategory.category_id == Category.category_id)
        .join(Inventory, Film.film_id == Inventory.film_id)
        .join(Rental, Inventory.inventory_id == Rental.inventory_id)
        .group_by(Film.film_id, Film.title, Category.category_id, Category.name)
        .subquery()
    )
    
    # Consulta principal: filtrar solo rank = 1
    results = (
        session.query(
            rental_counts.c.category,
            rental_counts.c.title,
            rental_counts.c.rental_count
        )
        .filter(rental_counts.c.rank_in_category == 1)
        .order_by(rental_counts.c.rental_count.desc(), rental_counts.c.category)
        .all()
    )
    
    return results


def get_high_spending_customers(session):
    """
    Consulta 2: Clientes con gasto total superior al promedio.
    
    Identifica clientes cuyo gasto acumulado supera el gasto
    promedio global de todos los clientes.
    
    Args:
        session: Sesión SQLAlchemy activa
        
    Returns:
        List[tuple]: (customer_id, nombre, email, gasto_total, 
                      promedio_global, diferencia)
    """
    # Subconsulta: gasto total por cliente
    customer_spending = (
        session.query(
            Customer.customer_id,
            (Customer.first_name + ' ' + Customer.last_name).label('customer_name'),
            Customer.email,
            func.sum(Payment.amount).label('total_spent')
        )
        .join(Payment, Customer.customer_id == Payment.customer_id)
        .group_by(Customer.customer_id, Customer.first_name, Customer.last_name, Customer.email)
        .subquery()
    )
    
    # Calcular promedio global
    avg_spending = session.query(func.avg(customer_spending.c.total_spent)).scalar()
    
    # Filtrar clientes sobre el promedio
    results = (
        session.query(
            customer_spending.c.customer_id,
            customer_spending.c.customer_name,
            customer_spending.c.email,
            func.round(customer_spending.c.total_spent, 2).label('total_spent'),
            func.round(literal_column(str(avg_spending)), 2).label('average_spent'),
            func.round(customer_spending.c.total_spent - avg_spending, 2).label('difference')
        )
        .filter(customer_spending.c.total_spent > avg_spending)
        .order_by(customer_spending.c.total_spent.desc())
        .all()
    )
    
    return results


def get_films_above_category_average(session):
    """
    Consulta 3: Películas más alquiladas que el promedio de su categoría.
    
    Encuentra todas las películas cuyo número de alquileres supera
    el promedio de alquileres dentro de su propia categoría.
    
    Args:
        session: Sesión SQLAlchemy activa
        
    Returns:
        List[tuple]: (categoría, título, alquileres, promedio_categoría, diferencia)
    """
    # Subconsulta: alquileres por película
    film_rentals = (
        session.query(
            Film.film_id,
            Film.title,
            Category.category_id,
            Category.name.label('category'),
            func.count(Rental.rental_id).label('rental_count')
        )
        .join(FilmCategory, Film.film_id == FilmCategory.film_id)
        .join(Category, FilmCategory.category_id == Category.category_id)
        .join(Inventory, Film.film_id == Inventory.film_id)
        .join(Rental, Inventory.inventory_id == Rental.inventory_id)
        .group_by(Film.film_id, Film.title, Category.category_id, Category.name)
        .subquery()
    )
    
    # Subconsulta: promedio por categoría
    category_averages = (
        session.query(
            film_rentals.c.category_id,
            func.avg(film_rentals.c.rental_count).label('avg_rentals')
        )
        .group_by(film_rentals.c.category_id)
        .subquery()
    )
    
    # Join y filtro
    results = (
        session.query(
            film_rentals.c.category,
            film_rentals.c.title,
            film_rentals.c.rental_count,
            func.round(category_averages.c.avg_rentals, 2).label('category_avg'),
            func.round(film_rentals.c.rental_count - category_averages.c.avg_rentals, 2).label('difference')
        )
        .join(category_averages, film_rentals.c.category_id == category_averages.c.category_id)
        .filter(film_rentals.c.rental_count > category_averages.c.avg_rentals)
        .order_by(film_rentals.c.category, film_rentals.c.rental_count.desc())
        .all()
    )
    
    return results


def get_churned_customers(session):
    """
    Consulta 4: Clientes activos al inicio pero no al final del período.
    
    Detecta clientes que realizaron alquileres en mayo-junio 2005
    pero no volvieron en febrero 2006, indicando churn o pérdida
    de engagement a largo plazo.
    
    Args:
        session: Sesión SQLAlchemy activa
        
    Returns:
        List[Row]: Filas con información de clientes con churn
    """
    from sqlalchemy import text
    
    # Usar SQL directo para esta consulta que es problemática con ORM
    sql = text("""
        WITH first_period_customers AS (
            SELECT DISTINCT customer_id
            FROM rental
            WHERE EXTRACT(MONTH FROM rental_date) IN (5, 6)
        ),
        last_period_customers AS (
            SELECT DISTINCT customer_id
            FROM rental
            WHERE EXTRACT(MONTH FROM rental_date) = 2
        )
        SELECT 
            c.customer_id,
            c.first_name || ' ' || c.last_name AS customer_name,
            c.email,
            c.active,
            COUNT(r.rental_id) AS first_period_rentals,
            MAX(r.rental_date) AS last_rental_date
        FROM customer c
        INNER JOIN first_period_customers fp ON c.customer_id = fp.customer_id
        LEFT JOIN last_period_customers lp ON c.customer_id = lp.customer_id
        INNER JOIN rental r ON c.customer_id = r.customer_id
        WHERE lp.customer_id IS NULL
          AND EXTRACT(MONTH FROM r.rental_date) IN (5, 6)
        GROUP BY c.customer_id, c.first_name, c.last_name, c.email, c.active
        ORDER BY COUNT(r.rental_id) DESC
    """)
    
    results = session.execute(sql).mappings().all()
    return results
    






