"""
Scraper Otimizado - Baseado na estrutura real dos dados da Betano
"""
import time
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from playwright.sync_api import sync_playwright, BrowserContext, Page
from arbitrage_detector import ArbitrageDetector
from database import DatabaseManager
from risk_manager import RiskManager
import config

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('optimized_network_scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class OptimizedNetworkScraper:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.db = DatabaseManager()
        self.risk_manager = RiskManager(self.db)
        self.arbitrage_detector = ArbitrageDetector()
        
        # Estatísticas
        self.total_scans = 0
        self.total_opportunities = 0
        self.total_viable_opportunities = 0
        self.start_time = datetime.now()
        
        # Dados coletados
        self.betano_events = []
        self.bet365_events = []
        
        # URLs dos endpoints identificados
        self.betano_endpoints = [
            'https://www.betano.bet.br/danae-webapi/api/live/overview/latest?includeVirtuals=true',
            'https://www.betano.bet.br/danae-webapi/api/live/overview/252530000089012?isInit=false&includeVirtuals=true'
        ]
        
        self.bet365_urls = {
            'futebol': 'https://www.bet365.bet.br/#/IP/B1',
            'tennis': 'https://www.bet365.bet.br/#/IP/B13',
            'basquete': 'https://www.bet365.bet.br/#/IP/B18'
        }
    
    def setup_browser(self):
        """Configura o browser com perfil persistente"""
        try:
            print("Configurando Playwright...")
            self.playwright = sync_playwright().start()
            
            # Usa perfil persistente para manter logins
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir="profiles/betano",
                headless=False,
                channel="chrome",
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            
            print("✅ Browser configurado com perfil persistente!")
            
        except Exception as e:
            print(f"❌ Erro ao configurar browser: {e}")
            raise
    
    def setup_network_interception(self, page: Page, source: str):
        """Configura interceptação de rede para uma página"""
        def on_response(response):
            try:
                url = response.url
                
                # Intercepta respostas específicas da Betano
                if source == 'betano':
                    if any(endpoint in url for endpoint in [
                        'danae-webapi/api/live/overview',
                        'api/liveevent',
                        'api/statsstream'
                    ]):
                        self.process_betano_response(response)
                
                # Intercepta respostas da Bet365
                elif source == 'bet365':
                    if any(pattern in url for pattern in [
                        'bet365', 'odds', 'events', 'markets', 'live',
                        'api', 'data', 'feed', 'stream'
                    ]):
                        self.process_bet365_response(response)
                        
            except Exception as e:
                logging.error(f"Erro ao processar resposta: {e}")
        
        page.on("response", on_response)
    
    def process_betano_response(self, response):
        """Processa resposta da Betano"""
        try:
            if response.status == 200:
                content_type = response.headers.get('content-type', '')
                if 'application/json' in content_type:
                    data = response.json()
                    
                    # Processa dados estruturados
                    events = self.extract_betano_events(data)
                    self.betano_events.extend(events)
                    
                    if events:
                        print(f"📊 Betano: {len(events)} eventos processados")
                        
        except Exception as e:
            logging.error(f"Erro ao processar resposta Betano: {e}")
    
    def process_bet365_response(self, response):
        """Processa resposta da Bet365"""
        try:
            if response.status == 200:
                content_type = response.headers.get('content-type', '')
                if 'application/json' in content_type:
                    data = response.json()
                    
                    # Processa dados estruturados
                    events = self.extract_bet365_events(data)
                    self.bet365_events.extend(events)
                    
                    if events:
                        print(f"📊 Bet365: {len(events)} eventos processados")
                        
        except Exception as e:
            logging.error(f"Erro ao processar resposta Bet365: {e}")
    
    def extract_betano_events(self, data: Dict) -> List[Dict]:
        """Extrai eventos da resposta da Betano baseado na estrutura real"""
        events = []
        
        try:
            # Estrutura real da Betano: data.sports.byId e data.events.byId
            if 'sports' in data and 'events' in data:
                sports_data = data['sports']
                events_data = data['events']
                
                # Processa eventos
                if 'byId' in events_data:
                    for event_id, event in events_data['byId'].items():
                        try:
                            parsed_event = self.parse_betano_event(event, sports_data)
                            if parsed_event:
                                events.append(parsed_event)
                        except Exception as e:
                            continue
                
                # Processa zonas (competições)
                if 'zones' in data and 'byId' in data['zones']:
                    for zone_id, zone in data['zones']['byId'].items():
                        if 'events' in zone:
                            for event_id in zone['events']:
                                if event_id in events_data.get('byId', {}):
                                    try:
                                        event = events_data['byId'][event_id]
                                        parsed_event = self.parse_betano_event(event, sports_data)
                                        if parsed_event:
                                            events.append(parsed_event)
                                    except Exception as e:
                                        continue
            
            # Estrutura alternativa: lista direta de eventos
            elif isinstance(data, list):
                for event in data:
                    if isinstance(event, dict):
                        parsed_event = self.parse_betano_event(event, {})
                        if parsed_event:
                            events.append(parsed_event)
                            
        except Exception as e:
            logging.error(f"Erro ao extrair eventos Betano: {e}")
        
        return events
    
    def extract_bet365_events(self, data: Dict) -> List[Dict]:
        """Extrai eventos da resposta da Bet365"""
        events = []
        
        try:
            # Estrutura típica da Bet365
            if isinstance(data, dict):
                # Procura por eventos em diferentes estruturas possíveis
                event_lists = []
                
                if 'events' in data:
                    event_lists.append(data['events'])
                if 'data' in data and isinstance(data['data'], dict) and 'events' in data['data']:
                    event_lists.append(data['data']['events'])
                if 'live_events' in data:
                    event_lists.append(data['live_events'])
                if 'results' in data:
                    event_lists.append(data['results'])
                
                for event_list in event_lists:
                    if isinstance(event_list, list):
                        for event in event_list:
                            if isinstance(event, dict):
                                parsed_event = self.parse_bet365_event(event)
                                if parsed_event:
                                    events.append(parsed_event)
            
            elif isinstance(data, list):
                for event in data:
                    if isinstance(event, dict):
                        parsed_event = self.parse_bet365_event(event)
                        if parsed_event:
                            events.append(parsed_event)
                            
        except Exception as e:
            logging.error(f"Erro ao extrair eventos Bet365: {e}")
        
        return events
    
    def parse_betano_event(self, event: Dict, sports_data: Dict) -> Optional[Dict]:
        """Converte evento da Betano para formato canônico baseado na estrutura real"""
        try:
            # Extrai dados básicos do evento
            event_id = event.get('id', '')
            sport_id = event.get('sportId', '')
            zone_id = event.get('zoneId', '')
            
            # Determina o esporte
            sport = 'futebol'  # Default
            if 'byId' in sports_data:
                for sport_key, sport_info in sports_data['byId'].items():
                    if sport_info.get('sportId') == sport_id:
                        sport_name = sport_info.get('name', '').lower()
                        if 'tenis' in sport_name:
                            sport = 'tennis'
                        elif 'basquete' in sport_name:
                            sport = 'basquete'
                        elif 'volei' in sport_name:
                            sport = 'volei'
                        elif 'handebol' in sport_name:
                            sport = 'handebol'
                        elif 'esports' in sport_name:
                            sport = 'esports'
                        else:
                            sport = 'futebol'
                        break
            
            # Extrai times
            home_team = event.get('homeTeam', {}).get('name', '')
            away_team = event.get('awayTeam', {}).get('name', '')
            
            # Extrai odds do mercado 1X2
            markets = event.get('markets', [])
            odds_1x2 = None
            
            for market in markets:
                if market.get('name') in ['1X2', '1x2', 'Match Result', 'Resultado da Partida']:
                    outcomes = market.get('outcomes', [])
                    if len(outcomes) >= 3:
                        odds_1x2 = {
                            'home': outcomes[0].get('odds', 0),
                            'draw': outcomes[1].get('odds', 0),
                            'away': outcomes[2].get('odds', 0)
                        }
                    break
            
            # Se não encontrou mercado 1X2, tenta extrair de outras estruturas
            if not odds_1x2:
                odds_1x2 = self.extract_odds_from_betano_event(event)
            
            if odds_1x2 and all(odds_1x2.values()) and home_team and away_team:
                return {
                    'source': 'betano',
                    'event_key': f"{self.normalize_team_name(home_team)}_{self.normalize_team_name(away_team)}_{event_id}",
                    'sport': sport,
                    'league': event.get('zoneName', ''),
                    'market': '1X2',
                    'outcomes': odds_1x2,
                    'timestamp': int(time.time()),
                    'inplay': True,
                    'home_team': home_team,
                    'away_team': away_team,
                    'event_id': event_id,
                    'sport_id': sport_id,
                    'zone_id': zone_id
                }
                
        except Exception as e:
            logging.error(f"Erro ao parsear evento Betano: {e}")
        
        return None
    
    def parse_bet365_event(self, event: Dict) -> Optional[Dict]:
        """Converte evento da Bet365 para formato canônico"""
        try:
            # Extrai dados básicos do evento
            event_id = event.get('id', event.get('event_id', ''))
            sport = event.get('sport', event.get('sport_name', 'futebol'))
            league = event.get('league', event.get('competition', ''))
            
            # Extrai times
            home_team = event.get('home_team', event.get('home', ''))
            away_team = event.get('away_team', event.get('away', ''))
            
            # Extrai odds do mercado 1X2
            markets = event.get('markets', [])
            odds_1x2 = None
            
            for market in markets:
                if market.get('name') in ['1X2', '1x2', 'Match Result', 'Resultado da Partida']:
                    outcomes = market.get('outcomes', [])
                    if len(outcomes) >= 3:
                        odds_1x2 = {
                            'home': outcomes[0].get('odds', 0),
                            'draw': outcomes[1].get('odds', 0),
                            'away': outcomes[2].get('odds', 0)
                        }
                    break
            
            # Se não encontrou mercado 1X2, tenta extrair de outras estruturas
            if not odds_1x2:
                odds_1x2 = self.extract_odds_from_event(event)
            
            if odds_1x2 and all(odds_1x2.values()) and home_team and away_team:
                return {
                    'source': 'bet365',
                    'event_key': f"{self.normalize_team_name(home_team)}_{self.normalize_team_name(away_team)}_{event_id}",
                    'sport': self.normalize_sport(sport),
                    'league': league,
                    'market': '1X2',
                    'outcomes': odds_1x2,
                    'timestamp': int(time.time()),
                    'inplay': True,
                    'home_team': home_team,
                    'away_team': away_team,
                    'event_id': event_id
                }
                
        except Exception as e:
            logging.error(f"Erro ao parsear evento Bet365: {e}")
        
        return None
    
    def extract_odds_from_betano_event(self, event: Dict) -> Optional[Dict]:
        """Extrai odds de diferentes estruturas de evento da Betano"""
        try:
            # Tenta diferentes estruturas possíveis
            odds_structures = [
                event.get('odds', {}),
                event.get('prices', {}),
                event.get('outcomes', {}),
                event.get('selections', {})
            ]
            
            for odds_struct in odds_structures:
                if isinstance(odds_struct, dict):
                    # Procura por odds 1X2
                    if 'home' in odds_struct and 'draw' in odds_struct and 'away' in odds_struct:
                        return {
                            'home': float(odds_struct['home']),
                            'draw': float(odds_struct['draw']),
                            'away': float(odds_struct['away'])
                        }
                    
                    # Procura por odds 1, X, 2
                    if '1' in odds_struct and 'X' in odds_struct and '2' in odds_struct:
                        return {
                            'home': float(odds_struct['1']),
                            'draw': float(odds_struct['X']),
                            'away': float(odds_struct['2'])
                        }
            
            # Se não encontrou, tenta extrair de listas
            if 'outcomes' in event and isinstance(event['outcomes'], list):
                outcomes = event['outcomes']
                if len(outcomes) >= 3:
                    return {
                        'home': float(outcomes[0].get('odds', 0)),
                        'draw': float(outcomes[1].get('odds', 0)),
                        'away': float(outcomes[2].get('odds', 0))
                    }
                    
        except Exception as e:
            logging.error(f"Erro ao extrair odds Betano: {e}")
        
        return None
    
    def extract_odds_from_event(self, event: Dict) -> Optional[Dict]:
        """Extrai odds de diferentes estruturas de evento"""
        try:
            # Tenta diferentes estruturas possíveis
            odds_structures = [
                event.get('odds', {}),
                event.get('prices', {}),
                event.get('outcomes', {}),
                event.get('selections', {})
            ]
            
            for odds_struct in odds_structures:
                if isinstance(odds_struct, dict):
                    # Procura por odds 1X2
                    if 'home' in odds_struct and 'draw' in odds_struct and 'away' in odds_struct:
                        return {
                            'home': float(odds_struct['home']),
                            'draw': float(odds_struct['draw']),
                            'away': float(odds_struct['away'])
                        }
                    
                    # Procura por odds 1, X, 2
                    if '1' in odds_struct and 'X' in odds_struct and '2' in odds_struct:
                        return {
                            'home': float(odds_struct['1']),
                            'draw': float(odds_struct['X']),
                            'away': float(odds_struct['2'])
                        }
            
            # Se não encontrou, tenta extrair de listas
            if 'outcomes' in event and isinstance(event['outcomes'], list):
                outcomes = event['outcomes']
                if len(outcomes) >= 3:
                    return {
                        'home': float(outcomes[0].get('odds', 0)),
                        'draw': float(outcomes[1].get('odds', 0)),
                        'away': float(outcomes[2].get('odds', 0))
                    }
                    
        except Exception as e:
            logging.error(f"Erro ao extrair odds: {e}")
        
        return None
    
    def normalize_team_name(self, team_name: str) -> str:
        """Normaliza nome do time para matching"""
        if not team_name:
            return ""
        
        # Remove acentos, espaços extras, siglas comuns
        normalized = team_name.lower()
        normalized = re.sub(r'[àáâãäå]', 'a', normalized)
        normalized = re.sub(r'[èéêë]', 'e', normalized)
        normalized = re.sub(r'[ìíîï]', 'i', normalized)
        normalized = re.sub(r'[òóôõö]', 'o', normalized)
        normalized = re.sub(r'[ùúûü]', 'u', normalized)
        normalized = re.sub(r'[ç]', 'c', normalized)
        normalized = re.sub(r'[ñ]', 'n', normalized)
        
        # Remove siglas comuns
        normalized = re.sub(r'\b(fc|cf|sc|ac|bc|ec|rc|sp|fc|united|city|town|rovers|athletic|sporting|real|atletico|atletico)\b', '', normalized)
        normalized = re.sub(r'\b(u19|u21|u23|b|ii|2|reserves|youth)\b', '', normalized)
        
        # Remove espaços extras e caracteres especiais
        normalized = re.sub(r'[^\w\s]', '', normalized)
        normalized = re.sub(r'\s+', '_', normalized.strip())
        
        return normalized
    
    def normalize_sport(self, sport: str) -> str:
        """Normaliza nome do esporte"""
        if not sport:
            return 'futebol'
        
        sport_lower = sport.lower()
        
        if any(word in sport_lower for word in ['football', 'soccer', 'futebol']):
            return 'futebol'
        elif any(word in sport_lower for word in ['tennis', 'tenis']):
            return 'tennis'
        elif any(word in sport_lower for word in ['basketball', 'basquete']):
            return 'basquete'
        elif any(word in sport_lower for word in ['volleyball', 'volei']):
            return 'volei'
        elif any(word in sport_lower for word in ['handball', 'handebol']):
            return 'handebol'
        else:
            return 'futebol'  # Default
    
    def collect_betano_data(self):
        """Coleta dados da Betano"""
        try:
            print("🏠 Coletando dados da Betano...")
            
            page = self.context.new_page()
            self.setup_network_interception(page, 'betano')
            
            page.goto('https://www.betano.bet.br/live')
            page.wait_for_timeout(15000)  # Aguarda 15 segundos para capturar dados
            
            page.close()
            
        except Exception as e:
            print(f"❌ Erro ao coletar dados da Betano: {e}")
    
    def collect_bet365_data(self):
        """Coleta dados da Bet365"""
        try:
            print("🏠 Coletando dados da Bet365...")
            
            for sport, url in self.bet365_urls.items():
                try:
                    print(f"  📊 {sport.upper()}...")
                    
                    page = self.context.new_page()
                    self.setup_network_interception(page, 'bet365')
                    
                    page.goto(url)
                    page.wait_for_timeout(10000)  # Aguarda 10 segundos para capturar dados
                    
                    page.close()
                    
                except Exception as e:
                    print(f"    ❌ Erro em {sport}: {e}")
                    continue
                    
        except Exception as e:
            print(f"❌ Erro ao coletar dados da Bet365: {e}")
    
    def collect_all_data(self):
        """Coleta dados de todas as casas"""
        print("🔥 COLETANDO DADOS VIA INTERCEPTAÇÃO DE REDE...")
        print("=" * 60)
        
        # Limpa dados anteriores
        self.betano_events = []
        self.bet365_events = []
        
        # Coleta dados da Betano
        self.collect_betano_data()
        
        time.sleep(3)
        
        # Coleta dados da Bet365
        self.collect_bet365_data()
        
        print(f"\n📊 RESUMO DA COLETA:")
        print(f"   Betano: {len(self.betano_events)} eventos")
        print(f"   Bet365: {len(self.bet365_events)} eventos")
        print(f"   Total: {len(self.betano_events) + len(self.bet365_events)} eventos")
    
    def scan_for_opportunities(self):
        """Executa varredura completa"""
        self.total_scans += 1
        
        print(f"\n🔍 VARREDURA #{self.total_scans} - {datetime.now().strftime('%H:%M:%S')}")
        print("🎯 Foco: Dados reais via interceptação de rede")
        
        # Coleta dados
        self.collect_all_data()
        
        if not self.betano_events and not self.bet365_events:
            print("❌ Nenhum evento coletado")
            return
        
        # Converte para formato do detector de arbitragem
        all_odds = []
        
        for event in self.betano_events:
            all_odds.append({
                'house': 'betano',
                'sport': event['sport'],
                'home_team': event['home_team'],
                'away_team': event['away_team'],
                'home_odds': event['outcomes']['home'],
                'draw_odds': event['outcomes']['draw'],
                'away_odds': event['outcomes']['away'],
                'timestamp': event['timestamp'],
                'event_key': event['event_key']
            })
        
        for event in self.bet365_events:
            all_odds.append({
                'house': 'bet365',
                'sport': event['sport'],
                'home_team': event['home_team'],
                'away_team': event['away_team'],
                'home_odds': event['outcomes']['home'],
                'draw_odds': event['outcomes']['draw'],
                'away_odds': event['outcomes']['away'],
                'timestamp': event['timestamp'],
                'event_key': event['event_key']
            })
        
        print(f"📈 Total: {len(all_odds)} odds coletadas")
        
        # Agrupa por esporte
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
        print("MONITOR OTIMIZADO 24/7 - DADOS REAIS VIA XHR")
        print("=" * 60)
        print(f"💰 Capital: R$ 50 em cada conta")
        print(f"🎯 Meta: Encontrar oportunidades de arbitragem")
        print(f"🏆 Fonte: Dados reais via interceptação de rede")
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
    
    def close(self):
        """Fecha o browser"""
        if self.context:
            self.context.close()
        if self.playwright:
            self.playwright.stop()

def main():
    """Menu principal"""
    print("=" * 60)
    print("SCRAPER OTIMIZADO - DADOS REAIS VIA INTERCEPTAÇÃO XHR")
    print("=" * 60)
    
    scraper = None
    
    try:
        scraper = OptimizedNetworkScraper()
        scraper.setup_browser()
        
        while True:
            print("\n📋 OPÇÕES:")
            print("1. Varredura única")
            print("2. Monitoramento contínuo (24h)")
            print("3. Monitoramento contínuo (8h)")
            print("4. Ver estatísticas")
            print("5. Sair")
            
            choice = input("\nEscolha uma opção (1-5): ").strip()
            
            if choice == "1":
                scraper.scan_for_opportunities()
                scraper.show_statistics()
                
            elif choice == "2":
                scraper.run_continuous_monitoring(24)
                
            elif choice == "3":
                scraper.run_continuous_monitoring(8)
                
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
                
    except Exception as e:
        print(f"❌ Erro: {e}")
    finally:
        if scraper:
            scraper.close()

if __name__ == "__main__":
    main()
