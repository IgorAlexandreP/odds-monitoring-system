"""
Configurações do Sistema de Apostas Automatizado
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Configurações de Banca
INITIAL_CAPITAL = 100.0  # R$ 50 em cada conta
MAX_BET_PERCENTAGE = 0.02  # 2% da banca por aposta (mais conservador com R$ 50)
DAILY_STOP_LOSS = 0.05     # 5% da banca por dia (R$ 2.50 máximo)
MONTHLY_TARGET = 0.20      # 20% de lucro mensal (R$ 20)

# Configurações de Arbitragem
MIN_ARBITRAGE_PROFIT = 0.02  # 2% de lucro mínimo
MAX_ARBITRAGE_PROFIT = 0.10  # 10% de lucro máximo

# Configurações de Value Betting
MIN_VALUE_BET = 0.05  # 5% de valor mínimo
MIN_ODDS = 1.50       # Odds mínimas para apostar
MAX_ODDS = 5.00       # Odds máximas para apostar

# Casas de Apostas (Web Scraping)
BETTING_HOUSES = {
    'bet365': {
        'url': 'https://www.bet365.com',
        'sports_urls': {
            'futebol': 'https://www.bet365.com/#/AC/B1/C1/D13/E1/F1/',
            'tennis': 'https://www.bet365.com/#/AC/B1/C1/D13/E2/F1/',
            'basquete': 'https://www.bet365.com/#/AC/B1/C1/D13/E3/F1/',
            'volei': 'https://www.bet365.com/#/AC/B1/C1/D13/E4/F1/',
            'handebol': 'https://www.bet365.com/#/AC/B1/C1/D13/E5/F1/'
        },
        'enabled': True  # Mantém ativa para arbitragem
    },
    'betano': {
        'url': 'https://br.betano.com',
        'sports_urls': {
            'futebol': 'https://br.betano.com/sport/futebol/',
            'tennis': 'https://br.betano.com/sport/tenis/',
            'basquete': 'https://br.betano.com/sport/basquete/',
            'volei': 'https://br.betano.com/sport/volei/',
            'handebol': 'https://br.betano.com/sport/handebol/'
        },
        'enabled': True  # Sua casa principal
    },
    'sportingbet': {
        'url': 'https://sports.sportingbet.com',
        'sports_urls': {
            'futebol': 'https://sports.sportingbet.com/pt-br/sports/futebol',
            'tennis': 'https://sports.sportingbet.com/pt-br/sports/tenis',
            'basquete': 'https://sports.sportingbet.com/pt-br/sports/basquete',
            'volei': 'https://sports.sportingbet.com/pt-br/sports/volei',
            'handebol': 'https://sports.sportingbet.com/pt-br/sports/handebol'
        },
        'enabled': False  # Desativa por enquanto
    }
}

# Esportes Configurados (por prioridade de arbitragem)
SPORTS_CONFIG = {
    'futebol': {
        'enabled': True,
        'priority': 1,  # Maior prioridade
        'markets': ['1x2', 'over_under', 'both_teams_score'],
        'min_odds': 1.50,
        'max_odds': 5.00
    },
    'tennis': {
        'enabled': True,
        'priority': 2,
        'markets': ['match_winner', 'set_betting', 'total_games'],
        'min_odds': 1.20,
        'max_odds': 8.00
    },
    'basquete': {
        'enabled': True,
        'priority': 3,
        'markets': ['moneyline', 'spread', 'total_points'],
        'min_odds': 1.30,
        'max_odds': 6.00
    },
    'volei': {
        'enabled': True,
        'priority': 4,
        'markets': ['match_winner', 'set_betting', 'total_sets'],
        'min_odds': 1.40,
        'max_odds': 4.50
    },
    'handebol': {
        'enabled': True,
        'priority': 5,
        'markets': ['match_winner', 'total_goals', 'handicap'],
        'min_odds': 1.50,
        'max_odds': 5.00
    }
}

# Configurações de Web Scraping
SCRAPING_DELAY = 2  # Delay entre requisições (segundos)
MAX_RETRIES = 3     # Máximo de tentativas por requisição
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
]

# Configurações de Notificação
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')

# Configurações de Banco de Dados
DATABASE_PATH = 'betting_system.db'

# Configurações de Log
LOG_LEVEL = 'INFO'
LOG_FILE = 'betting_system.log'
