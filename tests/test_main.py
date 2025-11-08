from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

def test_flujo_base(driver, wait):
    driver.get("https://vaniavi.github.io/")

    hamb = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.navbar-toggler")))
    hamb.click()
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".navbar-collapse.show")))

    icono = wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, 'button[data-bs-target="#exampleModal"] .material-symbols-outlined')
    ))
    icono.click()

    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#exampleModal.show")))
    print("✅ Modal abierto correctamente")
