# AMPARO — QR Code e phishing | arquivos do QRCode.zip
# Execute com Source no RStudio. Ajuste somente os caminhos abaixo.
# Importacao adaptada aos formatos reais; neste ZIP ha tres arquivos .bib.
# Nao filtra ano, idioma ou tipo documental e nao consulta metadados externos.
# Campos ausentes permanecem NA e nao impedem a importacao.
# A remocao de duplicados e somente a do mergeDbSources; revise a aba Removidos.

zip_entrada <- "C:/Users/alani/Desktop/TCC-SIS-Monografia/Revisão Bibliográfica ETAPAS/Código R/dados brutos/QRCode.zip"
pasta_saida <- "C:/Users/alani/Desktop/TCC-SIS-Monografia/Revisão Bibliográfica ETAPAS/Código R/saída/QRCode"

abrir_biblioshiny <- TRUE

pacotes <- c("bibliometrix", "writexl")
faltantes <- pacotes[!vapply(pacotes, requireNamespace, logical(1), quietly = TRUE)]
if (length(faltantes)) install.packages(faltantes, repos = "https://cloud.r-project.org")
library(bibliometrix)
library(writexl)

if (!file.exists(zip_entrada)) stop("ZIP nao encontrado: ", zip_entrada)
dir.create(pasta_saida, recursive = TRUE, showWarnings = FALSE)
pasta_temporaria <- tempfile("qrcode_")
dir.create(pasta_temporaria)
unzip(zip_entrada, exdir = pasta_temporaria)
entrada <- file.path(pasta_temporaria, "QRCode")
if (!dir.exists(entrada)) entrada <- pasta_temporaria

arquivo_ieee <- file.path(entrada, "Tema1_IEEE_QrCode.bib")
arquivo_scopus <- file.path(entrada, "Tema1_Scopus_QRCode.bib")
arquivo_wos <- file.path(entrada, "Tema1_WOS_QRCode.bib")

arquivos_esperados <- c(arquivo_ieee, arquivo_scopus, arquivo_wos)
faltando <- arquivos_esperados[!file.exists(arquivos_esperados)]
if (length(faltando)) {
  stop("Arquivos nao encontrados no ZIP: ", paste(basename(faltando), collapse = ", "))
}

# Le BibTeX como dado bruto, sem depender do pos-processamento do convert2df.
# Isso permite manter registros mesmo quando AU, DE, ID, C1 ou CR estao ausentes.
ler_bibtex <- function(arquivo) {
  linhas <- readLines(arquivo, encoding = "UTF-8", warn = FALSE)
  linhas <- sub("^\\ufeff", "", linhas)

  inicio <- grep("^\\s*@[[:alpha:]][[:alnum:]_-]*\\s*[({]", linhas, perl = TRUE)
  if (!length(inicio)) stop("Nenhuma entrada BibTeX encontrada em: ", arquivo)

  blocos <- character()
  atual <- character()
  profundidade <- 0L
  dentro <- FALSE

  contar_chaves <- function(x, caractere) {
    ocorrencias <- gregexpr(paste0("(?<!\\\\)", caractere), x, perl = TRUE)[[1]]
    if (length(ocorrencias) == 1L && ocorrencias[1] == -1L) 0L else length(ocorrencias)
  }

  for (linha in linhas) {
    if (!dentro && grepl("^\\s*@[[:alpha:]][[:alnum:]_-]*\\s*[({]", linha, perl = TRUE)) {
      dentro <- TRUE
      atual <- character()
      profundidade <- 0L
    }

    if (dentro) {
      atual <- c(atual, linha)
      profundidade <- profundidade + contar_chaves(linha, "\\{") - contar_chaves(linha, "\\}")

      if (profundidade <= 0L && length(atual)) {
        blocos <- c(blocos, paste(atual, collapse = "\n"))
        dentro <- FALSE
        atual <- character()
        profundidade <- 0L
      }
    }
  }

  if (dentro && length(atual)) {
    stop("Entrada BibTeX nao finalizada em: ", arquivo)
  }

  limpar_valor <- function(x) {
    x <- trimws(x)
    x <- sub(",\\s*$", "", x, perl = TRUE)
    x <- trimws(x)

    if (nchar(x) >= 2L && startsWith(x, "{") && endsWith(x, "}")) {
      x <- substr(x, 2L, nchar(x) - 1L)
    } else if (nchar(x) >= 2L && startsWith(x, "\"") && endsWith(x, "\"")) {
      x <- substr(x, 2L, nchar(x) - 1L)
    }

    trimws(x)
  }

  extrair_campos <- function(bloco) {
    primeira <- regexec("^\\s*@([[:alpha:]][[:alnum:]_-]*)\\s*[({]\\s*([^,]+),", bloco, perl = TRUE)
    cab <- regmatches(bloco, primeira)[[1]]
    if (length(cab) < 3L) stop("Cabecalho BibTeX invalido em: ", arquivo)

    tipo <- cab[2]
    chave <- trimws(cab[3])

    pos_cab <- attr(primeira[[1]], "match.length")[1]
    corpo <- substr(bloco, pos_cab + 1L, nchar(bloco))
    corpo <- sub("[})]\\s*$", "", corpo, perl = TRUE)

    padrao <- "(?m)^\\s*([[:alpha:]][[:alnum:]_.:-]*)\\s*=\\s*"
    m <- gregexpr(padrao, corpo, perl = TRUE)[[1]]

    campos <- list(ENTRYTYPE = tipo, BIBTEXKEY = chave)

    if (!(length(m) == 1L && m[1] == -1L)) {
      comprimentos <- attr(m, "match.length")
      nomes_brutos <- regmatches(corpo, gregexpr(padrao, corpo, perl = TRUE))[[1]]
      nomes <- tolower(sub(padrao, "\\1", nomes_brutos, perl = TRUE))

      for (i in seq_along(m)) {
        inicio_valor <- m[i] + comprimentos[i]
        fim_valor <- if (i < length(m)) m[i + 1L] - 1L else nchar(corpo)
        valor <- substr(corpo, inicio_valor, fim_valor)
        campos[[nomes[i]]] <- limpar_valor(valor)
      }
    }

    campos$REGISTRO_BRUTO <- bloco
    campos
  }

  registros <- lapply(blocos, extrair_campos)
  nomes <- unique(unlist(lapply(registros, names)))

  dados <- as.data.frame(setNames(lapply(nomes, function(nome) {
    vapply(registros, function(registro) {
      valor <- registro[[nome]]
      if (is.null(valor) || !length(valor) || !nzchar(trimws(valor))) NA_character_ else as.character(valor)
    }, character(1))
  }), nomes), stringsAsFactors = FALSE, check.names = FALSE)

  dados
}

# Mesmo principio do codigo de Idoso: mapeia os campos existentes e cria NA
# para os que nao existem, preservando tambem todas as colunas originais.
mapear <- function(dados, mapa, base, arquivo) {
  obter_coluna <- function(opcoes) {
    disponiveis <- opcoes[opcoes %in% names(dados)]
    if (!length(disponiveis)) return(rep(NA_character_, nrow(dados)))

    resultado <- as.character(dados[[disponiveis[1]]])
    if (length(disponiveis) > 1L) {
      for (coluna in disponiveis[-1]) {
        alternativa <- as.character(dados[[coluna]])
        usar <- (is.na(resultado) | !nzchar(trimws(resultado))) &
          !is.na(alternativa) & nzchar(trimws(alternativa))
        resultado[usar] <- alternativa[usar]
      }
    }
    resultado
  }

  resultado <- as.data.frame(setNames(lapply(mapa, obter_coluna), names(mapa)),
                             stringsAsFactors = FALSE)

  originais <- as.data.frame(lapply(dados, as.character), check.names = FALSE,
                             stringsAsFactors = FALSE)
  names(originais) <- paste0("ORIGINAL_", names(originais))

  resultado <- cbind(resultado, originais)
  resultado$DB <- base
  resultado$BASE_ORIGEM <- base
  resultado$ARQUIVO_ORIGEM <- basename(arquivo)
  resultado$LINHA_ORIGEM <- seq_len(nrow(dados))
  resultado
}

# 1. Web of Science (.bib)
wos_bruto <- ler_bibtex(arquivo_wos)
mapa_wos <- list(
  AU = c("author", "authors"),
  AF = c("author_full_names", "authorfullnames", "author"),
  TI = c("title"),
  SO = c("journal", "booktitle"),
  PY = c("year", "publication_year"),
  DI = c("doi"),
  AB = c("abstract"),
  DE = c("keywords", "author_keywords"),
  ID = c("keywords_plus", "keywords-plus"),
  DT = c("document_type", "type"),
  LA = c("language"),
  C1 = c("addresses", "address", "affiliation", "affiliations"),
  RP = c("reprint_addresses", "reprint_address"),
  CR = c("cited_references", "references"),
  TC = c("times_cited", "times-cited", "citations"),
  NR = c("cited_reference_count", "reference_count"),
  VL = c("volume"),
  IS = c("number", "issue"),
  BP = c("pages", "start_page"),
  EP = c("end_page"),
  AR = c("article_number", "art_number"),
  SN = c("issn"),
  EI = c("eissn", "e-issn"),
  PU = c("publisher"),
  J9 = c("journal_abbreviation"),
  JI = c("journal_iso_abbreviation"),
  UT = c("ut", "unique_id"),
  WC = c("wos_categories"),
  SC = c("research_areas"),
  URL = c("url")
)
wos_planilha <- mapear(wos_bruto, mapa_wos, "ISI", arquivo_wos)

# 2. IEEE (.bib)
ieee_bruto <- ler_bibtex(arquivo_ieee)
mapa_ieee <- list(
  AU = c("author", "authors"),
  TI = c("title"),
  SO = c("journal", "booktitle"),
  PY = c("year", "publication_year"),
  DI = c("doi"),
  AB = c("abstract"),
  DE = c("keywords", "author_keywords"),
  ID = c("ieee_terms", "index_terms", "indexterms"),
  C1 = c("author_affiliations", "affiliation", "affiliations", "address"),
  TC = c("article_citation_count", "citations"),
  NR = c("reference_count"),
  VL = c("volume"),
  IS = c("number", "issue"),
  BP = c("pages", "start_page"),
  EP = c("end_page"),
  SN = c("issn"),
  BN = c("isbn", "isbns"),
  PU = c("publisher"),
  DT = c("document_type", "type"),
  LA = c("language"),
  CR = c("references", "cited_references"),
  RP = c("reprint_address", "reprint_addresses"),
  URL = c("url")
)
ieee_planilha <- mapear(ieee_bruto, mapa_ieee, "IEEE", arquivo_ieee)

# 3. Scopus (.bib)
scopus_bruto <- ler_bibtex(arquivo_scopus)
mapa_scopus <- list(
  AU = c("author", "authors"),
  AF = c("author_full_names", "author"),
  TI = c("title"),
  SO = c("journal", "booktitle"),
  PY = c("year", "publication_year"),
  DI = c("doi"),
  AB = c("abstract"),
  DE = c("keywords", "author_keywords"),
  ID = c("index_keywords", "index_terms"),
  DT = c("document_type", "type"),
  LA = c("language"),
  C1 = c("affiliation", "affiliations", "address"),
  RP = c("correspondence_address", "reprint_address"),
  CR = c("references", "cited_references"),
  TC = c("cited_by", "citations", "times_cited"),
  NR = c("reference_count"),
  VL = c("volume"),
  IS = c("number", "issue"),
  BP = c("pages", "start_page"),
  EP = c("end_page"),
  AR = c("article_number", "art_number"),
  SN = c("issn"),
  EI = c("eissn", "e-issn"),
  PU = c("publisher"),
  J9 = c("journal_abbreviation"),
  URL = c("url")
)
scopus_planilha <- mapear(scopus_bruto, mapa_scopus, "SCOPUS", arquivo_scopus)

# 4. Harmonizar campos para mergeDbSources, preservando origem e valores brutos.
bases <- list(wos_planilha, ieee_planilha, scopus_planilha)
campos <- unique(c(unlist(lapply(bases, names)), "CR", "J9", "JI", "ID", "DE"))

bases <- lapply(bases, function(d) {
  for (campo in setdiff(campos, names(d))) d[[campo]] <- NA_character_
  d <- d[, campos, drop = FALSE]

  d$TI_ORIGINAL <- d$TI
  d$DOI_ORIGINAL <- d$DI

  d$TI <- ifelse(is.na(d$TI), NA_character_, toupper(trimws(d$TI)))
  d$DI <- ifelse(
    is.na(d$DI),
    NA_character_,
    toupper(sub("^(https?://(dx\\.)?doi\\.org/|doi: *)", "",
                  trimws(d$DI), ignore.case = TRUE))
  )

  d$PY <- suppressWarnings(as.integer(d$PY))
  d$TC <- suppressWarnings(as.numeric(d$TC))
  d$AU <- ifelse(
    is.na(d$AU),
    NA_character_,
    toupper(gsub("\\s+and\\s+|\\s*;\\s*", ";", d$AU, ignore.case = TRUE, perl = TRUE))
  )

  d
})

base_completa <- do.call(rbind, bases)
base_completa$ID_REGISTRO <- sprintf("REG%05d", seq_len(nrow(base_completa)))

if (any(is.na(base_completa$TI) | !nzchar(trimws(base_completa$TI)))) {
  sem_titulo <- base_completa[is.na(base_completa$TI) | !nzchar(trimws(base_completa$TI)),
                              c("ID_REGISTRO", "BASE_ORIGEM", "ARQUIVO_ORIGEM", "LINHA_ORIGEM"),
                              drop = FALSE]
  print(sem_titulo)
  stop("Registro sem titulo: revisar antes de deduplicar.")
}

# A uniao ja esta em base_completa; somente aqui ocorre a deduplicacao.
planilha_unificada <- mergeDbSources(base_completa, remove.duplicated = TRUE)

removidos <- base_completa[
  !base_completa$ID_REGISTRO %in% planilha_unificada$ID_REGISTRO,
  , drop = FALSE
]

resumo <- data.frame(
  Etapa = c(
    "WoS importados",
    "IEEE importados",
    "Scopus importados",
    "Total antes da deduplicacao",
    "Removidos pelo Bibliometrix",
    "Total apos deduplicacao"
  ),
  Registros = c(
    nrow(wos_planilha),
    nrow(ieee_planilha),
    nrow(scopus_planilha),
    nrow(base_completa),
    nrow(removidos),
    nrow(planilha_unificada)
  ),
  stringsAsFactors = FALSE
)

stopifnot(nrow(base_completa) == nrow(planilha_unificada) + nrow(removidos))

# 5. Exportar Excel e preservar os objetos R completos.
write_xlsx(
  list(
    Database = as.data.frame(planilha_unificada),
    Antes_deduplicacao = base_completa,
    Removidos = removidos,
    Resumo = resumo
  ),
  file.path(pasta_saida, "Database.xlsx")
)

saveRDS(planilha_unificada, file.path(pasta_saida, "Database.rds"))
saveRDS(
  list(
    wos = wos_bruto,
    ieee = ieee_bruto,
    scopus = scopus_bruto
  ),
  file.path(pasta_saida, "Dados_importados.rds")
)

capture.output(sessionInfo(), file = file.path(pasta_saida, "Versoes_R.txt"))
print(resumo)
message("Concluido. Arquivos em: ", pasta_saida)

# A lista de removidos precisa de revisao: nao representa triagem por relevancia.
# Os nomes dos autores nao estao desambiguados entre bases; revisar antes de
# interpretar produtividade/redes de autores. Ausencia de metadados limita
# redes de citacao, afiliacoes e paises. Dados ausentes nao sao inventados.
# Abrir Biblioshiny NAO carrega automaticamente planilha_unificada.
# O RDS serve para readRDS() no R; use as opcoes de importacao da sua versao
# do Biblioshiny, sem presumir que ele aceite um XLSX/RDS arbitrario.
if (abrir_biblioshiny && interactive()) biblioshiny()
