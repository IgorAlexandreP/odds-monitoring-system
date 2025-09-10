#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para examinar um evento específico da Betano
"""

import json
import os

def examine_single_event():
    print("=== EXAMINANDO UM EVENTO ESPECÍFICO DA BETANO ===\n")
    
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
                
                events_data = data['data']['events']
                
                if isinstance(events_data, dict):
                    # Pegar o primeiro evento
                    first_event_id = list(events_data.keys())[0]
                    first_event = events_data[first_event_id]
                    
                    print(f"\n🔍 EVENTO (ID: {first_event_id}):")
                    print(f"Estrutura completa:")
                    print(json.dumps(first_event, indent=2, ensure_ascii=False))
                    
                    # Examinar mercados deste evento
                    if 'markets' in first_event:
                        print(f"\n📋 MERCADOS DO EVENTO:")
                        markets = first_event['markets']
                        print(f"IDs dos mercados: {markets}")
                        
                        # Examinar os mercados
                        if 'markets' in data['data']:
                            markets_data = data['data']['markets']
                            if isinstance(markets_data, dict) and 'byId' in markets_data:
                                markets_by_id = markets_data['byId']
                                
                                for market_id in markets[:3]:  # Primeiros 3 mercados
                                    if market_id in markets_by_id:
                                        market = markets_by_id[market_id]
                                        print(f"\n🔍 MERCADO {market_id}:")
                                        print(f"Estrutura:")
                                        print(json.dumps(market, indent=2, ensure_ascii=False))
                                        
                                        # Examinar seleções deste mercado
                                        if 'selections' in market:
                                            selections = market['selections']
                                            print(f"\n📋 SELEÇÕES DO MERCADO {market_id}:")
                                            print(f"IDs das seleções: {selections}")
                                            
                                            # Examinar as seleções
                                            if 'selections' in data['data']:
                                                selections_data = data['data']['selections']
                                                if isinstance(selections_data, dict) and 'byId' in selections_data:
                                                    selections_by_id = selections_data['byId']
                                                    
                                                    for sel_id in selections:
                                                        if sel_id in selections_by_id:
                                                            selection = selections_by_id[sel_id]
                                                            print(f"\n🔍 SELEÇÃO {sel_id}:")
                                                            print(f"Estrutura:")
                                                            print(json.dumps(selection, indent=2, ensure_ascii=False))
                
                break
                
        except Exception as e:
            print(f"❌ Erro ao processar linha {i+1}: {e}")

if __name__ == "__main__":
    examine_single_event()
