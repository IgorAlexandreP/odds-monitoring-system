"""
Teste Simples - Verifica se conseguimos capturar dados básicos
"""
import time
import json
from playwright.sync_api import sync_playwright

def test_betano_capture():
    """Testa captura básica da Betano"""
    print("=" * 60)
    print("TESTE SIMPLES - CAPTURA DE DADOS")
    print("=" * 60)
    
    with sync_playwright() as p:
        # Usa perfil persistente
        context = p.chromium.launch_persistent_context(
            user_data_dir="profiles/betano",
            headless=False,
            channel="chrome"
        )
        
        page = context.new_page()
        
        # Lista para armazenar respostas
        responses = []
        
        def on_response(response):
            try:
                url = response.url
                if 'danae-webapi' in url and response.status == 200:
                    print(f"🔍 Resposta interessante: {url}")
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
        
        print("🏠 Navegando para Betano ao vivo...")
        page.goto('https://www.betano.bet.br/live')
        
        print("⏳ Aguardando 20 segundos...")
        page.wait_for_timeout(20000)
        
        print(f"\n📊 Total de respostas capturadas: {len(responses)}")
        
        # Salva dados capturados
        if responses:
            with open('test_captured_data.json', 'w', encoding='utf-8') as f:
                json.dump(responses, f, ensure_ascii=False, indent=2)
            print("💾 Dados salvos em: test_captured_data.json")
        
        context.close()

if __name__ == "__main__":
    test_betano_capture()