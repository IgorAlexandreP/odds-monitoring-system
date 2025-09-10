"""
Sistema Principal de Apostas Automatizadas
"""
import time
import logging
import schedule
from datetime import datetime
from typing import List, Dict
from database import DatabaseManager
from risk_manager import RiskManager
from odds_scraper import OddsScraper
from arbitrage_detector import ArbitrageDetector
from betting_automation import BettingAutomation
import config

# Configuração de logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)

class BettingSystem:
    def __init__(self):
        self.db = DatabaseManager()
        self.risk_manager = RiskManager(self.db)
        self.arbitrage_detector = ArbitrageDetector()
        self.automation = None
        
        # Estatísticas
        self.total_opportunities_found = 0
        self.total_bets_placed = 0
        self.total_profit = 0.0
        
        logging.info("Sistema de apostas inicializado")
    
    def scan_opportunities(self) -> List[Dict]:
        """
        Escaneia oportunidades de arbitragem
        
        Returns:
            Lista de oportunidades encontradas
        """
        logging.info("Iniciando escaneamento de oportunidades...")
        
        opportunities = []
        
        try:
            # Coleta odds de todas as casas
            with OddsScraper() as scraper:
                odds_data = scraper.scrape_all_odds()
            
            if not odds_data:
                logging.warning("Nenhuma odds coletada")
                return opportunities
            
            logging.info(f"Coletadas {len(odds_data)} odds de {len(set(odds['house'] for odds in odds_data))} casas")
            
            # Detecta oportunidades de arbitragem
            arbitrage_opportunities = self.arbitrage_detector.find_arbitrage_opportunities(odds_data)
            
            if arbitrage_opportunities:
                logging.info(f"Encontradas {len(arbitrage_opportunities)} oportunidades de arbitragem")
                
                # Filtra oportunidades viáveis
                current_balance = self.db.get_current_balance()
                viable_opportunities = []
                
                for opportunity in arbitrage_opportunities:
                    if self.arbitrage_detector.validate_opportunity(opportunity, current_balance):
                        # Ajusta tamanhos de aposta
                        opportunity = self.arbitrage_detector.calculate_optimal_bet_sizes(
                            opportunity, current_balance
                        )
                        
                        # Salva no banco
                        opportunity_id = self.db.save_arbitrage_opportunity(opportunity)
                        opportunity['id'] = opportunity_id
                        
                        viable_opportunities.append(opportunity)
                
                opportunities.extend(viable_opportunities)
                self.total_opportunities_found += len(viable_opportunities)
                
                logging.info(f"{len(viable_opportunities)} oportunidades viáveis encontradas")
            else:
                logging.info("Nenhuma oportunidade de arbitragem encontrada")
        
        except Exception as e:
            logging.error(f"Erro ao escanear oportunidades: {e}")
        
        return opportunities
    
    def execute_opportunities(self, opportunities: List[Dict]) -> int:
        """
        Executa oportunidades de arbitragem
        
        Args:
            opportunities: Lista de oportunidades para executar
        
        Returns:
            Número de apostas executadas com sucesso
        """
        if not opportunities:
            return 0
        
        logging.info(f"Executando {len(opportunities)} oportunidades...")
        
        executed_bets = 0
        
        try:
            # Inicializa automação
            self.automation = BettingAutomation(self.db, self.risk_manager)
            
            for opportunity in opportunities:
                try:
                    # Verifica se ainda pode apostar
                    can_bet, reason = self.risk_manager.can_place_bet(
                        opportunity['bet_amount1'], opportunity
                    )
                    
                    if not can_bet:
                        logging.warning(f"Pulando oportunidade: {reason}")
                        continue
                    
                    # Executa apostas em ambas as casas
                    bet1_id = self.automation.place_bet(opportunity['house1'], opportunity)
                    
                    if bet1_id:
                        # Ajusta opportunity para segunda casa
                        opportunity2 = opportunity.copy()
                        opportunity2['bet_amount1'] = opportunity['bet_amount2']
                        opportunity2['odds1'] = opportunity['odds2']
                        
                        bet2_id = self.automation.place_bet(opportunity['house2'], opportunity2)
                        
                        if bet2_id:
                            # Marca oportunidade como executada
                            self.db.update_opportunity_status(opportunity['id'], 'executed')
                            executed_bets += 1
                            self.total_bets_placed += 1
                            
                            logging.info(f"Arbitragem executada: {opportunity['event_name']}")
                            
                            # Atualiza saldo (lucro garantido)
                            current_balance = self.db.get_current_balance()
                            new_balance = current_balance + opportunity['guaranteed_profit']
                            self.db.update_balance(new_balance)
                            
                            self.total_profit += opportunity['guaranteed_profit']
                            
                            logging.info(f"Lucro garantido: R$ {opportunity['guaranteed_profit']:.2f}")
                        else:
                            logging.error(f"Falha na segunda aposta: {opportunity['house2']}")
                    else:
                        logging.error(f"Falha na primeira aposta: {opportunity['house1']}")
                
                except Exception as e:
                    logging.error(f"Erro ao executar oportunidade {opportunity['id']}: {e}")
                    continue
            
        except Exception as e:
            logging.error(f"Erro na execução de oportunidades: {e}")
        finally:
            if self.automation:
                self.automation.close()
                self.automation = None
        
        logging.info(f"Executadas {executed_bets} apostas com sucesso")
        return executed_bets
    
    def run_cycle(self):
        """Executa um ciclo completo do sistema"""
        logging.info("=== INICIANDO CICLO DO SISTEMA ===")
        
        try:
            # Verifica se deve parar
            should_stop, reason = self.risk_manager.should_stop_trading()
            if should_stop:
                logging.warning(f"Parando sistema: {reason}")
                return
            
            # Escaneia oportunidades
            opportunities = self.scan_opportunities()
            
            if opportunities:
                # Executa oportunidades
                executed = self.execute_opportunities(opportunities)
                
                if executed > 0:
                    logging.info(f"Ciclo concluído: {executed} apostas executadas")
                else:
                    logging.info("Ciclo concluído: nenhuma aposta executada")
            else:
                logging.info("Ciclo concluído: nenhuma oportunidade encontrada")
            
            # Salva resumo diário
            daily_summary = self.risk_manager.get_daily_summary()
            if daily_summary['total_bets'] > 0:
                self.db.save_daily_summary(daily_summary)
            
            # Log de estatísticas
            self.log_statistics()
            
        except Exception as e:
            logging.error(f"Erro no ciclo do sistema: {e}")
        
        logging.info("=== CICLO FINALIZADO ===")
    
    def log_statistics(self):
        """Log das estatísticas atuais"""
        metrics = self.risk_manager.get_risk_metrics()
        
        logging.info("=== ESTATÍSTICAS ===")
        logging.info(f"Saldo atual: R$ {metrics['current_balance']:.2f}")
        logging.info(f"Lucro mensal: R$ {metrics['monthly_profit']:.2f} ({metrics['monthly_profit_percentage']:.2f}%)")
        logging.info(f"Win rate: {metrics['win_rate']:.1f}%")
        logging.info(f"Dias positivos: {metrics['winning_days']}/{metrics['total_days']}")
        logging.info(f"Perdas consecutivas: {metrics['consecutive_losses']}")
        logging.info(f"Oportunidades encontradas: {self.total_opportunities_found}")
        logging.info(f"Apostas executadas: {self.total_bets_placed}")
        logging.info(f"Lucro total: R$ {self.total_profit:.2f}")
        
        # Recomendações
        recommendations = self.risk_manager.get_trading_recommendations()
        if recommendations:
            logging.info("=== RECOMENDAÇÕES ===")
            for rec in recommendations:
                logging.info(f"- {rec}")
    
    def start_system(self):
        """Inicia o sistema de apostas"""
        logging.info("Iniciando sistema de apostas automatizado...")
        
        # Configura agendamento
        schedule.every(5).minutes.do(self.run_cycle)  # Executa a cada 5 minutos
        schedule.every().hour.do(self.log_statistics)  # Log de estatísticas a cada hora
        
        # Execução inicial
        self.run_cycle()
        
        # Loop principal
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Verifica a cada minuto
                
        except KeyboardInterrupt:
            logging.info("Sistema interrompido pelo usuário")
        except Exception as e:
            logging.error(f"Erro crítico no sistema: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Encerra o sistema"""
        logging.info("Encerrando sistema...")
        
        # Salva estado final
        daily_summary = self.risk_manager.get_daily_summary()
        if daily_summary['total_bets'] > 0:
            self.db.save_daily_summary(daily_summary)
        
        # Log final
        self.log_statistics()
        
        logging.info("Sistema encerrado")

def main():
    """Função principal"""
    try:
        system = BettingSystem()
        system.start_system()
    except Exception as e:
        logging.critical(f"Erro fatal: {e}")
        raise

if __name__ == "__main__":
    main()
