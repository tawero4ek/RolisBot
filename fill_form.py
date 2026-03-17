import logging
import sys

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

# Настройка логирования
logging.basicConfig(
    filename="form_actions.log", level=logging.INFO, format="%(asctime)s - %(message)s"
)


def fill_form(terminal, time_input, last_name):
    # Настройки для запуска браузера
    options = Options()
    options.add_argument("--start-maximized")  # Открыть браузер в развернутом виде

    # Инициализация WebDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    try:
        # Открываем веб-сайт
        driver.get("http://127.0.0.1:5000/#")
        logging.info("Открыт веб-сайт http://127.0.0.1:5000/#")

        # Выбор терминала из выпадающего меню
        dropdown = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "menuButton"))
        )
        dropdown.click()
        logging.info("Нажата кнопка выбора терминала")

        terminals = {
            "ПКТ": "ПКТ",
            "ЛП Янино": "ЛП Янино",
            "Моби Дик": "Моби Дик",
            "НЕВА-МЕТАЛЛ": "НЕВА-МЕТАЛЛ",
            "Логистика-Терминал": "Логистика-Терминал",
            "УЛКТ": "УЛКТ",
            "МПК ЮГ-2": "МПК ЮГ-2",
            "ПЕТРОЛЕСПОРТ": "ПЕТРОЛЕСПОРТ",
            "НУТЭП": "НУТЭП",
            "РОЛИС-АВТО": "РОЛИС-АВТО",
        }
        if terminal not in terminals:
            logging.error(
                f"Ошибка: Терминал '{terminal}' не найден. Доступные терминалы: {', '.join(terminals.keys())}"
            )
            return

        # Найдите терминал в выпадающем меню
        terminal_element = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    f"//td[@class='gwt-MenuItem']/span[text()='{terminals[terminal]}']",
                )
            )
        )
        terminal_element.click()
        logging.info(f"Выбран терминал: {terminals[terminal]}")

        # Заполните время и фамилию (предполагая, что есть поля ввода для этих данных)
        time_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "timeInput"))
        )
        time_field.send_keys(time_input)
        logging.info(f"Заполнено время: {time_input}")

        last_name_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "lastNameInput"))
        )
        last_name_field.send_keys(last_name)
        logging.info(f"Заполнена фамилия: {last_name}")

        # Отправьте форму (настройте отправку формы по мере необходимости)
        submit_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "submitButton"))
        )
        submit_button.click()
        logging.info("Отправлена форма")

    except Exception as e:
        logging.error(f"Произошла ошибка: {e}")
        logging.error("Детали ошибки:", exc_info=True)
    finally:
        # Закройте WebDriver
        driver.quit()
        logging.info("WebDriver закрыт")


if __name__ == "__main__":
    terminal = sys.argv[1]
    time_input = sys.argv[2]
    last_name = sys.argv[3]
    fill_form(terminal, time_input, last_name)
