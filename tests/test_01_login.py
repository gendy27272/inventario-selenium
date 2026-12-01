from helpers import iniciar_sesion
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_hu01_camino_feliz_login_y_logout(driver, url):
    iniciar_sesion(driver, url)
    espera = WebDriverWait(driver, 10)
    espera.until(EC.text_to_be_present_in_element((By.TAG_NAME, "h2"), "Productos"))
    assert driver.find_element(By.TAG_NAME, "h2").text == "Productos"
    assert driver.find_element(By.ID, "usuario-actual").text == "admin"
    driver.find_element(By.ID, "btn-logout").click()
    espera.until(EC.url_contains("/login"))
    assert "/login" in driver.current_url


def test_hu01_negativa_clave_incorrecta(driver, url):
    iniciar_sesion(driver, url, clave="incorrecta")
    error = driver.find_element(By.ID, "mensaje-error").text
    assert error == "Usuario o contraseña incorrectos."
    assert "/login" in driver.current_url


def test_hu01_negativa_campos_vacios(driver, url):
    iniciar_sesion(driver, url, usuario="", clave="")
    error = driver.find_element(By.ID, "mensaje-error").text
    assert error == "Usuario o contraseña incorrectos."


def test_hu01_negativa_acceso_sin_sesion(driver, url):
    driver.get(url + "/")
    assert "/login" in driver.current_url


def test_hu01_limites_usuario_de_200_caracteres(driver, url):
    iniciar_sesion(driver, url, usuario="a" * 200, clave="admin123")
    error = driver.find_element(By.ID, "mensaje-error").text
    assert error == "Usuario o contraseña incorrectos."
    assert "/login" in driver.current_url