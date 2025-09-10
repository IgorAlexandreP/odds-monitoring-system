"""
Sistema de Banco de Dados para o Sistema de Apostas
"""
import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Optional
import config

class DatabaseManager:
    def __init__(self, db_path: str = config.DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializa o banco de dados com as tabelas necessárias"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Tabela de oportunidades de arbitragem
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS arbitrage_opportunities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL,
                    event_name TEXT NOT NULL,
                    home_team TEXT NOT NULL,
                    away_team TEXT NOT NULL,
                    house1 TEXT NOT NULL,
                    house2 TEXT NOT NULL,
                    odds1 REAL NOT NULL,
                    odds2 REAL NOT NULL,
                    profit_percentage REAL NOT NULL,
                    bet_amount1 REAL NOT NULL,
                    bet_amount2 REAL NOT NULL,
                    total_investment REAL NOT NULL,
                    guaranteed_profit REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'available'
                )
            ''')
            
            # Tabela de apostas executadas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS executed_bets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    arbitrage_id INTEGER,
                    house TEXT NOT NULL,
                    bet_type TEXT NOT NULL,
                    amount REAL NOT NULL,
                    odds REAL NOT NULL,
                    potential_return REAL NOT NULL,
                    status TEXT DEFAULT 'pending',
                    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    result TEXT,
                    actual_return REAL,
                    FOREIGN KEY (arbitrage_id) REFERENCES arbitrage_opportunities (id)
                )
            ''')
            
            # Tabela de histórico de banca
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bank_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    initial_balance REAL NOT NULL,
                    final_balance REAL NOT NULL,
                    daily_profit REAL NOT NULL,
                    daily_profit_percentage REAL NOT NULL,
                    total_bets INTEGER NOT NULL,
                    winning_bets INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabela de configurações do sistema
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Inserir configurações iniciais
            cursor.execute('''
                INSERT OR IGNORE INTO system_settings (key, value) VALUES 
                ('current_balance', '200.0'),
                ('total_profit', '0.0'),
                ('total_bets', '0'),
                ('winning_bets', '0')
            ''')
            
            conn.commit()
    
    def save_arbitrage_opportunity(self, opportunity: Dict) -> int:
        """Salva uma oportunidade de arbitragem"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO arbitrage_opportunities 
                (event_id, event_name, home_team, away_team, house1, house2, 
                 odds1, odds2, profit_percentage, bet_amount1, bet_amount2, 
                 total_investment, guaranteed_profit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                opportunity['event_id'],
                opportunity['event_name'],
                opportunity['home_team'],
                opportunity['away_team'],
                opportunity['house1'],
                opportunity['house2'],
                opportunity['odds1'],
                opportunity['odds2'],
                opportunity['profit_percentage'],
                opportunity['bet_amount1'],
                opportunity['bet_amount2'],
                opportunity['total_investment'],
                opportunity['guaranteed_profit']
            ))
            return cursor.lastrowid
    
    def get_available_opportunities(self) -> List[Dict]:
        """Retorna oportunidades de arbitragem disponíveis"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM arbitrage_opportunities 
                WHERE status = 'available' 
                ORDER BY profit_percentage DESC
            ''')
            return [dict(row) for row in cursor.fetchall()]
    
    def update_opportunity_status(self, opportunity_id: int, status: str):
        """Atualiza o status de uma oportunidade"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE arbitrage_opportunities 
                SET status = ? 
                WHERE id = ?
            ''', (status, opportunity_id))
    
    def save_executed_bet(self, bet_data: Dict) -> int:
        """Salva uma aposta executada"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO executed_bets 
                (arbitrage_id, house, bet_type, amount, odds, potential_return, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                bet_data.get('arbitrage_id'),
                bet_data['house'],
                bet_data['bet_type'],
                bet_data['amount'],
                bet_data['odds'],
                bet_data['potential_return'],
                bet_data['status']
            ))
            return cursor.lastrowid
    
    def update_bet_result(self, bet_id: int, result: str, actual_return: float):
        """Atualiza o resultado de uma aposta"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE executed_bets 
                SET result = ?, actual_return = ?
                WHERE id = ?
            ''', (result, actual_return, bet_id))
    
    def get_current_balance(self) -> float:
        """Retorna o saldo atual"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT value FROM system_settings WHERE key = ?', ('current_balance',))
            result = cursor.fetchone()
            return float(result[0]) if result else config.INITIAL_CAPITAL
    
    def update_balance(self, new_balance: float):
        """Atualiza o saldo atual"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE system_settings 
                SET value = ?, updated_at = CURRENT_TIMESTAMP
                WHERE key = ?
            ''', (str(new_balance), 'current_balance'))
    
    def save_daily_summary(self, summary: Dict):
        """Salva resumo diário"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO bank_history 
                (date, initial_balance, final_balance, daily_profit, 
                 daily_profit_percentage, total_bets, winning_bets)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                summary['date'],
                summary['initial_balance'],
                summary['final_balance'],
                summary['daily_profit'],
                summary['daily_profit_percentage'],
                summary['total_bets'],
                summary['winning_bets']
            ))
    
    def get_performance_stats(self, days: int = 30) -> Dict:
        """Retorna estatísticas de performance"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as total_days,
                    SUM(daily_profit) as total_profit,
                    AVG(daily_profit_percentage) as avg_daily_return,
                    SUM(total_bets) as total_bets,
                    SUM(winning_bets) as total_wins,
                    COUNT(CASE WHEN daily_profit > 0 THEN 1 END) as winning_days
                FROM bank_history 
                WHERE date >= date('now', '-{} days')
            '''.format(days))
            
            result = cursor.fetchone()
            return dict(result) if result else {}
