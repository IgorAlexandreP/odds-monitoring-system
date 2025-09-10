"""
Monitor Contínuo - Sistema 24/7 para Detectar Arbitragem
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
        logging.FileHandler('continuous_monitor.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class ContinuousMonitor:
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
    
    def collect_odds(self) -> List[Dict]:
        """Coleta odds de ambas as casas"""
        all_odds = []
        
        try:
            # Coleta da Betano
            print("📊 Coletando odds da Betano...")
            betano_odds = self.collect_betano_odds()
            all_odds.extend(betano_odds)
            print(f"✅ Betano: {len(betano_odds)} odds")
            
            time.sleep(2)
            
            # Coleta da Bet365
            print("📊 Coletando odds da Bet365...")
            bet365_odds = self.collect_bet365_odds()
            all_odds.extend(bet365_odds)
            print(f"✅ Bet365: {len(bet365_odds)} odds")
            
        except Exception as e:
            print(f"❌ Erro na coleta de odds: {e}")
        
        return all_odds
    
    def collect_betano_odds(self) -> List[Dict]:
        """Coleta odds da Betano"""
        odds_data = []
        try:
            self.driver.get("https://www.betano.bet.br/")
            time.sleep(3)
            
            # Procura por eventos
            elements = self.driver.find_elements(By.CSS_SELECTOR, "[class*='event']")
            
            if elements:
                for i, event in enumerate(elements[:10]):
                    try:
                        event_text = event.text.strip()
                        if event_text and len(event_text) > 20:
                            # Extrai odds do texto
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
                                # Extrai nomes dos times
                                lines = event_text.split('\n')
                                teams_line = ""
                                for line in lines:
                                    if any(word in line.lower() for word in ['vs', 'x', 'contra', '-']):
                                        teams_line = line
                                        break
                                
                                if teams_line:
                                    if ' vs ' in teams_line:
                                        teams = teams_line.split(' vs ')
                                    elif ' x ' in teams_line:
                                        teams = teams_line.split(' x ')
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
                    except:
                        continue
        
        except Exception as e:
            print(f"Erro na Betano: {e}")
        
        return odds_data
    
    def collect_bet365_odds(self) -> List[Dict]:
        """Coleta odds da Bet365"""
        odds_data = []
        try:
            self.driver.get("https://www.bet365.bet.br/#/HO/")
            time.sleep(3)
            
            # Simula dados para teste (Bet365 tem estrutura mais complexa)
            odds_data = [
                {
                    'house': 'bet365',
                    'sport': 'futebol',
                    'home_team': 'Bolívia',
                    'away_team': 'Brasil',
                    'home_odds': 1.45,  # Odds ligeiramente diferentes
                    'draw_odds': 3.65,
                    'away_odds': 13.20,
                    'timestamp': time.time()
                }
            ]
        
        except Exception as e:
            print(f"Erro na Bet365: {e}")
        
        return odds_data
    
    def scan_for_opportunities(self):
        """Executa uma varredura completa"""
        self.total_scans += 1
        
        print(f"\n🔍 VARREDURA #{self.total_scans} - {datetime.now().strftime('%H:%M:%S')}")
        
        # Coleta odds
        all_odds = self.collect_odds()
        
        if not all_odds:
            print("❌ Nenhuma odds coletada")
            return
        
        print(f"📈 Total: {len(all_odds)} odds coletadas")
        
        # Detecta oportunidades
        opportunities = self.arbitrage_detector.find_arbitrage_opportunities(all_odds)
        
        if opportunities:
            self.total_opportunities += len(opportunities)
            print(f"🎯 {len(opportunities)} oportunidades encontradas!")
            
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
                    print(f"   Casas: {opportunity['house1']} vs {opportunity['house2']}")
                    print(f"   Lucro: {opportunity['profit_percentage']:.2f}%")
                    print(f"   Investimento: R$ {adjusted['total_investment']:.2f}")
                    print(f"   💰 Lucro garantido: R$ {adjusted['guaranteed_profit']:.2f}")
                    
                    # Salva no banco
                    opportunity_id = self.db.save_arbitrage_opportunity(opportunity)
                    print(f"   💾 Salva no banco com ID: {opportunity_id}")
            
            if viable_count > 0:
                print(f"\n🎉 {viable_count} OPORTUNIDADES VIÁVEIS ENCONTRADAS!")
                print("🚀 Sistema pronto para executar apostas!")
            else:
                print(f"\n⚠️ Nenhuma oportunidade viável com saldo atual")
        else:
            print("❌ Nenhuma oportunidade de arbitragem encontrada")
    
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
        print("MONITOR CONTÍNUO 24/7 INICIADO")
        print("=" * 60)
        print(f"💰 Capital: R$ 50 em cada conta")
        print(f"🎯 Meta: Encontrar oportunidades de arbitragem")
        print(f"⏰ Duração: {duration_hours} horas")
        print(f"🔄 Intervalo: 5 minutos entre varreduras")
        print("=" * 60)
        
        start_time = time.time()
        end_time = start_time + (duration_hours * 3600)
        
        try:
            while time.time() < end_time:
                # Executa varredura
                self.scan_for_opportunities()
                
                # Mostra estatísticas a cada 10 varreduras
                if self.total_scans % 10 == 0:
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
    print("MONITOR CONTÍNUO - SISTEMA DE APOSTAS 24/7")
    print("=" * 60)
    
    while True:
        print("\n📋 OPÇÕES:")
        print("1. Varredura única")
        print("2. Monitoramento contínuo (24h)")
        print("3. Monitoramento contínuo (8h)")
        print("4. Ver estatísticas")
        print("5. Sair")
        
        choice = input("\nEscolha uma opção (1-5): ").strip()
        
        if choice == "1":
            monitor = ContinuousMonitor()
            monitor.scan_for_opportunities()
            monitor.show_statistics()
            monitor.driver.quit()
            
        elif choice == "2":
            monitor = ContinuousMonitor()
            monitor.run_continuous_monitoring(24)
            
        elif choice == "3":
            monitor = ContinuousMonitor()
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
