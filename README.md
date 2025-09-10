# Sistema de Apostas Automatizadas com IA

Sistema inteligente para detecção e execução automática de oportunidades de arbitragem em apostas esportivas, focado em **evitar prejuízo** e garantir lucro consistente.

## 🎯 Objetivo

Desenvolver um sistema que:
- ✅ **NUNCA saia no prejuízo** ao final de 30 dias
- ✅ Funcione com orçamento inicial de R$ 200
- ✅ Automatize apostas e retiradas
- ✅ Use arbitragem como estratégia principal
- ✅ Tenha proteções rigorosas contra perdas

## 🏗️ Arquitetura do Sistema

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Scraping  │    │  Detector de    │    │   Gestão de     │
│   (Coleta Odds) │───▶│  Arbitragem     │───▶│     Risco       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Automação     │    │   Banco de      │    │   Execução      │
│   de Apostas    │    │     Dados       │    │   Automática    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Componentes Principais

### 1. **OddsScraper** (`odds_scraper.py`)
- Coleta odds em tempo real de múltiplas casas de apostas
- Web scraping com Selenium
- Suporte para Bet365, Betano, Sportingbet

### 2. **ArbitrageDetector** (`arbitrage_detector.py`)
- Detecta oportunidades de arbitragem
- Calcula lucro garantido
- Valida viabilidade das apostas

### 3. **RiskManager** (`risk_manager.py`)
- Gestão rigorosa de risco
- Stop loss diário (2% da banca)
- Máximo 1% da banca por aposta
- Controle de perdas consecutivas

### 4. **BettingAutomation** (`betting_automation.py`)
- Automação de login e apostas
- Execução simultânea em múltiplas casas
- Integração com APIs das casas

### 5. **DatabaseManager** (`database.py`)
- Armazenamento de oportunidades
- Histórico de apostas
- Estatísticas de performance

## 🚀 Instalação

### 1. Clone o repositório
```bash
git clone <url-do-repositorio>
cd sistema-apostas-ia
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Configure as credenciais
```bash
# Copie o arquivo de exemplo
cp env_example.txt .env

# Edite o arquivo .env com suas credenciais
nano .env
```

### 4. Execute o sistema
```bash
python main.py
```

## ⚙️ Configuração

### Arquivo `.env`
```env
# Credenciais das casas de apostas
BET365_USERNAME=seu_usuario
BET365_PASSWORD=sua_senha

BETANO_USERNAME=seu_usuario
BETANO_PASSWORD=sua_senha

SPORTINGBET_USERNAME=seu_usuario
SPORTINGBET_PASSWORD=sua_senha

# Telegram (opcional)
TELEGRAM_BOT_TOKEN=seu_token
TELEGRAM_CHAT_ID=seu_chat_id
```

### Configurações de Banca (`config.py`)
```python
INITIAL_CAPITAL = 200.0        # Capital inicial
MAX_BET_PERCENTAGE = 0.01      # Máximo 1% da banca por aposta
DAILY_STOP_LOSS = 0.02         # Stop loss diário de 2%
MONTHLY_TARGET = 0.10          # Meta de 10% ao mês
```

## 📊 Estratégia de Arbitragem

### Como Funciona
1. **Coleta de Odds**: Sistema monitora odds de múltiplas casas
2. **Detecção**: Identifica discrepâncias que geram arbitragem
3. **Cálculo**: Determina valores de aposta para lucro garantido
4. **Execução**: Coloca apostas simultâneas em ambas as casas
5. **Lucro**: Retorna lucro independente do resultado

### Exemplo Prático
```
Casa A: Time X ganha @ 2.10
Casa B: Time Y ganha @ 2.10

Aposta: R$ 100 em cada casa
Retorno garantido: R$ 210
Lucro: R$ 10 (5%)
```

## 🛡️ Proteções Anti-Prejuízo

### 1. **Gestão de Banca Ultra-Conservadora**
- Máximo 1% da banca por aposta
- Stop loss diário de 2%
- Diversificação entre casas

### 2. **Controle de Risco**
- Para após 3 perdas consecutivas
- Pausa de 24h após 2 dias negativos
- Validação rigorosa de oportunidades

### 3. **Monitoramento Contínuo**
- Logs detalhados de todas as operações
- Estatísticas em tempo real
- Alertas de risco

## 📈 Expectativas Realistas

### Cenário Conservador
- **80% dos meses**: Positivos
- **20% dos meses**: Neutros (0% a -2%)
- **0% dos meses**: Prejuízo significativo
- **ROI médio**: 10-20% ao mês

### Exemplo de Mês Típico
```
Semana 1: +R$ 8 (4 arbitragens)
Semana 2: +R$ 6 (3 arbitragens)
Semana 3: +R$ 7 (3 arbitragens + 1 value)
Semana 4: +R$ 9 (4 arbitragens)
Total: +R$ 30 (15% de lucro)
```

## 🔧 Uso

### Execução Manual
```python
from main import BettingSystem

system = BettingSystem()
system.run_cycle()  # Executa um ciclo
```

### Execução Contínua
```python
system = BettingSystem()
system.start_system()  # Executa continuamente
```

### Monitoramento
```python
# Ver estatísticas
metrics = system.risk_manager.get_risk_metrics()
print(f"Saldo: R$ {metrics['current_balance']:.2f}")
print(f"Lucro mensal: {metrics['monthly_profit_percentage']:.2f}%")
```

## 📝 Logs

O sistema gera logs detalhados em:
- **Console**: Logs em tempo real
- **Arquivo**: `betting_system.log`
- **Banco**: Histórico completo de operações

## ⚠️ Avisos Importantes

### Riscos
- Apostas esportivas envolvem risco
- Nenhuma estratégia garante lucro 100% do tempo
- Requer monitoramento constante

### Legalidade
- Verifique leis locais sobre apostas
- Use apenas em casas regulamentadas
- Mantenha registros para fins fiscais

### Limitações
- Casas podem limitar/banir contas de arbitragem
- Oportunidades são raras e de curta duração
- Requer capital em múltiplas casas

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto é para fins educacionais. Use por sua conta e risco.

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs do sistema
2. Consulte a documentação
3. Abra uma issue no GitHub

---

**⚠️ DISCLAIMER**: Este sistema é para fins educacionais. Apostas esportivas envolvem risco de perda financeira. Use por sua conta e risco.
