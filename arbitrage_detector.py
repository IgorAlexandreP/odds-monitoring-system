"""
Detector de Oportunidades de Arbitragem
"""
import logging
from typing import List, Dict, Optional, Tuple
from itertools import combinations
import config

class ArbitrageDetector:
    def __init__(self):
        self.min_profit = config.MIN_ARBITRAGE_PROFIT
        self.max_profit = config.MAX_ARBITRAGE_PROFIT
    
    def calculate_arbitrage(self, odds1: float, odds2: float, odds3: float = None) -> Optional[Dict]:
        """
        Calcula se existe oportunidade de arbitragem entre 2 ou 3 odds
        
        Args:
            odds1: Odds do resultado 1
            odds2: Odds do resultado 2  
            odds3: Odds do resultado 3 (opcional para empate)
        
        Returns:
            Dict com dados da arbitragem ou None se não houver oportunidade
        """
        if odds3 is None:
            # Arbitragem 2-way (sem empate)
            return self._calculate_2way_arbitrage(odds1, odds2)
        else:
            # Arbitragem 3-way (com empate)
            return self._calculate_3way_arbitrage(odds1, odds2, odds3)
    
    def _calculate_2way_arbitrage(self, odds1: float, odds2: float) -> Optional[Dict]:
        """Calcula arbitragem 2-way"""
        # Fórmula: 1/odds1 + 1/odds2 < 1 para haver arbitragem
        implied_probability = (1/odds1) + (1/odds2)
        
        if implied_probability < 1:
            profit_percentage = (1 - implied_probability) * 100
            
            if self.min_profit <= profit_percentage/100 <= self.max_profit:
                # Calcula valores de aposta para lucro garantido
                total_investment = 100  # Valor base
                bet1 = total_investment / (1 + odds1/odds2)
                bet2 = total_investment - bet1
                
                return {
                    'type': '2way',
                    'odds1': odds1,
                    'odds2': odds2,
                    'profit_percentage': profit_percentage,
                    'bet_amount1': bet1,
                    'bet_amount2': bet2,
                    'total_investment': total_investment,
                    'guaranteed_profit': total_investment * (profit_percentage/100)
                }
        
        return None
    
    def _calculate_3way_arbitrage(self, odds1: float, odds2: float, odds3: float) -> Optional[Dict]:
        """Calcula arbitragem 3-way"""
        # Fórmula: 1/odds1 + 1/odds2 + 1/odds3 < 1 para haver arbitragem
        implied_probability = (1/odds1) + (1/odds2) + (1/odds3)
        
        if implied_probability < 1:
            profit_percentage = (1 - implied_probability) * 100
            
            if self.min_profit <= profit_percentage/100 <= self.max_profit:
                # Calcula valores de aposta para lucro garantido
                total_investment = 100  # Valor base
                bet1 = total_investment / (1 + odds1/odds2 + odds1/odds3)
                bet2 = total_investment / (1 + odds2/odds1 + odds2/odds3)
                bet3 = total_investment / (1 + odds3/odds1 + odds3/odds2)
                
                return {
                    'type': '3way',
                    'odds1': odds1,
                    'odds2': odds2,
                    'odds3': odds3,
                    'profit_percentage': profit_percentage,
                    'bet_amount1': bet1,
                    'bet_amount2': bet2,
                    'bet_amount3': bet3,
                    'total_investment': bet1 + bet2 + bet3,
                    'guaranteed_profit': (bet1 + bet2 + bet3) * (profit_percentage/100)
                }
        
        return None
    
    def find_arbitrage_opportunities(self, odds_data: List[Dict]) -> List[Dict]:
        """
        Encontra oportunidades de arbitragem entre diferentes casas de apostas
        
        Args:
            odds_data: Lista de dados de odds de diferentes casas
        
        Returns:
            Lista de oportunidades de arbitragem encontradas
        """
        opportunities = []
        
        # Agrupa odds por evento (mesmo jogo)
        events = self._group_odds_by_event(odds_data)
        
        for event_id, event_odds in events.items():
            if len(event_odds) < 2:
                continue  # Precisa de pelo menos 2 casas para arbitragem
            
            # Testa todas as combinações de casas para o mesmo evento
            for house1, house2 in combinations(event_odds.keys(), 2):
                odds1_data = event_odds[house1]
                odds2_data = event_odds[house2]
                
                # Testa arbitragem 2-way (casa 1 vs casa 2)
                arbitrage = self.calculate_arbitrage(
                    odds1_data['home_odds'], 
                    odds2_data['away_odds']
                )
                
                if arbitrage:
                    opportunity = self._create_opportunity_dict(
                        event_id, odds1_data, odds2_data, arbitrage, 'home_vs_away'
                    )
                    opportunities.append(opportunity)
                
                # Testa outras combinações
                arbitrage = self.calculate_arbitrage(
                    odds1_data['away_odds'], 
                    odds2_data['home_odds']
                )
                
                if arbitrage:
                    opportunity = self._create_opportunity_dict(
                        event_id, odds1_data, odds2_data, arbitrage, 'away_vs_home'
                    )
                    opportunities.append(opportunity)
                
                # Testa arbitragem 3-way se ambas as casas têm odds de empate
                if 'draw_odds' in odds1_data and 'draw_odds' in odds2_data:
                    arbitrage = self.calculate_arbitrage(
                        odds1_data['home_odds'],
                        odds1_data['draw_odds'], 
                        odds2_data['away_odds']
                    )
                    
                    if arbitrage:
                        opportunity = self._create_opportunity_dict(
                            event_id, odds1_data, odds2_data, arbitrage, '3way'
                        )
                        opportunities.append(opportunity)
        
        # Ordena por lucro decrescente
        opportunities.sort(key=lambda x: x['profit_percentage'], reverse=True)
        
        return opportunities
    
    def _group_odds_by_event(self, odds_data: List[Dict]) -> Dict:
        """Agrupa odds por evento (mesmo jogo e esporte)"""
        events = {}
        
        for odds in odds_data:
            # Cria ID único para o evento baseado no esporte e nos times
            sport = odds.get('sport', 'futebol')
            event_id = f"{sport}_{odds['home_team']}_vs_{odds['away_team']}"
            
            if event_id not in events:
                events[event_id] = {}
            
            events[event_id][odds['house']] = odds
        
        return events
    
    def _create_opportunity_dict(self, event_id: str, odds1_data: Dict, 
                                odds2_data: Dict, arbitrage: Dict, bet_type: str) -> Dict:
        """Cria dicionário com dados da oportunidade de arbitragem"""
        return {
            'event_id': event_id,
            'event_name': f"{odds1_data['home_team']} vs {odds1_data['away_team']}",
            'sport': odds1_data.get('sport', 'futebol'),
            'home_team': odds1_data['home_team'],
            'away_team': odds1_data['away_team'],
            'house1': odds1_data['house'],
            'house2': odds2_data['house'],
            'bet_type': bet_type,
            'odds1': arbitrage['odds1'],
            'odds2': arbitrage['odds2'],
            'odds3': arbitrage.get('odds3'),
            'profit_percentage': arbitrage['profit_percentage'],
            'bet_amount1': arbitrage['bet_amount1'],
            'bet_amount2': arbitrage['bet_amount2'],
            'bet_amount3': arbitrage.get('bet_amount3', 0),
            'total_investment': arbitrage['total_investment'],
            'guaranteed_profit': arbitrage['guaranteed_profit'],
            'timestamp': odds1_data['timestamp']
        }
    
    def validate_opportunity(self, opportunity: Dict, current_balance: float) -> bool:
        """
        Valida se uma oportunidade é viável com o saldo atual
        
        Args:
            opportunity: Dados da oportunidade
            current_balance: Saldo atual da conta
        
        Returns:
            True se a oportunidade é viável
        """
        # Verifica se tem saldo suficiente
        if opportunity['total_investment'] > current_balance:
            return False
        
        # Verifica se o lucro é significativo
        if opportunity['profit_percentage'] < self.min_profit * 100:
            return False
        
        # Verifica se não excede limite máximo de aposta
        max_bet = current_balance * config.MAX_BET_PERCENTAGE
        if opportunity['bet_amount1'] > max_bet or opportunity['bet_amount2'] > max_bet:
            return False
        
        return True
    
    def calculate_optimal_bet_sizes(self, opportunity: Dict, available_balance: float) -> Dict:
        """
        Calcula tamanhos ótimos de aposta baseado no saldo disponível
        
        Args:
            opportunity: Dados da oportunidade
            available_balance: Saldo disponível
        
        Returns:
            Dados da oportunidade com tamanhos de aposta ajustados
        """
        # Escala a oportunidade para o saldo disponível
        scale_factor = available_balance / opportunity['total_investment']
        
        # Aplica critério de Kelly conservador (máximo 1% da banca)
        max_investment = available_balance * config.MAX_BET_PERCENTAGE
        if opportunity['total_investment'] * scale_factor > max_investment:
            scale_factor = max_investment / opportunity['total_investment']
        
        # Ajusta os valores
        opportunity['bet_amount1'] *= scale_factor
        opportunity['bet_amount2'] *= scale_factor
        if opportunity.get('bet_amount3'):
            opportunity['bet_amount3'] *= scale_factor
        
        opportunity['total_investment'] *= scale_factor
        opportunity['guaranteed_profit'] *= scale_factor
        
        return opportunity
