"""
Scraper Abrangente - Coleta TODOS os tipos de jogos disponíveis
"""
import time
import logging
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

class ComprehensiveScraper:
    def __init__(self):
        self.driver = None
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
    
    def scrape_all_betano_sports(self) -> List[Dict]:
        """Coleta odds de TODOS os esportes da Betano"""
        all_odds = []
        
        # Lista de esportes para coletar
        sports_to_scrape = [
            'futebol',
            'tenis', 
            'basquete',
            'volei',
            'handebol',
            'futsal',
            'futebol-americano',
            'beisebol',
            'hockey',
            'boxe',
            'mma',
            'esports',
            'ciclismo',
            'natacao',
            'atletismo'
        ]
        
        print("🏆 COLETANDO TODOS OS ESPORTES DA BETANO...")
        
        for sport in sports_to_scrape:
            try:
                print(f"\n📊 Coletando {sport.upper()}...")
                
                # Navega para o esporte específico
                sport_url = f"https://www.betano.bet.br/sport/{sport}/"
                self.driver.get(sport_url)
                time.sleep(3)
                
                # Coleta odds do esporte
                sport_odds = self.collect_sport_odds('betano', sport)
                all_odds.extend(sport_odds)
                
                print(f"✅ {sport}: {len(sport_odds)} odds coletadas")
                
                time.sleep(2)  # Delay entre esportes
                
            except Exception as e:
                print(f"⚠️ Erro ao coletar {sport}: {e}")
                continue
        
        return all_odds
    
    def scrape_all_bet365_sports(self) -> List[Dict]:
        """Coleta odds de TODOS os esportes da Bet365"""
        all_odds = []
        
        # Lista de esportes para coletar
        sports_to_scrape = [
            'futebol',
            'tenis',
            'basquete', 
            'volei',
            'handebol',
            'futsal',
            'futebol-americano',
            'beisebol',
            'hockey',
            'boxe',
            'mma',
            'esports',
            'ciclismo',
            'natacao',
            'atletismo'
        ]
        
        print("🏆 COLETANDO TODOS OS ESPORTES DA BET365...")
        
        for sport in sports_to_scrape:
            try:
                print(f"\n📊 Coletando {sport.upper()}...")
                
                # Navega para o esporte específico
                sport_url = f"https://www.bet365.bet.br/#/AC/B1/C1/D13/E{i+1}/F1/"
                self.driver.get(sport_url)
                time.sleep(3)
                
                # Coleta odds do esporte
                sport_odds = self.collect_sport_odds('bet365', sport)
                all_odds.extend(sport_odds)
                
                print(f"✅ {sport}: {len(sport_odds)} odds coletadas")
                
                time.sleep(2)  # Delay entre esportes
                
            except Exception as e:
                print(f"⚠️ Erro ao coletar {sport}: {e}")
                continue
        
        return all_odds
    
    def collect_sport_odds(self, house: str, sport: str) -> List[Dict]:
        """Coleta odds de um esporte específico"""
        odds_data = []
        
        try:
            # Aguarda carregamento
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Múltiplos seletores para encontrar eventos
            selectors_to_try = [
                "[class*='event']",
                "[class*='match']", 
                "[class*='game']",
                "[class*='fixture']",
                "[class*='competition']",
                ".sport-event",
                ".betting-event",
                ".match-row",
                ".game-row",
                ".event-row",
                "[data-testid*='event']",
                "[data-testid*='match']",
                "[data-testid*='game']"
            ]
            
            events_found = False
            for selector in selectors_to_try:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and len(elements) > 0:
                        print(f"  🔍 Encontrados {len(elements)} eventos com seletor: {selector}")
                        events_found = True
                        
                        # Processa os eventos encontrados
                        for i, event in enumerate(elements[:20]):  # Limita a 20 eventos por esporte
                            try:
                                event_text = event.text.strip()
                                if event_text and len(event_text) > 10:
                                    # Extrai odds do texto
                                    odds_values = self.extract_odds_from_text(event_text)
                                    
                                    if len(odds_values) >= 2:
                                        # Extrai nomes dos times/participantes
                                        teams = self.extract_teams_from_text(event_text, sport)
                                        
                                        if len(teams) >= 2:
                                            odds_data.append({
                                                'house': house,
                                                'sport': sport,
                                                'home_team': teams[0],
                                                'away_team': teams[1],
                                                'home_odds': odds_values[0],
                                                'draw_odds': odds_values[1] if len(odds_values) > 1 else 3.0,
                                                'away_odds': odds_values[2] if len(odds_values) > 2 else odds_values[1],
                                                'timestamp': time.time()
                                            })
                                    
                            except Exception as e:
                                continue
                        
                        break
                        
                except Exception as e:
                    continue
            
            if not events_found:
                print(f"  ⚠️ Nenhum evento encontrado para {sport}")
        
        except Exception as e:
            print(f"  ❌ Erro ao coletar {sport}: {e}")
        
        return odds_data
    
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
    
    def collect_all_odds(self) -> List[Dict]:
        """Coleta odds de todas as casas e esportes"""
        all_odds = []
        
        print("🚀 INICIANDO COLETA ABRANGENTE DE ODDS...")
        print("=" * 60)
        
        # Coleta da Betano
        print("\n🏠 BETANO:")
        betano_odds = self.scrape_all_betano_sports()
        all_odds.extend(betano_odds)
        print(f"✅ Betano total: {len(betano_odds)} odds")
        
        time.sleep(5)
        
        # Coleta da Bet365
        print("\n🏠 BET365:")
        bet365_odds = self.scrape_all_bet365_sports()
        all_odds.extend(bet365_odds)
        print(f"✅ Bet365 total: {len(bet365_odds)} odds")
        
        print(f"\n📈 TOTAL GERAL: {len(all_odds)} odds coletadas")
        
        return all_odds
    
    def close(self):
        """Fecha a conexão"""
        if self.driver:
            self.driver.quit()

def test_comprehensive_scraper():
    """Testa o scraper abrangente"""
    print("=" * 60)
    print("SCRAPER ABRANGENTE - TODOS OS ESPORTES")
    print("=" * 60)
    print("🎯 Meta: Coletar TODOS os tipos de jogos disponíveis")
    print("🏆 Esportes: Futebol, Tênis, Basquete, Vôlei, Handebol, etc.")
    print("=" * 60)
    
    try:
        scraper = ComprehensiveScraper()
        
        # Coleta todas as odds
        all_odds = scraper.collect_all_odds()
        
        if all_odds:
            print(f"\n📊 RESUMO DA COLETA:")
            
            # Agrupa por casa
            houses = {}
            sports = {}
            
            for odds in all_odds:
                house = odds['house']
                sport = odds['sport']
                
                if house not in houses:
                    houses[house] = 0
                houses[house] += 1
                
                if sport not in sports:
                    sports[sport] = 0
                sports[sport] += 1
            
            print(f"\n🏠 POR CASA:")
            for house, count in houses.items():
                print(f"   {house}: {count} odds")
            
            print(f"\n🏆 POR ESPORTE:")
            for sport, count in sports.items():
                print(f"   {sport}: {count} odds")
            
            # Detecta oportunidades de arbitragem
            print(f"\n🎯 PROCURANDO OPORTUNIDADES DE ARBITRAGEM...")
            
            detector = ArbitrageDetector()
            opportunities = detector.find_arbitrage_opportunities(all_odds)
            
            if opportunities:
                print(f"\n🎉 ENCONTRADAS {len(opportunities)} OPORTUNIDADES!")
                
                # Inicializa componentes do sistema
                db = DatabaseManager()
                risk_manager = RiskManager(db)
                
                current_balance = db.get_current_balance()
                viable_count = 0
                
                for i, opportunity in enumerate(opportunities, 1):
                    if detector.validate_opportunity(opportunity, current_balance):
                        viable_count += 1
                        
                        # Ajusta para saldo atual
                        adjusted = detector.calculate_optimal_bet_sizes(opportunity, current_balance)
                        
                        print(f"\n✅ OPORTUNIDADE {i} (VIÁVEL):")
                        print(f"   Evento: {opportunity['event_name']}")
                        print(f"   Esporte: {opportunity.get('sport', 'futebol')}")
                        print(f"   Casas: {opportunity['house1']} vs {opportunity['house2']}")
                        print(f"   Lucro: {opportunity['profit_percentage']:.2f}%")
                        print(f"   Investimento: R$ {adjusted['total_investment']:.2f}")
                        print(f"   💰 Lucro garantido: R$ {adjusted['guaranteed_profit']:.2f}")
                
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
        else:
            print("\n❌ Nenhuma odds coletada!")
            print("💡 Verifique se as páginas carregaram corretamente")
        
        scraper.close()
        
    except Exception as e:
        print(f"❌ ERRO: {e}")

if __name__ == "__main__":
    test_comprehensive_scraper()
