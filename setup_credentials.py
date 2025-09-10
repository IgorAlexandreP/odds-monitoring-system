"""
Script para configurar credenciais das casas de apostas
"""
import os

def setup_credentials():
    """Configura as credenciais das casas de apostas"""
    print("🔐 CONFIGURAÇÃO DE CREDENCIAIS")
    print("=" * 50)
    
    # Cria arquivo .env
    env_content = """# Configurações do Sistema de Apostas
# Preencha com suas credenciais reais

# Telegram (opcional - para notificações)
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=

# Credenciais das Casas de Apostas
# IMPORTANTE: Configure suas credenciais reais

# Bet365
BET365_USERNAME=seu_usuario_bet365
BET365_PASSWORD=sua_senha_bet365

# Betano
BETANO_USERNAME=seu_usuario_betano
BETANO_PASSWORD=sua_senha_betano

# Sportingbet (desabilitada por enquanto)
SPORTINGBET_USERNAME=
SPORTINGBET_PASSWORD=

# Configurações de Banca (opcional - padrões em config.py)
# INITIAL_CAPITAL=200.0
# MAX_BET_PERCENTAGE=0.01
# DAILY_STOP_LOSS=0.02
# MONTHLY_TARGET=0.10
"""
    
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print("✅ Arquivo .env criado!")
    print("\n📝 PRÓXIMOS PASSOS:")
    print("1. Abra o arquivo .env")
    print("2. Substitua 'seu_usuario_bet365' pelo seu usuário real")
    print("3. Substitua 'sua_senha_bet365' pela sua senha real")
    print("4. Substitua 'seu_usuario_betano' pelo seu usuário real")
    print("5. Substitua 'sua_senha_betano' pela sua senha real")
    print("\n⚠️  IMPORTANTE:")
    print("- Use credenciais reais das suas contas")
    print("- Mantenha o arquivo .env seguro")
    print("- Não compartilhe suas credenciais")
    
    print("\n🎯 CONFIGURAÇÃO ATUAL:")
    print("- Betano: ✅ Ativa (sua conta principal)")
    print("- Bet365: ✅ Ativa (conta secundária)")
    print("- Sportingbet: ❌ Desabilitada")
    print("\n💰 DISTRIBUIÇÃO RECOMENDADA DO CAPITAL (R$ 200):")
    print("- Betano: R$ 100")
    print("- Bet365: R$ 100")
    
    print("\n🚀 APÓS CONFIGURAR AS CREDENCIAIS:")
    print("Execute: python main.py")

if __name__ == "__main__":
    setup_credentials()
