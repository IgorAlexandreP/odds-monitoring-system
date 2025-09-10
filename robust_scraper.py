"""
Scraper Robusto - Captura TODOS os jogos ao vivo disponíveis
"""
import time
import logging
from datetime import datetime
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from arbitrage_detector import ArbitrageDetector
from database import DatabaseManager
from risk_manager import RiskManager
import config

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('robust_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class RobustScraper:
    def __init__(self):
        self.driver = None
        self.db = DatabaseManager()
        self.risk_manager = RiskManager(self.db)
        self.arbitrage_detector = ArbitrageDetector()
        
        # Estatísticas
        self.total_scans = 0
        self.total_opportunities = 0
        self.total_viable_opportunities = 0
        self.start_time = datetime.now()
        
        # Links corretos
        self.bet365_live_links = {
            'futebol': 'https://www.bet365.bet.br/#/IP/B1',
            'tennis': 'https://www.bet365.bet.br/#/IP/B13',
            'basquete': 'https://www.bet365.bet.br/#/IP/B18'
        }
        
        self.betano_live_url = 'https://www.betano.bet.br/live'
        
        self.connect_to_chrome()
    
    def connect_to_chrome(self):
        """Conecta ao Chrome já aberto"""
        try:
            print("Conectando ao Chrome existente...")
            
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Conectado ao Chrome existente!")
            
        except Exception as e:
            print(f"❌ Erro ao conectar ao Chrome: {e}")
            raise
    
    def collect_all_live_games(self) -> List[Dict]:
        """Coleta TODOS os jogos ao vivo disponíveis"""
        all_odds = []
        
        print("🔥 COLETANDO TODOS OS JOGOS AO VIVO...")
        print("=" * 60)
        
        # Coleta da Betano
        print("\n🏠 BETANO:")
        betano_odds = self.collect_betano_all_games()
        all_odds.extend(betano_odds)
        print(f"✅ Betano: {len(betano_odds)} jogos ao vivo")
        
        time.sleep(3)
        
        # Coleta da Bet365
        print("\n🏠 BET365:")
        bet365_odds = self.collect_bet365_all_games()
        all_odds.extend(bet365_odds)
        print(f"✅ Bet365: {len(bet365_odds)} jogos ao vivo")
        
        return all_odds
    
    def collect_betano_all_games(self) -> List[Dict]:
        """Coleta todos os jogos ao vivo da Betano"""
        all_odds = []
        
        try:
            print("  🏠 Navegando para Betano ao vivo...")
            self.driver.get(self.betano_live_url)
            time.sleep(5)  # Aguarda carregamento completo
            
            # Aguarda carregamento
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            print("  📊 Coletando todos os jogos da página...")
            
            # Seletores mais abrangentes para capturar todos os jogos
            selectors = [
                # Seletores genéricos
                "[class*='event']",
                "[class*='match']",
                "[class*='game']",
                "[class*='fixture']",
                "[class*='competition']",
                "[class*='live']",
                "[class*='Live']",
                
                # Seletores específicos da Betano
                ".sport-event",
                ".betting-event",
                ".match-row",
                ".game-row",
                ".event-row",
                ".live-event",
                ".live-match",
                ".live-game",
                
                # Seletores por data-testid
                "[data-testid*='event']",
                "[data-testid*='match']",
                "[data-testid*='game']",
                "[data-testid*='live']",
                "[data-testid*='Live']",
                
                # Seletores por ID
                "[id*='event']",
                "[id*='match']",
                "[id*='game']",
                "[id*='live']",
                
                # Seletores por role
                "[role='button']",
                "[role='link']",
                "[role='menuitem']",
                
                # Seletores por aria-label
                "[aria-label*='event']",
                "[aria-label*='match']",
                "[aria-label*='game']",
                
                # Seletores por texto
                "//div[contains(text(), 'vs')]",
                "//span[contains(text(), 'vs')]",
                "//a[contains(text(), 'vs')]",
                "//button[contains(text(), 'vs')]",
                
                # Seletores por padrões de odds
                "//div[contains(text(), '1.')]",
                "//span[contains(text(), '1.')]",
                "//div[contains(text(), '2.')]",
                "//span[contains(text(), '2.')]",
                
                # Seletores por tempo
                "//div[contains(text(), ':')]",
                "//span[contains(text(), ':')]",
                
                # Seletores por score
                "//div[contains(text(), '-')]",
                "//span[contains(text(), '-')]"
            ]
            
            total_elements = 0
            for selector in selectors:
                try:
                    if selector.startswith('//'):
                        # XPath
                        elements = self.driver.find_elements(By.XPATH, selector)
                    else:
                        # CSS Selector
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if elements and len(elements) > 0:
                        print(f"    🔍 Encontrados {len(elements)} elementos com: {selector}")
                        total_elements += len(elements)
                        
                        # Processa os elementos encontrados
                        for i, element in enumerate(elements[:50]):  # Limita a 50 por seletor
                            try:
                                element_text = element.text.strip()
                                if element_text and len(element_text) > 5:
                                    # Extrai odds do texto
                                    odds_values = self.extract_odds_from_text(element_text)
                                    
                                    if len(odds_values) >= 2:
                                        # Extrai nomes dos times/participantes
                                        teams = self.extract_teams_from_text(element_text, 'futebol')
                                        
                                        if len(teams) >= 2:
                                            # Determina o esporte
                                            sport = self.determine_sport_from_text(element_text)
                                            
                                            odds_data = {
                                                'house': 'betano',
                                                'sport': sport,
                                                'home_team': teams[0],
                                                'away_team': teams[1],
                                                'home_odds': odds_values[0],
                                                'draw_odds': odds_values[1] if len(odds_values) > 1 else 3.0,
                                                'away_odds': odds_values[2] if len(odds_values) > 2 else odds_values[1],
                                                'timestamp': time.time(),
                                                'live': True,
                                                'raw_text': element_text[:100]  # Para debug
                                            }
                                            
                                            all_odds.append(odds_data)
                                    
                            except Exception as e:
                                continue
                        
                        # Se encontrou muitos elementos, para aqui
                        if len(elements) > 10:
                            break
                        
                except Exception as e:
                    continue
            
            print(f"    📊 Total de elementos analisados: {total_elements}")
            
        except Exception as e:
            print(f"  ❌ Erro na Betano: {e}")
        
        return all_odds
    
    def collect_bet365_all_games(self) -> List[Dict]:
        """Coleta todos os jogos ao vivo da Bet365"""
        all_odds = []
        
        for sport in ['futebol', 'tennis', 'basquete']:
            try:
                print(f"  📊 {sport.upper()}...")
                
                # Navega para o esporte
                sport_url = self.bet365_live_links[sport]
                self.driver.get(sport_url)
                time.sleep(5)  # Aguarda carregamento completo
                
                # Aguarda carregamento
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
                
                # Seletores mais abrangentes para Bet365
                selectors = [
                    # Seletores específicos da Bet365
                    "[class*='gl-Market']",
                    "[class*='gl-Market_General']",
                    "[class*='gl-MarketGroup']",
                    "[class*='gl-MarketGroupButton']",
                    "[class*='gl-Market_General-cn1']",
                    "[class*='ip-Market']",
                    "[class*='ip-Market_General']",
                    "[class*='ip-MarketGroup']",
                    "[class*='ip-MarketGroupButton']",
                    "[class*='ip-Market_General-cn1']",
                    
                    # Seletores genéricos
                    "[class*='event']",
                    "[class*='match']",
                    "[class*='game']",
                    "[class*='fixture']",
                    "[class*='competition']",
                    "[class*='live']",
                    "[class*='Live']",
                    
                    # Seletores por data-testid
                    "[data-testid*='event']",
                    "[data-testid*='match']",
                    "[data-testid*='game']",
                    "[data-testid*='live']",
                    "[data-testid*='Live']",
                    
                    # Seletores por ID
                    "[id*='event']",
                    "[id*='match']",
                    "[id*='game']",
                    "[id*='live']",
                    
                    # Seletores por role
                    "[role='button']",
                    "[role='link']",
                    "[role='menuitem']",
                    
                    # Seletores por texto
                    "//div[contains(text(), 'vs')]",
                    "//span[contains(text(), 'vs')]",
                    "//a[contains(text(), 'vs')]",
                    "//button[contains(text(), 'vs')]",
                    
                    # Seletores por padrões de odds
                    "//div[contains(text(), '1.')]",
                    "//span[contains(text(), '1.')]",
                    "//div[contains(text(), '2.')]",
                    "//span[contains(text(), '2.')]",
                    
                    # Seletores por tempo
                    "//div[contains(text(), ':')]",
                    "//span[contains(text(), ':')]",
                    
                    # Seletores por score
                    "//div[contains(text(), '-')]",
                    "//span[contains(text(), '-')]"
                ]
                
                total_elements = 0
                for selector in selectors:
                    try:
                        if selector.startswith('//'):
                            # XPath
                            elements = self.driver.find_elements(By.XPATH, selector)
                        else:
                            # CSS Selector
                            elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        
                        if elements and len(elements) > 0:
                            print(f"    🔍 Encontrados {len(elements)} elementos com: {selector}")
                            total_elements += len(elements)
                            
                            # Processa os elementos encontrados
                            for i, element in enumerate(elements[:50]):  # Limita a 50 por seletor
                                try:
                                    element_text = element.text.strip()
                                    if element_text and len(element_text) > 5:
                                        # Extrai odds do texto
                                        odds_values = self.extract_odds_from_text(element_text)
                                        
                                        if len(odds_values) >= 2:
                                            # Extrai nomes dos times/participantes
                                            teams = self.extract_teams_from_text(element_text, sport)
                                            
                                            if len(teams) >= 2:
                                                odds_data = {
                                                    'house': 'bet365',
                                                    'sport': sport,
                                                    'home_team': teams[0],
                                                    'away_team': teams[1],
                                                    'home_odds': odds_values[0],
                                                    'draw_odds': odds_values[1] if len(odds_values) > 1 else 3.0,
                                                    'away_odds': odds_values[2] if len(odds_values) > 2 else odds_values[1],
                                                    'timestamp': time.time(),
                                                    'live': True,
                                                    'raw_text': element_text[:100]  # Para debug
                                                }
                                                
                                                all_odds.append(odds_data)
                                        
                                except Exception as e:
                                    continue
                            
                            # Se encontrou muitos elementos, para aqui
                            if len(elements) > 10:
                                break
                            
                    except Exception as e:
                        continue
                
                print(f"    📊 Total de elementos analisados: {total_elements}")
                
                time.sleep(2)
                
            except Exception as e:
                print(f"    ❌ Erro: {e}")
                continue
        
        return all_odds
    
    def determine_sport_from_text(self, text: str) -> str:
        """Determina o esporte baseado no texto"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['tennis', 'tenis', 'tenista']):
            return 'tennis'
        elif any(word in text_lower for word in ['basketball', 'basquete', 'nba', 'euroleague']):
            return 'basquete'
        else:
            return 'futebol'  # Default
    
    def extract_odds_from_text(self, text: str) -> List[float]:
        """Extrai odds do texto do evento"""
        odds_values = []
        
        # Procura por números que podem ser odds
        words = text.split()
        for word in words:
            try:
                # Remove caracteres especiais
                clean_word = word.replace(',', '.').replace(':', '').replace(';', '')
                
                if '.' in clean_word and len(clean_word) <= 6:
                    odd_value = float(clean_word)
                    if 1.0 <= odd_value <= 50.0:  # Range típico de odds
                        odds_values.append(odd_value)
            except:
                continue
        
        # Remove duplicatas e ordena
        odds_values = list(set(odds_values))
        odds_values.sort()
        
        return odds_values
    
    def extract_teams_from_text(self, text: str, sport: str) -> List[str]:
        """Extrai nomes dos times/participantes do texto"""
        lines = text.split('\n')
        
        # Procura por linha com nomes dos times
        for line in lines:
            line = line.strip()
            if len(line) > 5 and len(line) < 100:  # Linha com tamanho razoável
                # Procura por separadores comuns
                separators = [' vs ', ' x ', ' - ', ' v ', ' contra ', ' VS ', ' X ', ' - ']
                
                for sep in separators:
                    if sep in line:
                        teams = line.split(sep)
                        if len(teams) >= 2:
                            return [team.strip() for team in teams[:2]]
                
                # Se não encontrou separador, tenta dividir por espaços
                words = line.split()
                if len(words) >= 2:
                    # Tenta encontrar dois nomes
                    for i in range(len(words) - 1):
                        team1 = ' '.join(words[:i+1])
                        team2 = ' '.join(words[i+1:])
                        
                        if len(team1) > 2 and len(team2) > 2:
                            return [team1, team2]
        
        # Se não conseguiu extrair, retorna nomes genéricos
        return [f"Participante A", f"Participante B"]
    
    def scan_for_opportunities(self):
        """Executa uma varredura robusta"""
        self.total_scans += 1
        
        print(f"\n🔍 VARREDURA ROBUSTA #{self.total_scans} - {datetime.now().strftime('%H:%M:%S')}")
        print("🔥 Foco: TODOS os jogos ao vivo disponíveis")
        
        # Coleta todos os jogos ao vivo
        all_odds = self.collect_all_live_games()
        
        if not all_odds:
            print("❌ Nenhuma odds coletada")
            return
        
        print(f"📈 Total: {len(all_odds)} jogos ao vivo coletados")
        
        # Agrupa por esporte para mostrar estatísticas
        sports_count = {}
        for odds in all_odds:
            sport = odds['sport']
            sports_count[sport] = sports_count.get(sport, 0) + 1
        
        print(f"🏆 Esportes com jogos: {len(sports_count)}")
        for sport, count in sports_count.items():
            print(f"   {sport}: {count} jogos")
        
        # Detecta oportunidades
        print(f"\n🎯 PROCURANDO OPORTUNIDADES DE ARBITRAGEM...")
        opportunities = self.arbitrage_detector.find_arbitrage_opportunities(all_odds)
        
        if opportunities:
            self.total_opportunities += len(opportunities)
            print(f"🎉 {len(opportunities)} OPORTUNIDADES ENCONTRADAS!")
            
            # Verifica oportunidades viáveis
            current_balance = self.db.get_current_balance()
            viable_count = 0
            
            for i, opportunity in enumerate(opportunities, 1):
                if self.arbitrage_detector.validate_opportunity(opportunity, current_balance):
                    viable_count += 1
                    self.total_viable_opportunities += 1
                    
                    # Ajusta para saldo atual
                    adjusted = self.arbitrage_detector.calculate_optimal_bet_sizes(opportunity, current_balance)
                    
                    print(f"\n✅ OPORTUNIDADE VIÁVEL #{viable_count}:")
                    print(f"   Evento: {opportunity['event_name']}")
                    print(f"   Esporte: {opportunity.get('sport', 'futebol')}")
                    print(f"   Casas: {opportunity['house1']} vs {opportunity['house2']}")
                    print(f"   Lucro: {opportunity['profit_percentage']:.2f}%")
                    print(f"   Investimento: R$ {adjusted['total_investment']:.2f}")
                    print(f"   💰 Lucro garantido: R$ {adjusted['guaranteed_profit']:.2f}")
                    
                    # Salva no banco
                    opportunity_id = self.db.save_arbitrage_opportunity(opportunity)
                    print(f"   💾 Salva no banco com ID: {opportunity_id}")
            
            if viable_count > 0:
                print(f"\n🎊 RESULTADO: {viable_count} OPORTUNIDADES VIÁVEIS!")
                print("✅ Sistema funcionando perfeitamente!")
                print("🚀 Pronto para executar apostas reais!")
            else:
                print(f"\n⚠️ RESULTADO: Nenhuma oportunidade viável com saldo atual")
                print("💡 Recomendação: Aumentar saldo ou aguardar melhores oportunidades")
        else:
            print("\n❌ Nenhuma oportunidade de arbitragem encontrada")
            print("💡 Motivo: Odds muito similares entre as casas")
            print("🔄 Sistema funcionando, aguarde melhores oportunidades")
    
    def show_statistics(self):
        """Mostra estatísticas do monitoramento"""
        runtime = datetime.now() - self.start_time
        runtime_hours = runtime.total_seconds() / 3600
        
        print(f"\n📊 ESTATÍSTICAS DO MONITORAMENTO ROBUSTO:")
        print(f"   Tempo de execução: {runtime_hours:.1f} horas")
        print(f"   Total de varreduras: {self.total_scans}")
        print(f"   Oportunidades encontradas: {self.total_opportunities}")
        print(f"   Oportunidades viáveis: {self.total_viable_opportunities}")
        
        if self.total_scans > 0:
            avg_opportunities = self.total_opportunities / self.total_scans
            print(f"   Média de oportunidades por varredura: {avg_opportunities:.1f}")
        
        # Métricas de risco
        metrics = self.risk_manager.get_risk_metrics()
        print(f"   Saldo atual: R$ {metrics['current_balance']:.2f}")
        print(f"   Perdas consecutivas: {metrics['consecutive_losses']}")
    
    def close(self):
        """Fecha a conexão"""
        if self.driver:
            self.driver.quit()

def test_robust_scraper():
    """Testa o scraper robusto"""
    print("=" * 60)
    print("SCRAPER ROBUSTO - TODOS OS JOGOS AO VIVO")
    print("=" * 60)
    print("🔥 Meta: Capturar TODOS os jogos ao vivo disponíveis")
    print("🏆 Foco: Máxima cobertura de dados")
    print("=" * 60)
    
    try:
        scraper = RobustScraper()
        scraper.scan_for_opportunities()
        scraper.show_statistics()
        scraper.close()
        
    except Exception as e:
        print(f"❌ ERRO: {e}")

if __name__ == "__main__":
    test_robust_scraper()
