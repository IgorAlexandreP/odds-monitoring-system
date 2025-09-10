#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para examinar a estrutura específica dos eventos da Betano
"""

import json
import os

def examine_betano_events():
    print("=== EXAMINANDO EVENTOS DA BETANO ===\n")
    
    betano_file = "snapshots/betano.ndjson"
    if not os.path.exists(betano_file):
        print("❌ Arquivo betano.ndjson não encontrado")
        return
    
    with open(betano_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Procurar pela linha com dados de eventos
    for i, line in enumerate(lines):
        try:
            data = json.loads(line.strip())
            if 'data' in data and 'events' in data['data']:
                print(f"📊 ENCONTRADO DADOS DE EVENTOS NA LINHA {i+1}")
                print(f"URL: {data.get('url', 'N/A')}")
                
                events_data = data['data']['events']
                print(f"Tipo: {type(events_data)}")
                
                if isinstance(events_data, dict):
                    print(f"Chaves: {list(events_data.keys())}")
                    
                    # Examinar a estrutura byId
                    if 'byId' in events_data:
                        by_id = events_data['byId']
                        print(f"\n📋 ESTRUTURA byId:")
                        print(f"Total de eventos: {len(by_id)}")
                        
                        # Examinar o primeiro evento
                        if by_id:
                            first_event_id = list(by_id.keys())[0]
                            first_event = by_id[first_event_id]
                            print(f"\n🔍 PRIMEIRO EVENTO (ID: {first_event_id}):")
                            print(f"Chaves: {list(first_event.keys())}")
                            
                            # Mostrar detalhes importantes
                            for key in ['homeTeam', 'awayTeam', 'sport', 'league', 'markets']:
                                if key in first_event:
                                    value = first_event[key]
                                    print(f"  {key}: {value}")
                    
                    # Examinar allIds
                    if 'allIds' in events_data:
                        all_ids = events_data['allIds']
                        print(f"\n📋 ESTRUTURA allIds:")
                        print(f"Total de IDs: {len(all_ids)}")
                        print(f"Primeiros 5 IDs: {all_ids[:5]}")
                
                # Examinar mercados
                if 'markets' in data['data']:
                    markets_data = data['data']['markets']
                    print(f"\n📋 ESTRUTURA MARKETS:")
                    if isinstance(markets_data, dict) and 'byId' in markets_data:
                        markets_by_id = markets_data['byId']
                        print(f"Total de mercados: {len(markets_by_id)}")
                        
                        # Examinar o primeiro mercado
                        if markets_by_id:
                            first_market_id = list(markets_by_id.keys())[0]
                            first_market = markets_by_id[first_market_id]
                            print(f"\n🔍 PRIMEIRO MERCADO (ID: {first_market_id}):")
                            print(f"Chaves: {list(first_market.keys())}")
                            
                            for key in ['name', 'marketName', 'selections', 'outcomes']:
                                if key in first_market:
                                    value = first_market[key]
                                    print(f"  {key}: {value}")
                
                # Examinar seleções
                if 'selections' in data['data']:
                    selections_data = data['data']['selections']
                    print(f"\n📋 ESTRUTURA SELECTIONS:")
                    if isinstance(selections_data, dict) and 'byId' in selections_data:
                        selections_by_id = selections_data['byId']
                        print(f"Total de seleções: {len(selections_by_id)}")
                        
                        # Examinar as primeiras 3 seleções
                        for i, (sel_id, selection) in enumerate(list(selections_by_id.items())[:3]):
                            print(f"\n🔍 SELEÇÃO {i+1} (ID: {sel_id}):")
                            print(f"Chaves: {list(selection.keys())}")
                            
                            for key in ['label', 'name', 'odds', 'price', 'status']:
                                if key in selection:
                                    value = selection[key]
                                    print(f"  {key}: {value}")
                
                break
                
        except Exception as e:
            print(f"❌ Erro ao processar linha {i+1}: {e}")

if __name__ == "__main__":
    examine_betano_events()
