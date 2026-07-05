# 📅 Agendador de Atualizações - Apontamentos Cabofix

## O que foi criado?

### Arquivos:
1. **scheduler_apontamentos.py** - Script Python que agenda automaticamente as execuções
2. **iniciar_agendador.bat** - Atalho para iniciar o agendador facilmente

## 🚀 Como usar?

### Opção 1: Execução Manual Rápida
Clique duas vezes em `iniciar_agendador.bat` para iniciar o agendador.

### Opção 2: Agendador de Tarefas do Windows (RECOMENDADO)

Para que o script execute automaticamente mesmo quando você não está usando o PC:

#### Passo a passo:

1. **Abra o Agendador de Tarefas:**
   - Pressione `⊞ + R`
   - Digite: `taskscheduler`
   - Clique em "OK"

2. **Crie uma nova tarefa:**
   - À direita: "Criar Tarefa Básica..."
   - Nome: `Agendador Apontamentos Cabofix`
   - Descrição: `Executa atualização do banco de dados Cabofix automaticamente`
   - ✅ Marque: "Executar com privilégios mais elevados"

3. **Configurar Gatilho:**
   - Clique em "Próximo"
   - Selecione: "Iniciar uma tarefa em uma hora específica"
   - Escolha "Diariamente"
   - Horário: **08:00** (escolha o horário desejado)
   - Clique "Próximo"

4. **Configurar Ação:**
   - Selecione: "Iniciar um programa"
   - **Programa/script:**
     ```
     C:\Windows\System32\cmd.exe
     ```
   - **Adicionar argumentos:**
     ```
     /c "G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects\iniciar_agendador.bat"
     ```
   - **Iniciar em (opcional):**
     ```
     G:\Meu Drive\01_Portfólio_Rogério_Hatsuo_Yoshitake\03_Projetos\00_Projetos_Pessoais\Python_Projects
     ```

5. **Finalizar:**
   - Clique "Próximo"
   - Revise as configurações
   - Clique "Concluir"

## ⚙️ Como Customizar os Horários?

Abra `scheduler_apontamentos.py` e modifique a seção:

```python
# Defina os horários de execução (formato 24h)
HORARIOS_EXECUCAO = [
    "08:00",  # 8 da manhã
    "12:00",  # 12 do meio-dia
    "18:00",  # 6 da tarde
    # Adicione mais horários conforme necessário
]
```

**Exemplos de horários:**
- `"06:00"` → 6 da manhã
- `"14:30"` → 14h30 (2h30 da tarde)
- `"23:59"` → 23h59 (quase meia-noite)

## 📊 O que o agendador faz?

1. ✅ Executa `05_Scrapping_Apont_Prod_Cabofix.py` nos horários definidos
2. ✅ Extrai dados da planilha Google
3. ✅ Insere no SQL Server da Cabofix
4. ✅ Log de cada execução com data/hora
5. ✅ Tratamento de erros automático

## 🔍 Monitorar Execuções

As execuções aparecerão no console com:
- ✅ Horário de início
- ✅ Status (sucesso ou erro)
- ✅ Timestamps de cada operação

## ⚠️ Importante

1. O PC deve estar **ligado** nos horários programados
2. Certifique-se que o SQL Server está **sempre disponível**
3. Verifique se a URL da planilha Google está sempre acessível
4. Credenciais Windows devem estar válidas

## ❌ Solução de Problemas

**Se não executar:**
- Verifique se o arquivo `05_Scrapping_Apont_Prod_Cabofix.py` existe
- Confirme permissões do arquivo no Agendador de Tarefas
- Teste manualmente: clique em `iniciar_agendador.bat`

**Se houver erros no SQL:**
- Verifique a conexão com o servidor SQL Server
- Confirme credenciais Windows

## 📝 Notas

- O agendador verifica execuções a cada 60 segundos
- Timeout configurado para 10 minutos por execução
- Totalmente automático e sem intervenção necessária
