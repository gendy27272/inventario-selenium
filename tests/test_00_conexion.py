def test_pagina_de_login_carga(driver, url):
    driver.get(url + "/login")
    assert "Iniciar sesión" in driver.page_source