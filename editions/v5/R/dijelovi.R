# dijelovi.R ----------------------------------------------------------------
# Crteži za šest razdjelnica. Bijele crte idu na crnu stranicu, pa je svaka
# deblja od 0,45 pt da je crna boja u tisku ne zatvori. Svaka mreža je obitelj
# krivulja izračunata iz podataka knjige, a ne ukras.
#
#   Rscript R/dijelovi.R crna   ili   Rscript R/dijelovi.R oker
# ---------------------------------------------------------------------------
suppressPackageStartupMessages(library(grid))
arg  <- commandArgs(trailingOnly = TRUE)
boja <- if (length(arg)) arg[[1]] else "crna"
MAPA <- file.path("images", paste0("dijelovi_", boja)); dir.create(MAPA, FALSE, TRUE)
W <- 499 * 25.4 / 72; OS <- 47                    # 176 mm, s napustom od 3 mm
B <- "white"; N <- if (boja == "oker") "#E8B343" else "white"
pt <- function(x) x * 96 / 72.27
source("R/podaci-nastavni.R"); pop <- populacija_medija
xs <- seq(-3, W + 3, by = .4)

platno <- function(ime, izraz, H = 284 * 25.4 / 72) {
  grDevices::pdf(file.path(MAPA, paste0(ime, ".pdf")), width = W / 25.4,
                 height = H / 25.4, bg = "transparent", useDingbats = FALSE,
                 colormodel = if (boja == "oker") "srgb" else "gray")
  on.exit(grDevices::dev.off())
  pushViewport(viewport(xscale = c(0, W), yscale = c(0, H), clip = "on"))
  izraz()
}
linija <- function(x, y, lwd = .5, col = B)
  grid.lines(unit(x, "native"), unit(y, "native"),
             gp = gpar(col = col, lwd = pt(lwd), linejoin = "round"))
krug <- function(x, y, r, fill = NA, col = B, lwd = .5)
  grid.circle(unit(x, "native"), unit(y, "native"), unit(r, "mm"),
              gp = gpar(fill = fill, col = col, lwd = pt(lwd)))
luk <- function(r, lwd = .5, col = B) {
  a <- seq(0, pi, length.out = 361); linija(OS + r * cos(a), r * sin(a), lwd, col)
}
puna <- function(r, fill = N) {
  a <- seq(0, pi, length.out = 181)
  grid.polygon(unit(OS + r * cos(a), "native"), unit(r * sin(a), "native"),
               gp = gpar(fill = fill, col = NA))
}
os <- function(od = 0, do = 100) linija(c(OS, OS), c(od, do), .9)

# I  Kupola knjige, trideset puta. Polumjeri rastu kao korijen iz n, pa svaki
#    prsten ima jednaku površinu.
d1 <- function() { for (n in 2:44) luk(14.5 * sqrt(n), .5); puna(14.5); os(14.5) }

# II Tristo ispitanika i trideset širina izglađivanja. Ista anketa daje i
#    nazubljen i gladak oblik. Os je medijan od 39 minuta.
d2 <- function() {
  a <- anketa_mreze$minute_dnevno; k <- OS / median(a)
  for (bw in exp(seq(log(1.7), log(30), length.out = 30))) {
    g <- density(a, bw = bw, from = 0, to = W / k, n = 700)
    linija(g$x * k, g$y * 4600, if (bw < 1.75) 1.1 else .5, if (bw < 1.75) N else B)
  }
  os()
}

# III Sedamdeset uzoraka od po 25 osoba iz iste populacije. Svaki crta svoju
#     krivulju, a deblja crta je cijela populacija. Os je njezina sredina.
d3 <- function() {
  set.seed(2026); v <- pop$minute_medija; m <- mean(v); k <- .43
  od <- m - OS / k; do <- m + (W - OS) / k
  for (i in 1:70) {
    g <- density(sample(v, 25), bw = 34, from = od, to = do, n = 500)
    linija(OS + (g$x - m) * k, g$y * 12600, .45)
  }
  g <- density(v, bw = 14, from = od, to = do, n = 500)
  linija(OS + (g$x - m) * k, g$y * 12600, 2.2, N); os()
}

# IV Krivulje snage za uzorke od 10 do 400 osoba po skupini. Os je nulti
#    učinak, a obrnuta kupola pokazuje što test pri tom učinku ne vidi.
d4 <- function() {
  d <- (xs - OS) / 118
  for (n in round(exp(seq(log(10), log(400), length.out = 26)))) {
    z <- d * sqrt(n / 2)
    linija(xs, 94 * (pnorm(-1.96 - z) + 1 - pnorm(1.96 - z)),
           if (n == 10) 1.8 else .5, if (n == 10) N else B)
  }
  os()
}

# V  Osamdeset uzoraka od po 40 osoba i osamdeset pravaca povjerenja prema
#    dobi. Najuži su ondje gdje podataka ima najviše. Os je prosječna dob.
d5 <- function() {
  set.seed(2027); mx <- mean(pop$dob); k <- 2.6; ky <- 15; y0 <- 30
  my <- mean(pop$povjerenje_medijima)
  L <- function(f, ...) {
    x <- c(-3, W + 3); y <- coef(f)[1] + coef(f)[2] * (mx + (x - OS) / k)
    linija(x, y0 + (y - my) * ky, ...)
  }
  for (i in 1:80) L(lm(povjerenje_medijima ~ dob, pop[sample(nrow(pop), 40), ]), lwd = .5)
  L(lm(povjerenje_medijima ~ dob, pop), lwd = 2.4, col = N); os()
}

# Završnica. Kupola se zatvara u puni disk.
d6 <- function() {
  for (n in 2:44) krug(OS, 63.8, 9.6 * sqrt(n), lwd = .5)
  krug(OS, 63.8, 9.6, fill = N, col = NA); os(73.4, 128)
}
for (i in 1:6) platno(paste0("0", i), get(paste0("d", i)), (if (i == 6) 363 else 284) * 25.4 / 72)
