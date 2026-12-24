# korica.R   obitelj raspodjela sredina preko cijelog omota (stražnja, hrbat, prednja)
# Iste krivulje kao u osmom poglavlju, n od 1 do 16. Izlaz je bez boje podloge.
suppressPackageStartupMessages(library(grid))
hrbat <- as.numeric(commandArgs(trailingOnly = TRUE)[1])
W <- 3 + 170 + hrbat + 170 + 3; H <- 120; OS <- 3 + 170 + hrbat + 126
source("R/podaci-nastavni.R"); sg <- sd(populacija_medija$povjerenje_medijima)
pt <- function(x) x * 96 / 72.27; xs <- seq(-5, W + 5, by = .3)
grDevices::pdf("images/korica_mreza.pdf", width = W / 25.4, height = H / 25.4, bg = "transparent", useDingbats = FALSE)
pushViewport(viewport(xscale = c(0, W), yscale = c(0, H), clip = "on"))
n <- exp(seq(log(1), log(16), length.out = 30)); k <- 4 * 33 / sg
for (i in seq_along(n)) {
  s <- k * sg / sqrt(n[i]); y <- 112 * sqrt(n[i] / 16) * exp(-(xs - OS)^2 / (2 * s^2))
  grid.lines(unit(xs, "native"), unit(y, "native"), gp = gpar(col = "#1E3F7A", lwd = pt(.75)))
}
grDevices::dev.off()
