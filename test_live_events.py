#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para testar se há eventos ao vivo disponíveis
"""

import json
import time
from playwright.sync_api import sync_playwright

def test_live_events():
    print("=== TESTANDO EVENTOS AO VIVO ===\n")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        # Interceptar respostas
        captured_responses = []
        
        def handle_response(response):
            if response.status == 200:
                try:
                    data = response.json()
                    captured_responses.append({
                        "url": response.url,
                        "data": data,
                        "timestamp": time.time()
                    })
                except:
                    pass
        
        page.on("response", handle_response)
        
        # Tentar diferentes URLs
        urls_to_test = [
            "https://www.betano.bet.br/live",
            "https://www.betano.bet.br/danae-webapi/api/live/overview/latest?includeVirtuals=true",
            "https://www.betano.bet.br/sports/futebol/",
            "https://www.betano.bet.br/sports/tennis/"
        ]
        
        for url in urls_to_test:
            print(f"🔍 Testando: {url}")
            try:
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(5000)  # Aguardar 5 segundos
                
                # Verificar se capturou dados de eventos
                events_found = False
                for resp in captured_responses:
                    if "events" in str(resp.get("data", {})):
                        events_found = True
                        print(f"✅ Encontrou eventos em: {resp['url']}")
                        break
                
                if not events_found:
                    print("❌ Nenhum evento encontrado")
                
            except Exception as e:
                print(f"❌ Erro: {e}")
        
        # Salvar dados capturados
        if captured_responses:
            with open("test_captured_data.json", "w", encoding="utf-8") as f:
                json.dump(captured_responses, f, indent=2, ensure_ascii=False)
            print(f"\n📊 Total de respostas capturadas: {len(captured_responses)}")
            print("💾 Dados salvos em test_captured_data.json")
        
        browser.close()

if __name__ == "__main__":
    test_live_events()
