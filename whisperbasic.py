import whisper
from pathlib import Path

CARPETA_BASE = Path(__file__).resolve().parent
CARPETA_RESULTADOS = CARPETA_BASE / "Resultados"

audio = input("Arrastra aquí el audio y presiona Enter: ").strip().strip('"').strip("'")

modelo = whisper.load_model("tiny")

resultado = modelo.transcribe(audio, language="es")

CARPETA_RESULTADOS.mkdir(exist_ok=True)
salida = CARPETA_RESULTADOS / Path(audio).with_suffix(".md").name

with open(salida, "w", encoding="utf-8") as f:
    f.write(resultado["text"])

print(f"\nTranscripción guardada en:\n{salida}")
