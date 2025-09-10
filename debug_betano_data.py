#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para debugar especificamente os dados da Betano
"""

import json
import os

def analyze_betano_data():
    print("=== ANÁLISE ESPECÍFICA DA BETANO ===\n")
    
    betano_file = "snapshots/betano.ndjson"
    if not os.path.exists(betano_file):
        print("❌ Arquivo betano.ndjson não encontrado")
        return
    
    with open(betano_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    print(f"📊 Total de linhas capturadas: {len(lines)}")
    
    for i, line in enumerate(lines[:3]):  # Analisar apenas as primeiras 3 linhas
        try:
            data = json.loads(line.strip())
            print(f"\n--- LINHA {i+1} ---")
            print(f"URL: {data.get('url', 'N/A')}")
            
            if 'data' in data:
                data_content = data['data']
                print(f"Tipo dos dados: {type(data_content)}")
                
                if isinstance(data_content, dict):
                    print(f"Chaves principais: {list(data_content.keys())}")
                    
                    # Procurar por estruturas específicas da Betano
                    for key in data_content.keys():
                        if key.lower() in ['events', 'sports', 'zones', 'leagues', 'markets', 'selections']:
                            print(f"✅ ENCONTRADO: {key} = {type(data_content[key])}")
                            if isinstance(data_content[key], dict):
                                print(f"   Sub-chaves: {list(data_content[key].keys())[:5]}")
                            elif isinstance(data_content[key], list):
                                print(f"   Lista com {len(data_content[key])} itens")
                                if data_content[key]:
                                    print(f"   Primeiro item: {type(data_content[key][0])}")
                                    if isinstance(data_content[key][0], dict):
                                        print(f"   Chaves do primeiro item: {list(data_content[key][0].keys())[:5]}")
                
                # Procurar recursivamente por eventos
                def find_events_recursive(obj, path=""):
                    events_found = []
                    if isinstance(obj, dict):
                        for key, value in obj.items():
                            current_path = f"{path}.{key}" if path else key
                            if key.lower() in ['events', 'event', 'matches', 'games', 'fixtures']:
                                events_found.append(current_path)
                            if isinstance(value, (dict, list)):
                                events_found.extend(find_events_recursive(value, current_path))
                    elif isinstance(obj, list):
                        for i, item in enumerate(obj):
                            current_path = f"{path}[{i}]"
                            if isinstance(item, (dict, list)):
                                events_found.extend(find_events_recursive(item, current_path))
                    return events_found
                
                events_paths = find_events_recursive(data_content)
                if events_paths:
                    print(f"🔍 Caminhos com eventos encontrados:")
                    for path in events_paths:
                        print(f"   ✅ {path}")
                else:
                    print("❌ Nenhum caminho de eventos encontrado")
                    
        except Exception as e:
            print(f"❌ Erro ao processar linha {i+1}: {e}")

if __name__ == "__main__":
    analyze_betano_data()
