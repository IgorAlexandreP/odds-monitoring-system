#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar a estrutura real dos dados
"""

import json

def check_real_structure():
    print("=== VERIFICANDO ESTRUTURA REAL ===\n")
    
    with open('test_captured_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Encontrar a resposta com eventos
    events_response = None
    for r in data:
        if 'overview' in r.get('url', '') and 'events' in r.get('data', {}):
            events_response = r
            break
    
    if not events_response:
        print("❌ Nenhuma resposta com eventos encontrada")
        return
    
    print(f"📊 URL: {events_response['url']}")
    
    blob_data = events_response.get("data")
    
    print(f"Chaves principais: {list(blob_data.keys())}")
    
    # Verificar estrutura de events
    events = blob_data.get("events", {})
    print(f"\n📋 ESTRUTURA EVENTS:")
    print(f"Tipo: {type(events)}")
    
    if isinstance(events, dict):
        print(f"Chaves: {list(events.keys())}")
        
        # Verificar se tem byId
        if 'byId' in events:
            by_id = events['byId']
            print(f"byId tipo: {type(by_id)}")
            print(f"byId chaves: {list(by_id.keys())[:5]}")
        else:
            print("❌ Sem byId em events")
            
            # Verificar se events é diretamente um dict com IDs
            if events:
                first_key = list(events.keys())[0]
                first_event = events[first_key]
                print(f"\n🔍 PRIMEIRO EVENTO (ID: {first_key}):")
                print(f"Tipo: {type(first_event)}")
                if isinstance(first_event, dict):
                    print(f"Chaves: {list(first_event.keys())}")
    
    # Verificar estrutura de markets
    markets = blob_data.get("markets", {})
    print(f"\n📋 ESTRUTURA MARKETS:")
    print(f"Tipo: {type(markets)}")
    
    if isinstance(markets, dict):
        print(f"Chaves: {list(markets.keys())}")
        
        # Verificar se tem byId
        if 'byId' in markets:
            by_id = markets['byId']
            print(f"byId tipo: {type(by_id)}")
            print(f"byId chaves: {list(by_id.keys())[:5]}")
        else:
            print("❌ Sem byId em markets")
            
            # Verificar se markets é diretamente um dict com IDs
            if markets:
                first_key = list(markets.keys())[0]
                first_market = markets[first_key]
                print(f"\n🔍 PRIMEIRO MERCADO (ID: {first_key}):")
                print(f"Tipo: {type(first_market)}")
                if isinstance(first_market, dict):
                    print(f"Chaves: {list(first_market.keys())}")
    
    # Verificar estrutura de selections
    selections = blob_data.get("selections", {})
    print(f"\n📋 ESTRUTURA SELECTIONS:")
    print(f"Tipo: {type(selections)}")
    
    if isinstance(selections, dict):
        print(f"Chaves: {list(selections.keys())}")
        
        # Verificar se tem byId
        if 'byId' in selections:
            by_id = selections['byId']
            print(f"byId tipo: {type(by_id)}")
            print(f"byId chaves: {list(by_id.keys())[:5]}")
        else:
            print("❌ Sem byId em selections")
            
            # Verificar se selections é diretamente um dict com IDs
            if selections:
                first_key = list(selections.keys())[0]
                first_selection = selections[first_key]
                print(f"\n🔍 PRIMEIRA SELEÇÃO (ID: {first_key}):")
                print(f"Tipo: {type(first_selection)}")
                if isinstance(first_selection, dict):
                    print(f"Chaves: {list(first_selection.keys())}")

if __name__ == "__main__":
    check_real_structure()
