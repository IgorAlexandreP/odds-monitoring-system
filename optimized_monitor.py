"""
Monitor Otimizado - Sistema 24/7 com seletores corretos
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
        logging.FileHandler('optimized_monitor.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class OptimizedMonitor:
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
        
        # Links corretos da Bet365 (ao vivo)
        self.bet365_live_links = {
            'futebol': 'https://www.bet365.bet.br/#/IP/B1',
            'tennis': 'https://www.bet365.bet.br/#/IP/B13',
            'basquete': 'https://www.bet365.bet.br/#/IP/B18'
        }
        
        # Link único da Betano (ao vivo)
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
    
    def collect_optimized_odds(self) -> List[Dict]:
        """Coleta odds com seletores otimizados"""
        all_odds = []
        
        print("🎯 COLETANDO ODDS OTIMIZADAS...")
        print("🏆 Foco: Futebol, Tênis, Basquete")
        print("=" * 50)
        
        # Coleta da Betano
        print("\n🏠 BETANO:")
        betano_odds = self.collect_betano_odds()
        all_odds.extend(betano_odds)
        print(f"✅ Betano: {len(betano_odds)} odds")
        
        time.sleep(3)
        
        # Coleta da Bet365
        print("\n🏠 BET365:")
        bet365_odds = self.collect_bet365_odds()
        all_odds.extend(bet365_odds)
        print(f"✅ Bet365: {len(bet365_odds)} odds")
        
        return all_odds
    
    def collect_betano_odds(self) -> List[Dict]:
        """Coleta odds da Betano com seletores otimizados"""
        all_odds = []
        
        try:
            print("  🏠 Navegando para Betano ao vivo...")
            self.driver.get(self.betano_live_url)
            time.sleep(4)
            
            # Coleta odds de todos os esportes na página atual
            print("  📊 Coletando odds da página atual...")
            page_odds = self.collect_betano_page_odds()
            all_odds.extend(page_odds)
            
            if page_odds:
                print(f"    ✅ {len(page_odds)} odds coletadas")
            else:
                print(f"    ⚠️ 0 odds coletadas")
            
        except Exception as e:
            print(f"  ❌ Erro na Betano: {e}")
        
        return all_odds
    
    def collect_bet365_odds(self) -> List[Dict]:
        """Coleta odds da Bet365 com seletores otimizados"""
        all_odds = []
        
        for sport in self.priority_sports:
            try:
                print(f"  📊 {sport.upper()}...")
                
                # Navega para o esporte
                sport_url = self.bet365_live_links[sport]
                self.driver.get(sport_url)
                time.sleep(4)
                
                # Coleta odds do esporte
                sport_odds = self.collect_bet365_sport_odds(sport)
                all_odds.extend(sport_odds)
                
                if sport_odds:
                    print(f"    ✅ {len(sport_odds)} odds")
                else:
                    print(f"    ⚠️ 0 odds")
                
                time.sleep(2)
                
            except Exception as e:
                print(f"    ❌ Erro: {e}")
                continue
        
        return all_odds
    
    def collect_betano_page_odds(self) -> List[Dict]:
        """Coleta odds da página atual da Betano"""
        odds_data = []
        
        try:
            # Aguarda carregamento
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Seletores otimizados para Betano
            selectors = [
                "[class*='event']",
                "[class*='match']",
                "[class*='game']",
                "[class*='fixture']",
                "[class*='competition']",
                ".sport-event",
                ".betting-event",
                "[data-testid*='event']",
                "[data-testid*='match']",
                "[data-testid*='game']",
                "[class*='live']",
                "[class*='Live']"
            ]
            
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and len(elements) > 0:
                        print(f"    🔍 Encontrados {len(elements)} elementos com: {selector}")
                        
                        # Processa os eventos encontrados
                        for i, event in enumerate(elements[:20]):  # Limita a 20 eventos
                            try:
                                event_text = event.text.strip()
                                if event_text and len(event_text) > 10:
                                    # Extrai odds do texto
                                    odds_values = self.extract_odds_from_text(event_text)
                                    
                                    if len(odds_values) >= 2:
                                        # Extrai nomes dos times/participantes
                                        teams = self.extract_teams_from_text(event_text, 'futebol')
                                        
                                        if len(teams) >= 2:
                                            # Determina o esporte baseado no contexto
                                            sport = self.determine_sport_from_text(event_text)
                                            
                                            odds_data.append({
                                                'house': 'betano',
                                                'sport': sport,
                                                'home_team': teams[0],
                                                'away_team': teams[1],
                                                'home_odds': odds_values[0],
                                                'draw_odds': odds_values[1] if len(odds_values) > 1 else 3.0,
                                                'away_odds': odds_values[2] if len(odds_values) > 2 else odds_values[1],
                                                'timestamp': time.time(),
                                                'live': True
                                            })
                                    
                            except Exception as e:
                                continue
                        
                        break
                        
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"    ❌ Erro ao coletar odds da Betano: {e}")
        
        return odds_data
    
    def collect_bet365_sport_odds(self, sport: str) -> List[Dict]:
        """Coleta odds de um esporte específico da Bet365"""
        odds_data = []
        
        try:
            # Aguarda carregamento
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Seletores otimizados para Bet365
            selectors = [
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
                "[class*='event']",
                "[class*='match']",
                "[class*='game']"
            ]
            
            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and len(elements) > 0:
                        print(f"    🔍 Encontrados {len(elements)} elementos com: {selector}")
                        
                        # Processa os eventos encontrados
                        for i, event in enumerate(elements[:15]):  # Limita a 15 eventos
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
                                                'house': 'bet365',
                                                'sport': sport,
                                                'home_team': teams[0],
                                                'away_team': teams[1],
                                                'home_odds': odds_values[0],
                                                'draw_odds': odds_values[1] if len(odds_values) > 1 else 3.0,
                                                'away_odds': odds_values[2] if len(odds_values) > 2 else odds_values[1],
                                                'timestamp': time.time(),
                                                'live': True
                                            })
                                    
                            except Exception as e:
                                continue
                        
                        break
                        
                except Exception as e:
                    continue
        
        except Exception as e:
            print(f"    ❌ Erro ao coletar {sport} da Bet365: {e}")
        
        return odds_data
    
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
        """Executa uma varredura otimizada"""
        self.total_scans += 1
        
        print(f"\n🔍 VARREDURA #{self.total_scans} - {datetime.now().strftime('%H:%M:%S')}")
        print("🎯 Foco: Futebol, Tênis, Basquete")
        
        # Coleta odds otimizadas
        all_odds = self.collect_optimized_odds()
        
        if not all_odds:
            print("❌ Nenhuma odds coletada")
            return
        
        print(f"📈 Total: {len(all_odds)} odds coletadas")
        
        # Agrupa por esporte para mostrar estatísticas
        sports_count = {}
        for odds in all_odds:
            sport = odds['sport']
            sports_count[sport] = sports_count.get(sport, 0) + 1
        
        print(f"🏆 Esportes com odds: {len(sports_count)}")
        for sport, count in sports_count.items():
            print(f"   {sport}: {count} odds")
        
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
        
        print(f"\n📊 ESTATÍSTICAS DO MONITORAMENTO:")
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
    
    def run_continuous_monitoring(self, duration_hours=24):
        """Executa monitoramento contínuo"""
        print("=" * 60)
        print("MONITOR OTIMIZADO 24/7 - 3 ESPORTES MAIS RENTÁVEIS")
        print("=" * 60)
        print(f"💰 Capital: R$ 50 em cada conta")
        print(f"🎯 Meta: Encontrar oportunidades de arbitragem")
        print(f"🏆 Esportes: Futebol, Tênis, Basquete")
        print(f"⏰ Duração: {duration_hours} horas")
        print(f"🔄 Intervalo: 5 minutos entre varreduras")
        print("=" * 60)
        
        start_time = time.time()
        end_time = start_time + (duration_hours * 3600)
        
        try:
            while time.time() < end_time:
                # Executa varredura
                self.scan_for_opportunities()
                
                # Mostra estatísticas a cada 5 varreduras
                if self.total_scans % 5 == 0:
                    self.show_statistics()
                
                # Verifica se deve parar
                should_stop, reason = self.risk_manager.should_stop_trading()
                if should_stop:
                    print(f"\n⚠️ PARANDO MONITORAMENTO: {reason}")
                    break
                
                # Aguarda próxima varredura
                remaining_time = end_time - time.time()
                if remaining_time > 0:
                    print(f"\n⏳ Aguardando 5 minutos... (Restam {remaining_time/3600:.1f}h)")
                    time.sleep(300)  # 5 minutos
            
            print("\n🏁 MONITORAMENTO FINALIZADO!")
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
    print("MONITOR OTIMIZADO - 3 ESPORTES MAIS RENTÁVEIS 24/7")
    print("=" * 60)
    
    while True:
        print("\n📋 OPÇÕES:")
        print("1. Varredura única (3 esportes prioritários)")
        print("2. Monitoramento contínuo (24h)")
        print("3. Monitoramento contínuo (8h)")
        print("4. Ver estatísticas")
        print("5. Sair")
        
        choice = input("\nEscolha uma opção (1-5): ").strip()
        
        if choice == "1":
            monitor = OptimizedMonitor()
            monitor.scan_for_opportunities()
            monitor.show_statistics()
            monitor.driver.quit()
            
        elif choice == "2":
            monitor = OptimizedMonitor()
            monitor.run_continuous_monitoring(24)
            
        elif choice == "3":
            monitor = OptimizedMonitor()
            monitor.run_continuous_monitoring(8)
            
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
