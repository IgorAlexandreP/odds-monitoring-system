# 🚀 INSTRUÇÕES PARA USAR O SISTEMA COM CHROME

## 📋 Passo a Passo:

### 1. **Feche o Chrome Completamente**
- Feche todas as abas do Chrome
- Certifique-se que não há processos do Chrome rodando

### 2. **Inicie o Chrome com Debug**
Execute o arquivo: `start_chrome_debug.bat`
- Isso abrirá o Chrome com debug habilitado
- O Chrome será iniciado em modo especial

### 3. **Faça Login nas Casas de Apostas**
- Acesse: https://www.betano.bet.br/
- Faça login na sua conta
- Acesse: https://www.bet365.bet.br/#/HO/
- Faça login na sua conta

### 4. **Execute o Sistema**
```bash
python chrome_connected.py
```

## 🎯 O que o Sistema Faz:

1. **Conecta ao Chrome** que você já tem aberto
2. **Coleta odds** das casas logadas
3. **Detecta arbitragem** entre as casas
4. **Calcula lucro garantido**
5. **Mostra oportunidades** viáveis

## 💰 Configuração Atual:

- **Capital**: R$ 50 em cada conta
- **Máximo por aposta**: R$ 1 (2% da banca)
- **Stop loss diário**: R$ 2.50 (5% da banca)
- **Meta mensal**: R$ 20 (20% de lucro)

## ⚠️ Importante:

- **Modo SIMULAÇÃO**: Nenhuma aposta real será feita
- **Apenas detecta** oportunidades
- **Mostra lucro garantido** de cada oportunidade
- **Sistema 24/7** seguindo suas regras

## 🔧 Se Der Erro:

1. **Chrome não conecta**: Execute `start_chrome_debug.bat` novamente
2. **Login perdido**: Faça login novamente nas casas
3. **Nenhuma odds**: Aguarde alguns minutos e tente novamente

## 📊 Resultado Esperado:

```
🎉 ENCONTRADAS 2 OPORTUNIDADES!

✅ OPORTUNIDADE 1 (VIÁVEL):
   Evento: Flamengo vs Vasco
   Casas: betano vs bet365
   Lucro: 3.5%
   Investimento: R$ 2.00
   💰 Lucro garantido: R$ 0.07

🎊 RESULTADO: 1 OPORTUNIDADES VIÁVEIS!
✅ Sistema funcionando perfeitamente!
🚀 Pronto para executar apostas reais!
```
