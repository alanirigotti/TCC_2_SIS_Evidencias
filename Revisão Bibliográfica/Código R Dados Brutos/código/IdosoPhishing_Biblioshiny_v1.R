# Comando para instalar a biblioteca Bibliometrix, se necessário 
install.packages("bibliometrix")
install.packages("writexl")

# "Ativar" biblioteca
library(bibliometrix)
library(writexl)

# Tratar os arquivos pelo bibliometrix
wos_planilha <-  convert2df("C:/Users/alani/Downloads/Código R/entrada/Idoso_e_Phishing.bib", format = "bibtex", remove.duplicates = FALSE)
scopus_planilha <- convert2df("C:/Users/alani/Downloads/Código R/entrada/QRCode.bibib", format = "bibtex", remove.duplicates = FALSE)

# x duplicados 
planilha_unificada <- mergeDbSources(wos_planilha, scopus_planilha, remove.duplicated = TRUE)

write_xlsx(
  planilha_unificada,
  path = "C:/Users/alani/Downloads/Código R/saída/Database.xlsx"
)

# O IEEE não consta na análise de dados pelo Biblioshiny. O IEEE é feito manulmente. 

# Visualizar gráficos 
biblioshiny()