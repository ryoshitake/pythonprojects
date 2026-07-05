import schedule
import time
import subprocess
import sys
from datetime import datetime

# ============================================
# CONFIGURAÇÕES DE AGENDAMENTO
# ============================================
SCRIPT_PRINCIPAL = "05_Scrapping_Apont_Prod_Cabofix.py"

# Defina os horários de execução (formato 24h)
HORARIOS_EXECUCAO = [
    "08:00",  # 8 da manhã
    "12:00",  # 12 do meio-dia
    "18:00",  # 6 da tarde
    # Adicione mais horários conforme necessário
]

# ============================================
# FUNÇÕES
# ============================================

def executar_script():
    """Executa o script principal"""
    try:
        print(f"\n{'='*60}")
        print(f"🔄 Iniciando execução em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"{'='*60}")
        
        # Executa o script Python
        resultado = subprocess.run(
            [sys.executable, SCRIPT_PRINCIPAL],
            capture_output=True,
            text=True,
            timeout=600  # 10 minutos de timeout
        )
        
        if resultado.returncode == 0:
            print("✅ Execução concluída com sucesso!")
        else:
            print(f"❌ Erro na execução:\n{resultado.stderr}")
            
    except subprocess.TimeoutExpired:
        print(f"⏱️ Timeout: Script levou mais de 10 minutos para executar")
    except Exception as e:
        print(f"❌ Erro ao executar script: {e}")
    
    print(f"{'='*60}\n")


def agendar_horarios():
    """Agenda o script para executar nos horários definidos"""
    for horario in HORARIOS_EXECUCAO:
        schedule.every().day.at(horario).do(executar_script)
        print(f"✅ Script agendado para: {horario}")


def loop_agendador():
    """Loop principal do agendador"""
    print("\n" + "="*60)
    print("🚀 AGENDADOR DE ATUALIZAÇÕES INICIADO")
    print("="*60)
    print(f"Data/Hora atual: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    agendar_horarios()
    
    print("\n⏳ Aguardando próxima execução...\n")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Verifica a cada 60 segundos
    except KeyboardInterrupt:
        print("\n\n❌ Agendador interrompido pelo usuário")
        sys.exit(0)


# ============================================
# EXECUÇÃO
# ============================================

if __name__ == "__main__":
    try:
        loop_agendador()
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        sys.exit(1)
