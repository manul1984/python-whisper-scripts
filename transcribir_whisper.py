import urllib.error
import whisper
from pathlib import Path

# Para Word y PDF necesitas instalar:
# python3 -m pip install python-docx reportlab

CARPETA_BASE = Path(__file__).resolve().parent
CARPETA_INSUMOS = CARPETA_BASE / "Insumos"
CARPETA_RESULTADOS = CARPETA_BASE / "Resultados"
MODELO_WHISPER = "tiny"

def limpiar_ruta(ruta):
    ruta = ruta.strip()
    ruta = ruta.replace("\\ ", " ")
    ruta = ruta.strip("'").strip('"')
    return Path(ruta).expanduser()

def resolver_audio(ruta_audio):
    if ruta_audio.is_absolute():
        return ruta_audio

    if ruta_audio.parent != Path("."):
        return CARPETA_BASE / ruta_audio

    return CARPETA_INSUMOS / ruta_audio

def ruta_salida(nombre_archivo):
    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    return CARPETA_RESULTADOS / nombre_archivo

def guardar_md(texto, salida):
    with open(salida, "w", encoding="utf-8") as f:
        f.write("# Transcripción\n\n")
        f.write(texto)

def guardar_word(texto, salida):
    from docx import Document
    doc = Document()
    doc.add_heading("Transcripción", level=1)
    doc.add_paragraph(texto)
    doc.save(salida)

def guardar_pdf(texto, salida):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    doc = SimpleDocTemplate(str(salida), pagesize=A4)
    styles = getSampleStyleSheet()
    contenido = []

    contenido.append(Paragraph("Transcripción", styles["Title"]))
    contenido.append(Spacer(1, 12))

    for parrafo in texto.split("\n"):
        contenido.append(Paragraph(parrafo, styles["BodyText"]))
        contenido.append(Spacer(1, 8))

    doc.build(contenido)

def main():
    print("=== TRANSCRIPTOR CON WHISPER ===")
    print("Puedes escribir la ruta del audio o arrastrar el archivo a esta Terminal.")
    print("Ejemplo: /Users/manuel/Desktop/audio.mp3")
    print()

    ruta_audio = limpiar_ruta(
        input("Arrastra o escribe aquí el archivo de audio y presiona ENTER: ")
    )
    ruta_audio = resolver_audio(ruta_audio)

    if not ruta_audio.exists():
        print("ERROR: No se encontró el archivo.")
        print("Ruta recibida:", ruta_audio)
        return

    print()
    print("¿Cómo quieres ver la transcripción?")
    print("1. Mostrar todo al final")
    print("2. Ir mostrando segmentos en la Terminal")
    opcion_vista = input("Opción: ")

    print()
    print(f"Cargando modelo Whisper: {MODELO_WHISPER}")
    try:
        modelo = whisper.load_model(MODELO_WHISPER)
    except urllib.error.URLError:
        print("ERROR: Whisper está instalado, pero el modelo no está descargado.")
        print("Conéctate a internet y ejecuta de nuevo el script para descargarlo.")
        print(f"Modelo solicitado: {MODELO_WHISPER}")
        return

    if opcion_vista == "2":
        print("Transcribiendo audio. Se mostrarán segmentos mientras avanza...")
    else:
        print("Transcribiendo audio. Espera...")

    resultado = modelo.transcribe(
        str(ruta_audio),
        language="es",
        verbose=(opcion_vista == "2")
    )

    texto = resultado["text"].strip()

    print()
    print("=== TRANSCRIPCIÓN COMPLETA ===")
    print(texto)

    nombre_base = ruta_audio.stem

    print()
    print("¿Qué archivo quieres generar?")
    print("1. Markdown .md")
    print("2. Word .docx")
    print("3. PDF .pdf")
    print("4. Todos")
    print("5. Ninguno")
    opcion_salida = input("Opción: ")

    if opcion_salida == "1" or opcion_salida == "4":
        salida_md = ruta_salida(f"{nombre_base}_transcripcion.md")
        guardar_md(texto, salida_md)
        print("Archivo MD creado:", salida_md)

    if opcion_salida == "2" or opcion_salida == "4":
        salida_word = ruta_salida(f"{nombre_base}_transcripcion.docx")
        guardar_word(texto, salida_word)
        print("Archivo Word creado:", salida_word)

    if opcion_salida == "3" or opcion_salida == "4":
        salida_pdf = ruta_salida(f"{nombre_base}_transcripcion.pdf")
        guardar_pdf(texto, salida_pdf)
        print("Archivo PDF creado:", salida_pdf)

    print()
    print("Proceso terminado.")

if __name__ == "__main__":
    main()
