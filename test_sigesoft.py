import os
import time
import allure

from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@allure.feature("SIGESOFT")
@allure.story("Login y carga del sistema")
@allure.title("Validar login exitoso en SIGESOFT")
def test_login_sigesoft():

    load_dotenv()

    user = os.getenv("SIGESOFT_USER")
    pwd = os.getenv("SIGESOFT_PASSWORD")

    assert user, "No existe SIGESOFT_USER en el archivo .env"
    assert pwd, "No existe SIGESOFT_PASSWORD en el archivo .env"

    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")

    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 60)

    tiempo_inicio_total = time.time()

    try:
        with allure.step("Abrir SIGESOFT"):
            inicio = time.time()
            driver.get("https://sigesoft.quito.gob.ec")
            tiempo_apertura = round(time.time() - inicio, 2)
            print(f"⏱ Tiempo de apertura: {tiempo_apertura} segundos")

        with allure.step("Ingresar credenciales"):
            inicio = time.time()

            wait.until(
                EC.presence_of_element_located((By.ID, "username"))
            ).send_keys(user)

            wait.until(
                EC.presence_of_element_located((By.ID, "password"))
            ).send_keys(pwd + Keys.ENTER)

            tiempo_login = round(time.time() - inicio, 2)
            print(f"⏱ Tiempo de envío de login: {tiempo_login} segundos")

        with allure.step("Esperar ingreso al sistema"):
            inicio = time.time()

            wait.until(lambda d: "admin" in d.current_url)

            tiempo_carga = round(time.time() - inicio, 2)
            print(f"⏱ Tiempo ddir .\allure-resultse carga del sistema: {tiempo_carga} segundos")

            print("URL:", driver.current_url)
            print("Título:", driver.title)

        with allure.step("Esperar renderizado visual de SIGESOFT"):
            time.sleep(5)

            posibles_textos = [
                "SIGESOFT",
                "Reportería",
                "Bandeja de QA",
                "QA / Pruebas",
                "Carga Diaria",
                "Cerrar Sesión",
                user
            ]

            encontrado = False

            for texto in posibles_textos:
                elementos = driver.find_elements(
                    By.XPATH,
                    f"//*[contains(normalize-space(.), '{texto}')]"
                )

                if len(elementos) > 0:
                    print(f"✅ Encontrado en pantalla: {texto}")
                    encontrado = True
                    break

            if not encontrado:
                print("❌ No se encontró texto visible del sistema.")
                print("Guardando evidencia...")

                driver.save_screenshot("error_sigesoft.png")

                with open("debug_sigesoft.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)

            assert encontrado, "El sistema cargó /admin, pero no se visualizó el menú o contenido principal"

        with allure.step("Registrar tiempo total"):
            tiempo_total = round(time.time() - tiempo_inicio_total, 2)
            print(f"✅ Tiempo total de ejecución: {tiempo_total} segundos")

    finally:
        time.sleep(2)
        driver.quit()