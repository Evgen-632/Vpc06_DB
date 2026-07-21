"""Демонстрация работы с пользователями и заказами в PostgreSQL."""

from decimal import Decimal

from postgres_driver import PostgresDriver


def main():
    driver = PostgresDriver()
    try:
        driver.connect()
        driver.create_tables()
        driver.clear_test_data()

        # Уникальные имена позволяют безопасно повторять демонстрацию.
        ivan_id = driver.add_user("Vpc06 test: Иван", 28)
        maria_id = driver.add_user("Vpc06 test: Мария", 31)
        alexey_id = driver.add_user("Vpc06 test: Алексей", 24)

        driver.add_order(ivan_id, Decimal("1250.50"))
        driver.add_order(maria_id, Decimal("2500.00"))

        print("Сумма заказов по пользователям:")
        for _, name, total in driver.get_user_totals():
            display_name = name.removeprefix(driver.TEST_PREFIX)
            print(f"{display_name} — {total:.2f}")

        # Отдельная проверка ON DELETE CASCADE.
        cascade_user_id = driver.add_user("Vpc06 test: Cascade", 40)
        driver.add_order(cascade_user_id, Decimal("99.99"))
        driver.delete_user(cascade_user_id)
        cascade_orders = driver.get_orders_by_user(cascade_user_id)
        print(
            "ON DELETE CASCADE подтверждено: заказы тестового пользователя удалены."
            if not cascade_orders
            else "ON DELETE CASCADE НЕ подтверждено: заказы остались."
        )
    except Exception as error:
        print(f"Работа приложения завершилась с ошибкой: {error}")
    finally:
        driver.close()


if __name__ == "__main__":
    main()
