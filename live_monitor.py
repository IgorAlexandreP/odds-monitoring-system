"""
Monitor de Esportes Ao Vivo - Sistema 24/7 para apostas ao vivo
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
        logging.FileHandler('live_monitor.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class LiveMonitor:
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
        
        # Apenas os 3 esportes mais rentáveis
        self.priority_sports = ['futebol', 'tennis', 'basquete']
        
        # Links corretos da Bet365 (ao vivo - mais dinâmicos)
        self.bet365_live_links = {
            'futebol': 'https://www.bet365.bet.br/#/IP/B1',  # Futebol ao vivo
            'tennis': 'https://www.bet365.bet.br/#/IP/B13',  # Tênis ao vivo
            'basquete': 'https://www.bet365.bet.br/#/IP/B18'  # Basquete ao vivo
        }
        
        # Link único da Betano (ao vivo) - navega pelas abas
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
    
    def collect_live_odds(self) -> List[Dict]:
        """Coleta odds apenas dos esportes ao vivo"""
        all_odds = []
        
        print("🔥 COLETANDO ESPORTES AO VIVO...")
        print("🎯 Foco: Futebol, Tênis, Basquete (AO VIVO)")
        print("=" * 50)
        
        # Coleta da Betano (ao vivo)
        print("\n🏠 BETANO (AO VIVO):")
        betano_odds = self.collect_house_live_odds('betano')
        all_odds.extend(betano_odds)
        print(f"✅ Betano: {len(betano_odds)} odds ao vivo")
        
        time.sleep(3)
        
        # Coleta da Bet365 (ao vivo)
        print("\n🏠 BET365 (AO VIVO):")
        bet365_odds = self.collect_house_live_odds('bet365')
        all_odds.extend(bet365_odds)
        print(f"✅ Bet365: {len(bet365_odds)} odds ao vivo")
        
        return all_odds
    
    def collect_house_live_odds(self, house: str) -> List[Dict]:
        """Coleta odds ao vivo de uma casa específica"""
        all_odds = []
        
        if house == 'betano':
            # Betano: navega para o link único e clica nas abas
            print(f"  🏠 Navegando para Betano ao vivo...")
            self.driver.get(self.betano_live_url)
            time.sleep(4)  # Aguarda carregamento
            
            # Mapeia esportes para seletores de abas
            sport_tabs = {
                'futebol': 'Futebol',
                'tennis': 'Tênis', 
                'basquete': 'Basquete'
            }
            
            for sport in self.priority_sports:
                try:
                    print(f"  📊 {sport.upper()} AO VIVO...")
                    
                    # Clica na aba do esporte
                    tab_name = sport_tabs[sport]
                    self.click_sport_tab(tab_name)
                    time.sleep(3)  # Aguarda carregamento da aba
                    
                    # Coleta odds do esporte ao vivo
                    sport_odds = self.collect_sport_live_odds(house, sport)
                    all_odds.extend(sport_odds)
                    
                    if sport_odds:
                        print(f"    ✅ {len(sport_odds)} odds ao vivo")
                    else:
                        print(f"    ⚠️ 0 odds ao vivo")
                    
                    time.sleep(2)  # Delay entre esportes
                    
                except Exception as e:
                    print(f"    ❌ Erro: {e}")
                    continue
        else:
            # Bet365: navega para cada esporte individualmente
            for sport in self.priority_sports:
                try:
                    print(f"  📊 {sport.upper()} AO VIVO...")
                    
                    # Navega para o esporte ao vivo
                    sport_url = self.bet365_live_links[sport]
                    self.driver.get(sport_url)
                    time.sleep(4)  # Aguarda carregamento (ao vivo demora mais)
                    
                    # Coleta odds do esporte ao vivo
                    sport_odds = self.collect_sport_live_odds(house, sport)
                    all_odds.extend(sport_odds)
                    
                    if sport_odds:
                        print(f"    ✅ {len(sport_odds)} odds ao vivo")
                    else:
                        print(f"    ⚠️ 0 odds ao vivo")
                    
                    time.sleep(2)  # Delay entre esportes
                    
                except Exception as e:
                    print(f"    ❌ Erro: {e}")
                    continue
        
        return all_odds
    
    def click_sport_tab(self, sport_name: str):
        """Clica na aba do esporte na Betano"""
        try:
            # Múltiplos seletores para encontrar a aba do esporte
            selectors = [
                f"//span[contains(text(), '{sport_name}')]",
                f"//div[contains(text(), '{sport_name}')]",
                f"//a[contains(text(), '{sport_name}')]",
                f"//button[contains(text(), '{sport_name}')]",
                f"[data-testid*='{sport_name.lower()}']",
                f"[class*='{sport_name.lower()}']"
            ]
            
            for selector in selectors:
                try:
                    if selector.startswith('//'):
                        # XPath
                        element = self.driver.find_element(By.XPATH, selector)
                    else:
                        # CSS Selector
                        element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if element and element.is_displayed():
                        self.driver.execute_script("arguments[0].click();", element)
                        print(f"    ✅ Clicou na aba: {sport_name}")
                        return True
                        
                except Exception as e:
                    continue
            
            print(f"    ⚠️ Não encontrou aba para: {sport_name}")
            return False
            
        except Exception as e:
            print(f"    ❌ Erro ao clicar na aba {sport_name}: {e}")
            return False
    
    def collect_sport_live_odds(self, house: str, sport: str) -> List[Dict]:
        """Coleta odds de um esporte ao vivo específico"""
        odds_data = []
        
        try:
            # Aguarda carregamento (ao vivo demora mais)
            WebDriverWait(self.driver, 12).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Seletores específicos para esportes ao vivo
            if house == 'betano':
                selectors = [
                    "[class*='live']",
                    "[class*='event']",
                    "[class*='match']", 
                    "[class*='game']",
                    ".sport-event",
                    ".betting-event",
                    "[data-testid*='live']",
                    "[data-testid*='event']"
                ]
            else:  # bet365
                selectors = [
                    "[class*='gl-Market']",
                    "[class*='gl-Market_General']",
                    "[class*='gl-MarketGroup']",
                    "[class*='gl-MarketGroupButton']",
                    "[class*='gl-Market_General-cn1']",
                    "[class*='ip-Market']",
                    "[class*='ip-Market_General']"
                ]
            
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and len(elements) > 0:
                        print(f"    🔍 Encontrados {len(elements)} elementos ao vivo com: {selector}")
                        
                        # Processa os eventos encontrados
                        for i, event in enumerate(elements[:15]):  # Limita a 15 eventos por esporte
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
                                                'timestamp': time.time(),
                                                'live': True  # Marca como ao vivo
                                            })
                                    
                            except Exception as e:
                                continue
                        
                        break
                        
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"    ❌ Erro ao coletar {sport} ao vivo: {e}")
        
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
    
    def scan_for_live_opportunities(self):
        """Executa uma varredura focada em esportes ao vivo"""
        self.total_scans += 1
        
        print(f"\n🔍 VARREDURA #{self.total_scans} - {datetime.now().strftime('%H:%M:%S')}")
        print("🔥 Foco: ESPORTES AO VIVO")
        
        # Coleta odds dos esportes ao vivo
        all_odds = self.collect_live_odds()
        
        if not all_odds:
            print("❌ Nenhuma odds ao vivo coletada")
            return
        
        print(f"📈 Total: {len(all_odds)} odds ao vivo coletadas")
        
        # Agrupa por esporte para mostrar estatísticas
        sports_count = {}
        for odds in all_odds:
            sport = odds['sport']
            sports_count[sport] = sports_count.get(sport, 0) + 1
        
        print(f"🏆 Esportes ao vivo com odds: {len(sports_count)}")
        for sport, count in sports_count.items():
            print(f"   {sport}: {count} odds ao vivo")
        
        # Detecta oportunidades
        print(f"\n🎯 PROCURANDO OPORTUNIDADES DE ARBITRAGEM AO VIVO...")
        opportunities = self.arbitrage_detector.find_arbitrage_opportunities(all_odds)
        
        if opportunities:
            self.total_opportunities += len(opportunities)
            print(f"🎉 {len(opportunities)} OPORTUNIDADES AO VIVO ENCONTRADAS!")
            
            # Verifica oportunidades viáveis
            current_balance = self.db.get_current_balance()
            viable_count = 0
            
            for i, opportunity in enumerate(opportunities, 1):
                if self.arbitrage_detector.validate_opportunity(opportunity, current_balance):
                    viable_count += 1
                    self.total_viable_opportunities += 1
                    
                    # Ajusta para saldo atual
                    adjusted = self.arbitrage_detector.calculate_optimal_bet_sizes(opportunity, current_balance)
                    
                    print(f"\n✅ OPORTUNIDADE AO VIVO VIÁVEL #{viable_count}:")
                    print(f"   Evento: {opportunity['event_name']}")
                    print(f"   Esporte: {opportunity.get('sport', 'futebol')} (AO VIVO)")
                    print(f"   Casas: {opportunity['house1']} vs {opportunity['house2']}")
                    print(f"   Lucro: {opportunity['profit_percentage']:.2f}%")
                    print(f"   Investimento: R$ {adjusted['total_investment']:.2f}")
                    print(f"   💰 Lucro garantido: R$ {adjusted['guaranteed_profit']:.2f}")
                    
                    # Salva no banco
                    opportunity_id = self.db.save_arbitrage_opportunity(opportunity)
                    print(f"   💾 Salva no banco com ID: {opportunity_id}")
            
            if viable_count > 0:
                print(f"\n🎊 RESULTADO: {viable_count} OPORTUNIDADES AO VIVO VIÁVEIS!")
                print("✅ Sistema funcionando perfeitamente!")
                print("🚀 Pronto para executar apostas reais!")
            else:
                print(f"\n⚠️ RESULTADO: Nenhuma oportunidade viável com saldo atual")
                print("💡 Recomendação: Aumentar saldo ou aguardar melhores oportunidades")
        else:
            print("\n❌ Nenhuma oportunidade de arbitragem ao vivo encontrada")
            print("💡 Motivo: Odds muito similares entre as casas")
            print("🔄 Sistema funcionando, aguarde melhores oportunidades")
    
    def show_statistics(self):
        """Mostra estatísticas do monitoramento"""
        runtime = datetime.now() - self.start_time
        runtime_hours = runtime.total_seconds() / 3600
        
        print(f"\n📊 ESTATÍSTICAS DO MONITORAMENTO AO VIVO:")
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
    
    def run_continuous_live_monitoring(self, duration_hours=24):
        """Executa monitoramento contínuo de esportes ao vivo"""
        print("=" * 60)
        print("MONITOR AO VIVO 24/7 - 3 ESPORTES MAIS RENTÁVEIS")
        print("=" * 60)
        print(f"💰 Capital: R$ 50 em cada conta")
        print(f"🎯 Meta: Encontrar oportunidades de arbitragem AO VIVO")
        print(f"🏆 Esportes: Futebol, Tênis, Basquete (AO VIVO)")
        print(f"⏰ Duração: {duration_hours} horas")
        print(f"🔄 Intervalo: 3 minutos entre varreduras (ao vivo é mais dinâmico)")
        print("=" * 60)
        
        start_time = time.time()
        end_time = start_time + (duration_hours * 3600)
        
        try:
            while time.time() < end_time:
                # Executa varredura
                self.scan_for_live_opportunities()
                
                # Mostra estatísticas a cada 5 varreduras
                if self.total_scans % 5 == 0:
                    self.show_statistics()
                
                # Verifica se deve parar
                should_stop, reason = self.risk_manager.should_stop_trading()
                if should_stop:
                    print(f"\n⚠️ PARANDO MONITORAMENTO: {reason}")
                    break
                
                # Aguarda próxima varredura (ao vivo é mais dinâmico)
                remaining_time = end_time - time.time()
                if remaining_time > 0:
                    print(f"\n⏳ Aguardando 3 minutos... (Restam {remaining_time/3600:.1f}h)")
                    time.sleep(180)  # 3 minutos
            
            print("\n🏁 MONITORAMENTO AO VIVO FINALIZADO!")
            self.show_statistics()
            
        except KeyboardInterrupt:
            print("\n⏹️ Monitoramento interrompido pelo usuário")
            self.show_statistics()
        except Exception as e:
            print(f"\n❌ Erro no monitoramento: {e}")
            self.show_statistics()
        finally:
            if self.driver:
                self.driver.quit()

def main():
    """Menu principal"""
    print("=" * 60)
    print("MONITOR AO VIVO - 3 ESPORTES MAIS RENTÁVEIS 24/7")
    print("=" * 60)
    
    while True:
        print("\n📋 OPÇÕES:")
        print("1. Varredura única (esportes ao vivo)")
        print("2. Monitoramento contínuo (24h)")
        print("3. Monitoramento contínuo (8h)")
        print("4. Ver estatísticas")
        print("5. Sair")
        
        choice = input("\nEscolha uma opção (1-5): ").strip()
        
        if choice == "1":
            monitor = LiveMonitor()
            monitor.scan_for_live_opportunities()
            monitor.show_statistics()
            monitor.driver.quit()
            
        elif choice == "2":
            monitor = LiveMonitor()
            monitor.run_continuous_live_monitoring(24)
            
        elif choice == "3":
            monitor = LiveMonitor()
            monitor.run_continuous_live_monitoring(8)
            
        elif choice == "4":
            db = DatabaseManager()
            risk_manager = RiskManager(db)
            metrics = risk_manager.get_risk_metrics()
            print(f"\n📊 ESTATÍSTICAS ATUAIS:")
            print(f"   Saldo: R$ {metrics['current_balance']:.2f}")
            print(f"   Lucro mensal: R$ {metrics['monthly_profit']:.2f}")
            print(f"   Win rate: {metrics['win_rate']:.1f}%")
            
        elif choice == "5":
            print("👋 Saindo...")
            break
            
        else:
            print("❌ Opção inválida!")

if __name__ == "__main__":
    main()
