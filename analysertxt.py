import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

PASTA_DOWNLOADS = Path.home() / "Downloads"
REGEX_PALAVRA = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")

STOPWORDS_EXTRAS = {
    "ser", "ter", "assim", "pode", "podem", "ainda", "porque", "então",
    "sobre", "cada", "outro", "outra", "outros", "outras", "além", "apenas",
}

STOPWORDS_BASICAS = {
    "a", "o", "as", "os", "um", "uma", "uns", "umas", "de", "do", "da", "dos",
    "das", "em", "no", "na", "nos", "nas", "e", "ou", "que", "se", "para",
    "por", "com", "sem", "ao", "aos", "à", "às", "é", "são", "foi", "mais",
    "como", "mas", "seu", "sua", "seus", "suas", "não", "já", "também",
}


def carregar_stopwords():
    try:
        from nltk.corpus import stopwords
        try:
            base = set(stopwords.words("portuguese"))
        except LookupError:
            import nltk
            nltk.download("stopwords", quiet=True)
            base = set(stopwords.words("portuguese"))
    except Exception:
        print("Aviso: NLTK indisponível, usando lista básica de stopwords.")
        base = set(STOPWORDS_BASICAS)
    return base | STOPWORDS_EXTRAS


def escolher_pdf(nome, pasta):
    """Procura PDFs na pasta e devolve o escolhido (ou None)."""
    nome = nome.strip(" \"'")
    if nome.lower().endswith(".pdf"):
        nome = nome[:-4]
    if not nome:
        print("Nome vazio.")
        return None

    encontrados = [
        arq for arq in pasta.glob("*.[pP][dD][fF]")
        if nome.lower() in arq.name.lower()
    ]

    if not encontrados:
        print(f"Não encontrado '{nome}' em {pasta}, verifique a grafia.")
        return None
    if len(encontrados) == 1:
        return encontrados[0]

    for i, arq in enumerate(encontrados, start=1):
        print(f"[{i}] {arq.name}")
    while True:
        try:
            escolha = int(input("Qual deseja abrir? ")) - 1
        except ValueError:
            print("Erro: digite um número inteiro válido.")
            continue
        if 0 <= escolha < len(encontrados):
            return encontrados[escolha]
        print(f"Erro: escolha um número entre 1 e {len(encontrados)}.")


def extrair_paginas(caminho):
    leitor = PdfReader(caminho)
    paginas = []
    for pagina in leitor.pages:
        try:
            paginas.append(pagina.extract_text() or "")
        except Exception:
            paginas.append("") 
    return paginas


def tokenizar(texto):
    return REGEX_PALAVRA.findall(texto.lower())


def filtrar(palavras, stopwords, tam_min):
    return [p for p in palavras if p not in stopwords and len(p) >= tam_min]


def media_palavras_por_frase(texto):
    frases = [f for f in re.split(r"[.!?]+\s", texto) if f.strip()]
    if not frases:
        return 0.0
    total = sum(len(tokenizar(f)) for f in frases)
    return total / len(frases)


def imprimir_top(titulo, contagem, n):
    print(f"\n=== {titulo} ===")
    for palavra, qtd in contagem.most_common(n):
        print(f"{palavra:<20} {qtd}")


def imprimir_lado_a_lado(antes, depois, n):
    print(f"\n{'ANTES (bruto)':<28}{'DEPOIS (sem stopwords)'}")
    print("-" * 56)
    topo_a = antes.most_common(n)
    topo_d = depois.most_common(n)
    for i in range(n):
        a = f"{topo_a[i][0]}: {topo_a[i][1]}" if i < len(topo_a) else ""
        d = f"{topo_d[i][0]}: {topo_d[i][1]}" if i < len(topo_d) else ""
        print(f"{a:<28}{d}")


def salvar_csv(contagem, destino):
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.writer(f)
        escritor.writerow(["palavra", "quantidade"])
        escritor.writerows(contagem.most_common())
    print(f"\nFrequências salvas em: {destino}")


def main():
    parser = argparse.ArgumentParser(description="Analisador de texto de PDFs")
    parser.add_argument("nome", nargs="?", help="nome (ou pedaço) do PDF")
    parser.add_argument("--pasta", type=Path, default=PASTA_DOWNLOADS,
                        help="pasta onde procurar (padrão: Downloads)")
    parser.add_argument("--top", type=int, default=10, help="tamanho do ranking")
    parser.add_argument("--min-len", type=int, default=2,
                        help="tamanho mínimo da palavra (use 1 para manter 'x', 'n')")
    parser.add_argument("--csv", action="store_true",
                        help="salvar frequências completas em CSV")
    args = parser.parse_args()

    nome = args.nome or input("Nome do PDF: ")
    pdf = escolher_pdf(nome, args.pasta)
    if not pdf:
        sys.exit("Nenhum PDF foi escolhido. Encerrando o programa.")

    print(f"\nAbrindo: {pdf.name}\n")
    paginas = extrair_paginas(pdf)
    vazias = sum(1 for p in paginas if not p.strip())
    texto_final = "\n".join(paginas)

    print(f"Páginas: {len(paginas)} | vazias: {vazias}")
    print(f"Tamanho do texto: {len(texto_final)} caracteres")
    if paginas and vazias / len(paginas) > 0.3:
        print("Aviso: muitas páginas sem texto. Pode ser scan sem OCR "
              "(veja o ocrmypdf).")
    if not texto_final.strip():
        sys.exit("Nenhum texto extraído. Encerrando.")

    stopwords = carregar_stopwords()
    palavras = tokenizar(texto_final)
    filtradas = filtrar(palavras, stopwords, args.min_len)

    contagem_bruta = Counter(palavras)
    contagem = Counter(filtradas)

    imprimir_lado_a_lado(contagem_bruta, contagem, args.top)

    print("\n=== Estatísticas ===")
    print(f"Total de palavras:        {len(palavras)}")
    print(f"Palavras únicas:          {len(contagem_bruta)}")
    if palavras:
        riqueza = len(contagem_bruta) / len(palavras)
        print(f"Riqueza de vocabulário:   {riqueza:.3f}")
    print(f"Média de palavras/frase:  {media_palavras_por_frase(texto_final):.1f}")

    # Bigramas (sobre as palavras já filtradas)
    bigramas = Counter(zip(filtradas, filtradas[1:]))
    print("\n=== Bigramas mais comuns ===")
    for (a, b), qtd in bigramas.most_common(args.top):
        print(f"{a} {b:<20} {qtd}")

    if args.csv:
        salvar_csv(contagem, pdf.with_suffix(".frequencias.csv").name)


if __name__ == "__main__":
    main()