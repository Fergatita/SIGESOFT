# Propuesta de un Modelo de Automatización de Pruebas para el Aseguramiento de la Calidad de Sistemas de Información

## Caso de estudio: Sistema SIGESOFT – Municipio del Distrito Metropolitano de Quito

---

## Descripción

Este repositorio contiene la Prueba de Concepto (PoC) desarrollada como parte de la investigación de tesis de maestría **"Propuesta de un modelo de automatización de pruebas para el aseguramiento de la calidad de sistemas de información. Caso de estudio: Departamento de Desarrollo de Software del Municipio del Distrito Metropolitano de Quito"**.

La solución implementa pruebas automatizadas utilizando **Python**, **Selenium WebDriver** y **PyTest**, permitiendo validar funcionalidades críticas del sistema SIGESOFT, generar evidencias automáticas mediante **Allure Report** y reducir significativamente el tiempo requerido para ejecutar pruebas funcionales repetitivas.

---

# Arquitectura General

```mermaid
flowchart LR

A[Usuario QA] --> B[Scripts Python]

B --> C[Selenium WebDriver]

C --> D[ChromeDriver]

D --> E[Navegador Chrome]

E --> F[SIGESOFT]

F --> G[Keycloak]

F --> H[Módulo QA]

H --> I[PyTest]

I --> J[Allure Report]

J --> K[Evidencias]
```

---

# Flujo de Automatización

```mermaid
flowchart TD

Inicio --> AbrirChrome

AbrirChrome --> Login

Login --> Keycloak

Keycloak --> Validar

Validar --> BandejaQA

BandejaQA --> CasoPrueba

CasoPrueba --> Assert

Assert --> Capturas

Capturas --> Allure

Allure --> Fin
```

---

# Tecnologías utilizadas

| Herramienta | Uso |
|-------------|-----|
| Python 3.14 | Desarrollo de scripts |
| Selenium WebDriver | Automatización Web |
| PyTest | Ejecución de pruebas |
| Allure Report | Reportes gráficos |
| ChromeDriver | Automatización del navegador |
| Visual Studio Code | Desarrollo |
| Git | Control de versiones |
| GitHub | Gestión del repositorio |
| python-dotenv | Gestión segura de credenciales |

---

# Estructura del proyecto

```text
SIGESOFT
│
├── .venv
├── allure-results
├── evidencias
├── .env
├── pytest.ini
├── requirements.txt
├── test_sigesoft.py
├── README.md
└── .gitignore
```

---

# Casos de prueba implementados

Durante la Prueba de Concepto se automatizaron funcionalidades críticas del sistema SIGESOFT, incluyendo:

- Inicio de sesión.
- Validación de autenticación mediante Keycloak.
- Acceso al módulo Bandeja QA.
- Búsqueda de propuestas técnicas.
- Validación de resultados.
- Generación automática de evidencias.
- Reportes mediante Allure.

---

# Instalación

Clonar el repositorio

```bash
git clone https://github.com/usuario/sigesoft-automation-tests.git
```

Crear entorno virtual

```bash
python -m venv .venv
```

Activar entorno

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalar dependencias

```bash
pip install -r requirements.txt
```

Crear archivo `.env`

```text
USER_SIGESOFT=usuario
PASSWORD_SIGESOFT=contraseña
```

Ejecutar las pruebas

```bash
python -m pytest test_sigesoft.py -v -s
```

Generar reporte Allure

```bash
python -m pytest test_sigesoft.py --alluredir=allure-results

allure serve allure-results
```

---

# Pipeline de ejecución

```mermaid
flowchart LR

GitHub --> PyTest

PyTest --> Selenium

Selenium --> SIGESOFT

SIGESOFT --> Validación

Validación --> Allure

Allure --> Reporte

Reporte --> Evidencias
```

---

# Resultados obtenidos

```mermaid
graph LR

Manual["Pruebas Manuales (60 min)"] --> Comparación

Automatizado["Pruebas Automatizadas (7.2 min)"] --> Comparación

Comparación --> Ahorro["Reducción aproximada del 88%"]

Ahorro --> Calidad

Calidad --> Productividad
```

La implementación permitió disminuir el tiempo de ejecución de pruebas funcionales, mejorar la repetibilidad de los casos de prueba, generar evidencias automáticas y facilitar la validación de futuras versiones del sistema mediante pruebas de regresión.

---

# Buenas prácticas implementadas

- Uso de WebDriverWait.
- Eliminación de esperas estáticas (`sleep`).
- Gestión segura de credenciales mediante `.env`.
- Validaciones con `assert`.
- Generación automática de reportes Allure.
- Organización modular del código.
- Control de versiones con Git.
- Respaldo del proyecto mediante GitHub.

---

# Autora

**Fernanda Elizabeth Escobar Arturo**

Maestría en Tecnologías de la Información

Instituto de Estudios Universitarios (IEXE)

2026