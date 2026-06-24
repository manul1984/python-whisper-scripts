import sys
from pathlib import Path
from urllib.parse import unquote, urlparse
from zipfile import BadZipFile, ZipFile
import xml.etree.ElementTree as ET

import pymupdf  # PyMuPDF

EXTENSIONES_PERMITIDAS = {".pdf", ".docx"}
WORD_NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
CARPETA_BASE = Path(__file__).resolve().parent
CARPETA_INSUMOS = CARPETA_BASE / "Insumos"
CARPETA_RESULTADOS = CARPETA_BASE / "Resultados"


def limpiar_ruta(entrada):
    entrada = entrada.strip()

    if not entrada:
        return None

    if (entrada.startswith('"') and entrada.endswith('"')) or (
        entrada.startswith("'") and entrada.endswith("'")
    ):
        entrada = entrada[1:-1]

    entrada = entrada.replace("\\ ", " ")

    if entrada.startswith("file://"):
        ruta_url = urlparse(entrada)
        entrada = unquote(ruta_url.path)

    return Path(entrada).expanduser()


def resolver_archivo(archivo_path):
    if archivo_path.is_absolute():
        return archivo_path

    if archivo_path.parent != Path("."):
        return CARPETA_BASE / archivo_path

    return CARPETA_INSUMOS / archivo_path


def validar_archivo(archivo_path):
    if not archivo_path.exists():
        print(f"No se encontro el archivo: {archivo_path}")
        return False

    if not archivo_path.is_file():
        print("La ruta indicada no es un archivo.")
        return False

    if archivo_path.suffix.lower() not in EXTENSIONES_PERMITIDAS:
        print("El archivo debe tener extension .pdf o .docx")
        return False

    return True


def pedir_archivo():
    print("Convertidor de PDF o Word a Markdown")
    print("Escribe el nombre del archivo o arrastralo a esta terminal.")
    print("Si escribes solo el nombre, se buscara en la carpeta Insumos.")
    print("Formatos aceptados: .pdf, .docx")

    while True:
        entrada = input("\nArchivo: ")
        archivo_path = limpiar_ruta(entrada)

        if archivo_path is None:
            print("Ingresa un archivo PDF o Word.")
            continue

        archivo_path = resolver_archivo(archivo_path)

        if validar_archivo(archivo_path):
            return archivo_path


def ruta_salida_md(archivo_path):
    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    return CARPETA_RESULTADOS / archivo_path.with_suffix(".md").name


def convertir_pdf_a_md(pdf_path, md_path):
    contenido = []

    with pymupdf.open(pdf_path) as doc:
        total_paginas = len(doc)

        for pagina_num, pagina in enumerate(doc, start=1):
            print(f"Convirtiendo pagina {pagina_num} de {total_paginas}...")
            texto = pagina.get_text().strip()
            contenido.append(f"# Pagina {pagina_num}\n\n{texto}")

    print("Guardando archivo Markdown...")
    md_path.write_text("\n\n".join(contenido), encoding="utf-8")
    return md_path


def texto_de_parrafo(parrafo):
    partes = []

    for nodo in parrafo.iter():
        if nodo.tag == f"{{{WORD_NS['w']}}}t" and nodo.text:
            partes.append(nodo.text)
        elif nodo.tag == f"{{{WORD_NS['w']}}}tab":
            partes.append("\t")
        elif nodo.tag == f"{{{WORD_NS['w']}}}br":
            partes.append("\n")

    return "".join(partes).strip()


def convertir_docx_a_md(docx_path, md_path):
    print("Leyendo archivo Word...")

    try:
        with ZipFile(docx_path) as archivo_docx:
            xml_documento = archivo_docx.read("word/document.xml")
    except (BadZipFile, KeyError):
        raise ValueError("No se pudo leer el archivo Word. Verifica que sea un .docx valido.")

    raiz = ET.fromstring(xml_documento)
    contenido = []

    for elemento in raiz.findall(".//w:body/*", WORD_NS):
        if elemento.tag == f"{{{WORD_NS['w']}}}p":
            texto = texto_de_parrafo(elemento)
            if texto:
                contenido.append(texto)
        elif elemento.tag == f"{{{WORD_NS['w']}}}tbl":
            for fila in elemento.findall(".//w:tr", WORD_NS):
                celdas = []
                for celda in fila.findall("./w:tc", WORD_NS):
                    textos = [
                        texto_de_parrafo(parrafo)
                        for parrafo in celda.findall(".//w:p", WORD_NS)
                    ]
                    celdas.append(" ".join(texto for texto in textos if texto))

                if celdas:
                    contenido.append("| " + " | ".join(celdas) + " |")

    print("Guardando archivo Markdown...")
    md_path.write_text("\n\n".join(contenido), encoding="utf-8")
    return md_path


def convertir_archivo_a_md(archivo_path):
    extension = archivo_path.suffix.lower()
    md_path = ruta_salida_md(archivo_path)

    if extension == ".pdf":
        return convertir_pdf_a_md(archivo_path, md_path)

    if extension == ".docx":
        return convertir_docx_a_md(archivo_path, md_path)

    raise ValueError("Formato no soportado. Usa un archivo .pdf o .docx.")


def main():
    try:
        archivo_path = limpiar_ruta(" ".join(sys.argv[1:])) if len(sys.argv) > 1 else None

        if archivo_path is None:
            archivo_path = pedir_archivo()
        else:
            archivo_path = resolver_archivo(archivo_path)

        if not validar_archivo(archivo_path):
            print("El archivo indicado no existe o no tiene un formato valido.")
            archivo_path = pedir_archivo()

        md_path = convertir_archivo_a_md(archivo_path)
        print(f"\nArchivo creado: {md_path}")
    except ValueError as error:
        print(f"\nError: {error}")
    except KeyboardInterrupt:
        print("\nOperacion cancelada.")


if __name__ == "__main__":
    main()
