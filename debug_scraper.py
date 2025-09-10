"""
Debug Scraper - Analisa a estrutura dos sites para entender como extrair dados
"""
import time
import logging
from datetime import datetime
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import json

class DebugScraper:
    def __init__(self):
        self.driver = None
        self.connect_to_chrome()
    
    def connect_to_chrome(self):
        """Conecta ao Chrome já aberto"""
        try:
            print("Conectando ao Chrome existente...")
            
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Conectado ao Chrome existente!")
            
        except Exception as e:
            print(f"❌ Erro ao conectar ao Chrome: {e}")
            raise
    
    def debug_betano_structure(self):
        """Analisa a estrutura da Betano para entender como extrair dados"""
        print("=" * 60)
        print("DEBUG BETANO - ANALISANDO ESTRUTURA")
        print("=" * 60)
        
        try:
            print("🏠 Navegando para Betano ao vivo...")
            self.driver.get('https://www.betano.bet.br/live')
            time.sleep(5)
            
            # Aguarda carregamento
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            print("📊 Analisando estrutura da página...")
            
            # Analisa diferentes tipos de elementos
            self.analyze_elements_by_tag()
            self.analyze_elements_by_class()
            self.analyze_elements_by_text()
            self.analyze_elements_by_attributes()
            
        except Exception as e:
            print(f"❌ Erro na análise da Betano: {e}")
    
    def debug_bet365_structure(self):
        """Analisa a estrutura da Bet365 para entender como extrair dados"""
        print("=" * 60)
        print("DEBUG BET365 - ANALISANDO ESTRUTURA")
        print("=" * 60)
        
        try:
            print("🏠 Navegando para Bet365 futebol ao vivo...")
            self.driver.get('https://www.bet365.bet.br/#/IP/B1')
            time.sleep(5)
            
            # Aguarda carregamento
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            print("📊 Analisando estrutura da página...")
            
            # Analisa diferentes tipos de elementos
            self.analyze_elements_by_tag()
            self.analyze_elements_by_class()
            self.analyze_elements_by_text()
            self.analyze_elements_by_attributes()
            
        except Exception as e:
            print(f"❌ Erro na análise da Bet365: {e}")
    
    def analyze_elements_by_tag(self):
        """Analisa elementos por tag HTML"""
        print("\n🔍 ANALISANDO ELEMENTOS POR TAG:")
        
        tags_to_analyze = ['div', 'span', 'a', 'button', 'li', 'ul', 'ol', 'table', 'tr', 'td']
        
        for tag in tags_to_analyze:
            try:
                elements = self.driver.find_elements(By.TAG_NAME, tag)
                if elements:
                    print(f"  {tag.upper()}: {len(elements)} elementos encontrados")
                    
                    # Analisa alguns elementos para entender a estrutura
                    for i, element in enumerate(elements[:3]):
                        try:
                            text = element.text.strip()
                            if text and len(text) > 5 and len(text) < 100:
                                print(f"    Exemplo {i+1}: {text[:50]}...")
                        except:
                            continue
                            
            except Exception as e:
                continue
    
    def analyze_elements_by_class(self):
        """Analisa elementos por classe CSS"""
        print("\n🔍 ANALISANDO ELEMENTOS POR CLASSE:")
        
        # Busca por classes que podem conter dados de apostas
        class_patterns = [
            'event', 'match', 'game', 'fixture', 'competition',
            'live', 'Live', 'bet', 'betting', 'odds', 'market',
            'sport', 'football', 'tennis', 'basketball',
            'team', 'home', 'away', 'score', 'result'
        ]
        
        for pattern in class_patterns:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, f"[class*='{pattern}']")
                if elements:
                    print(f"  [class*='{pattern}']: {len(elements)} elementos encontrados")
                    
                    # Analisa alguns elementos para entender a estrutura
                    for i, element in enumerate(elements[:2]):
                        try:
                            text = element.text.strip()
                            if text and len(text) > 5 and len(text) < 100:
                                print(f"    Exemplo {i+1}: {text[:50]}...")
                        except:
                            continue
                            
            except Exception as e:
                continue
    
    def analyze_elements_by_text(self):
        """Analisa elementos por conteúdo de texto"""
        print("\n🔍 ANALISANDO ELEMENTOS POR TEXTO:")
        
        # Busca por padrões de texto que indicam apostas
        text_patterns = [
            'vs', 'VS', 'x', 'X', '-', ':', '1.', '2.', '3.',
            'gol', 'goal', 'tempo', 'time', 'minuto', 'minute',
            'casa', 'home', 'fora', 'away', 'empate', 'draw'
        ]
        
        for pattern in text_patterns:
            try:
                elements = self.driver.find_elements(By.XPATH, f"//*[contains(text(), '{pattern}')]")
                if elements:
                    print(f"  Contém '{pattern}': {len(elements)} elementos encontrados")
                    
                    # Analisa alguns elementos para entender a estrutura
                    for i, element in enumerate(elements[:2]):
                        try:
                            text = element.text.strip()
                            if text and len(text) > 5 and len(text) < 100:
                                print(f"    Exemplo {i+1}: {text[:50]}...")
                        except:
                            continue
                            
            except Exception as e:
                continue
    
    def analyze_elements_by_attributes(self):
        """Analisa elementos por atributos"""
        print("\n🔍 ANALISANDO ELEMENTOS POR ATRIBUTOS:")
        
        # Busca por atributos que podem conter dados de apostas
        attribute_patterns = [
            'data-testid', 'data-id', 'data-event', 'data-match',
            'data-game', 'data-odds', 'data-market', 'data-sport',
            'aria-label', 'title', 'alt'
        ]
        
        for attr in attribute_patterns:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, f"[{attr}]")
                if elements:
                    print(f"  [{attr}]: {len(elements)} elementos encontrados")
                    
                    # Analisa alguns elementos para entender a estrutura
                    for i, element in enumerate(elements[:2]):
                        try:
                            attr_value = element.get_attribute(attr)
                            text = element.text.strip()
                            if attr_value and len(attr_value) > 2:
                                print(f"    Exemplo {i+1}: {attr}='{attr_value[:30]}...' | Texto: {text[:30]}...")
                        except:
                            continue
                            
            except Exception as e:
                continue
    
    def extract_sample_data(self):
        """Extrai dados de exemplo para análise"""
        print("\n📊 EXTRAINDO DADOS DE EXEMPLO:")
        
        # Coleta todos os elementos que podem conter dados de apostas
        all_elements = []
        
        # Busca por diferentes seletores
        selectors = [
            "[class*='event']",
            "[class*='match']",
            "[class*='game']",
            "[class*='live']",
            "[class*='bet']",
            "[class*='odds']",
            "[class*='market']",
            "[data-testid*='event']",
            "[data-testid*='match']",
            "[data-testid*='game']",
            "[data-testid*='live']",
            "[data-testid*='bet']",
            "[data-testid*='odds']",
            "[data-testid*='market']"
        ]
        
        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for element in elements:
                    try:
                        text = element.text.strip()
                        if text and len(text) > 10 and len(text) < 200:
                            all_elements.append({
                                'selector': selector,
                                'text': text,
                                'tag': element.tag_name,
                                'class': element.get_attribute('class'),
                                'id': element.get_attribute('id'),
                                'data_testid': element.get_attribute('data-testid')
                            })
                    except:
                        continue
            except:
                continue
        
        # Remove duplicatas
        unique_elements = []
        seen_texts = set()
        for element in all_elements:
            if element['text'] not in seen_texts:
                unique_elements.append(element)
                seen_texts.add(element['text'])
        
        print(f"  Total de elementos únicos encontrados: {len(unique_elements)}")
        
        # Mostra os primeiros 10 elementos
        for i, element in enumerate(unique_elements[:10]):
            print(f"\n  Elemento {i+1}:")
            print(f"    Seletor: {element['selector']}")
            print(f"    Tag: {element['tag']}")
            print(f"    Classe: {element['class']}")
            print(f"    ID: {element['id']}")
            print(f"    Data-testid: {element['data_testid']}")
            print(f"    Texto: {element['text']}")
        
        return unique_elements
    
    def save_debug_data(self, data, filename):
        """Salva dados de debug em arquivo"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"💾 Dados salvos em: {filename}")
        except Exception as e:
            print(f"❌ Erro ao salvar dados: {e}")
    
    def close(self):
        """Fecha a conexão"""
        if self.driver:
            self.driver.quit()

def main():
    """Menu principal de debug"""
    print("=" * 60)
    print("DEBUG SCRAPER - ANALISADOR DE ESTRUTURA")
    print("=" * 60)
    
    while True:
        print("\n📋 OPÇÕES DE DEBUG:")
        print("1. Analisar estrutura da Betano")
        print("2. Analisar estrutura da Bet365")
        print("3. Extrair dados de exemplo (Betano)")
        print("4. Extrair dados de exemplo (Bet365)")
        print("5. Sair")
        
        choice = input("\nEscolha uma opção (1-5): ").strip()
        
        if choice == "1":
            scraper = DebugScraper()
            scraper.debug_betano_structure()
            scraper.close()
            
        elif choice == "2":
            scraper = DebugScraper()
            scraper.debug_bet365_structure()
            scraper.close()
            
        elif choice == "3":
            scraper = DebugScraper()
            scraper.driver.get('https://www.betano.bet.br/live')
            time.sleep(5)
            data = scraper.extract_sample_data()
            scraper.save_debug_data(data, 'betano_debug_data.json')
            scraper.close()
            
        elif choice == "4":
            scraper = DebugScraper()
            scraper.driver.get('https://www.bet365.bet.br/#/IP/B1')
            time.sleep(5)
            data = scraper.extract_sample_data()
            scraper.save_debug_data(data, 'bet365_debug_data.json')
            scraper.close()
            
        elif choice == "5":
            print("👋 Saindo...")
            break
            
        else:
            print("❌ Opção inválida!")

if __name__ == "__main__":
    main()
