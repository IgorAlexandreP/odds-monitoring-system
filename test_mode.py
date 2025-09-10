"""
Modo de Teste - Sistema de Apostas com Contas Já Logadas
"""
import time
import logging
from datetime import datetime
from database import DatabaseManager
from risk_manager import RiskManager
from odds_scraper import OddsScraper
from arbitrage_detector import ArbitrageDetector
import config

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_mode.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class TestMode:
    def __init__(self):
        self.db = DatabaseManager()
        self.risk_manager = RiskManager(self.db)
        self.arbitrage_detector = ArbitrageDetector()
        
        # Estatísticas de teste
        self.opportunities_found = 0
        self.opportunities_executed = 0
        self.total_profit = 0.0
        
        logging.info("🧪 MODO DE TESTE INICIADO")
        logging.info(f"💰 Capital total: R$ {config.INITIAL_CAPITAL * 2:.2f} (R$ 50 em cada conta)")
        logging.info(f"🎯 Meta mensal: R$ {config.INITIAL_CAPITAL * 2 * config.MONTHLY_TARGET:.2f}")
    
    def run_single_scan(self):
        """Executa uma única varredura de oportunidades"""
        logging.info("🔍 INICIANDO VARREDURA DE OPORTUNIDADES...")
        
        try:
            # Coleta odds de todas as casas
            with OddsScraper() as scraper:
                odds_data = scraper.scrape_all_odds()
            
            if not odds_data:
                logging.warning("❌ Nenhuma odds coletada")
                return
            
            logging.info(f"📊 Coletadas {len(odds_data)} odds")
            
            # Agrupa por casa
            houses = {}
            for odds in odds_data:
                house = odds['house']
                if house not in houses:
                    houses[house] = []
                houses[house].append(odds)
            
            for house, odds_list in houses.items():
                logging.info(f"🏠 {house}: {len(odds_list)} odds")
            
            # Detecta oportunidades de arbitragem
            opportunities = self.arbitrage_detector.find_arbitrage_opportunities(odds_data)
            
            if opportunities:
                logging.info(f"🎯 ENCONTRADAS {len(opportunities)} OPORTUNIDADES!")
                
                # Filtra oportunidades viáveis
                current_balance = self.db.get_current_balance()
                viable_opportunities = []
                
                for i, opportunity in enumerate(opportunities, 1):
                    if self.arbitrage_detector.validate_opportunity(opportunity, current_balance):
                        # Ajusta tamanhos de aposta
                        opportunity = self.arbitrage_detector.calculate_optimal_bet_sizes(
                            opportunity, current_balance
                        )
                        
                        viable_opportunities.append(opportunity)
                        
                        logging.info(f"✅ Oportunidade {i}: {opportunity['event_name']}")
                        logging.info(f"   Esporte: {opportunity.get('sport', 'futebol')}")
                        logging.info(f"   Casas: {opportunity['house1']} vs {opportunity['house2']}")
                        logging.info(f"   Lucro: {opportunity['profit_percentage']:.2f}%")
                        logging.info(f"   Investimento: R$ {opportunity['total_investment']:.2f}")
                        logging.info(f"   Lucro garantido: R$ {opportunity['guaranteed_profit']:.2f}")
                        logging.info("")
                
                self.opportunities_found += len(viable_opportunities)
                
                if viable_opportunities:
                    logging.info(f"🎉 {len(viable_opportunities)} OPORTUNIDADES VIÁVEIS!")
                    self.simulate_execution(viable_opportunities)
                else:
                    logging.info("⚠️ Nenhuma oportunidade viável com o saldo atual")
            else:
                logging.info("❌ Nenhuma oportunidade de arbitragem encontrada")
        
        except Exception as e:
            logging.error(f"❌ Erro na varredura: {e}")
    
    def simulate_execution(self, opportunities):
        """Simula a execução das oportunidades (modo teste)"""
        logging.info("🎮 SIMULANDO EXECUÇÃO DAS APOSTAS...")
        
        for i, opportunity in enumerate(opportunities, 1):
            try:
                # Verifica se pode apostar
                can_bet, reason = self.risk_manager.can_place_bet(
                    opportunity['bet_amount1'], opportunity
                )
                
                if not can_bet:
                    logging.warning(f"⚠️ Oportunidade {i} não executada: {reason}")
                    continue
                
                # Simula a execução
                logging.info(f"🎯 Executando oportunidade {i}:")
                logging.info(f"   Evento: {opportunity['event_name']}")
                logging.info(f"   Casa 1 ({opportunity['house1']}): R$ {opportunity['bet_amount1']:.2f} @ {opportunity['odds1']}")
                logging.info(f"   Casa 2 ({opportunity['house2']}): R$ {opportunity['bet_amount2']:.2f} @ {opportunity['odds2']}")
                logging.info(f"   Lucro garantido: R$ {opportunity['guaranteed_profit']:.2f}")
                
                # Simula delay de execução
                time.sleep(1)
                
                # Atualiza estatísticas
                self.opportunities_executed += 1
                self.total_profit += opportunity['guaranteed_profit']
                
                # Atualiza saldo (simulação)
                current_balance = self.db.get_current_balance()
                new_balance = current_balance + opportunity['guaranteed_profit']
                self.db.update_balance(new_balance)
                
                logging.info(f"✅ Oportunidade {i} executada com sucesso!")
                logging.info(f"💰 Novo saldo: R$ {new_balance:.2f}")
                logging.info("")
                
            except Exception as e:
                logging.error(f"❌ Erro ao executar oportunidade {i}: {e}")
    
    def show_statistics(self):
        """Mostra estatísticas do teste"""
        logging.info("📊 ESTATÍSTICAS DO TESTE:")
        logging.info(f"   Oportunidades encontradas: {self.opportunities_found}")
        logging.info(f"   Oportunidades executadas: {self.opportunities_executed}")
        logging.info(f"   Lucro total simulado: R$ {self.total_profit:.2f}")
        
        current_balance = self.db.get_current_balance()
        initial_balance = config.INITIAL_CAPITAL * 2
        profit_percentage = ((current_balance - initial_balance) / initial_balance) * 100
        
        logging.info(f"   Saldo atual: R$ {current_balance:.2f}")
        logging.info(f"   Lucro percentual: {profit_percentage:.2f}%")
        
        if self.opportunities_executed > 0:
            avg_profit = self.total_profit / self.opportunities_executed
            logging.info(f"   Lucro médio por oportunidade: R$ {avg_profit:.2f}")
    
    def run_continuous_test(self, duration_minutes=30):
        """Executa teste contínuo por um período"""
        logging.info(f"🔄 INICIANDO TESTE CONTÍNUO POR {duration_minutes} MINUTOS")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        scan_count = 0
        
        while time.time() < end_time:
            scan_count += 1
            logging.info(f"\n🔍 VARREDURA #{scan_count}")
            logging.info(f"⏰ Tempo restante: {int((end_time - time.time()) / 60)} minutos")
            
            self.run_single_scan()
            
            # Aguarda 5 minutos entre varreduras
            if time.time() < end_time:
                logging.info("⏳ Aguardando 5 minutos para próxima varredura...")
                time.sleep(300)  # 5 minutos
        
        logging.info("🏁 TESTE CONTÍNUO FINALIZADO!")
        self.show_statistics()

def main():
    """Função principal do modo de teste"""
    print("🧪 SISTEMA DE APOSTAS - MODO DE TESTE")
    print("=" * 50)
    print("💰 Capital: R$ 50 em cada conta (Betano + Bet365)")
    print("🎯 Meta: Encontrar oportunidades de arbitragem")
    print("⚠️  MODO SIMULAÇÃO - Nenhuma aposta real será feita")
    print("=" * 50)
    
    test_mode = TestMode()
    
    while True:
        print("\n📋 OPÇÕES:")
        print("1. Executar varredura única")
        print("2. Teste contínuo (30 minutos)")
        print("3. Ver estatísticas")
        print("4. Sair")
        
        choice = input("\nEscolha uma opção (1-4): ").strip()
        
        if choice == "1":
            test_mode.run_single_scan()
        elif choice == "2":
            test_mode.run_continuous_test(30)
        elif choice == "3":
            test_mode.show_statistics()
        elif choice == "4":
            print("👋 Saindo do modo de teste...")
            break
        else:
            print("❌ Opção inválida!")

if __name__ == "__main__":
    main()
