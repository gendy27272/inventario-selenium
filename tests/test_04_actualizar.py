import pytest
from helpers import abrir_edicion, crear_producto, entrar, esperar_texto, llenar
from selenium.webdriver.common.by import By


def test_hu04_camino_feliz_editar_cantidad(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Mouse", "10", "5")
    abrir_edicion(driver)
    llenar(driver, "cantidad", "20")
    driver.find_element(By.ID, "btn-guardar").click()
    assert esperar_texto(driver, "mensaje-exito", "Producto actualizado correctamente.") == "Producto actualizado correctamente."
    assert driver.find_element(By.CLASS_NAME, "col-cantidad").text == "20"


@pytest.mark.parametrize(
    "campo, valor, esperado",
    [
        pytest.param("nombre", "", "El nombre es obligatorio.", id="nombre_vacio"),
        pytest.param("precio", "-5", "El precio debe ser mayor que 0 y no más de 1000000.", id="precio_negativo"),
    ],
)
def test_hu04_negativa_datos_invalidos(driver, url, campo, valor, esperado):
    entrar(driver, url)
    crear_producto(driver, url, "Mouse", "10", "5")
    abrir_edicion(driver)
    llenar(driver, campo, valor)
    driver.find_element(By.ID, "btn-guardar").click()
    assert esperar_texto(driver, "mensaje-error", esperado) == esperado
    driver.get(url + "/")
    assert driver.find_element(By.CLASS_NAME, "col-nombre").text == "Mouse"


@pytest.mark.parametrize(
    "campo, valor, id_mensaje, esperado",
    [
        pytest.param("cantidad", "10000", "mensaje-exito", "Producto actualizado correctamente.", id="cantidad_10000_acepta"),
        pytest.param("cantidad", "10001", "mensaje-error", "La cantidad debe estar entre 0 y 10000.", id="cantidad_10001_rechaza"),
        pytest.param("nombre", "a" * 51, "mensaje-error", "El nombre no puede tener más de 50 caracteres.", id="nombre_51_rechaza"),
    ],
)
def test_hu04_limites(driver, url, campo, valor, id_mensaje, esperado):
    entrar(driver, url)
    crear_producto(driver, url, "Mouse", "10", "5")
    abrir_edicion(driver)
    llenar(driver, campo, valor)
    driver.find_element(By.ID, "btn-guardar").click()
    assert esperar_texto(driver, id_mensaje, esperado) == esperado