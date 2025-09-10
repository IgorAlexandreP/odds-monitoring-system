"""
Debug Data Structure - Analisa a estrutura dos dados capturados
"""
import json
from typing import Dict, List, Any

def analyze_data_structure(data: Dict, path: str = "root") -> None:
    """Analisa recursivamente a estrutura dos dados"""
    if isinstance(data, dict):
        print(f"\n📁 {path} (dict com {len(data)} chaves):")
        for key, value in data.items():
            if isinstance(value, dict):
                print(f"  📁 {key}: dict com {len(value)} chaves")
                if len(value) <= 5:  # Se tem poucas chaves, mostra todas
                    for sub_key in value.keys():
                        print(f"    - {sub_key}")
            elif isinstance(value, list):
                print(f"  📋 {key}: list com {len(value)} itens")
                if len(value) > 0 and len(value) <= 3:  # Se tem poucos itens, mostra estrutura
                    for i, item in enumerate(value):
                        if isinstance(item, dict):
                            print(f"    [{i}]: dict com {len(item)} chaves")
                        else:
                            print(f"    [{i}]: {type(item).__name__}")
            else:
                print(f"  📄 {key}: {type(value).__name__}")
                
        # Analisa chaves importantes
        important_keys = ['events', 'sports', 'zones', 'markets', 'outcomes', 'odds']
        for key in important_keys:
            if key in data:
                print(f"\n🔍 ANÁLISE DETALHADA DE '{key}':")
                analyze_data_structure(data[key], f"{path}.{key}")
                
    elif isinstance(data, list):
        print(f"\n📋 {path} (list com {len(data)} itens):")
        if len(data) > 0:
            print(f"  Primeiro item: {type(data[0]).__name__}")
            if isinstance(data[0], dict):
                print(f"  Chaves do primeiro item: {list(data[0].keys())}")
                # Analisa o primeiro item se for dict
                analyze_data_structure(data[0], f"{path}[0]")

def main():
    """Analisa os dados capturados"""
    print("=" * 60)
    print("DEBUG ESTRUTURA DE DADOS")
    print("=" * 60)
    
    try:
        # Carrega dados do teste anterior
        with open('test_captured_data.json', 'r', encoding='utf-8') as f:
            responses = json.load(f)
        
        print(f"📊 Total de respostas: {len(responses)}")
        
        for i, response in enumerate(responses):
            print(f"\n{'='*60}")
            print(f"RESPOSTA {i+1}: {response['url']}")
            print(f"{'='*60}")
            
            data = response['data']
            analyze_data_structure(data, f"response_{i+1}")
            
            # Procura especificamente por eventos
            print(f"\n🔍 PROCURANDO EVENTOS...")
            find_events(data, f"response_{i+1}")
            
    except FileNotFoundError:
        print("❌ Arquivo test_captured_data.json não encontrado")
        print("💡 Execute primeiro: python simple_test.py")
    except Exception as e:
        print(f"❌ Erro: {e}")

def find_events(data: Any, path: str = "root") -> None:
    """Procura especificamente por eventos nos dados"""
    if isinstance(data, dict):
        # Procura por chaves que podem conter eventos
        event_keys = ['events', 'event', 'matches', 'games', 'fixtures']
        for key in event_keys:
            if key in data:
                print(f"🎯 ENCONTRADO: {path}.{key}")
                events_data = data[key]
                
                if isinstance(events_data, dict):
                    print(f"   Tipo: dict com {len(events_data)} chaves")
                    if 'byId' in events_data:
                        print(f"   Estrutura byId encontrada com {len(events_data['byId'])} eventos")
                        # Analisa alguns eventos
                        for event_id, event in list(events_data['byId'].items())[:3]:
                            print(f"   Evento {event_id}: {type(event).__name__}")
                            if isinstance(event, dict):
                                print(f"     Chaves: {list(event.keys())}")
                elif isinstance(events_data, list):
                    print(f"   Tipo: list com {len(events_data)} itens")
                    if len(events_data) > 0:
                        print(f"   Primeiro item: {type(events_data[0]).__name__}")
                        if isinstance(events_data[0], dict):
                            print(f"   Chaves do primeiro: {list(events_data[0].keys())}")
        
        # Procura recursivamente
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                find_events(value, f"{path}.{key}")
                
    elif isinstance(data, list):
        for i, item in enumerate(data):
            if isinstance(item, (dict, list)):
                find_events(item, f"{path}[{i}]")

if __name__ == "__main__":
    main()
