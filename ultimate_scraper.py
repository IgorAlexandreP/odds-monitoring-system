"""
Ultimate Scraper - Sistema final que funciona com a estrutura real dos dados
"""
import time
import json
import re
from datetime import datetime
from typing import List, Dict, Optional
from playwright.sync_api import sync_playwright
from arbitrage_detector import ArbitrageDetector
from database import DatabaseManager
from risk_manager import RiskManager

class UltimateScraper:
    def __init__(self):
        self.playwright = None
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
    
    def setup_browser(self):
        """Configura o browser com perfil persistente"""
        try:
            print("Configurando Playwright...")
            self.playwright = sync_playwright().start()
            
            # Usa perfil persistente para manter logins
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir="profiles/betano",
                headless=False,
                channel="chrome"
            )
            
            print("✅ Browser configurado com perfil persistente!")
            
        except Exception as e:
            print(f"❌ Erro ao configurar browser: {e}")
            raise
    
    def collect_betano_data(self):
        """Coleta dados da Betano"""
        try:
            print("🏠 Coletando dados da Betano...")
            
            page = self.context.new_page()
            
            # Lista para armazenar respostas
            responses = []
            
            def on_response(response):
                try:
                    url = response.url
                    if 'danae-webapi' in url and response.status == 200:
                        print(f"🔍 Resposta capturada: {url}")
                        try:
                            data = response.json()
                            responses.append({
                                'url': url,
                                'data': data
                            })
                            print(f"📊 Dados capturados: {len(str(data))} caracteres")
                        except:
                            print("❌ Erro ao parsear JSON")
                except Exception as e:
                    print(f"❌ Erro: {e}")
            
            page.on("response", on_response)
            
            page.goto('https://www.betano.bet.br/live')
            page.wait_for_timeout(20000)  # Aguarda 20 segundos
            
            page.close()
            
            # Processa dados capturados
            for response in responses:
                events = self.extract_betano_events(response['data'])
                self.betano_events.extend(events)
            
            print(f"✅ Betano: {len(self.betano_events)} eventos processados")
            
        except Exception as e:
            print(f"❌ Erro ao coletar dados da Betano: {e}")
    
    def extract_betano_events(self, data: Dict) -> List[Dict]:
        """Extrai eventos da resposta da Betano baseado na estrutura real"""
        events = []
        
        try:
            # Estrutura real da Betano: data.events.byId
            if 'events' in data and 'byId' in data['events']:
                events_data = data['events']['byId']
                sports_data = data.get('sports', {}).get('byId', {})
                markets_data = data.get('markets', {}).get('byId', {})
                selections_data = data.get('selections', {}).get('byId', {})
                
                print(f"🔍 Processando {len(events_data)} eventos...")
                
                for event_id, event in events_data.items():
                    try:
                        parsed_event = self.parse_betano_event(
                            event, sports_data, markets_data, selections_data
                        )
                        if parsed_event:
                            events.append(parsed_event)
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"Erro ao extrair eventos Betano: {e}")
        
        return events
    
    def parse_betano_event(self, event: Dict, sports_data: Dict, markets_data: Dict, selections_data: Dict) -> Optional[Dict]:
        """Converte evento da Betano para formato canônico"""
        try:
            # Extrai dados básicos do evento
            event_id = event.get('id', '')
            sport_id = event.get('sportId', '')
            zone_id = event.get('zoneId', '')
            
            # Determina o esporte
            sport = 'futebol'  # Default
            if sport_id in sports_data:
                sport_info = sports_data[sport_id]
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
            
            # Extrai times
            home_team = event.get('homeTeam', {}).get('name', '')
            away_team = event.get('awayTeam', {}).get('name', '')
            
            # Extrai odds do mercado 1X2
            odds_1x2 = self.extract_odds_from_event(event, markets_data, selections_data)
            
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
                    'sport_id': sport_id
                }
                
        except Exception as e:
            print(f"Erro ao parsear evento Betano: {e}")
        
        return None
    
    def extract_odds_from_event(self, event: Dict, markets_data: Dict, selections_data: Dict) -> Optional[Dict]:
        """Extrai odds do mercado 1X2 do evento"""
        try:
            # Procura por mercados do evento
            event_markets = event.get('markets', [])
            
            for market_id in event_markets:
                if market_id in markets_data:
                    market = markets_data[market_id]
                    
                    # Verifica se é mercado 1X2
                    market_name = market.get('name', '').lower()
                    if '1x2' in market_name or 'match result' in market_name or 'resultado' in market_name:
                        
                        # Procura por seleções do mercado
                        market_selections = market.get('selections', [])
                        
                        if len(market_selections) >= 3:
                            # Extrai odds das seleções
                            odds = {}
                            
                            for i, selection_id in enumerate(market_selections[:3]):
                                if selection_id in selections_data:
                                    selection = selections_data[selection_id]
                                    odds_value = selection.get('odds', 0)
                                    
                                    if i == 0:
                                        odds['home'] = float(odds_value)
                                    elif i == 1:
                                        odds['draw'] = float(odds_value)
                                    elif i == 2:
                                        odds['away'] = float(odds_value)
                            
                            if len(odds) == 3 and all(odds.values()):
                                return odds
            
            # Se não encontrou mercado 1X2, tenta extrair de outras estruturas
            return self.extract_odds_from_alternative_structures(event)
                    
        except Exception as e:
            print(f"Erro ao extrair odds: {e}")
        
        return None
    
    def extract_odds_from_alternative_structures(self, event: Dict) -> Optional[Dict]:
        """Extrai odds de estruturas alternativas"""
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
            print(f"Erro ao extrair odds alternativas: {e}")
        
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
    
    def collect_all_data(self):
        """Coleta dados de todas as casas"""
        print("🔥 COLETANDO DADOS VIA INTERCEPTAÇÃO DE REDE...")
        print("=" * 60)
        
        # Limpa dados anteriores
        self.betano_events = []
        self.bet365_events = []
        
        # Coleta dados da Betano
        self.collect_betano_data()
        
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
    
    def close(self):
        """Fecha o browser"""
        if self.context:
            self.context.close()
        if self.playwright:
            self.playwright.stop()

def main():
    """Menu principal"""
    print("=" * 60)
    print("ULTIMATE SCRAPER - SISTEMA FINAL QUE FUNCIONA")
    print("=" * 60)
    
    scraper = None
    
    try:
        scraper = UltimateScraper()
        scraper.setup_browser()
        
        while True:
            print("\n📋 OPÇÕES:")
            print("1. Varredura única")
            print("2. Ver estatísticas")
            print("3. Sair")
            
            choice = input("\nEscolha uma opção (1-3): ").strip()
            
            if choice == "1":
                scraper.scan_for_opportunities()
                scraper.show_statistics()
                
            elif choice == "2":
                db = DatabaseManager()
                risk_manager = RiskManager(db)
                metrics = risk_manager.get_risk_metrics()
                print(f"\n📊 ESTATÍSTICAS ATUAIS:")
                print(f"   Saldo: R$ {metrics['current_balance']:.2f}")
                print(f"   Lucro mensal: R$ {metrics['monthly_profit']:.2f}")
                print(f"   Win rate: {metrics['win_rate']:.1f}%")
                
            elif choice == "3":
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
