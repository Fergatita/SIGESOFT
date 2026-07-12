import os
import time
from pathlib import Path

import allure
import pytest
from dotenv import load_dotenv
from selenium import webdriver
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# ============================================================
# CONFIGURACIÓN
# ============================================================

load_dotenv()

BANDEJA_QA_URL = (
    "https://sigesoft.quito.gob.ec/"
    "admin/qa/bandeja-propuesta-tecnica"
)

USUARIO = os.getenv("SIGESOFT_USER")
PASSWORD = os.getenv("SIGESOFT_PASSWORD")
TEXTO_BUSQUEDA = os.getenv("SIGESOFT_BUSQUEDA", "SIGEN")

TIEMPO_ESPERA = 40

CARPETA_EVIDENCIAS = Path("evidencias")
CARPETA_EVIDENCIAS.mkdir(exist_ok=True)


# ============================================================
# CONFIGURACIÓN DEL NAVEGADOR
# ============================================================

@pytest.fixture
def driver():
    opciones = Options()

    opciones.add_argument("--start-maximized")
    opciones.add_argument("--disable-notifications")
    opciones.add_argument("--disable-popup-blocking")
    opciones.add_argument("--ignore-certificate-errors")
    opciones.add_argument("--disable-dev-shm-usage")
    opciones.add_argument("--no-sandbox")

    navegador = webdriver.Chrome(options=opciones)
    navegador.set_page_load_timeout(60)

    yield navegador

    navegador.quit()


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def adjuntar_evidencia(driver, nombre):
    """Guarda una captura y la adjunta al reporte Allure."""

    nombre_archivo = nombre.lower().replace(" ", "_")
    ruta = CARPETA_EVIDENCIAS / f"{nombre_archivo}.png"

    captura = driver.get_screenshot_as_png()

    with open(ruta, "wb") as archivo:
        archivo.write(captura)

    allure.attach(
        captura,
        name=nombre,
        attachment_type=allure.attachment_type.PNG,
    )


def buscar_elemento_visible(driver, selectores, timeout=20):
    """
    Busca el primer elemento visible utilizando varios selectores.
    """

    limite = time.time() + timeout

    while time.time() < limite:
        for tipo, selector in selectores:
            elementos = driver.find_elements(tipo, selector)

            for elemento in elementos:
                try:
                    if elemento.is_displayed():
                        return elemento
                except Exception:
                    continue

        time.sleep(0.5)

    raise TimeoutException(
        "No se encontró un elemento visible con los selectores indicados."
    )


def hacer_click_seguro(driver, elemento):
    """
    Intenta hacer clic normalmente y utiliza JavaScript
    cuando otro elemento intercepta el clic.
    """

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        elemento,
    )

    time.sleep(1)

    try:
        elemento.click()
    except (ElementClickInterceptedException, Exception):
        driver.execute_script(
            "arguments[0].click();",
            elemento,
        )


# ============================================================
# INICIO DE SESIÓN
# ============================================================

def realizar_login(driver):
    """Inicia sesión en SIGESOFT."""

    if not USUARIO or not PASSWORD:
        pytest.fail(
            "No se encontraron las credenciales. "
            "Revisa SIGESOFT_USER y SIGESOFT_PASSWORD en el archivo .env."
        )

    wait = WebDriverWait(driver, TIEMPO_ESPERA)

    with allure.step("Abrir SIGESOFT"):
        driver.get(BANDEJA_QA_URL)

    with allure.step("Esperar la pantalla de autenticación"):
        campo_usuario = wait.until(
            EC.visibility_of_element_located(
                (By.ID, "username")
            )
        )

        campo_password = wait.until(
            EC.visibility_of_element_located(
                (By.ID, "password")
            )
        )

    with allure.step("Ingresar las credenciales"):
        campo_usuario.clear()
        campo_usuario.send_keys(USUARIO)

        campo_password.clear()
        campo_password.send_keys(PASSWORD)

        adjuntar_evidencia(
            driver,
            "Credenciales ingresadas",
        )

    with allure.step("Enviar el formulario de autenticación"):
        selectores_login = [
            (By.ID, "kc-login"),
            (By.NAME, "login"),
            (By.CSS_SELECTOR, "input[type='submit']"),
            (By.CSS_SELECTOR, "button[type='submit']"),
        ]

        boton_login = buscar_elemento_visible(
            driver,
            selectores_login,
            timeout=15,
        )

        hacer_click_seguro(
            driver,
            boton_login,
        )

    with allure.step("Esperar el ingreso al sistema"):
        wait.until(
            lambda navegador:
            "/admin" in navegador.current_url
            and "openid-connect" not in navegador.current_url
        )

        time.sleep(4)

    with allure.step("Validar la carga de SIGESOFT"):
        assert "/admin" in driver.current_url, (
            f"No se ingresó al panel de SIGESOFT. "
            f"URL actual: {driver.current_url}"
        )

        adjuntar_evidencia(
            driver,
            "SIGESOFT cargado correctamente",
        )


# ============================================================
# APERTURA DE LA BANDEJA DE QA
# ============================================================

def abrir_bandeja_qa(driver):
    """Abre la pantalla Bandeja de QA."""

    driver.get(BANDEJA_QA_URL)

    WebDriverWait(driver, TIEMPO_ESPERA).until(
        lambda navegador:
        "bandeja-propuesta-tecnica" in navegador.current_url
    )

    selectores_bandeja = [
        (
            By.XPATH,
            "//h1[contains(normalize-space(), 'Bandeja de QA')]",
        ),
        (
            By.XPATH,
            "//*[contains(normalize-space(), 'Bandeja de QA')]",
        ),
        (
            By.CSS_SELECTOR,
            "input[placeholder*='Título']",
        ),
    ]

    buscar_elemento_visible(
        driver,
        selectores_bandeja,
        timeout=30,
    )

    time.sleep(2)

    adjuntar_evidencia(
        driver,
        "Bandeja de QA cargada",
    )


# ============================================================
# BÚSQUEDA DE REGISTROS
# ============================================================

def localizar_campo_busqueda(driver):
    """Localiza el campo de búsqueda de la Bandeja de QA."""

    selectores = [
        (
            By.CSS_SELECTOR,
            "input[placeholder='Título, descripción, área o requerimiento']",
        ),
        (
            By.CSS_SELECTOR,
            "input[placeholder*='Título']",
        ),
        (
            By.XPATH,
            "//input[contains(@placeholder, 'requerimiento')]",
        ),
    ]

    return buscar_elemento_visible(
        driver,
        selectores,
        timeout=30,
    )


def ejecutar_busqueda(driver, texto_busqueda):
    """
    Ingresa el criterio utilizando JavaScript para evitar
    que el mat-label de Angular intercepte el clic.
    """

    campo_busqueda = localizar_campo_busqueda(driver)

    with allure.step(
        f"Ingresar el criterio de búsqueda: {texto_busqueda}"
    ):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            campo_busqueda,
        )

        time.sleep(1)

        driver.execute_script(
            "arguments[0].focus();",
            campo_busqueda,
        )

        driver.execute_script(
            "arguments[0].value = arguments[1];",
            campo_busqueda,
            texto_busqueda,
        )

        driver.execute_script(
            """
            arguments[0].dispatchEvent(
                new Event('input', {bubbles: true})
            );

            arguments[0].dispatchEvent(
                new Event('change', {bubbles: true})
            );
            """,
            campo_busqueda,
        )

        assert campo_busqueda.get_attribute("value") == texto_busqueda, (
            "El criterio no se ingresó correctamente "
            "en el campo de búsqueda."
        )

        adjuntar_evidencia(
            driver,
            "Criterio ingresado en el buscador",
        )

    with allure.step("Ejecutar la búsqueda"):
        selectores_boton = [
            (
                By.XPATH,
                "//button[@aria-label='Buscar']",
            ),
            (
                By.XPATH,
                "//button[contains(@aria-label, 'Buscar')]",
            ),
            (
                By.XPATH,
                "//button[.//mat-icon[contains(text(), 'search')]]",
            ),
        ]

        try:
            boton_buscar = buscar_elemento_visible(
                driver,
                selectores_boton,
                timeout=10,
            )

            hacer_click_seguro(
                driver,
                boton_buscar,
            )

        except TimeoutException:
            # En algunos formularios Angular la búsqueda se actualiza
            # automáticamente al escribir.
            pass

    time.sleep(4)

    adjuntar_evidencia(
        driver,
        "Resultados de la búsqueda",
    )


def obtener_texto_resultados(driver):
    """Obtiene el texto visible de los registros encontrados."""

    selectores = [
        (By.CSS_SELECTOR, ".propuestas-grid"),
        (By.CSS_SELECTOR, "[class*='propuestas-grid']"),
        (By.CSS_SELECTOR, "[class*='propuesta']"),
        (By.CSS_SELECTOR, "mat-card"),
        (By.CSS_SELECTOR, "table"),
    ]

    for tipo, selector in selectores:
        elementos = driver.find_elements(tipo, selector)

        textos = []

        for elemento in elementos:
            try:
                texto = elemento.text.strip()

                if elemento.is_displayed() and texto:
                    textos.append(texto)
            except Exception:
                continue

        if textos:
            return "\n".join(textos)

    return ""


# ============================================================
# CIERRE DE SESIÓN
# ============================================================

def cerrar_sesion(driver):
    """
    Cierra la sesión de SIGESOFT y valida la salida del área autenticada.
    """

    wait = WebDriverWait(driver, TIEMPO_ESPERA)
    url_antes = driver.current_url

    with allure.step("Localizar la opción Cerrar Sesión"):
        selectores_cerrar = [
            (
                By.XPATH,
                "//*[normalize-space()='Cerrar Sesión']"
            ),
            (
                By.XPATH,
                "//*[normalize-space()='Cerrar sesión']"
            ),
            (
                By.XPATH,
                "//a[contains(normalize-space(), 'Cerrar Sesión')]"
            ),
            (
                By.XPATH,
                "//button[contains(normalize-space(), 'Cerrar Sesión')]"
            ),
        ]

        opcion_cerrar = buscar_elemento_visible(
            driver,
            selectores_cerrar,
            timeout=20,
        )

    with allure.step("Presionar Cerrar Sesión"):
        adjuntar_evidencia(
            driver,
            "Antes de cerrar sesión",
        )

        # Busca el elemento padre que realmente sea clicable.
        elemento_clicable = driver.execute_script(
            """
            let elemento = arguments[0];

            return elemento.closest(
                'a, button, [role="button"], .sidemenu-link, li'
            ) || elemento;
            """,
            opcion_cerrar,
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            elemento_clicable,
        )

        time.sleep(1)

        driver.execute_script(
            "arguments[0].click();",
            elemento_clicable,
        )

    # Algunas aplicaciones muestran una confirmación.
    time.sleep(2)

    with allure.step("Aceptar confirmación si aparece"):
        selectores_confirmacion = [
            (
                By.XPATH,
                "//button[normalize-space()='Aceptar']"
            ),
            (
                By.XPATH,
                "//button[normalize-space()='Sí']"
            ),
            (
                By.XPATH,
                "//button[contains(normalize-space(), 'Confirmar')]"
            ),
            (
                By.XPATH,
                "//button[contains(normalize-space(), 'Cerrar sesión')]"
            ),
        ]

        for tipo, selector in selectores_confirmacion:
            elementos = driver.find_elements(tipo, selector)

            for elemento in elementos:
                try:
                    if elemento.is_displayed():
                        driver.execute_script(
                            "arguments[0].click();",
                            elemento,
                        )
                        time.sleep(2)
                        break
                except Exception:
                    continue

    with allure.step("Esperar que finalice la sesión"):
        try:
            wait.until(
                lambda navegador: (
                    navegador.current_url != url_antes
                    or navegador.find_elements(By.ID, "username")
                    or "login" in navegador.current_url.lower()
                    or "openid-connect" in navegador.current_url.lower()
                    or "auth" in navegador.current_url.lower()
                )
            )
        except TimeoutException:
            # Da un tiempo adicional por si el SSO responde lentamente.
            time.sleep(5)

    url_despues = driver.current_url
    texto_pagina = driver.find_element(By.TAG_NAME, "body").text.lower()

    allure.attach(
        url_antes,
        name="URL antes del cierre",
        attachment_type=allure.attachment_type.TEXT,
    )

    allure.attach(
        url_despues,
        name="URL después del cierre",
        attachment_type=allure.attachment_type.TEXT,
    )

    adjuntar_evidencia(
        driver,
        "Después de cerrar sesión",
    )

    print(f"URL antes del cierre: {url_antes}")
    print(f"URL después del cierre: {url_despues}")

    # Validaciones posibles del cierre.
    aparece_login = bool(
        driver.find_elements(By.ID, "username")
    )

    url_autenticacion = any(
        palabra in url_despues.lower()
        for palabra in [
            "login",
            "auth",
            "openid-connect",
            "sso",
        ]
    )

    texto_autenticacion = any(
        mensaje in texto_pagina
        for mensaje in [
            "iniciar sesión",
            "inicio de sesión",
            "usuario",
            "contraseña",
        ]
    )

    salio_de_bandeja = (
        "bandeja-propuesta-tecnica"
        not in url_despues.lower()
    )

    assert (
        aparece_login
        or url_autenticacion
        or texto_autenticacion
        or salio_de_bandeja
    ), (
        "El sistema permaneció en la Bandeja de QA "
        "después de presionar Cerrar Sesión."
    )


# ============================================================
# CP01 - INICIO DE SESIÓN VÁLIDO
# ============================================================

@allure.epic("SIGESOFT")
@allure.feature("Autenticación")
@allure.story("Inicio de sesión")
@allure.title("CP01 - Inicio de sesión válido")
@allure.description(
    "Verificar que el sistema permita el acceso "
    "con credenciales institucionales correctas."
)
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.login
def test_cp01_inicio_sesion_valido(driver):
    try:
        realizar_login(driver)

        with allure.step("Validar el panel principal"):
            assert "/admin" in driver.current_url, (
                f"No se ingresó al panel principal. "
                f"URL actual: {driver.current_url}"
            )

            assert "SIGESOFT" in driver.title.upper(), (
                f"El título de la página no corresponde a SIGESOFT. "
                f"Título actual: {driver.title}"
            )

        adjuntar_evidencia(
            driver,
            "CP01 inicio de sesión aprobado",
        )

        print("✅ CP01 PASSED: inicio de sesión correcto")
        print(f"URL: {driver.current_url}")
        print(f"Título: {driver.title}")

    except Exception as error:
        adjuntar_evidencia(
            driver,
            "Error CP01",
        )

        allure.attach(
            str(error),
            name="Detalle del error CP01",
            attachment_type=allure.attachment_type.TEXT,
        )

        pytest.fail(
            f"CP01 falló: {error}"
        )


# ============================================================
# CP03 - CIERRE DE SESIÓN
# ============================================================

@allure.epic("SIGESOFT")
@allure.feature("Autenticación")
@allure.story("Cierre de sesión")
@allure.title("CP03 - Cierre de sesión")
@allure.description(
    "Verificar que el usuario pueda cerrar la sesión "
    "y salir del área autenticada."
)
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.cierre
def test_cp03_cierre_sesion(driver):
    try:
        realizar_login(driver)

        with allure.step("Confirmar que la sesión esté iniciada"):
            assert "/admin" in driver.current_url, (
                f"No se inició sesión correctamente. "
                f"URL actual: {driver.current_url}"
            )

        cerrar_sesion(driver)

        print("✅ CP03 PASSED: cierre de sesión correcto")
        print(f"URL final: {driver.current_url}")

    except Exception as error:
        adjuntar_evidencia(
            driver,
            "Error CP03 cierre de sesión",
        )

        allure.attach(
            str(error),
            name="Detalle del error CP03",
            attachment_type=allure.attachment_type.TEXT,
        )

        pytest.fail(
            f"CP03 falló: {error}"
        )

# ============================================================
# CP08 - BÚSQUEDA DE REGISTROS
# ============================================================

@allure.epic("SIGESOFT")
@allure.feature("Bandeja de QA")
@allure.story("Búsqueda de propuestas")
@allure.title("CP08 - Búsqueda de registros")
@allure.description(
    "Verificar que el sistema permita buscar propuestas "
    "por título, descripción, área o requerimiento."
)
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.busqueda
def test_cp08_busqueda_registros(driver):
    try:
        realizar_login(driver)
        abrir_bandeja_qa(driver)

        with allure.step("Validar el criterio configurado"):
            assert TEXTO_BUSQUEDA.strip(), (
                "El criterio de búsqueda está vacío."
            )

            allure.attach(
                TEXTO_BUSQUEDA,
                name="Criterio de búsqueda",
                attachment_type=allure.attachment_type.TEXT,
            )

        ejecutar_busqueda(
            driver,
            TEXTO_BUSQUEDA,
        )

        with allure.step("Obtener los registros encontrados"):
            texto_resultados = obtener_texto_resultados(driver)

            allure.attach(
                texto_resultados or "No se obtuvo texto visible",
                name="Resultados encontrados",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("Validar los resultados"):
            texto_pagina = driver.find_element(
                By.TAG_NAME,
                "body",
            ).text

            mensajes_sin_resultados = [
                "no se encontraron resultados",
                "sin resultados",
                "no existen registros",
                "no hay propuestas",
                "0 resultados",
            ]

            sin_resultados = any(
                mensaje in texto_pagina.lower()
                for mensaje in mensajes_sin_resultados
            )

            assert not sin_resultados, (
                f"No se encontraron registros para "
                f"el criterio '{TEXTO_BUSQUEDA}'."
            )

            assert texto_resultados, (
                "No se pudo obtener el contenido "
                "de los registros encontrados."
            )

            assert TEXTO_BUSQUEDA.lower() in texto_resultados.lower(), (
                f"Los resultados no contienen el criterio "
                f"'{TEXTO_BUSQUEDA}'."
            )

        adjuntar_evidencia(
            driver,
            "CP08 búsqueda aprobada",
        )

        print("✅ CP08 PASSED: búsqueda realizada correctamente")
        print(f"Criterio utilizado: {TEXTO_BUSQUEDA}")
        print("Resultados:")
        print(texto_resultados)

    except Exception as error:
        adjuntar_evidencia(
            driver,
            "Error CP08",
        )

        allure.attach(
            str(error),
            name="Detalle del error CP08",
            attachment_type=allure.attachment_type.TEXT,
        )

        pytest.fail(
            f"CP08 falló: {error}"
        )