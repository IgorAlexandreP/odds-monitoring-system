#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para analisar os dados capturados e entender a estrutura
"""

import json
import os
from typing import Any, Dict, List

def analyze_json_structure(data: Any, path: str = "", max_depth: int = 3, current_depth: int = 0) -> None:
    """Analisa recursivamente a estrutura de um JSON"""
    if current_depth >= max_depth:
        return
    
    if isinstance(data, dict):
        for key, value in data.items():
            current_path = f"{path}.{key}" if path else key
            if isinstance(value, (dict, list)) and value:
                print(f"{'  ' * current_depth}{key}: {type(value).__name__} (len={len(value)})")
                if current_depth < max_depth - 1:
                    analyze_json_structure(value, current_path, max_depth, current_depth + 1)
            else:
                print(f"{'  ' * current_depth}{key}: {type(value).__name__} = {str(value)[:100]}")
    elif isinstance(data, list) and data:
        print(f"{'  ' * current_depth}List with {len(data)} items")
        if current_depth < max_depth - 1 and len(data) > 0:
            analyze_json_structure(data[0], f"{path}[0]", max_depth, current_depth + 1)

def find_events_in_data(data: Any, path: str = "") -> List[str]:
    """Procura por estruturas que podem conter eventos"""
    events_paths = []
    
    if isinstance(data, dict):
        for key, value in data.items():
            current_path = f"{path}.{key}" if path else key
            
            # Procurar por chaves que podem conter eventos
            if key.lower() in ['events', 'event', 'matches', 'games', 'fixtures', 'live']:
                events_paths.append(current_path)
                print(f"ENCONTRADO: {current_path} = {type(value).__name__}")
            
            # Recursão
            if isinstance(value, (dict, list)):
                events_paths.extend(find_events_in_data(value, current_path))
    
    elif isinstance(data, list):
        for i, item in enumerate(data):
            current_path = f"{path}[{i}]"
            if isinstance(item, (dict, list)):
                events_paths.extend(find_events_in_data(item, current_path))
    
    return events_paths

def main():
    print("=== ANÁLISE DOS DADOS CAPTURADOS ===\n")
    
    # Analisar Betano
    betano_file = "snapshots/betano.ndjson"
    if os.path.exists(betano_file):
        print("📊 BETANO:")
        with open(betano_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            if lines:
                try:
                    data = json.loads(lines[0])
                    print(f"URL: {data.get('url', 'N/A')}")
                    print("Estrutura dos dados:")
                    analyze_json_structure(data.get('data', {}), max_depth=4)
                    
                    print("\n🔍 Procurando por eventos:")
                    events_paths = find_events_in_data(data.get('data', {}))
                    if not events_paths:
                        print("❌ Nenhuma estrutura de eventos encontrada")
                    else:
                        for path in events_paths:
                            print(f"✅ {path}")
                except Exception as e:
                    print(f"❌ Erro ao processar: {e}")
        print("\n" + "="*50 + "\n")
    
    # Analisar Bet365
    bet365_file = "snapshots/bet365.ndjson"
    if os.path.exists(bet365_file):
        print("📊 BET365:")
        with open(bet365_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            if lines:
                try:
                    data = json.loads(lines[0])
                    print(f"URL: {data.get('url', 'N/A')}")
                    print("Estrutura dos dados:")
                    analyze_json_structure(data.get('data', {}), max_depth=4)
                    
                    print("\n🔍 Procurando por eventos:")
                    events_paths = find_events_in_data(data.get('data', {}))
                    if not events_paths:
                        print("❌ Nenhuma estrutura de eventos encontrada")
                    else:
                        for path in events_paths:
                            print(f"✅ {path}")
                except Exception as e:
                    print(f"❌ Erro ao processar: {e}")

if __name__ == "__main__":
    main()
