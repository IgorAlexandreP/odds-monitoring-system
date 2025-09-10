"""
Network Debug - Analisa todas as respostas de rede para identificar endpoints
"""
import time
import json
import logging
from datetime import datetime
from playwright.sync_api import sync_playwright

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('network_debug.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class NetworkDebug:
    def __init__(self):
        self.playwright = None
        self.context = None
        self.responses = []
    
    def setup_browser(self):
        """Configura o browser"""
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
            
            print("✅ Browser configurado!")
            
        except Exception as e:
            print(f"❌ Erro ao configurar browser: {e}")
            raise
    
    def debug_betano_network(self):
        """Analisa todas as respostas de rede da Betano"""
        print("=" * 60)
        print("DEBUG BETANO - ANALISANDO RESPOSTAS DE REDE")
        print("=" * 60)
        
        try:
            page = self.context.new_page()
            
            def on_response(response):
                try:
                    url = response.url
                    status = response.status
                    content_type = response.headers.get('content-type', '')
                    
                    # Salva informações da resposta
                    response_info = {
                        'url': url,
                        'status': status,
                        'content_type': content_type,
                        'timestamp': datetime.now().isoformat(),
                        'method': response.request.method
                    }
                    
                    # Se é JSON, tenta salvar o conteúdo
                    if 'application/json' in content_type and status == 200:
                        try:
                            data = response.json()
                            response_info['data'] = data
                            
                            # Salva dados brutos
                            filename = f"betano_response_{int(time.time())}.json"
                            with open(filename, 'w', encoding='utf-8') as f:
                                json.dump({
                                    'url': url,
                                    'data': data,
                                    'timestamp': datetime.now().isoformat()
                                }, f, ensure_ascii=False, indent=2)
                            
                            print(f"📊 JSON salvo: {filename}")
                            
                        except Exception as e:
                            response_info['error'] = str(e)
                    
                    self.responses.append(response_info)
                    
                    # Log de respostas interessantes
                    if any(pattern in url.lower() for pattern in [
                        'api', 'odds', 'events', 'markets', 'live', 'sportsbook', 'data', 'feed'
                    ]):
                        print(f"🔍 Resposta interessante: {url}")
                        print(f"   Status: {status}")
                        print(f"   Content-Type: {content_type}")
                        print(f"   Method: {response.request.method}")
                        
                except Exception as e:
                    logging.error(f"Erro ao processar resposta: {e}")
            
            page.on("response", on_response)
            
            print("🏠 Navegando para Betano ao vivo...")
            page.goto('https://www.betano.bet.br/live')
            
            print("⏳ Aguardando 15 segundos para capturar respostas...")
            page.wait_for_timeout(15000)
            
            page.close()
            
            # Analisa respostas coletadas
            self.analyze_responses('betano')
            
        except Exception as e:
            print(f"❌ Erro na análise da Betano: {e}")
    
    def debug_bet365_network(self):
        """Analisa todas as respostas de rede da Bet365"""
        print("=" * 60)
        print("DEBUG BET365 - ANALISANDO RESPOSTAS DE REDE")
        print("=" * 60)
        
        try:
            page = self.context.new_page()
            
            def on_response(response):
                try:
                    url = response.url
                    status = response.status
                    content_type = response.headers.get('content-type', '')
                    
                    # Salva informações da resposta
                    response_info = {
                        'url': url,
                        'status': status,
                        'content_type': content_type,
                        'timestamp': datetime.now().isoformat(),
                        'method': response.request.method
                    }
                    
                    # Se é JSON, tenta salvar o conteúdo
                    if 'application/json' in content_type and status == 200:
                        try:
                            data = response.json()
                            response_info['data'] = data
                            
                            # Salva dados brutos
                            filename = f"bet365_response_{int(time.time())}.json"
                            with open(filename, 'w', encoding='utf-8') as f:
                                json.dump({
                                    'url': url,
                                    'data': data,
                                    'timestamp': datetime.now().isoformat()
                                }, f, ensure_ascii=False, indent=2)
                            
                            print(f"📊 JSON salvo: {filename}")
                            
                        except Exception as e:
                            response_info['error'] = str(e)
                    
                    self.responses.append(response_info)
                    
                    # Log de respostas interessantes
                    if any(pattern in url.lower() for pattern in [
                        'api', 'odds', 'events', 'markets', 'live', 'sportsbook', 'data', 'feed'
                    ]):
                        print(f"🔍 Resposta interessante: {url}")
                        print(f"   Status: {status}")
                        print(f"   Content-Type: {content_type}")
                        print(f"   Method: {response.request.method}")
                        
                except Exception as e:
                    logging.error(f"Erro ao processar resposta: {e}")
            
            page.on("response", on_response)
            
            print("🏠 Navegando para Bet365 futebol ao vivo...")
            page.goto('https://www.bet365.bet.br/#/IP/B1')
            
            print("⏳ Aguardando 15 segundos para capturar respostas...")
            page.wait_for_timeout(15000)
            
            page.close()
            
            # Analisa respostas coletadas
            self.analyze_responses('bet365')
            
        except Exception as e:
            print(f"❌ Erro na análise da Bet365: {e}")
    
    def analyze_responses(self, source: str):
        """Analisa as respostas coletadas"""
        print(f"\n📊 ANÁLISE DAS RESPOSTAS - {source.upper()}")
        print("=" * 50)
        
        # Filtra respostas interessantes
        interesting_responses = []
        for response in self.responses:
            if any(pattern in response['url'].lower() for pattern in [
                'api', 'odds', 'events', 'markets', 'live', 'sportsbook', 'data', 'feed'
            ]):
                interesting_responses.append(response)
        
        print(f"Total de respostas coletadas: {len(self.responses)}")
        print(f"Respostas interessantes: {len(interesting_responses)}")
        
        # Agrupa por domínio
        domains = {}
        for response in interesting_responses:
            domain = response['url'].split('/')[2] if '/' in response['url'] else 'unknown'
            if domain not in domains:
                domains[domain] = []
            domains[domain].append(response)
        
        print(f"\nDomínios encontrados:")
        for domain, responses in domains.items():
            print(f"  {domain}: {len(responses)} respostas")
            
            # Mostra algumas URLs de exemplo
            for i, response in enumerate(responses[:3]):
                print(f"    Exemplo {i+1}: {response['url']}")
                print(f"      Status: {response['status']}")
                print(f"      Content-Type: {response['content_type']}")
        
        # Salva resumo
        summary = {
            'source': source,
            'total_responses': len(self.responses),
            'interesting_responses': len(interesting_responses),
            'domains': {domain: len(responses) for domain, responses in domains.items()},
            'responses': interesting_responses
        }
        
        filename = f"{source}_network_summary.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Resumo salvo em: {filename}")
    
    def close(self):
        """Fecha o browser"""
        if self.context:
            self.context.close()
        if self.playwright:
            self.playwright.stop()

def main():
    """Menu principal"""
    print("=" * 60)
    print("NETWORK DEBUG - ANALISADOR DE RESPOSTAS DE REDE")
    print("=" * 60)
    
    debug = None
    
    try:
        debug = NetworkDebug()
        debug.setup_browser()
        
        while True:
            print("\n📋 OPÇÕES:")
            print("1. Analisar rede da Betano")
            print("2. Analisar rede da Bet365")
            print("3. Sair")
            
            choice = input("\nEscolha uma opção (1-3): ").strip()
            
            if choice == "1":
                debug.debug_betano_network()
                
            elif choice == "2":
                debug.debug_bet365_network()
                
            elif choice == "3":
                print("👋 Saindo...")
                break
                
            else:
                print("❌ Opção inválida!")
                
    except Exception as e:
        print(f"❌ Erro: {e}")
    finally:
        if debug:
            debug.close()

if __name__ == "__main__":
    main()
