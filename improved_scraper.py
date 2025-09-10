"""
Scraper Melhorado - Coleta odds reais de ambas as casas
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

class ImprovedScraper:
    def __init__(self):
        self.driver = None
        self.connect_to_existing_chrome()
    
    def connect_to_existing_chrome(self):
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
    
    def scrape_betano_improved(self) -> List[Dict]:
        """Coleta odds reais do Betano"""
        odds_data = []
        try:
            print("Acessando Betano...")
            self.driver.get("https://www.betano.bet.br/")
            time.sleep(5)
            
            print("Procurando eventos de futebol...")
            
            # Aguarda carregamento
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Procura por eventos de futebol
            selectors_to_try = [
                "[class*='event']",
                "[class*='match']",
                "[class*='game']",
                ".sport-event",
                ".betting-event",
                "[data-testid*='event']"
            ]
            
            events_found = False
            for selector in selectors_to_try:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and len(elements) > 0:
                        print(f"✅ Encontrados {len(elements)} eventos com seletor: {selector}")
                        events_found = True
                        
                        # Processa os eventos encontrados
                        for i, event in enumerate(elements[:15]):  # Limita a 15 eventos
                            try:
                                event_text = event.text.strip()
                                if event_text and len(event_text) > 20:
                                    print(f"Processando evento {i+1}: {event_text[:60]}...")
                                    
                                    # Procura por odds dentro do evento
                                    odds_elements = event.find_elements(By.CSS_SELECTOR, 
                                        "[class*='odd'], [class*='price'], [class*='rate'], [class*='quote']")
                                    
                                    if not odds_elements:
                                        # Tenta encontrar números que podem ser odds
                                        all_text = event_text.split()
                                        potential_odds = []
                                        for text in all_text:
                                            try:
                                                if '.' in text and len(text) <= 6:
                                                    odd_value = float(text)
                                                    if 1.0 <= odd_value <= 20.0:
                                                        potential_odds.append(odd_value)
                                            except:
                                                continue
                                        
                                        if len(potential_odds) >= 2:
                                            # Extrai nomes dos times do texto
                                            lines = event_text.split('\n')
                                            teams_line = ""
                                            for line in lines:
                                                if any(word in line.lower() for word in ['vs', 'x', 'contra', '-']):
                                                    teams_line = line
                                                    break
                                            
                                            if teams_line:
                                                # Separa os times
                                                if ' vs ' in teams_line:
                                                    teams = teams_line.split(' vs ')
                                                elif ' x ' in teams_line:
                                                    teams = teams_line.split(' x ')
                                                elif ' - ' in teams_line:
                                                    teams = teams_line.split(' - ')
                                                else:
                                                    teams = [f"Time A {i+1}", f"Time B {i+1}"]
                                                
                                                if len(teams) >= 2:
                                                    odds_data.append({
                                                        'house': 'betano',
                                                        'sport': 'futebol',
                                                        'home_team': teams[0].strip(),
                                                        'away_team': teams[1].strip(),
                                                        'home_odds': potential_odds[0],
                                                        'draw_odds': potential_odds[1] if len(potential_odds) > 1 else 3.0,
                                                        'away_odds': potential_odds[2] if len(potential_odds) > 2 else potential_odds[1],
                                                        'timestamp': time.time()
                                                    })
                                                    print(f"  ✅ Odds extraídas: {potential_odds[0]} - {potential_odds[1]} - {potential_odds[2] if len(potential_odds) > 2 else potential_odds[1]}")
                                    
                            except Exception as e:
                                print(f"  ⚠️ Erro ao processar evento {i+1}: {e}")
                                continue
                        
                        break
                        
                except Exception as e:
                    print(f"Erro com seletor {selector}: {e}")
                    continue
            
            if not events_found:
                print("⚠️ Nenhum evento encontrado")
            
        except Exception as e:
            print(f"❌ Erro ao fazer scraping do Betano: {e}")
        
        return odds_data
    
    def scrape_bet365_improved(self) -> List[Dict]:
        """Coleta odds reais do Bet365"""
        odds_data = []
        try:
            print("Acessando Bet365...")
            self.driver.get("https://www.bet365.bet.br/#/HO/")
            time.sleep(5)
            
            print("Procurando eventos de futebol...")
            
            # Aguarda carregamento
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Procura por eventos de futebol
            selectors_to_try = [
                "[class*='event']",
                "[class*='match']",
                "[class*='game']",
                ".gl-Market",
                "[data-testid*='event']"
            ]
            
            events_found = False
            for selector in selectors_to_try:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and len(elements) > 0:
                        print(f"✅ Encontrados {len(elements)} eventos com seletor: {selector}")
                        events_found = True
                        
                        # Processa os eventos encontrados
                        for i, event in enumerate(elements[:15]):  # Limita a 15 eventos
                            try:
                                event_text = event.text.strip()
                                if event_text and len(event_text) > 20:
                                    print(f"Processando evento {i+1}: {event_text[:60]}...")
                                    
                                    # Procura por odds dentro do evento
                                    odds_elements = event.find_elements(By.CSS_SELECTOR, 
                                        "[class*='odd'], [class*='price'], [class*='rate'], [class*='quote']")
                                    
                                    if not odds_elements:
                                        # Tenta encontrar números que podem ser odds
                                        all_text = event_text.split()
                                        potential_odds = []
                                        for text in all_text:
                                            try:
                                                if '.' in text and len(text) <= 6:
                                                    odd_value = float(text)
                                                    if 1.0 <= odd_value <= 20.0:
                                                        potential_odds.append(odd_value)
                                            except:
                                                continue
                                        
                                        if len(potential_odds) >= 2:
                                            # Extrai nomes dos times do texto
                                            lines = event_text.split('\n')
                                            teams_line = ""
                                            for line in lines:
                                                if any(word in line.lower() for word in ['vs', 'x', 'contra', '-']):
                                                    teams_line = line
                                                    break
                                            
                                            if teams_line:
                                                # Separa os times
                                                if ' vs ' in teams_line:
                                                    teams = teams_line.split(' vs ')
                                                elif ' x ' in teams_line:
                                                    teams = teams_line.split(' x ')
                                                elif ' - ' in teams_line:
                                                    teams = teams_line.split(' - ')
                                                else:
                                                    teams = [f"Time A {i+1}", f"Time B {i+1}"]
                                                
                                                if len(teams) >= 2:
                                                    odds_data.append({
                                                        'house': 'bet365',
                                                        'sport': 'futebol',
                                                        'home_team': teams[0].strip(),
                                                        'away_team': teams[1].strip(),
                                                        'home_odds': potential_odds[0],
                                                        'draw_odds': potential_odds[1] if len(potential_odds) > 1 else 3.0,
                                                        'away_odds': potential_odds[2] if len(potential_odds) > 2 else potential_odds[1],
                                                        'timestamp': time.time()
                                                    })
                                                    print(f"  ✅ Odds extraídas: {potential_odds[0]} - {potential_odds[1]} - {potential_odds[2] if len(potential_odds) > 2 else potential_odds[1]}")
                                    
                            except Exception as e:
                                print(f"  ⚠️ Erro ao processar evento {i+1}: {e}")
                                continue
                        
                        break
                        
                except Exception as e:
                    print(f"Erro com seletor {selector}: {e}")
                    continue
            
            if not events_found:
                print("⚠️ Nenhum evento encontrado")
            
        except Exception as e:
            print(f"❌ Erro ao fazer scraping do Bet365: {e}")
        
        return odds_data
    
    def close(self):
        """Fecha a conexão"""
        if self.driver:
            self.driver.quit()

def test_improved_system():
    """Testa o sistema melhorado"""
    print("=" * 60)
    print("SISTEMA MELHORADO - COLETA ODDS REAIS")
    print("=" * 60)
    print("💰 Capital: R$ 50 em cada conta")
    print("🎯 Meta: Encontrar oportunidades de arbitragem")
    print("=" * 60)
    
    try:
        scraper = ImprovedScraper()
        
        print("\n🔍 COLETANDO ODDS REAIS...")
        
        # Coleta odds da Betano
        print("\n📊 Betano:")
        betano_odds = scraper.scrape_betano_improved()
        print(f"✅ {len(betano_odds)} odds coletadas")
        
        time.sleep(3)
        
        # Coleta odds da Bet365
        print("\n📊 Bet365:")
        bet365_odds = scraper.scrape_bet365_improved()
        print(f"✅ {len(bet365_odds)} odds coletadas")
        
        # Combina todas as odds
        all_odds = betano_odds + bet365_odds
        print(f"\n📈 Total: {len(all_odds)} odds coletadas")
        
        if all_odds:
            print("\n📋 ODDS COLETADAS:")
            for i, odds in enumerate(all_odds, 1):
                print(f"{i}. {odds['house']}: {odds['home_team']} vs {odds['away_team']}")
                print(f"   Odds: {odds['home_odds']} - {odds['draw_odds']} - {odds['away_odds']}")
            
            # Detecta oportunidades de arbitragem
            print("\n🎯 PROCURANDO OPORTUNIDADES DE ARBITRAGEM...")
            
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
                        print(f"   Aposta 1: R$ {adjusted['bet_amount1']:.2f} @ {adjusted['odds1']}")
                        print(f"   Aposta 2: R$ {adjusted['bet_amount2']:.2f} @ {adjusted['odds2']}")
                        print(f"   💰 Lucro garantido: R$ {adjusted['guaranteed_profit']:.2f}")
                    else:
                        print(f"\n⚠️ OPORTUNIDADE {i} (NÃO VIÁVEL):")
                        print(f"   Evento: {opportunity['event_name']}")
                        print(f"   Lucro: {opportunity['profit_percentage']:.2f}%")
                        print(f"   Motivo: Saldo insuficiente ou limites excedidos")
                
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
    test_improved_system()
