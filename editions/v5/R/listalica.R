# listalica.R ---------------------------------------------------------------
# U donjem kutu neparnih stranica raste distribucija uzorkovanja. Svaki list
# knjige dodaje sredinu jednog novog uzorka od 100 osoba iz iste populacije.
# Kad se knjiga prelista palcem, od prve točke nastaje zvono.
#   Rscript R/listalica.R 290      (broj listova)
# ---------------------------------------------------------------------------
arg <- commandArgs(trailingOnly = TRUE)
n <- if (length(arg)) as.integer(arg[[1]]) else 290L
source("R/podaci-nastavni.R")
set.seed(2026)
v  <- populacija_medija$povjerenje_medijima
s  <- replicate(n, mean(sample(v, 100)))
se <- sd(v) / sqrt(100)
b  <- floor((s - mean(v)) / (se / 5)) + .5          # stupac širine petine SE
h  <- ave(seq_along(b), b, FUN = seq_along)
dir.create("images", showWarnings = FALSE)
write.table(data.frame(b, h), "images/listalica.csv", sep = ",",
            row.names = FALSE, col.names = FALSE)
message("listalica: ", n, " listova, najviši stupac ", max(h), ", raspon ", min(b), " do ", max(b))
