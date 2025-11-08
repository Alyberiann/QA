# tests/test_carrito_flujo.py

import pytest # Framework utilizado para la ejecución y gestión de tests.
import time # Módulo estándar para implementar pausas temporales.
from selenium.webdriver.common.by import By # Clase utilizada para definir los mecanismos de localización de elementos (localizadores).
from selenium.webdriver.support import expected_conditions as EC # Módulo utilizado en conjunción con WebDriverWait para definir condiciones de espera explícitas.


@pytest.mark.usefixtures("driver", "wait")
def test_flujo_carrito_basico(driver, wait):
    driver.get("https://vaniavi.github.io/")
    assert "github.io" in driver.current_url

    boton_comprar = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "a.btn-suscribir[href*='productos.html']"))
    )
    boton_comprar.click()
    wait.until(EC.url_contains("productos"))
    print("Entró correctamente a la página de productos.")

    boton_detalle = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "a.btn.btn-sm.btn-primary[href*='detalleProducto']"))
    )
    boton_detalle.click()
    wait.until(EC.url_contains("detalleProducto"))
    print("Entró a la página de detalle del producto.")

    boton_agregar = wait.until(EC.element_to_be_clickable((By.ID, "btnAgregar")))
    boton_agregar.click()

    alerta = wait.until(EC.alert_is_present())
    mensaje = alerta.text
    print(f"Mensaje del alert: {mensaje}")
    alerta.accept()

    assert "Se agregó 1 unidad" in mensaje, "No se mostró el mensaje correcto al añadir al carrito."

    menu_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.navbar-toggler")))
    menu_btn.click()
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".navbar-collapse.show")))
    print("Menú hamburguesa abierto correctamente.")

    link_carrito = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "a.nav-link[href='/carritoCompra.html']"))
    )
    link_carrito.click()
    wait.until(EC.url_contains("carritoCompra"))
    print("Página del carrito abierta correctamente.")

    try:
        producto_en_carrito = wait.until(
            EC.visibility_of_element_located((
                By.XPATH, 
                "//td[contains(text(), 'Collar de cuero')] | //div[contains(text(), 'Collar de cuero')]"
            )),
            message="El producto 'Collar de cuero' no apareció en la página del carrito después de esperar."
        )

        assert "Collar de cuero" in producto_en_carrito.text, \
            "El elemento encontrado no contiene el nombre 'Collar de cuero'."
            
        print("Producto 'Collar de cuero' encontrado y validado en el carrito.")
        print("Flujo completo de carrito ejecutado correctamente.")
        
    except Exception as e:
        pytest.fail(f"Fallo al validar el producto en el carrito. Error: {e}")