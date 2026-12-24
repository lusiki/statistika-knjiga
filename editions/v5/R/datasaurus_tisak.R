# datasaurus_tisak.R   Slika u 5. poglavlju u tiskarskoj temi.
# Rscript R/datasaurus_tisak.R put/do/DatasaurusDozen-Long.tsv
# Ulaz i kontrolni zbroj opisuje images/datasaurus/PROVENANCE.md.
a <- commandArgs(trailingOnly = TRUE)
stopifnot(unname(tools::md5sum(a[[1]])) == "c71ae2ac4233aa73d43691f24158b9c6")
source("R/setup.R"); source("R/theme_tisak.R"); knitr::opts_current$set(fig.width = 6.6)
d <- read.delim(a[[1]]); d <- d[d$dataset %in% c("dino", "circle"), ]
d$skup <- factor(d$dataset, levels = c("dino", "circle"), labels = c("Skup A", "Skup B"))
p <- ggplot(d, aes(x, y)) + geom_point(size = 2, colour = "#000000") +
  facet_wrap(~ skup, nrow = 1) + coord_equal(xlim = c(0, 100), ylim = c(0, 100)) +
  labs(x = "x", y = "y") + theme_knjiga(mreza = "oboje")
grDevices::cairo_pdf("images/datasaurus/reveal-print.pdf", width = 6.6, height = 3.7, bg = "transparent"); print(p); invisible(grDevices::dev.off())
