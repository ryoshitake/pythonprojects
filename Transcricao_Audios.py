import whisper
import os
import time
import threading
import sys

def contador(inicio):
    while True:
        decorrido = time.perf_counter() - inicio
        mins, secs = divmod(int(decorrido), 60)
        horas, mins = divmod(mins, 60)
        sys.stdout.write(
            f"\r⏳ Transcrevendo... Tempo decorrido: {horas:02d}:{mins:02d}:{secs:02d}"
        )
        sys.stdout.flush()
        time.sleep(1)

# Início do tempo
inicio = time.perf_counter()

# Thread do contador
thread = threading.Thread(target=contador, args=(inicio,), daemon=True)
thread.start()

# Carrega modelo
model = whisper.load_model("small")

# Caminhos (ATENÇÃO: Ajuste o caminho do áudio conforme seu ambiente)
audio_path = r"C:\Users\roger\OneDrive\Documentos\Gravações de som\Gravando.mp3"
pasta_audio = os.path.dirname(audio_path)
output_path = os.path.join(pasta_audio, "transcricao.txt")

# Transcrição
result = model.transcribe(
    audio_path,
    language="pt",
    fp16=False
)

# Salva resultado
with open(output_path, "w", encoding="utf-8") as f:
    f.write(result["text"])

# Final
tempo_total = time.perf_counter() - inicio
print(f"\n✅ Transcrição concluída em {tempo_total:.2f} segundos")