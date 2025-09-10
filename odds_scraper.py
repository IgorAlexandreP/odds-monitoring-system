"""
Sistema de Web Scraping para Coleta de Odds
"""
import time
import random
import logging
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
import config

class OddsScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.driver = None
        self.setup_driver()
    
    def setup_driver(self):
        """Configura o driver do Chrome para web scraping"""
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
        
        # Configurações para usar perfil do Opera GX (se disponível)
        # chrome_options.add_argument('--user-data-dir=C:/Users/SeuUsuario/AppData/Roaming/Opera Software/Opera GX Stable')
        
        try:
            self.driver = webdriver.Chrome(
                service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception as e:
            logging.error(f"Erro ao configurar driver: {e}")
            raise
    
    def scrape_bet365_odds(self, sport: str = 'futebol') -> List[Dict]:
        """Coleta odds do Bet365 para um esporte específico"""
        odds_data = []
        try:
            sports_url = config.BETTING_HOUSES['bet365']['sports_urls'].get(sport)
            if not sports_url:
                logging.warning(f"Esporte {sport} não configurado para Bet365")
                return odds_data
            
            self.driver.get(sports_url)
            time.sleep(3)
            
            # Aguarda carregamento da página
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "gl-Market"))
            )
            
            # Encontra eventos do esporte
            events = self.driver.find_elements(By.CSS_SELECTOR, ".gl-Market")
            
            for event in events[:10]:  # Limita a 10 eventos para teste
                try:
                    # Extrai informações do evento
                    teams = event.find_elements(By.CSS_SELECTOR, ".gl-Market_General-cn1")
                    if len(teams) >= 2:
                        home_team = teams[0].text.strip()
                        away_team = teams[1].text.strip()
                        
                        # Extrai odds
                        odds_elements = event.find_elements(By.CSS_SELECTOR, ".gl-ParticipantOddsOnly_Odds")
                        if len(odds_elements) >= 3:
                            home_odds = float(odds_elements[0].text)
                            draw_odds = float(odds_elements[1].text)
                            away_odds = float(odds_elements[2].text)
                            
                            odds_data.append({
                                'house': 'bet365',
                                'sport': sport,
                                'home_team': home_team,
                                'away_team': away_team,
                                'home_odds': home_odds,
                                'draw_odds': draw_odds,
                                'away_odds': away_odds,
                                'timestamp': time.time()
                            })
                except Exception as e:
                    logging.warning(f"Erro ao processar evento Bet365 ({sport}): {e}")
                    continue
                    
        except Exception as e:
            logging.error(f"Erro ao fazer scraping do Bet365 ({sport}): {e}")
        
        return odds_data
    
    def scrape_betano_odds(self, sport: str = 'futebol') -> List[Dict]:
        """Coleta odds do Betano para um esporte específico"""
        odds_data = []
        try:
            sports_url = config.BETTING_HOUSES['betano']['sports_urls'].get(sport)
            if not sports_url:
                logging.warning(f"Esporte {sport} não configurado para Betano")
                return odds_data
            
            self.driver.get(sports_url)
            time.sleep(3)
            
            # Aguarda carregamento da página
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "event-row"))
            )
            
            # Encontra eventos de futebol
            events = self.driver.find_elements(By.CSS_SELECTOR, ".event-row")
            
            for event in events[:10]:  # Limita a 10 eventos
                try:
                    # Extrai nomes dos times
                    team_elements = event.find_elements(By.CSS_SELECTOR, ".event-row__name")
                    if len(team_elements) >= 2:
                        home_team = team_elements[0].text.strip()
                        away_team = team_elements[1].text.strip()
                        
                        # Extrai odds
                        odds_elements = event.find_elements(By.CSS_SELECTOR, ".event-row__odd")
                        if len(odds_elements) >= 3:
                            home_odds = float(odds_elements[0].text)
                            draw_odds = float(odds_elements[1].text)
                            away_odds = float(odds_elements[2].text)
                            
                            odds_data.append({
                                'house': 'betano',
                                'sport': sport,
                                'home_team': home_team,
                                'away_team': away_team,
                                'home_odds': home_odds,
                                'draw_odds': draw_odds,
                                'away_odds': away_odds,
                                'timestamp': time.time()
                            })
                except Exception as e:
                    logging.warning(f"Erro ao processar evento Betano: {e}")
                    continue
                    
        except Exception as e:
            logging.error(f"Erro ao fazer scraping do Betano: {e}")
        
        return odds_data
    
    def scrape_sportingbet_odds(self, sport: str = 'futebol') -> List[Dict]:
        """Coleta odds do Sportingbet para um esporte específico"""
        odds_data = []
        try:
            sports_url = config.BETTING_HOUSES['sportingbet']['sports_urls'].get(sport)
            if not sports_url:
                logging.warning(f"Esporte {sport} não configurado para Sportingbet")
                return odds_data
            
            self.driver.get(sports_url)
            time.sleep(3)
            
            # Aguarda carregamento da página
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "event-item"))
            )
            
            # Encontra eventos de futebol
            events = self.driver.find_elements(By.CSS_SELECTOR, ".event-item")
            
            for event in events[:10]:  # Limita a 10 eventos
                try:
                    # Extrai nomes dos times
                    team_elements = event.find_elements(By.CSS_SELECTOR, ".event-item__name")
                    if len(team_elements) >= 2:
                        home_team = team_elements[0].text.strip()
                        away_team = team_elements[1].text.strip()
                        
                        # Extrai odds
                        odds_elements = event.find_elements(By.CSS_SELECTOR, ".event-item__odd")
                        if len(odds_elements) >= 3:
                            home_odds = float(odds_elements[0].text)
                            draw_odds = float(odds_elements[1].text)
                            away_odds = float(odds_elements[2].text)
                            
                            odds_data.append({
                                'house': 'sportingbet',
                                'sport': sport,
                                'home_team': home_team,
                                'away_team': away_team,
                                'home_odds': home_odds,
                                'draw_odds': draw_odds,
                                'away_odds': away_odds,
                                'timestamp': time.time()
                            })
                except Exception as e:
                    logging.warning(f"Erro ao processar evento Sportingbet: {e}")
                    continue
                    
        except Exception as e:
            logging.error(f"Erro ao fazer scraping do Sportingbet: {e}")
        
        return odds_data
    
    def scrape_all_odds(self) -> List[Dict]:
        """Coleta odds de todas as casas de apostas e esportes"""
        all_odds = []
        
        # Lista de esportes ativos (ordenados por prioridade)
        active_sports = [
            sport for sport, config_data in config.SPORTS_CONFIG.items() 
            if config_data['enabled']
        ]
        active_sports.sort(key=lambda x: config.SPORTS_CONFIG[x]['priority'])
        
        logging.info(f"Escaneando esportes: {', '.join(active_sports)}")
        
        # Para cada esporte, coleta odds de todas as casas
        for sport in active_sports:
            logging.info(f"Coletando odds de {sport}...")
            
            # Bet365
            try:
                odds = self.scrape_bet365_odds(sport)
                all_odds.extend(odds)
                time.sleep(random.uniform(2, 5))
            except Exception as e:
                logging.error(f"Erro ao coletar {sport} do Bet365: {e}")
            
            # Betano
            try:
                odds = self.scrape_betano_odds(sport)
                all_odds.extend(odds)
                time.sleep(random.uniform(2, 5))
            except Exception as e:
                logging.error(f"Erro ao coletar {sport} do Betano: {e}")
            
            # Sportingbet
            try:
                odds = self.scrape_sportingbet_odds(sport)
                all_odds.extend(odds)
                time.sleep(random.uniform(2, 5))
            except Exception as e:
                logging.error(f"Erro ao coletar {sport} do Sportingbet: {e}")
        
        logging.info(f"Total de odds coletadas: {len(all_odds)}")
        return all_odds
    
    def close(self):
        """Fecha o driver"""
        if self.driver:
            self.driver.quit()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
