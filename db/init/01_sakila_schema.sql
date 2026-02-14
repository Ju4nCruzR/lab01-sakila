SET client_encoding = 'UTF8';

-- Drop all tables in reverse dependency order
DROP TABLE IF EXISTS payment CASCADE;
DROP TABLE IF EXISTS rental CASCADE;
DROP TABLE IF EXISTS inventory CASCADE;
DROP TABLE IF EXISTS film_category CASCADE;
DROP TABLE IF EXISTS film_actor CASCADE;
DROP TABLE IF EXISTS film CASCADE;
DROP TABLE IF EXISTS category CASCADE;
DROP TABLE IF EXISTS language CASCADE;
DROP TABLE IF EXISTS customer CASCADE;
DROP TABLE IF EXISTS staff CASCADE;
DROP TABLE IF EXISTS store CASCADE;
DROP TABLE IF EXISTS address CASCADE;
DROP TABLE IF EXISTS city CASCADE;
DROP TABLE IF EXISTS country CASCADE;
DROP TABLE IF EXISTS actor CASCADE;

CREATE TABLE actor (
    actor_id SMALLINT PRIMARY KEY,
    first_name VARCHAR(45) NOT NULL,
    last_name VARCHAR(45) NOT NULL,
    last_update TIMESTAMP NOT NULL
);

CREATE TABLE country (
    country_id SMALLINT PRIMARY KEY,
    country VARCHAR(50) NOT NULL,
    last_update TIMESTAMP NOT NULL
);

CREATE TABLE city (
    city_id SMALLINT PRIMARY KEY,
    city VARCHAR(50) NOT NULL,
    country_id SMALLINT NOT NULL,
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_city_country
        FOREIGN KEY (country_id)
        REFERENCES country(country_id)
);

CREATE TABLE address (
    address_id SMALLINT PRIMARY KEY,
    address VARCHAR(50) NOT NULL,
    address2 VARCHAR(50),
    district VARCHAR(20) NOT NULL,
    city_id SMALLINT NOT NULL,
    postal_code VARCHAR(10),
    phone VARCHAR(20) NOT NULL,
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_address_city
        FOREIGN KEY (city_id)
        REFERENCES city(city_id)
);

CREATE TABLE store (
    store_id SMALLINT PRIMARY KEY,
    manager_staff_id SMALLINT,
    address_id SMALLINT NOT NULL,
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_store_address
        FOREIGN KEY (address_id)
        REFERENCES address(address_id)
);

CREATE TABLE staff (
    staff_id SMALLINT PRIMARY KEY,
    first_name VARCHAR(45) NOT NULL,
    last_name VARCHAR(45) NOT NULL,
    address_id SMALLINT NOT NULL,
    email VARCHAR(50),
    store_id SMALLINT NOT NULL,
    active SMALLINT NOT NULL,
    username VARCHAR(16) NOT NULL,
    contrasena VARCHAR(40),
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_staff_address
        FOREIGN KEY (address_id)
        REFERENCES address(address_id),
    CONSTRAINT fk_staff_store
        FOREIGN KEY (store_id)
        REFERENCES store(store_id)
);

CREATE TABLE customer (
    customer_id SMALLINT PRIMARY KEY,
    store_id SMALLINT NOT NULL,
    first_name VARCHAR(45) NOT NULL,
    last_name VARCHAR(45) NOT NULL,
    email VARCHAR(50),
    address_id SMALLINT NOT NULL,
    active SMALLINT NOT NULL,
    create_date TIMESTAMP NOT NULL,
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_customer_store
        FOREIGN KEY (store_id)
        REFERENCES store(store_id),
    CONSTRAINT fk_customer_address
        FOREIGN KEY (address_id)
        REFERENCES address(address_id)
);

CREATE TABLE language (
    language_id SMALLINT PRIMARY KEY,
    name VARCHAR(20) NOT NULL,
    last_update TIMESTAMP NOT NULL
);

CREATE TABLE category (
    category_id SMALLINT PRIMARY KEY,
    name VARCHAR(25) NOT NULL,
    last_update TIMESTAMP NOT NULL
);

CREATE TABLE film (
    film_id SMALLINT PRIMARY KEY,
    title VARCHAR(128) NOT NULL,
    description TEXT,
    release_year SMALLINT,
    language_id SMALLINT NOT NULL,
    original_language_id SMALLINT,
    rental_duration SMALLINT NOT NULL,
    rental_rate NUMERIC(4,2) NOT NULL,
    length SMALLINT,
    replacement_cost NUMERIC(5,2) NOT NULL,
    rating VARCHAR(10),
    special_features VARCHAR(255),
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_film_language
        FOREIGN KEY (language_id)
        REFERENCES language(language_id),
    CONSTRAINT fk_film_original_language
        FOREIGN KEY (original_language_id)
        REFERENCES language(language_id)
);

CREATE TABLE film_actor (
    actor_id SMALLINT NOT NULL,
    film_id SMALLINT NOT NULL,
    last_update TIMESTAMP NOT NULL,
    PRIMARY KEY (actor_id, film_id),
    CONSTRAINT fk_film_actor_actor
        FOREIGN KEY (actor_id)
        REFERENCES actor(actor_id),
    CONSTRAINT fk_film_actor_film
        FOREIGN KEY (film_id)
        REFERENCES film(film_id)
);

CREATE TABLE film_category (
    film_id SMALLINT NOT NULL,
    category_id SMALLINT NOT NULL,
    last_update TIMESTAMP NOT NULL,
    PRIMARY KEY (film_id, category_id),
    CONSTRAINT fk_film_category_film
        FOREIGN KEY (film_id)
        REFERENCES film(film_id),
    CONSTRAINT fk_film_category_category
        FOREIGN KEY (category_id)
        REFERENCES category(category_id)
);

CREATE TABLE inventory (
    inventory_id INTEGER PRIMARY KEY,
    film_id SMALLINT NOT NULL,
    store_id SMALLINT NOT NULL,
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_inventory_film
        FOREIGN KEY (film_id)
        REFERENCES film(film_id),
    CONSTRAINT fk_inventory_store
        FOREIGN KEY (store_id)
        REFERENCES store(store_id)
);

CREATE TABLE rental (
    rental_id INTEGER PRIMARY KEY,
    rental_date TIMESTAMP NOT NULL,
    inventory_id INTEGER NOT NULL,
    customer_id SMALLINT NOT NULL,
    return_date TIMESTAMP,
    staff_id SMALLINT NOT NULL,
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_rental_inventory
        FOREIGN KEY (inventory_id)
        REFERENCES inventory(inventory_id),
    CONSTRAINT fk_rental_customer
        FOREIGN KEY (customer_id)
        REFERENCES customer(customer_id),
    CONSTRAINT fk_rental_staff
        FOREIGN KEY (staff_id)
        REFERENCES staff(staff_id)
);

CREATE TABLE payment (
    payment_id SMALLINT PRIMARY KEY,
    customer_id SMALLINT NOT NULL,
    staff_id SMALLINT NOT NULL,
    rental_id INTEGER NOT NULL,
    amount NUMERIC(5,2) NOT NULL,
    payment_date TIMESTAMP NOT NULL,
    last_update TIMESTAMP NOT NULL,
    CONSTRAINT fk_payment_customer
        FOREIGN KEY (customer_id)
        REFERENCES customer(customer_id),
    CONSTRAINT fk_payment_staff
        FOREIGN KEY (staff_id)
        REFERENCES staff(staff_id),
    CONSTRAINT fk_payment_rental
        FOREIGN KEY (rental_id)
        REFERENCES rental(rental_id)
);
