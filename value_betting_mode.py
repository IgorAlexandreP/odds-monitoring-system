"""
Modo Value Betting - Funciona com apenas 1 casa de apostas
"""
import logging
from typing import List, Dict
from database import DatabaseManager
from risk_manager import RiskManager
import config

class ValueBettingMode:
    def __init__(self, db_manager: DatabaseManager, risk_manager: RiskManager):
        self.db = db_manager
        self.risk_manager = risk_manager
    
    def analyze_value_bets(self, odds_data: List[Dict]) -> List[Dict]:
        """
        Analisa oportunidades de value betting (apenas 1 casa)
        
        Args:
            odds_data: Dados de odds de uma casa
        
        Returns:
            Lista de oportunidades de value betting
        """
        value_opportunities = []
        
        for odds in odds_data:
            try:
                # Calcula probabilidade implícita das odds
                home_prob = 1 / odds['home_odds']
                draw_prob = 1 / odds['draw_odds'] if odds.get('draw_odds') else 0
                away_prob = 1 / odds['away_odds']
                
                # Verifica se há value em cada resultado
                opportunities = self._check_value_opportunities(odds, home_prob, draw_prob, away_prob)
                value_opportunities.extend(opportunities)
                
            except Exception as e:
                logging.warning(f"Erro ao analisar value bet: {e}")
                continue
        
        # Ordena por valor decrescente
        value_opportunities.sort(key=lambda x: x['value'], reverse=True)
        
        return value_opportunities
    
    def _check_value_opportunities(self, odds: Dict, home_prob: float, 
                                 draw_prob: float, away_prob: float) -> List[Dict]:
        """Verifica oportunidades de value betting"""
        opportunities = []
        
        # Análise simplificada baseada em estatísticas históricas
        # Em um sistema real, você usaria modelos de IA para prever probabilidades reais
        
        # Para demonstração, vamos usar probabilidades "estimadas" baseadas em odds
        estimated_home_prob = home_prob * 1.1  # Assume que a casa subestima em 10%
        estimated_away_prob = away_prob * 1.1
        
        # Verifica value betting para vitória da casa
        if estimated_home_prob > home_prob and odds['home_odds'] >= config.MIN_ODDS:
            value = (estimated_home_prob * odds['home_odds']) - 1
            if value >= config.MIN_VALUE_BET:
                opportunities.append({
                    'event_id': f"{odds['home_team']}_vs_{odds['away_team']}",
                    'event_name': f"{odds['home_team']} vs {odds['away_team']}",
                    'sport': odds.get('sport', 'futebol'),
                    'house': odds['house'],
                    'bet_type': 'home_win',
                    'odds': odds['home_odds'],
                    'estimated_probability': estimated_home_prob,
                    'implied_probability': home_prob,
                    'value': value,
                    'recommended_stake': self._calculate_stake(odds['home_odds'], estimated_home_prob),
                    'timestamp': odds['timestamp']
                })
        
        # Verifica value betting para vitória do visitante
        if estimated_away_prob > away_prob and odds['away_odds'] >= config.MIN_ODDS:
            value = (estimated_away_prob * odds['away_odds']) - 1
            if value >= config.MIN_VALUE_BET:
                opportunities.append({
                    'event_id': f"{odds['home_team']}_vs_{odds['away_team']}",
                    'event_name': f"{odds['home_team']} vs {odds['away_team']}",
                    'sport': odds.get('sport', 'futebol'),
                    'house': odds['house'],
                    'bet_type': 'away_win',
                    'odds': odds['away_odds'],
                    'estimated_probability': estimated_away_prob,
                    'implied_probability': away_prob,
                    'value': value,
                    'recommended_stake': self._calculate_stake(odds['away_odds'], estimated_away_prob),
                    'timestamp': odds['timestamp']
                })
        
        return opportunities
    
    def _calculate_stake(self, odds: float, probability: float) -> float:
        """Calcula stake recomendado usando critério de Kelly"""
        current_balance = self.db.get_current_balance()
        
        # Fórmula de Kelly: f = (bp - q) / b
        # Onde: b = odds - 1, p = probabilidade, q = 1 - p
        b = odds - 1
        p = probability
        q = 1 - p
        
        kelly_fraction = (b * p - q) / b
        
        # Aplica fator de segurança (Kelly conservador)
        kelly_fraction *= 0.25  # Usa apenas 25% do Kelly
        
        # Calcula stake
        stake = current_balance * kelly_fraction
        
        # Limita ao máximo permitido
        max_stake = current_balance * config.MAX_BET_PERCENTAGE
        stake = min(stake, max_stake)
        
        # Limita ao mínimo de R$ 1
        stake = max(stake, 1.0)
        
        return stake
    
    def execute_value_bet(self, opportunity: Dict) -> bool:
        """
        Executa uma aposta de value betting
        
        Args:
            opportunity: Dados da oportunidade
        
        Returns:
            True se a aposta foi executada com sucesso
        """
        try:
            # Verifica se pode apostar
            can_bet, reason = self.risk_manager.can_place_bet(
                opportunity['recommended_stake'], opportunity
            )
            
            if not can_bet:
                logging.warning(f"Não pode fazer value bet: {reason}")
                return False
            
            # Aqui você implementaria a lógica de automação
            # Por enquanto, apenas simula a aposta
            logging.info(f"Value bet executado: {opportunity['event_name']}")
            logging.info(f"Tipo: {opportunity['bet_type']}")
            logging.info(f"Odds: {opportunity['odds']}")
            logging.info(f"Stake: R$ {opportunity['recommended_stake']:.2f}")
            logging.info(f"Value: {opportunity['value']*100:.2f}%")
            
            # Salva no banco de dados
            bet_data = {
                'house': opportunity['house'],
                'bet_type': opportunity['bet_type'],
                'amount': opportunity['recommended_stake'],
                'odds': opportunity['odds'],
                'potential_return': opportunity['recommended_stake'] * opportunity['odds'],
                'status': 'pending'
            }
            
            bet_id = self.db.save_executed_bet(bet_data)
            logging.info(f"Value bet salvo com ID: {bet_id}")
            
            return True
            
        except Exception as e:
            logging.error(f"Erro ao executar value bet: {e}")
            return False
