#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar os dados capturados
"""

import json

def check_captured_data():
    print("=== VERIFICANDO DADOS CAPTURADOS ===\n")
    
    with open('test_captured_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"📊 Total de respostas: {len(data)}")
    
    # Procurar por URLs com dados de eventos reais
    event_urls = []
    for r in data:
        url = r.get('url', '')
        if 'events' in str(r.get('data', {})) and 'translations' not in url:
            event_urls.append(url)
    
    print(f"\n🔍 URLs com eventos reais: {len(event_urls)}")
    for url in event_urls:
        print(f"  ✅ {url}")
    
    # Procurar por dados de overview/live
    overview_urls = []
    for r in data:
        url = r.get('url', '')
        if 'overview' in url or 'live' in url:
            overview_urls.append(url)
    
    print(f"\n🔍 URLs de overview/live: {len(overview_urls)}")
    for url in overview_urls:
        print(f"  ✅ {url}")
    
    # Examinar uma resposta de overview se existir
    for r in data:
        url = r.get('url', '')
        if 'overview' in url:
            print(f"\n📋 EXAMINANDO: {url}")
            data_content = r.get('data', {})
            print(f"Chaves: {list(data_content.keys())}")
            
            if 'events' in data_content:
                events = data_content['events']
                print(f"Events type: {type(events)}")
                if isinstance(events, dict):
                    print(f"Events keys: {list(events.keys())[:5]}")
                elif isinstance(events, list):
                    print(f"Events count: {len(events)}")
            
            break

if __name__ == "__main__":
    check_captured_data()
