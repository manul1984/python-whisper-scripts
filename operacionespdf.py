import pymupdf
from pathlib import Path

CARPETA_BASE = Path(__file__).resolve().parent
CARPETA_RESULTADOS = CARPETA_BASE / "Resultados"

def limpiar_ruta(ruta):
    return ruta.strip().strip("'").strip('"')

def ruta_salida_pdf(nombre_archivo):
    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    return CARPETA_RESULTADOS / nombre_archivo

def convertir_paginas(texto):
    paginas = set()
    partes = texto.replace(" ", "").split(",")

    for parte in partes:
        if "-" in parte:
            inicio, fin = parte.split("-")
            for p in range(int(inicio), int(fin) + 1):
                paginas.add(p)
        else:
            paginas.add(int(parte))

    return sorted(paginas)

def extraer_paginas(doc, pdf_path):
    print("\nEjemplo: 1,3,5-8,12")
    seleccion = input("Indica las páginas que quieres extraer: ")

    paginas = convertir_paginas(seleccion)
    nuevo_pdf = pymupdf.open()

    for pagina in paginas:
        if 1 <= pagina <= len(doc):
            nuevo_pdf.insert_pdf(doc, from_page=pagina - 1, to_page=pagina - 1)
        else:
            print(f"Página fuera de rango: {pagina}")

    salida = ruta_salida_pdf(pdf_path.stem + "_extraido.pdf")
    nuevo_pdf.save(salida)
    nuevo_pdf.close()

    print(f"\nPDF creado: {salida}")

def dividir_en_dos(doc, pdf_path):
    corte = int(input("\n¿Después de qué página quieres dividir el PDF?: "))

    if corte < 1 or corte >= len(doc):
        print("Número inválido.")
        return

    parte1 = pymupdf.open()
    parte2 = pymupdf.open()

    parte1.insert_pdf(doc, from_page=0, to_page=corte - 1)
    parte2.insert_pdf(doc, from_page=corte, to_page=len(doc) - 1)

    salida1 = ruta_salida_pdf(pdf_path.stem + "_parte1.pdf")
    salida2 = ruta_salida_pdf(pdf_path.stem + "_parte2.pdf")

    parte1.save(salida1)
    parte2.save(salida2)

    parte1.close()
    parte2.close()

    print(f"\nPDF 1 creado: {salida1}")
    print(f"PDF 2 creado: {salida2}")

def extraer_rango(doc, pdf_path):
    inicio = int(input("\nPágina inicial: "))
    fin = int(input("Página final: "))

    if inicio < 1 or fin > len(doc) or inicio > fin:
        print("Rango inválido.")
        return

    nuevo_pdf = pymupdf.open()
    nuevo_pdf.insert_pdf(doc, from_page=inicio - 1, to_page=fin - 1)

    salida = ruta_salida_pdf(
        f"{pdf_path.stem}_paginas_{inicio}_a_{fin}.pdf"
    )

    nuevo_pdf.save(salida)
    nuevo_pdf.close()

    print(f"\nPDF creado: {salida}")

def main():
    print("====================================")
    print("          DIVISOR DE PDF")
    print("====================================")

    ruta = input("\nArrastra aquí el PDF o escribe su ruta: ")
    pdf_path = Path(limpiar_ruta(ruta))

    if not pdf_path.exists():
        print("\nNo se encontró el archivo.")
        return

    doc = pymupdf.open(pdf_path)

    print(f"\nEl PDF tiene {len(doc)} páginas.")

    while True:
        print("\n¿Qué deseas hacer?")
        print("1. Extraer páginas específicas")
        print("2. Dividir el PDF en dos partes")
        print("3. Extraer un rango continuo")
        print("4. Salir")

        opcion = input("\nElige una opción: ")

        if opcion == "1":
            extraer_paginas(doc, pdf_path)
        elif opcion == "2":
            dividir_en_dos(doc, pdf_path)
        elif opcion == "3":
            extraer_rango(doc, pdf_path)
        elif opcion == "4":
            print("\nPrograma finalizado.")
            break
        else:
            print("\nOpción no válida.")

    doc.close()

if __name__ == "__main__":
    main()
