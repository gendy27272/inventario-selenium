import os
import re
import sqlite3
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

RAIZ = Path(__file__).parent
DB_PRUEBAS = RAIZ / "test_inventario.db"
CAPTURAS = RAIZ / "reports" / "capturas"
PUERTO = 5001
URL_BASE = f"http://127.0.0.1:{PUERTO}"


@pytest.fixture(scope="session", autouse=True)
def servidor():
    """Arranca la app Flask con una base de datos de pruebas."""
    if DB_PRUEBAS.exists():
        DB_PRUEBAS.unlink()
    CAPTURAS.mkdir(parents=True, exist_ok=True)
    for vieja in CAPTURAS.glob("*.png"):
        vieja.unlink()

    entorno = os.environ.copy()
    entorno["INVENTARIO_DB"] = str(DB_PRUEBAS)
    entorno["PUERTO"] = str(PUERTO)
    proceso = subprocess.Popen([sys.executable, "app.py"], cwd=RAIZ, env=entorno)

    for _ in range(50):
        try:
            urllib.request.urlopen(URL_BASE + "/login")
            break
        except Exception:
            time.sleep(0.2)
    else:
        proceso.terminate()
        raise RuntimeError("La aplicación no arrancó")

    yield
    proceso.terminate()
    proceso.wait()


@pytest.fixture(autouse=True)
def limpiar_db(servidor):
    """Deja la tabla de productos vacía antes de cada prueba."""
    conn = sqlite3.connect(DB_PRUEBAS)
    conn.execute("DELETE FROM productos")
    conn.commit()
    conn.close()


@pytest.fixture
def url():
    return URL_BASE


@pytest.fixture
def driver():
    opciones = Options()
    opciones.add_argument("--start-maximized")
    if os.environ.get("HEADLESS") == "1":
        opciones.add_argument("--headless=new")
        opciones.add_argument("--window-size=1366,900")
    navegador = webdriver.Chrome(options=opciones)
    navegador.implicitly_wait(3)
    yield navegador
    navegador.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Toma una captura automática al final de cada prueba y la pone en el reporte HTML."""
    salida = yield
    reporte = salida.get_result()
    if reporte.when == "call":
        navegador = item.funcargs.get("driver")
        if navegador is not None:
            nombre = re.sub(r"[^\w\-]", "_", item.name)
            navegador.save_screenshot(str(CAPTURAS / f"{nombre}.png"))
            lista = getattr(reporte, "extras", [])
            lista.append(extras.png(navegador.get_screenshot_as_base64()))
            reporte.extras = lista