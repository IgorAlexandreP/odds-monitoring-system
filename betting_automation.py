"""
Sistema de Automação de Apostas
"""
import time
import logging
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
from database import DatabaseManager
from risk_manager import RiskManager
import config

class BettingAutomation:
    def __init__(self, db_manager: DatabaseManager, risk_manager: RiskManager):
        self.db = db_manager
        self.risk_manager = risk_manager
        self.ua = UserAgent()
        self.driver = None
        self.setup_driver()
        
        # Credenciais das casas de apostas (serão configuradas via .env)
        self.credentials = {
            'bet365': {
                'username': config.BET365_USERNAME if hasattr(config, 'BET365_USERNAME') else '',
                'password': config.BET365_PASSWORD if hasattr(config, 'BET365_PASSWORD') else ''
            },
            'betano': {
                'username': config.BETANO_USERNAME if hasattr(config, 'BETANO_USERNAME') else '',
                'password': config.BETANO_PASSWORD if hasattr(config, 'BETANO_PASSWORD') else ''
            },
            'sportingbet': {
                'username': config.SPORTINGBET_USERNAME if hasattr(config, 'SPORTINGBET_USERNAME') else '',
                'password': config.SPORTINGBET_PASSWORD if hasattr(config, 'SPORTINGBET_PASSWORD') else ''
            }
        }
    
    def setup_driver(self):
        """Configura o driver do Chrome para automação"""
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # Comentado para debug
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(f'--user-agent={self.ua.random}')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            self.driver = webdriver.Chrome(
                service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            logging.error(f"Erro ao configurar driver: {e}")
            raise
    
    def login_to_house(self, house: str) -> bool:
        """
        Faz login em uma casa de apostas
        
        Args:
            house: Nome da casa de apostas
        
        Returns:
            True se login foi bem-sucedido
        """
        try:
            credentials = self.credentials.get(house)
            if not credentials or not credentials['username'] or not credentials['password']:
                logging.warning(f"Credenciais não configuradas para {house}")
                return False
            
            # Navega para a página de login
            self.driver.get(config.BETTING_HOUSES[house]['url'])
            time.sleep(3)
            
            # Implementa login específico para cada casa
            if house == 'bet365':
                return self._login_bet365(credentials)
            elif house == 'betano':
                return self._login_betano(credentials)
            elif house == 'sportingbet':
                return self._login_sportingbet(credentials)
            
        except Exception as e:
            logging.error(f"Erro ao fazer login em {house}: {e}")
            return False
        
        return False
    
    def _login_bet365(self, credentials: Dict) -> bool:
        """Login específico para Bet365"""
        try:
            # Clica no botão de login
            login_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".hm-MainHeaderRHSLoggedOutWide_Login"))
            )
            login_btn.click()
            time.sleep(2)
            
            # Preenche username
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".lms-StandardTxtInput_Input"))
            )
            username_field.send_keys(credentials['username'])
            
            # Preenche password
            password_field = self.driver.find_element(By.CSS_SELECTOR, ".lms-StandardTxtInput_Input[type='password']")
            password_field.send_keys(credentials['password'])
            
            # Clica em login
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, ".lms-StandardTxtInput_Submit")
            submit_btn.click()
            
            # Aguarda login
            time.sleep(5)
            
            # Verifica se login foi bem-sucedido
            return self._verify_login_success('bet365')
            
        except Exception as e:
            logging.error(f"Erro no login Bet365: {e}")
            return False
    
    def _login_betano(self, credentials: Dict) -> bool:
        """Login específico para Betano"""
        try:
            # Clica no botão de login
            login_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-button"))
            )
            login_btn.click()
            time.sleep(2)
            
            # Preenche username
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='username']"))
            )
            username_field.send_keys(credentials['username'])
            
            # Preenche password
            password_field = self.driver.find_element(By.CSS_SELECTOR, "input[name='password']")
            password_field.send_keys(credentials['password'])
            
            # Clica em login
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, ".login-submit")
            submit_btn.click()
            
            # Aguarda login
            time.sleep(5)
            
            # Verifica se login foi bem-sucedido
            return self._verify_login_success('betano')
            
        except Exception as e:
            logging.error(f"Erro no login Betano: {e}")
            return False
    
    def _login_sportingbet(self, credentials: Dict) -> bool:
        """Login específico para Sportingbet"""
        try:
            # Clica no botão de login
            login_btn = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-link"))
            )
            login_btn.click()
            time.sleep(2)
            
            # Preenche username
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='username']"))
            )
            username_field.send_keys(credentials['username'])
            
            # Preenche password
            password_field = self.driver.find_element(By.CSS_SELECTOR, "input[name='password']")
            password_field.send_keys(credentials['password'])
            
            # Clica em login
            submit_btn = self.driver.find_element(By.CSS_SELECTOR, ".login-button")
            submit_btn.click()
            
            # Aguarda login
            time.sleep(5)
            
            # Verifica se login foi bem-sucedido
            return self._verify_login_success('sportingbet')
            
        except Exception as e:
            logging.error(f"Erro no login Sportingbet: {e}")
            return False
    
    def _verify_login_success(self, house: str) -> bool:
        """Verifica se o login foi bem-sucedido"""
        try:
            # Aguarda elementos que indicam login bem-sucedido
            if house == 'bet365':
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".hm-MainHeaderRHSLoggedInWide_UserName"))
                )
            elif house == 'betano':
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".user-menu"))
                )
            elif house == 'sportingbet':
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".user-account"))
                )
            
            logging.info(f"Login bem-sucedido em {house}")
            return True
            
        except TimeoutException:
            logging.error(f"Timeout ao verificar login em {house}")
            return False
    
    def place_bet(self, house: str, opportunity: Dict) -> Optional[int]:
        """
        Coloca uma aposta em uma casa específica
        
        Args:
            house: Nome da casa de apostas
            opportunity: Dados da oportunidade de arbitragem
        
        Returns:
            ID da aposta no banco de dados ou None se falhou
        """
        try:
            # Verifica se pode apostar
            can_bet, reason = self.risk_manager.can_place_bet(
                opportunity['bet_amount1'], opportunity
            )
            
            if not can_bet:
                logging.warning(f"Não pode apostar: {reason}")
                return None
            
            # Faz login se necessário
            if not self.login_to_house(house):
                logging.error(f"Falha no login em {house}")
                return None
            
            # Navega para o evento específico
            if not self._navigate_to_event(house, opportunity):
                logging.error(f"Falha ao navegar para evento em {house}")
                return None
            
            # Coloca a aposta
            bet_result = self._execute_bet(house, opportunity)
            
            if bet_result:
                # Salva no banco de dados
                bet_data = {
                    'arbitrage_id': opportunity.get('id'),
                    'house': house,
                    'bet_type': opportunity.get('bet_type', 'arbitrage'),
                    'amount': opportunity['bet_amount1'],
                    'odds': opportunity['odds1'],
                    'potential_return': opportunity['bet_amount1'] * opportunity['odds1'],
                    'status': 'pending'
                }
                
                bet_id = self.db.save_executed_bet(bet_data)
                logging.info(f"Aposta colocada em {house}: ID {bet_id}")
                return bet_id
            
        except Exception as e:
            logging.error(f"Erro ao colocar aposta em {house}: {e}")
        
        return None
    
    def _navigate_to_event(self, house: str, opportunity: Dict) -> bool:
        """Navega para o evento específico na casa de apostas"""
        try:
            # Implementa navegação específica para cada casa
            if house == 'bet365':
                return self._navigate_bet365_event(opportunity)
            elif house == 'betano':
                return self._navigate_betano_event(opportunity)
            elif house == 'sportingbet':
                return self._navigate_sportingbet_event(opportunity)
            
        except Exception as e:
            logging.error(f"Erro ao navegar para evento em {house}: {e}")
        
        return False
    
    def _navigate_bet365_event(self, opportunity: Dict) -> bool:
        """Navega para evento específico no Bet365"""
        try:
            # Busca pelo evento usando nomes dos times
            search_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".hm-SearchInput_Input"))
            )
            search_field.clear()
            search_field.send_keys(opportunity['home_team'])
            
            # Aguarda resultados
            time.sleep(2)
            
            # Clica no primeiro resultado
            first_result = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".hm-SearchResults_Item"))
            )
            first_result.click()
            
            time.sleep(3)
            return True
            
        except Exception as e:
            logging.error(f"Erro ao navegar para evento Bet365: {e}")
            return False
    
    def _navigate_betano_event(self, opportunity: Dict) -> bool:
        """Navega para evento específico no Betano"""
        try:
            # Busca pelo evento
            search_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".search-input"))
            )
            search_field.clear()
            search_field.send_keys(opportunity['home_team'])
            
            time.sleep(2)
            
            # Clica no primeiro resultado
            first_result = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".search-result"))
            )
            first_result.click()
            
            time.sleep(3)
            return True
            
        except Exception as e:
            logging.error(f"Erro ao navegar para evento Betano: {e}")
            return False
    
    def _navigate_sportingbet_event(self, opportunity: Dict) -> bool:
        """Navega para evento específico no Sportingbet"""
        try:
            # Busca pelo evento
            search_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".search-box"))
            )
            search_field.clear()
            search_field.send_keys(opportunity['home_team'])
            
            time.sleep(2)
            
            # Clica no primeiro resultado
            first_result = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".search-item"))
            )
            first_result.click()
            
            time.sleep(3)
            return True
            
        except Exception as e:
            logging.error(f"Erro ao navegar para evento Sportingbet: {e}")
            return False
    
    def _execute_bet(self, house: str, opportunity: Dict) -> bool:
        """Executa a aposta específica"""
        try:
            # Determina qual resultado apostar baseado no tipo de arbitragem
            bet_type = opportunity.get('bet_type', 'home_vs_away')
            
            if bet_type == 'home_vs_away':
                # Aposta na vitória do time da casa
                return self._click_bet_button(house, 'home')
            elif bet_type == 'away_vs_home':
                # Aposta na vitória do time visitante
                return self._click_bet_button(house, 'away')
            elif bet_type == '3way':
                # Aposta no empate
                return self._click_bet_button(house, 'draw')
            
        except Exception as e:
            logging.error(f"Erro ao executar aposta em {house}: {e}")
        
        return False
    
    def _click_bet_button(self, house: str, bet_type: str) -> bool:
        """Clica no botão de aposta específico"""
        try:
            # Seletores específicos para cada casa e tipo de aposta
            selectors = {
                'bet365': {
                    'home': '.gl-Market_General-cn1 .gl-ParticipantOddsOnly_Odds',
                    'away': '.gl-Market_General-cn1 .gl-ParticipantOddsOnly_Odds:nth-child(3)',
                    'draw': '.gl-Market_General-cn1 .gl-ParticipantOddsOnly_Odds:nth-child(2)'
                },
                'betano': {
                    'home': '.event-row__odd:first-child',
                    'away': '.event-row__odd:last-child',
                    'draw': '.event-row__odd:nth-child(2)'
                },
                'sportingbet': {
                    'home': '.event-item__odd:first-child',
                    'away': '.event-item__odd:last-child',
                    'draw': '.event-item__odd:nth-child(2)'
                }
            }
            
            selector = selectors[house][bet_type]
            
            # Clica no botão de aposta
            bet_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )
            bet_button.click()
            
            # Preenche valor da aposta
            bet_amount_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".bet-slip-input"))
            )
            bet_amount_field.clear()
            bet_amount_field.send_keys(str(opportunity['bet_amount1']))
            
            # Confirma a aposta
            confirm_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".confirm-bet"))
            )
            confirm_button.click()
            
            time.sleep(2)
            return True
            
        except Exception as e:
            logging.error(f"Erro ao clicar no botão de aposta {bet_type} em {house}: {e}")
            return False
    
    def close(self):
        """Fecha o driver"""
        if self.driver:
            self.driver.quit()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
