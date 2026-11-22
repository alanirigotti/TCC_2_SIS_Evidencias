# AMPARO — IA e phishing | arquivos do IAPhishing.zip
# Execute com Source no RStudio. Ajuste somente os caminhos abaixo.
# Importacao adaptada aos formatos reais; nao ha .bib neste ZIP.
# A pasta chamada "Scopus" contem exportacoes TXT do ScienceDirect.
# Nao filtra ano, idioma ou tipo documental e nao consulta metadados externos.
# A remocao de duplicados e a do mergeDbSources; revise a aba Removidos.

zip_entrada <- "C:/Users/alani/Desktop/TCC-SIS-Monografia/Revisão Bibliográfica ETAPAS/Código R/dados brutos/IAPhishing.zip"
pasta_saida <- "C:/Users/alani/Desktop/TCC-SIS-Monografia/Revisão Bibliográfica ETAPAS/Código R/saída/IAPhishing"

abrir_biblioshiny <- TRUE

pacotes <- c("bibliometrix", "writexl", "readxl")
faltantes <- pacotes[!vapply(pacotes, requireNamespace, logical(1), quietly = TRUE)]

if (length(faltantes)) {
  install.packages(faltantes, repos = "https://cloud.r-project.org")
}

library(bibliometrix)
library(writexl)

if (!file.exists(zip_entrada)) {
  stop("ZIP nao encontrado: ", zip_entrada)
}

dir.create(
  pasta_saida,
  recursive = TRUE,
  showWarnings = FALSE
)

pasta_temporaria <- tempfile("ia_phishing_")
dir.create(pasta_temporaria)

unzip(
  zip_entrada,
  exdir = pasta_temporaria
)

entrada <- file.path(
  pasta_temporaria,
  "IAPhishing"
)

if (!dir.exists(entrada)) {
  stop("Pasta IAPhishing nao encontrada dentro do ZIP.")
}


# ============================================================
# FUNCAO DE MAPEAMENTO
# ============================================================

# Campos ausentes permanecem NA.
# Colunas originais das tabelas tambem sao preservadas
# com prefixo ORIGINAL_.

mapear <- function(dados, mapa, base, arquivo) {
  
  resultado <- as.data.frame(
    setNames(
      lapply(
        mapa,
        function(coluna) {
          
          if (coluna %in% names(dados)) {
            as.character(dados[[coluna]])
          } else {
            rep(NA_character_, nrow(dados))
          }
          
        }
      ),
      names(mapa)
    ),
    stringsAsFactors = FALSE
  )
  
  originais <- as.data.frame(
    lapply(dados, as.character),
    check.names = FALSE
  )
  
  names(originais) <- paste0(
    "ORIGINAL_",
    names(originais)
  )
  
  resultado <- cbind(
    resultado,
    originais
  )
  
  resultado$DB <- base
  resultado$BASE_ORIGEM <- base
  resultado$ARQUIVO_ORIGEM <- basename(arquivo)
  resultado$LINHA_ORIGEM <- seq_len(nrow(dados))
  
  resultado
}


# ============================================================
# 1. WEB OF SCIENCE
# ============================================================

arquivo_wos <- file.path(
  entrada,
  "Wos_IAPhishing.xls"
)

if (!file.exists(arquivo_wos)) {
  stop("Arquivo WoS nao encontrado: ", arquivo_wos)
}

wos_bruto <- readxl::read_excel(
  arquivo_wos,
  col_types = "text"
)

mapa_wos <- c(
  
  AU = "Authors",
  AF = "Author Full Names",
  TI = "Article Title",
  SO = "Source Title",
  PY = "Publication Year",
  DI = "DOI",
  AB = "Abstract",
  DE = "Author Keywords",
  ID = "Keywords Plus",
  DT = "Document Type",
  LA = "Language",
  C1 = "Addresses",
  RP = "Reprint Addresses",
  CR = "Cited References",
  TC = "Times Cited, WoS Core",
  NR = "Cited Reference Count",
  VL = "Volume",
  IS = "Issue",
  BP = "Start Page",
  EP = "End Page",
  AR = "Article Number",
  SN = "ISSN",
  EI = "eISSN",
  PU = "Publisher",
  J9 = "Journal Abbreviation",
  JI = "Journal ISO Abbreviation",
  UT = "UT (Unique WOS ID)",
  WC = "WoS Categories",
  SC = "Research Areas",
  URL = "Web of Science Record"
  
)

wos_planilha <- mapear(
  wos_bruto,
  mapa_wos,
  "ISI",
  arquivo_wos
)


# ============================================================
# 2. IEEE
# ============================================================

arquivo_ieee <- file.path(
  entrada,
  "IEEE_unificado_IAPhishing.xlsx"
)

if (!file.exists(arquivo_ieee)) {
  stop("Arquivo IEEE nao encontrado: ", arquivo_ieee)
}

ieee_bruto <- readxl::read_excel(
  arquivo_ieee,
  col_types = "text"
)

mapa_ieee <- c(
  
  AU = "Authors",
  TI = "Document Title",
  SO = "Publication Title",
  PY = "Publication Year",
  DI = "DOI",
  AB = "Abstract",
  DE = "Author Keywords",
  ID = "IEEE Terms",
  C1 = "Author Affiliations",
  TC = "Article Citation Count",
  NR = "Reference Count",
  VL = "Volume",
  IS = "Issue",
  BP = "Start Page",
  EP = "End Page",
  SN = "ISSN",
  BN = "ISBNs",
  PU = "Publisher",
  URL = "PDF Link"
  
)

ieee_planilha <- mapear(
  ieee_bruto,
  mapa_ieee,
  "IEEE",
  arquivo_ieee
)


# ============================================================
# 3. SCIENCEDIRECT
# ============================================================

# Os arquivos estao fisicamente dentro de uma pasta chamada "Scopus",
# mas o conteudo foi exportado pelo ScienceDirect.
# Portanto, a origem bibliografica sera registrada como SCIENCEDIRECT.

ler_sciencedirect <- function(arquivo) {
  
  linhas <- readLines(
    arquivo,
    encoding = "UTF-8",
    warn = FALSE
  )
  
  texto <- paste(
    linhas,
    collapse = "\n"
  )
  
  partes <- strsplit(
    texto,
    "\n[[:blank:]]*\n",
    perl = TRUE
  )[[1]]
  
  blocos <- character()
  
  for (parte in partes) {
    
    if (!nzchar(trimws(parte))) {
      next
    }
    
    cabecalho <- strsplit(
      parte,
      "\nAbstract:",
      fixed = TRUE
    )[[1]][1]
    
    if (
      grepl(
        "(?m)^[0-9]{4},?\\s*$",
        cabecalho,
        perl = TRUE
      ) &&
      grepl(
        "(?m)^https://doi.org/",
        cabecalho,
        perl = TRUE
      )
    ) {
      
      blocos <- c(
        blocos,
        parte
      )
      
    } else {
      
      if (!length(blocos)) {
        stop(
          "Inicio nao reconhecido: ",
          arquivo
        )
      }
      
      blocos[length(blocos)] <- paste(
        blocos[length(blocos)],
        parte,
        sep = "\n\n"
      )
      
    }
    
  }
  
  total_dois <- sum(
    grepl(
      "^https://doi.org/",
      linhas
    )
  )
  
  if (
    !length(blocos) ||
    length(blocos) != total_dois
  ) {
    
    stop(
      "Falha na segmentacao de registros: ",
      arquivo,
      " | Blocos detectados: ",
      length(blocos),
      " | DOIs detectados: ",
      total_dois
    )
    
  }
  
  registros <- lapply(
    seq_along(blocos),
    function(i) {
      
      bloco <- blocos[i]
      
      l <- strsplit(
        bloco,
        "\n",
        fixed = TRUE
      )[[1]]
      
      a <- grep(
        "^Abstract:",
        l
      )
      
      k <- grep(
        "^Keywords:",
        l
      )
      
      fim_cab <- min(
        c(
          a,
          k,
          length(l) + 1L
        )
      ) - 1L
      
      cab <- l[
        seq_len(fim_cab)
      ]
      
      ano <- grep(
        "^[0-9]{4},?\\s*$",
        cab
      )
      
      if (
        length(ano) != 1L ||
        ano < 4L
      ) {
        
        stop(
          "Cabecalho inesperado: ",
          basename(arquivo),
          " registro ",
          i
        )
        
      }
      
      limpar <- function(x) {
        
        sub(
          ",\\s*$",
          "",
          trimws(x)
        )
        
      }
      
      obter <- function(
    padrao,
    remover = padrao
      ) {
        
        x <- grep(
          padrao,
          cab,
          value = TRUE
        )
        
        if (!length(x)) {
          return(NA_character_)
        }
        
        limpar(
          sub(
            remover,
            "",
            x[1]
          )
        )
        
      }
      
      resumo <- if (length(a)) {
        
        fim <- if (
          length(k) &&
          k[1] > a[1]
        ) {
          
          k[1] - 1L
          
        } else {
          
          length(l)
          
        }
        
        sub(
          "^Abstract: ?",
          "",
          paste(
            l[a[1]:fim],
            collapse = "\n"
          )
        )
        
      } else {
        
        NA_character_
        
      }
      
      data.frame(
        
        AU = gsub(
          ",\\s*",
          ";",
          limpar(l[1]),
          perl = TRUE
        ),
        
        TI = limpar(l[2]),
        
        SO = limpar(l[3]),
        
        PY = limpar(
          cab[ano]
        ),
        
        DI = sub(
          "\\.$",
          "",
          obter("^https://doi.org/")
        ),
        
        AB = resumo,
        
        DE = if (length(k)) {
          sub(
            "^Keywords: ?",
            "",
            l[k[1]]
          )
        } else {
          NA_character_
        },
        
        VL = obter(
          "^Volume[s]? "
        ),
        
        SN = obter(
          "^ISSN "
        ),
        
        URL = sub(
          "\\)$",
          "",
          obter(
            "^\\(https?://",
            "^\\("
          )
        ),
        
        DB = "SCIENCEDIRECT",
        BASE_ORIGEM = "SCIENCEDIRECT",
        ARQUIVO_ORIGEM = basename(arquivo),
        LINHA_ORIGEM = i,
        
        REGISTRO_BRUTO = bloco,
        
        stringsAsFactors = FALSE
        
      )
      
    }
  )
  
  do.call(
    rbind,
    registros
  )
}


pasta_sd <- file.path(
  entrada,
  "Scopus"
)

if (!dir.exists(pasta_sd)) {
  stop("Pasta Scopus/ScienceDirect nao encontrada.")
}

arquivos_sd <- sort(
  list.files(
    pasta_sd,
    pattern = "\\.txt$",
    full.names = TRUE
  )
)

if (length(arquivos_sd) != 8L) {
  
  stop(
    "Esperados oito TXT do ScienceDirect. Encontrados: ",
    length(arquivos_sd)
  )
  
}

sd_planilha <- do.call(
  rbind,
  lapply(
    arquivos_sd,
    ler_sciencedirect
  )
)


# ============================================================
# 4. HARMONIZACAO DAS BASES
# ============================================================

bases <- list(
  wos_planilha,
  ieee_planilha,
  sd_planilha
)

campos <- unique(
  c(
    unlist(
      lapply(
        bases,
        names
      )
    ),
    "CR",
    "J9",
    "JI",
    "ID",
    "DE"
  )
)

bases <- lapply(
  bases,
  function(d) {
    
    for (
      campo in setdiff(
        campos,
        names(d)
      )
    ) {
      
      d[[campo]] <- NA_character_
      
    }
    
    d <- d[
      ,
      campos,
      drop = FALSE
    ]
    
    # --------------------------------------------------------
    # Preservar os valores originais antes da normalizacao
    # --------------------------------------------------------
    
    d$TI_ORIGINAL <- d$TI
    d$DOI_ORIGINAL <- d$DI
    
    # --------------------------------------------------------
    # Normalizacao apenas para os campos de trabalho
    # --------------------------------------------------------
    
    d$TI <- toupper(
      trimws(
        d$TI
      )
    )
    
    d$DI <- toupper(
      sub(
        "^(https?://(dx\\.)?doi\\.org/|doi: *)",
        "",
        trimws(d$DI),
        ignore.case = TRUE
      )
    )
    
    d$PY <- suppressWarnings(
      as.integer(
        d$PY
      )
    )
    
    d$TC <- suppressWarnings(
      as.numeric(
        d$TC
      )
    )
    
    d$AU <- toupper(
      gsub(
        "\\s*;\\s*",
        ";",
        d$AU
      )
    )
    
    d
    
  }
)


# ============================================================
# 5. UNIAO DAS BASES
# ============================================================

base_completa <- do.call(
  rbind,
  bases
)

base_completa$ID_REGISTRO <- sprintf(
  "REG%05d",
  seq_len(
    nrow(base_completa)
  )
)


# ============================================================
# 6. VALIDACAO ANTES DA DEDUPLICACAO
# ============================================================

if (
  any(
    is.na(base_completa$TI) |
    !nzchar(base_completa$TI)
  )
) {
  
  stop(
    "Registro sem titulo: revisar antes de deduplicar."
  )
  
}


# ============================================================
# 7. DEDUPLICACAO PELO BIBLIOMETRIX
# ============================================================

planilha_unificada <- mergeDbSources(
  base_completa,
  remove.duplicated = TRUE
)


# ============================================================
# 8. IDENTIFICAR REGISTROS REMOVIDOS
# ============================================================

removidos <- base_completa[
  !base_completa$ID_REGISTRO %in%
    planilha_unificada$ID_REGISTRO,
  ,
  drop = FALSE
]


# ============================================================
# 9. RESUMO
# ============================================================

resumo <- data.frame(
  
  Etapa = c(
    "WoS importados",
    "IEEE importados",
    "ScienceDirect importados",
    "Total antes da deduplicacao",
    "Removidos pelo Bibliometrix",
    "Total apos deduplicacao"
  ),
  
  Registros = c(
    nrow(wos_planilha),
    nrow(ieee_planilha),
    nrow(sd_planilha),
    nrow(base_completa),
    nrow(removidos),
    nrow(planilha_unificada)
  ),
  
  stringsAsFactors = FALSE
  
)

stopifnot(
  nrow(base_completa) ==
    nrow(planilha_unificada) +
    nrow(removidos)
)


# ============================================================
# 10. EXPORTAR EXCEL
# ============================================================

write_xlsx(
  
  list(
    
    Database = as.data.frame(
      planilha_unificada
    ),
    
    Antes_deduplicacao = base_completa,
    
    Removidos = removidos,
    
    Resumo = resumo
    
  ),
  
  file.path(
    pasta_saida,
    "Database_IA_Phishing.xlsx"
  )
  
)


# ============================================================
# 11. SALVAR OBJETOS R
# ============================================================

saveRDS(
  planilha_unificada,
  file.path(
    pasta_saida,
    "Database_IA_Phishing.rds"
  )
)

saveRDS(
  
  list(
    wos = wos_bruto,
    ieee = ieee_bruto,
    sciencedirect = sd_planilha
  ),
  
  file.path(
    pasta_saida,
    "Dados_importados_IA_Phishing.rds"
  )
  
)


# ============================================================
# 12. SALVAR INFORMACOES DE REPRODUTIBILIDADE
# ============================================================

capture.output(
  
  sessionInfo(),
  
  file = file.path(
    pasta_saida,
    "Versoes_R_IA_Phishing.txt"
  )
  
)


# ============================================================
# 13. RESULTADO
# ============================================================

print(resumo)

message(
  "Concluido. Arquivos em: ",
  pasta_saida
)


# A lista de removidos precisa de revisao:
# nao representa triagem por relevancia.
#
# Os nomes dos autores nao estao desambiguados entre bases;
# revisar antes de interpretar produtividade e redes de autores.
#
# Ausencia de metadados limita algumas analises de citacoes,
# afiliacoes e paises.
#
# Dados ausentes nao sao inventados.
#
# A pasta denominada "Scopus" contem arquivos exportados
# pelo ScienceDirect. Por isso eles sao registrados como
# SCIENCEDIRECT e nao como SCOPUS.
#
# Abrir Biblioshiny NAO carrega automaticamente
# planilha_unificada.
#
# O arquivo RDS pode ser recuperado posteriormente com:
#
# dados <- readRDS("Database_IA_Phishing.rds")


if (
  abrir_biblioshiny &&
  interactive()
) {
  
  biblioshiny()
  
}