"""
Sistema de Gestão de Risco para Apostas Automatizadas
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from database import DatabaseManager
import config

class RiskManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.daily_loss_limit = config.DAILY_STOP_LOSS
        self.max_bet_percentage = config.MAX_BET_PERCENTAGE
        self.monthly_target = config.MONTHLY_TARGET
        
        # Controle de perdas diárias
        self.daily_losses = 0.0
        self.daily_bets = 0
        self.last_reset_date = datetime.now().date()
        
        # Histórico de performance
        self.consecutive_losses = 0
        self.max_consecutive_losses = 3
        
    def can_place_bet(self, bet_amount: float, opportunity: Dict) -> tuple[bool, str]:
        """
        Verifica se é seguro fazer uma aposta
        
        Args:
            bet_amount: Valor da aposta
            opportunity: Dados da oportunidade de arbitragem
        
        Returns:
            Tuple (pode_apostar, motivo)
        """
        current_balance = self.db.get_current_balance()
        
        # Verifica se é um novo dia (reset de perdas diárias)
        self._check_daily_reset()
        
        # 1. Verifica saldo suficiente
        if bet_amount > current_balance:
            return False, "Saldo insuficiente"
        
        # 2. Verifica limite de aposta (máximo 1% da banca)
        max_bet = current_balance * self.max_bet_percentage
        if bet_amount > max_bet:
            return False, f"Aposta excede limite de {self.max_bet_percentage*100}% da banca"
        
        # 3. Verifica stop loss diário
        if self.daily_losses >= current_balance * self.daily_loss_limit:
            return False, f"Stop loss diário atingido ({self.daily_loss_limit*100}%)"
        
        # 4. Verifica perdas consecutivas
        if self.consecutive_losses >= self.max_consecutive_losses:
            return False, f"Muitas perdas consecutivas ({self.consecutive_losses})"
        
        # 5. Verifica se é arbitragem (prioridade)
        if opportunity.get('type') == 'arbitrage':
            return True, "Arbitragem aprovada"
        
        # 6. Verifica valor mínimo para value betting
        if opportunity.get('value', 0) < config.MIN_VALUE_BET:
            return False, f"Valor insuficiente para value bet (mínimo {config.MIN_VALUE_BET*100}%)"
        
        # 7. Verifica odds dentro do range
        odds = opportunity.get('odds', 0)
        if odds < config.MIN_ODDS or odds > config.MAX_ODDS:
            return False, f"Odds fora do range permitido ({config.MIN_ODDS}-{config.MAX_ODDS})"
        
        return True, "Aposta aprovada"
    
    def calculate_bet_size(self, opportunity: Dict, current_balance: float) -> float:
        """
        Calcula o tamanho ideal da aposta usando critério de Kelly conservador
        
        Args:
            opportunity: Dados da oportunidade
            current_balance: Saldo atual
        
        Returns:
            Tamanho ideal da aposta
        """
        if opportunity.get('type') == 'arbitrage':
            # Para arbitragem, usa o valor calculado (lucro garantido)
            return opportunity.get('bet_amount1', 0)
        
        # Para value betting, usa critério de Kelly
        value = opportunity.get('value', 0)
        odds = opportunity.get('odds', 0)
        
        if value <= 0 or odds <= 1:
            return 0
        
        # Fórmula de Kelly: f = (bp - q) / b
        # Onde: b = odds - 1, p = probabilidade de ganhar, q = 1 - p
        probability = 1 / odds
        kelly_fraction = (odds * probability - 1) / (odds - 1)
        
        # Aplica fator de segurança (Kelly conservador)
        kelly_fraction *= 0.25  # Usa apenas 25% do Kelly
        
        # Calcula tamanho da aposta
        bet_size = current_balance * kelly_fraction
        
        # Limita ao máximo permitido
        max_bet = current_balance * self.max_bet_percentage
        bet_size = min(bet_size, max_bet)
        
        # Limita ao mínimo de R$ 1
        bet_size = max(bet_size, 1.0)
        
        return bet_size
    
    def record_bet_result(self, bet_id: int, result: str, actual_return: float):
        """
        Registra o resultado de uma aposta
        
        Args:
            bet_id: ID da aposta
            result: Resultado ('win', 'loss', 'void')
            actual_return: Retorno real da aposta
        """
        # Atualiza resultado no banco
        self.db.update_bet_result(bet_id, result, actual_return)
        
        # Atualiza controles internos
        if result == 'loss':
            self.daily_losses += abs(actual_return)
            self.consecutive_losses += 1
        elif result == 'win':
            self.consecutive_losses = 0  # Reset perdas consecutivas
        
        self.daily_bets += 1
        
        # Atualiza saldo
        current_balance = self.db.get_current_balance()
        new_balance = current_balance + actual_return
        self.db.update_balance(new_balance)
        
        logging.info(f"Resultado da aposta {bet_id}: {result}, Retorno: R$ {actual_return:.2f}")
    
    def get_daily_summary(self) -> Dict:
        """
        Retorna resumo do dia atual
        
        Returns:
            Dicionário com estatísticas do dia
        """
        current_balance = self.db.get_current_balance()
        initial_balance = current_balance + self.daily_losses  # Aproximação
        
        daily_profit = -self.daily_losses
        daily_profit_percentage = (daily_profit / initial_balance * 100) if initial_balance > 0 else 0
        
        return {
            'date': datetime.now().date(),
            'initial_balance': initial_balance,
            'current_balance': current_balance,
            'daily_profit': daily_profit,
            'daily_profit_percentage': daily_profit_percentage,
            'total_bets': self.daily_bets,
            'winning_bets': self.daily_bets - self.consecutive_losses,
            'consecutive_losses': self.consecutive_losses,
            'daily_losses': self.daily_losses
        }
    
    def should_stop_trading(self) -> tuple[bool, str]:
        """
        Verifica se deve parar de negociar
        
        Returns:
            Tuple (deve_parar, motivo)
        """
        current_balance = self.db.get_current_balance()
        
        # Verifica stop loss diário
        if self.daily_losses >= current_balance * self.daily_loss_limit:
            return True, f"Stop loss diário atingido: R$ {self.daily_losses:.2f}"
        
        # Verifica perdas consecutivas
        if self.consecutive_losses >= self.max_consecutive_losses:
            return True, f"Muitas perdas consecutivas: {self.consecutive_losses}"
        
        # Verifica se atingiu meta mensal
        monthly_stats = self.db.get_performance_stats(30)
        if monthly_stats.get('total_profit', 0) >= current_balance * self.monthly_target:
            return True, "Meta mensal atingida"
        
        return False, "Pode continuar negociando"
    
    def get_risk_metrics(self) -> Dict:
        """
        Retorna métricas de risco atuais
        
        Returns:
            Dicionário com métricas de risco
        """
        current_balance = self.db.get_current_balance()
        monthly_stats = self.db.get_performance_stats(30)
        
        total_profit = monthly_stats.get('total_profit', 0) or 0
        total_wins = monthly_stats.get('total_wins', 0) or 0
        total_bets = monthly_stats.get('total_bets', 0) or 0
        winning_days = monthly_stats.get('winning_days', 0) or 0
        total_days = monthly_stats.get('total_days', 0) or 0
        
        return {
            'current_balance': current_balance,
            'daily_losses': self.daily_losses,
            'daily_loss_percentage': (self.daily_losses / current_balance * 100) if current_balance > 0 else 0,
            'consecutive_losses': self.consecutive_losses,
            'max_bet_allowed': current_balance * self.max_bet_percentage,
            'monthly_profit': total_profit,
            'monthly_profit_percentage': (total_profit / current_balance * 100) if current_balance > 0 else 0,
            'win_rate': (total_wins / total_bets * 100) if total_bets > 0 else 0,
            'winning_days': winning_days,
            'total_days': total_days
        }
    
    def _check_daily_reset(self):
        """Verifica se é um novo dia e reseta contadores diários"""
        current_date = datetime.now().date()
        
        if current_date > self.last_reset_date:
            # Salva resumo do dia anterior
            if self.daily_bets > 0:
                daily_summary = self.get_daily_summary()
                self.db.save_daily_summary(daily_summary)
            
            # Reset contadores
            self.daily_losses = 0.0
            self.daily_bets = 0
            self.last_reset_date = current_date
            
            logging.info(f"Reset diário - Novo dia: {current_date}")
    
    def emergency_stop(self, reason: str):
        """
        Para todas as operações em caso de emergência
        
        Args:
            reason: Motivo da parada de emergência
        """
        logging.critical(f"PARADA DE EMERGÊNCIA: {reason}")
        
        # Salva estado atual
        daily_summary = self.get_daily_summary()
        self.db.save_daily_summary(daily_summary)
        
        # Reset contadores para forçar parada
        self.consecutive_losses = 999
        self.daily_losses = float('inf')
        
        # Notifica (se configurado)
        # TODO: Implementar notificação por Telegram
    
    def get_trading_recommendations(self) -> List[str]:
        """
        Retorna recomendações baseadas no estado atual
        
        Returns:
            Lista de recomendações
        """
        recommendations = []
        metrics = self.get_risk_metrics()
        
        # Verifica perdas consecutivas
        if self.consecutive_losses >= 2:
            recommendations.append("Reduzir tamanho das apostas - muitas perdas consecutivas")
        
        # Verifica perdas diárias
        if metrics['daily_loss_percentage'] > 1:
            recommendations.append("Atenção: perdas diárias acima de 1%")
        
        # Verifica win rate
        if metrics['win_rate'] < 50:
            recommendations.append("Win rate baixo - revisar estratégias")
        
        # Verifica meta mensal
        if metrics['monthly_profit_percentage'] >= self.monthly_target * 100:
            recommendations.append("Meta mensal atingida - considerar parada")
        
        # Verifica diversificação
        if metrics['total_days'] > 0 and metrics['winning_days'] / metrics['total_days'] < 0.7:
            recommendations.append("Baixa consistência - diversificar estratégias")
        
        return recommendations
