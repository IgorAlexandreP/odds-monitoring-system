#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para debugar o parser em detalhes
"""

import json
import time
from typing import List, Dict, Any

def debug_parser_detailed():
    print("=== DEBUGANDO PARSER EM DETALHES ===\n")
    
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
    ts = events_response.get("timestamp", time.time())
    
    # Simular o parser
    events_by_id = blob_data.get("events", {}).get("byId", {})
    markets_by_id = blob_data.get("markets", {}).get("byId", {})
    sels_by_id = blob_data.get("selections", {}).get("byId", {})
    
    print(f"Events byId: {len(events_by_id)}")
    print(f"Markets byId: {len(markets_by_id)}")
    print(f"Selections byId: {len(sels_by_id)}")
    
    if events_by_id and markets_by_id:
        print("✅ Tem eventos e mercados!")
        
        # Processar o primeiro evento
        first_event_id = list(events_by_id.keys())[0]
        ev = events_by_id[first_event_id]
        
        print(f"\n🔍 PRIMEIRO EVENTO (ID: {first_event_id}):")
        print(f"Chaves: {list(ev.keys())}")
        
        # Verificar participants
        if "participants" in ev:
            participants = ev["participants"]
            print(f"Participants: {participants}")
            
            home_name = None
            away_name = None
            
            for p in participants:
                if p.get("isHome"):
                    home_name = p.get("name")
                else:
                    away_name = p.get("name")
            
            print(f"Home: {home_name}")
            print(f"Away: {away_name}")
            
            if home_name and away_name:
                print("✅ Times extraídos com sucesso!")
                
                # Verificar mercados
                market_ids = ev.get("markets", []) or ev.get("marketIdList", [])
                print(f"Market IDs: {market_ids}")
                
                if market_ids:
                    # Examinar o primeiro mercado
                    first_market_id = market_ids[0]
                    if first_market_id in markets_by_id:
                        market = markets_by_id[first_market_id]
                        print(f"\n🔍 PRIMEIRO MERCADO (ID: {first_market_id}):")
                        print(f"Chaves: {list(market.keys())}")
                        
                        # Verificar seleções
                        selections = market.get("selections", [])
                        print(f"Selections: {selections}")
                        
                        if selections and sels_by_id:
                            print("✅ Tem seleções!")
                            
                            # Examinar a primeira seleção
                            first_sel_id = selections[0]
                            if first_sel_id in sels_by_id:
                                selection = sels_by_id[first_sel_id]
                                print(f"\n🔍 PRIMEIRA SELEÇÃO (ID: {first_sel_id}):")
                                print(f"Estrutura: {json.dumps(selection, indent=2, ensure_ascii=False)}")
                                
                                # Verificar odds
                                odds = selection.get("odds")
                                price = selection.get("price")
                                print(f"Odds: {odds}")
                                print(f"Price: {price}")
                                
                                if odds or price:
                                    print("✅ Tem odds!")
                                else:
                                    print("❌ Sem odds")
                            else:
                                print(f"❌ Seleção {first_sel_id} não encontrada em sels_by_id")
                        else:
                            print("❌ Sem seleções ou sels_by_id vazio")
                    else:
                        print(f"❌ Mercado {first_market_id} não encontrado em markets_by_id")
                else:
                    print("❌ Sem market IDs")
            else:
                print("❌ Não conseguiu extrair nomes dos times")
        else:
            print("❌ Sem participants")
    else:
        print("❌ Sem eventos ou mercados")

if __name__ == "__main__":
    debug_parser_detailed()
