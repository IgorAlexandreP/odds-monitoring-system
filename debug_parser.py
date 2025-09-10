#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para debugar o parser e ver por que não está extraindo eventos
"""

import json
import os
import time
from typing import List, Dict, Any

def debug_parser():
    print("=== DEBUGANDO O PARSER ===\n")
    
    betano_file = "snapshots/betano.ndjson"
    if not os.path.exists(betano_file):
        print("❌ Arquivo betano.ndjson não encontrado")
        return
    
    with open(betano_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    print(f"📊 Total de linhas: {len(lines)}")
    
    # Simular o parser
    events = []
    for i, line in enumerate(lines):
        try:
            data = json.loads(line.strip())
            blob_data = data.get("data")
            ts = data.get("ts", time.time())
            
            print(f"\n--- LINHA {i+1} ---")
            print(f"URL: {data.get('url', 'N/A')}")
            
            if blob_data:
                # Verificar se tem eventos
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
            else:
                print("❌ Sem dados")
                
        except Exception as e:
            print(f"❌ Erro ao processar linha {i+1}: {e}")

if __name__ == "__main__":
    debug_parser()
