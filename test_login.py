"""
Script para testar login nas casas de apostas
"""
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

def test_betano_login():
    """Testa login na Betano"""
    print("🔐 Testando login na Betano...")
    
    try:
        # Configura driver
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1920,1080')
        
        driver = webdriver.Chrome(
            service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        
        # Navega para Betano
        driver.get("https://br.betano.com")
        time.sleep(3)
        
        # Procura botão de login
        try:
            login_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-button, .btn-login, [data-test='login-button']"))
            )
            login_btn.click()
            time.sleep(2)
            print("✅ Botão de login encontrado")
        except:
            print("❌ Botão de login não encontrado")
            return False
        
        # Preenche credenciais
        username = os.getenv('BETANO_USERNAME')
        password = os.getenv('BETANO_PASSWORD')
        
        if not username or not password:
            print("❌ Credenciais da Betano não configuradas no .env")
            return False
        
        # Tenta encontrar campos de login
        try:
            username_field = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='username'], input[name='email'], input[type='email']"))
            )
            username_field.send_keys(username)
            print("✅ Campo de usuário preenchido")
        except:
            print("❌ Campo de usuário não encontrado")
            return False
        
        try:
            password_field = driver.find_element(By.CSS_SELECTOR, "input[name='password'], input[type='password']")
            password_field.send_keys(password)
            print("✅ Campo de senha preenchido")
        except:
            print("❌ Campo de senha não encontrado")
            return False
        
        # Clica em login
        try:
            submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit'], .login-submit, .btn-submit")
            submit_btn.click()
            time.sleep(5)
            print("✅ Botão de login clicado")
        except:
            print("❌ Botão de submit não encontrado")
            return False
        
        # Verifica se login foi bem-sucedido
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".user-menu, .account-menu, .profile-menu"))
            )
            print("✅ Login na Betano bem-sucedido!")
            return True
        except:
            print("❌ Login na Betano falhou")
            return False
        
    except Exception as e:
        print(f"❌ Erro no teste da Betano: {e}")
        return False
    finally:
        if 'driver' in locals():
            driver.quit()

def test_bet365_login():
    """Testa login na Bet365"""
    print("\n🔐 Testando login na Bet365...")
    
    try:
        # Configura driver
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1920,1080')
        
        driver = webdriver.Chrome(
            service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        
        # Navega para Bet365
        driver.get("https://www.bet365.com")
        time.sleep(3)
        
        # Procura botão de login
        try:
            login_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".hm-MainHeaderRHSLoggedOutWide_Login, .login-button, [data-test='login']"))
            )
            login_btn.click()
            time.sleep(2)
            print("✅ Botão de login encontrado")
        except:
            print("❌ Botão de login não encontrado")
            return False
        
        # Preenche credenciais
        username = os.getenv('BET365_USERNAME')
        password = os.getenv('BET365_PASSWORD')
        
        if not username or not password:
            print("❌ Credenciais da Bet365 não configuradas no .env")
            return False
        
        # Tenta encontrar campos de login
        try:
            username_field = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='username'], input[name='email'], .lms-StandardTxtInput_Input"))
            )
            username_field.send_keys(username)
            print("✅ Campo de usuário preenchido")
        except:
            print("❌ Campo de usuário não encontrado")
            return False
        
        try:
            password_field = driver.find_element(By.CSS_SELECTOR, "input[name='password'], input[type='password']")
            password_field.send_keys(password)
            print("✅ Campo de senha preenchido")
        except:
            print("❌ Campo de senha não encontrado")
            return False
        
        # Clica em login
        try:
            submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit'], .lms-StandardTxtInput_Submit, .login-submit")
            submit_btn.click()
            time.sleep(5)
            print("✅ Botão de login clicado")
        except:
            print("❌ Botão de submit não encontrado")
            return False
        
        # Verifica se login foi bem-sucedido
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".hm-MainHeaderRHSLoggedInWide_UserName, .user-menu, .account-menu"))
            )
            print("✅ Login na Bet365 bem-sucedido!")
            return True
        except:
            print("❌ Login na Bet365 falhou")
            return False
        
    except Exception as e:
        print(f"❌ Erro no teste da Bet365: {e}")
        return False
    finally:
        if 'driver' in locals():
            driver.quit()

def main():
    """Executa todos os testes de login"""
    print("🧪 TESTE DE LOGIN NAS CASAS DE APOSTAS")
    print("=" * 50)
    
    # Verifica se arquivo .env existe
    if not os.path.exists('.env'):
        print("❌ Arquivo .env não encontrado!")
        print("Execute: python setup_credentials.py")
        return
    
    # Testa Betano
    betano_success = test_betano_login()
    
    # Testa Bet365
    bet365_success = test_bet365_login()
    
    # Resultado final
    print("\n" + "=" * 50)
    print("📊 RESULTADO DOS TESTES:")
    print(f"Betano: {'✅ Sucesso' if betano_success else '❌ Falhou'}")
    print(f"Bet365: {'✅ Sucesso' if bet365_success else '❌ Falhou'}")
    
    if betano_success and bet365_success:
        print("\n🎉 TODOS OS LOGINS FUNCIONANDO!")
        print("✅ Sistema pronto para arbitragem")
        print("🚀 Execute: python main.py")
    else:
        print("\n⚠️  ALGUNS LOGINS FALHARAM")
        print("📝 Verifique:")
        print("1. Credenciais no arquivo .env")
        print("2. Conexão com internet")
        print("3. Se as contas estão ativas")

if __name__ == "__main__":
    main()
