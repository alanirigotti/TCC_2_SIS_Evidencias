# AMPARO — QR Code e phishing | arquivos do QRCode.zip
# Execute com Source no RStudio. Ajuste somente os caminhos abaixo.
# Importacao adaptada aos formatos reais; neste ZIP ha tres arquivos .bib.
# Nao filtra ano, idioma ou tipo documental e nao consulta metadados externos.
# A remocao de duplicados e a do mergeDbSources; revise a aba Removidos.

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
if (length(faltando)) stop("Arquivos nao encontrados no ZIP: ", paste(basename(faltando), collapse = ", "))

preparar_base <- function(dados, base, arquivo) {
  dados <- as.data.frame(dados, stringsAsFactors = FALSE)
  dados[] <- lapply(dados, function(x) {
    if (is.list(x)) vapply(x, function(y) paste(y, collapse = "; "), character(1))
    else as.character(x)
  })
  dados$DB <- base
  dados$BASE_ORIGEM <- base
  dados$ARQUIVO_ORIGEM <- basename(arquivo)
  dados$LINHA_ORIGEM <- seq_len(nrow(dados))
  dados
}

# 1. Web of Science (.bib)
wos_bruto <- convert2df(file = arquivo_wos, dbsource = "isi", format = "bibtex")
wos_planilha <- preparar_base(wos_bruto, "ISI", arquivo_wos)

# 2. Scopus (.bib)
scopus_bruto <- convert2df(file = arquivo_scopus, dbsource = "scopus", format = "bibtex")
scopus_planilha <- preparar_base(scopus_bruto, "SCOPUS", arquivo_scopus)

# 3. IEEE (.bib)
ieee_bruto <- convert2df(file = arquivo_ieee, dbsource = "generic", format = "bibtex")
ieee_planilha <- preparar_base(ieee_bruto, "IEEE", arquivo_ieee)

# 4. Harmonizar campos para mergeDbSources
bases <- list(wos_planilha, scopus_planilha, ieee_planilha)
campos_minimos <- c("AU", "TI", "SO", "PY", "DI", "AB", "DE", "ID", "CR",
                    "J9", "JI", "TC", "VL", "IS", "BP", "EP", "DT", "LA",
                    "C1", "RP", "URL", "DB", "BASE_ORIGEM", "ARQUIVO_ORIGEM",
                    "LINHA_ORIGEM")
campos <- unique(c(unlist(lapply(bases, names)), campos_minimos))

bases <- lapply(bases, function(d) {
  for (campo in setdiff(campos, names(d))) d[[campo]] <- NA_character_
  d <- d[, campos, drop = FALSE]
  
  d$TI_ORIGINAL <- d$TI
  d$DOI_ORIGINAL <- d$DI
  
  d$TI <- ifelse(is.na(d$TI), NA_character_, toupper(trimws(d$TI)))
  d$DI <- ifelse(
    is.na(d$DI),
    NA_character_,
    toupper(sub("^(https?://(dx\\.)?doi\\.org/|doi: *)", "", trimws(d$DI), ignore.case = TRUE))
  )
  d$PY <- suppressWarnings(as.integer(d$PY))
  d$TC <- suppressWarnings(as.numeric(d$TC))
  d$AU <- ifelse(is.na(d$AU), NA_character_, toupper(gsub("\\s*;\\s*", ";", d$AU)))
  
  d
})

base_completa <- do.call(rbind, bases)
base_completa$ID_REGISTRO <- sprintf("REG%05d", seq_len(nrow(base_completa)))

if (any(is.na(base_completa$TI) | !nzchar(base_completa$TI))) {
  stop("Registro sem titulo: revisar antes de deduplicar.")
}

# 5. Deduplicacao
planilha_unificada <- mergeDbSources(base_completa, remove.duplicated = TRUE)

removidos <- base_completa[!base_completa$ID_REGISTRO %in% planilha_unificada$ID_REGISTRO, , drop = FALSE]

resumo <- data.frame(
  Etapa = c("WoS importados",
            "Scopus importados",
            "IEEE importados",
            "Total antes da deduplicacao",
            "Removidos pelo Bibliometrix",
            "Total apos deduplicacao"),
  Registros = c(nrow(wos_planilha),
                nrow(scopus_planilha),
                nrow(ieee_planilha),
                nrow(base_completa),
                nrow(removidos),
                nrow(planilha_unificada)),
  stringsAsFactors = FALSE
)

stopifnot(nrow(base_completa) == nrow(planilha_unificada) + nrow(removidos))

# 6. Exportar resultados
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
    scopus = scopus_bruto,
    ieee = ieee_bruto
  ),
  file.path(pasta_saida, "Dados_importados.rds")
)

capture.output(sessionInfo(), file = file.path(pasta_saida, "Versoes_R.txt"))

print(resumo)
message("Concluido. Arquivos em: ", pasta_saida)

# A lista de removidos precisa de revisao: nao representa triagem por relevancia.
# Os nomes dos autores nao estao desambiguados entre bases; revisar antes de
# interpretar produtividade/redes de autores. Dados ausentes nao sao inventados.
# Abrir Biblioshiny NAO carrega automaticamente planilha_unificada.
# O RDS serve para readRDS() no R; use as opcoes de importacao da sua versao
# do Biblioshiny, sem presumir que ele aceite um XLSX/RDS arbitrario.

if (abrir_biblioshiny && interactive()) biblioshiny()