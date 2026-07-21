"""Небольшой драйвер для работы приложения с PostgreSQL."""

import os
from decimal import Decimal

import psycopg2
from dotenv import load_dotenv


class PostgresDriver:
    """Инкапсулирует подключение и операции с таблицами users и orders."""

    # Префикс позволяет удалять только записи, созданные этим примером.
    TEST_PREFIX = "Vpc06 test: "

    def __init__(self):
        load_dotenv()
        self.connection = None

    def connect(self):
        """Подключиться к PostgreSQL, используя настройки из окружения."""
        try:
            self.connection = psycopg2.connect(
                host=os.getenv("DB_HOST"),
                port=os.getenv("DB_PORT"),
                dbname=os.getenv("DB_NAME"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
            )
            print("Подключение к PostgreSQL установлено.")
        except psycopg2.Error as error:
            print(f"Ошибка подключения к PostgreSQL: {error}")
            raise

    def close(self):
        """Безопасно закрыть соединение."""
        if self.connection is not None and not self.connection.closed:
            self.connection.close()
            print("Соединение с PostgreSQL закрыто.")

    def create_tables(self):
        """Создать необходимые таблицы."""
        try:
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        """
                        CREATE TABLE IF NOT EXISTS users (
                            id SERIAL PRIMARY KEY,
                            name TEXT NOT NULL,
                            age INT CHECK (age >= 0)
                        );
                        CREATE TABLE IF NOT EXISTS orders (
                            id SERIAL PRIMARY KEY,
                            user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                            amount NUMERIC(10, 2) NOT NULL CHECK (amount > 0),
                            created_at TIMESTAMP DEFAULT NOW()
                        );
                        """
                    )
        except psycopg2.Error as error:
            print(f"Ошибка создания таблиц: {error}")
            raise

    def clear_test_data(self):
        """Удалить только пользователей с префиксом этого приложения."""
        try:
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM users WHERE name LIKE %s",
                        (f"{self.TEST_PREFIX}%",),
                    )
        except psycopg2.Error as error:
            print(f"Ошибка очистки тестовых данных: {error}")
            raise

    def add_user(self, name, age):
        """Добавить пользователя и вернуть его id."""
        try:
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO users (name, age) VALUES (%s, %s) RETURNING id",
                        (name, age),
                    )
                    return cursor.fetchone()[0]
        except psycopg2.Error as error:
            print(f"Ошибка добавления пользователя: {error}")
            raise

    def add_order(self, user_id, amount):
        """Добавить заказ и вернуть его id."""
        try:
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO orders (user_id, amount) VALUES (%s, %s) RETURNING id",
                        (user_id, amount),
                    )
                    return cursor.fetchone()[0]
        except psycopg2.Error as error:
            print(f"Ошибка добавления заказа: {error}")
            raise

    def get_user_totals(self):
        """Вернуть сумму заказов для каждого пользователя."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        u.id,
                        u.name,
                        COALESCE(SUM(o.amount), 0) AS total_amount
                    FROM users u
                    LEFT JOIN orders o ON o.user_id = u.id
                    GROUP BY u.id, u.name
                    ORDER BY total_amount DESC;
                    """
                )
                return cursor.fetchall()
        except psycopg2.Error as error:
            print(f"Ошибка получения сумм заказов: {error}")
            raise

    def delete_user(self, user_id):
        """Удалить пользователя; его заказы удалятся каскадно."""
        try:
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        except psycopg2.Error as error:
            print(f"Ошибка удаления пользователя: {error}")
            raise

    def get_orders_by_user(self, user_id):
        """Вернуть заказы указанного пользователя."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, user_id, amount, created_at FROM orders WHERE user_id = %s ORDER BY id",
                    (user_id,),
                )
                return cursor.fetchall()
        except psycopg2.Error as error:
            print(f"Ошибка получения заказов пользователя: {error}")
            raise


__all__ = ["PostgresDriver", "Decimal"]
