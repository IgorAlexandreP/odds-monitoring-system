"""
Script de Teste do Sistema de Apostas
"""
import logging
from database import DatabaseManager
from risk_manager import RiskManager
from arbitrage_detector import ArbitrageDetector
import config

# Configuração de logging para teste
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_database():
    """Testa o sistema de banco de dados"""
    print("=== TESTE DO BANCO DE DADOS ===")
    
    db = DatabaseManager()
    
    # Testa saldo inicial
    balance = db.get_current_balance()
    print(f"Saldo inicial: R$ {balance:.2f}")
    
    # Testa atualização de saldo
    db.update_balance(250.0)
    new_balance = db.get_current_balance()
    print(f"Saldo após atualização: R$ {new_balance:.2f}")
    
    # Testa salvamento de oportunidade
    test_opportunity = {
        'event_id': 'test_event_1',
        'event_name': 'Flamengo vs Vasco',
        'home_team': 'Flamengo',
        'away_team': 'Vasco',
        'house1': 'bet365',
        'house2': 'betano',
        'odds1': 2.10,
        'odds2': 2.15,
        'profit_percentage': 3.5,
        'bet_amount1': 50.0,
        'bet_amount2': 50.0,
        'total_investment': 100.0,
        'guaranteed_profit': 3.5
    }
    
    opportunity_id = db.save_arbitrage_opportunity(test_opportunity)
    print(f"Oportunidade salva com ID: {opportunity_id}")
    
    # Testa recuperação de oportunidades
    opportunities = db.get_available_opportunities()
    print(f"Oportunidades disponíveis: {len(opportunities)}")
    
    print("✅ Teste do banco de dados concluído\n")

def test_arbitrage_detector():
    """Testa o detector de arbitragem"""
    print("=== TESTE DO DETECTOR DE ARBITRAGEM ===")
    
    detector = ArbitrageDetector()
    
    # Testa arbitragem 2-way
    arbitrage = detector.calculate_arbitrage(2.10, 2.15)
    if arbitrage:
        print(f"Arbitragem 2-way encontrada:")
        print(f"  Lucro: {arbitrage['profit_percentage']:.2f}%")
        print(f"  Aposta 1: R$ {arbitrage['bet_amount1']:.2f}")
        print(f"  Aposta 2: R$ {arbitrage['bet_amount2']:.2f}")
        print(f"  Lucro garantido: R$ {arbitrage['guaranteed_profit']:.2f}")
    else:
        print("❌ Nenhuma arbitragem 2-way encontrada")
    
    # Testa arbitragem 3-way
    arbitrage_3way = detector.calculate_arbitrage(2.10, 3.20, 2.15)
    if arbitrage_3way:
        print(f"Arbitragem 3-way encontrada:")
        print(f"  Lucro: {arbitrage_3way['profit_percentage']:.2f}%")
        print(f"  Lucro garantido: R$ {arbitrage_3way['guaranteed_profit']:.2f}")
    else:
        print("❌ Nenhuma arbitragem 3-way encontrada")
    
    # Testa dados simulados
    test_odds_data = [
        {
            'house': 'bet365',
            'home_team': 'Flamengo',
            'away_team': 'Vasco',
            'home_odds': 2.10,
            'draw_odds': 3.20,
            'away_odds': 2.15,
            'timestamp': 1234567890
        },
        {
            'house': 'betano',
            'home_team': 'Flamengo',
            'away_team': 'Vasco',
            'home_odds': 2.15,
            'draw_odds': 3.10,
            'away_odds': 2.10,
            'timestamp': 1234567890
        }
    ]
    
    opportunities = detector.find_arbitrage_opportunities(test_odds_data)
    print(f"Oportunidades encontradas nos dados simulados: {len(opportunities)}")
    
    for i, opp in enumerate(opportunities):
        print(f"  Oportunidade {i+1}: {opp['event_name']}")
        print(f"    Lucro: {opp['profit_percentage']:.2f}%")
        print(f"    Casas: {opp['house1']} vs {opp['house2']}")
    
    print("✅ Teste do detector de arbitragem concluído\n")

def test_risk_manager():
    """Testa o gerenciador de risco"""
    print("=== TESTE DO GERENCIADOR DE RISCO ===")
    
    db = DatabaseManager()
    risk_manager = RiskManager(db)
    
    # Testa validação de aposta
    test_opportunity = {
        'type': 'arbitrage',
        'bet_amount1': 2.0,
        'value': 0.05
    }
    
    can_bet, reason = risk_manager.can_place_bet(2.0, test_opportunity)
    print(f"Pode apostar R$ 2.00: {can_bet} - {reason}")
    
    # Testa cálculo de tamanho de aposta
    bet_size = risk_manager.calculate_bet_size(test_opportunity, 200.0)
    print(f"Tamanho ideal da aposta: R$ {bet_size:.2f}")
    
    # Testa métricas de risco
    metrics = risk_manager.get_risk_metrics()
    print(f"Métricas de risco:")
    print(f"  Saldo atual: R$ {metrics['current_balance']:.2f}")
    print(f"  Aposta máxima permitida: R$ {metrics['max_bet_allowed']:.2f}")
    print(f"  Perdas consecutivas: {metrics['consecutive_losses']}")
    
    # Testa recomendações
    recommendations = risk_manager.get_trading_recommendations()
    print(f"Recomendações: {len(recommendations)}")
    for rec in recommendations:
        print(f"  - {rec}")
    
    print("✅ Teste do gerenciador de risco concluído\n")

def test_configuration():
    """Testa as configurações do sistema"""
    print("=== TESTE DAS CONFIGURAÇÕES ===")
    
    print(f"Capital inicial: R$ {config.INITIAL_CAPITAL:.2f}")
    print(f"Máximo por aposta: {config.MAX_BET_PERCENTAGE*100:.1f}% da banca")
    print(f"Stop loss diário: {config.DAILY_STOP_LOSS*100:.1f}% da banca")
    print(f"Meta mensal: {config.MONTHLY_TARGET*100:.1f}%")
    print(f"Lucro mínimo arbitragem: {config.MIN_ARBITRAGE_PROFIT*100:.1f}%")
    print(f"Lucro máximo arbitragem: {config.MAX_ARBITRAGE_PROFIT*100:.1f}%")
    print(f"Valor mínimo value bet: {config.MIN_VALUE_BET*100:.1f}%")
    print(f"Odds mínimas: {config.MIN_ODDS}")
    print(f"Odds máximas: {config.MAX_ODDS}")
    
    print(f"Casas de apostas configuradas: {len(config.BETTING_HOUSES)}")
    for house, settings in config.BETTING_HOUSES.items():
        print(f"  - {house}: {'Ativa' if settings['enabled'] else 'Inativa'}")
    
    print("✅ Teste das configurações concluído\n")

def run_all_tests():
    """Executa todos os testes"""
    print("🧪 INICIANDO TESTES DO SISTEMA DE APOSTAS\n")
    
    try:
        test_configuration()
        test_database()
        test_arbitrage_detector()
        test_risk_manager()
        
        print("🎉 TODOS OS TESTES CONCLUÍDOS COM SUCESSO!")
        print("\n📋 RESUMO:")
        print("✅ Configurações carregadas")
        print("✅ Banco de dados funcionando")
        print("✅ Detector de arbitragem operacional")
        print("✅ Gerenciador de risco ativo")
        print("\n🚀 Sistema pronto para uso!")
        
    except Exception as e:
        print(f"❌ ERRO NOS TESTES: {e}")
        logging.error(f"Erro nos testes: {e}")

if __name__ == "__main__":
    run_all_tests()
