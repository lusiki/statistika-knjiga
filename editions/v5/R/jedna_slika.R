# jedna_slika.R   Ponovno nacrta jednu sliku bez rendera cijele knjige.
# Rscript R/jedna_slika.R chapters/13-kategoricki-podaci.qmd fig-profili-izvora
# Blok bez oznake zove se unnamed-chunk-N, gdje je N njegov redni broj među takvima u datoteci.
# Quarto ih broji drukčije, pa se ime izlazne datoteke tada zadaje trećim argumentom:
# Rscript R/jedna_slika.R chapters/05-vizualizacija.qmd unnamed-chunk-5 unnamed-chunk-23
# Širina i visina čitaju se iz bloka koda, kao i u Quartu.
a <- commandArgs(trailingOnly = TRUE); stopifnot(length(a) %in% 2:3)
suppressPackageStartupMessages(library(knitr))
opts_knit$set(rmarkdown.pandoc.to = "latex", root.dir = getwd())
x <- readLines(a[1], encoding = "UTF-8"); p <- grep("^```\\{r", x); k <- grep("^```\\s*$", x)
bez <- 0   # blokovi bez oznake dobivaju redni broj, kao u knitru
for (i in p) {
  b <- x[(i + 1):(min(k[k > i]) - 1)]; o <- sub("^#\\| *", "", b[grepl("^#\\|", b)])
  op <- function(ime, zad = NULL) { r <- grep(paste0("^", ime, ":"), o, value = TRUE); if (length(r)) trimws(sub("^[^:]+:", "", r[1])) else zad }
  lab <- op("label", ""); if (!nzchar(lab)) { bez <- bez + 1; lab <- paste0("unnamed-chunk-", bez) }
  if (identical(op("eval"), "false")) next
  w <- as.numeric(op("fig-width", 4.7)); h <- as.numeric(op("fig-height", 3)); opts_current$set(fig.width = w, fig.height = h, label = lab)
  e <- parse(text = enc2utf8(b[!grepl("^#\\|", b)]), encoding = "UTF-8")
  if (lab == a[2]) {
    f <- file.path(sub("\\.qmd$", "_files/figure-pdf", a[1]), paste0(if (length(a) == 3) a[3] else lab, "-1.pdf")); dir.create(dirname(f), recursive = TRUE, showWarnings = FALSE)
    grDevices::cairo_pdf(f, width = w, height = h, bg = "transparent")
    for (z in e) { r <- withVisible(eval(z, globalenv())); if (r$visible) print(r$value) }
    invisible(grDevices::dev.off()); cat(f, w, "x", h, "\n"); break
  }
  if (!length(e)) next
  if (grepl("^fig-", lab)) next
  utils::capture.output(for (z in e) eval(z, globalenv()))
}
