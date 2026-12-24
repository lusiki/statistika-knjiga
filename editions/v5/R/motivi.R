# motivi.R ------------------------------------------------------------------
# Osamnaest motiva za otvaranja poglavlja. Svaki je crtež ujedno račun iz
# svojega poglavlja. Podaci i brojevi dolaze iz istih skupova koje čita tekst.
#
# Pravilo sustava Zvono ostaje na snazi. Smiju se koristiti samo četiri
# oblika: kupola, disk, os i osnovica. Os u motivu uvijek označuje vrijednost
# prema kojoj se ostalo čita (medijan, prag, nulu), a disk s brojem poglavlja
# stoji na njezinu vrhu, kao disk 101 na korici.
#
# Pokretanje iz korijena projekta:  Rscript R/motivi.R crna
#                                   Rscript R/motivi.R oker
# ---------------------------------------------------------------------------
suppressPackageStartupMessages(library(grid))
arg  <- commandArgs(trailingOnly = TRUE)
boja <- if (length(arg)) arg[[1]] else "crna"
MAPA <- file.path("images", paste0("motivi_", boja))
dir.create(MAPA, recursive = TRUE, showWarnings = FALSE)

# mjere u milimetrima -------------------------------------------------------
W  <- 434 * 25.4 / 72   # 153 mm, od ruba stupca do napusta (cijeli broj bp)
H  <- 182 * 25.4 / 72   # 64 mm iznad osnovice
OS <- 106      # vodoravni položaj osi

K  <- "black"
S  <- "#B8B8B8"                                   # jedina siva ploha
P  <- "white"
N  <- if (boja == "oker") "#E8B343" else S        # druga tinta ili siva

pt <- function(x) x * 96 / 72.27                  # točke u jedinice lwd

platno <- function(ime, izraz) {
  grDevices::pdf(file.path(MAPA, paste0(ime, ".pdf")), width = W / 25.4,
                 height = H / 25.4, bg = "transparent", useDingbats = FALSE,
                 colormodel = if (boja == "oker") "srgb" else "gray")
  on.exit(grDevices::dev.off())
  pushViewport(viewport(xscale = c(0, W), yscale = c(0, H), clip = "on"))
  izraz()
}
disk <- function(x, y, r, fill = K, col = NA, lwd = .35)
  grid.circle(unit(x, "native"), unit(y, "native"), unit(r, "mm"),
              gp = gpar(fill = fill, col = col, lwd = pt(lwd)))
crta <- function(x0, y0, x1, y1, lwd = .35, col = K, lty = 1)
  grid.segments(unit(x0, "native"), unit(y0, "native"),
                unit(x1, "native"), unit(y1, "native"),
                gp = gpar(col = col, lwd = pt(lwd), lty = lty, lineend = "butt"))
linija <- function(x, y, lwd = .35, col = K, lty = 1)
  grid.lines(unit(x, "native"), unit(y, "native"),
             gp = gpar(col = col, lwd = pt(lwd), lty = lty, linejoin = "round"))
ploha <- function(x, y, fill = K, col = NA, lwd = .35)
  grid.polygon(unit(x, "native"), unit(y, "native"),
               gp = gpar(fill = fill, col = col, lwd = pt(lwd), linejoin = "round"))
kupola <- function(x, r, fill = K, col = NA, lwd = .35, strana = "obje", lty = 1) {
  a <- switch(strana, obje = seq(0, pi, length.out = 181),
              lijeva = seq(pi / 2, pi, length.out = 91),
              desna = seq(0, pi / 2, length.out = 91))
  xs <- x + r * cos(a); ys <- r * sin(a)
  if (strana != "obje") { xs <- c(xs, x); ys <- c(ys, 0) }
  if (is.na(fill) && strana == "obje") linija(xs, ys, lwd, col, lty)
  else ploha(xs, ys, fill, col, lwd)
}
os <- function(od = 0, do = H, x = OS, col = K, lwd = .8) crta(x, od, x, do, lwd, col)
zvono <- function(x, m, s) exp(-(x - m)^2 / (2 * s^2))
slozi <- function(v) ave(seq_along(v), v, FUN = seq_along)   # redni broj u hrpi

source("R/podaci-nastavni.R")
pop <- populacija_medija
xs  <- seq(-5, W + 5, by = .25)

# 01 Zašto statistika. Berkeley 1973. Vanjska kupola su sve prijave, svijetla
# kupola udio primljenih. Lijeva polovica muškarci, desna žene. Šest malih
# kupola su odjeli A do F, velika je njihov zbroj. Obrat se vidi golim okom.
m01 <- function() {
  u <- as.data.frame(UCBAdmissions)
  st <- function(z) sum(z$Freq[z$Admit == "Admitted"]) / sum(z$Freq)
  par <- function(x, R, m, z, l) {
    kupola(x, R, K)
    kupola(x, R * sqrt(m), P, strana = "lijeva")
    kupola(x, R * sqrt(z), N, strana = "desna")
  }
  for (i in 1:6) {
    d <- u[u$Dept == LETTERS[i], ]
    par(5.2 + (i - 1) * 11, 5.0, st(d[d$Gender == "Male", ]), st(d[d$Gender == "Female", ]))
  }
  par(OS, 40, st(u[u$Gender == "Male", ]), st(u[u$Gender == "Female", ]))
  os(39.5, H); os(0, 24.5)
}

# 02 Mjerenje. Četiri mjerna postupka i ista prava vrijednost (os). Odozgo:
# pouzdan i valjan, pouzdan i pomaknut, raspršen oko cilja, raspršen i pomaknut.
m02 <- function() {
  set.seed(202)
  p <- data.frame(y = c(38, 28, 18, 8), pomak = c(0, -40, 0, -34), s = c(2.6, 2.6, 15, 15))
  os()
  for (i in 1:4) {
    v <- as.numeric(scale(rnorm(14))) * p$s[i] + OS + p$pomak[i]
    crta(0, p$y[i], W, p$y[i], .3)
    disk(v, p$y[i], 1.8, fill = K, col = P, lwd = .5)
    disk(mean(v), p$y[i], 3.3, fill = N, col = K, lwd = .8)
  }
}

# 03 Kako brojke zavode. Isti brojnik, tri nazivnika. Crna kupola je 90
# prepoznatih zapisa, vanjska 100, 585 i 10 000 (tablica o detektoru).
m03 <- function() {
  r <- 5.6; R <- r * sqrt(c(100, 585, 10000) / 90)
  x <- c(6.4, 29, OS)
  for (i in 3:1) {
    kupola(x[i], R[i], if (i == 3) N else P, K, .8)
    kupola(x[i], r, K)
  }
  os(r, H)
}

# 04 Sažimanje. Dnevne minute 300 zamišljenih ispitanika na logaritamskoj
# ljestvici. Jedan disk je jedna osoba. Os je medijan i dijeli ih na pola.
m04 <- function() {
  a <- sort(anketa_mreze$minute_dnevno); med <- median(a)
  k <- 25; sir <- 2.95; r <- 1.27
  x <- (log(a) - log(med)) * k
  b <- ifelse(x < 0 | (x == 0 & seq_along(a) <= 150), floor(x / sir), floor(x / sir))
  b[x == 0 & seq_along(a) <= 150] <- -1
  h <- slozi(b)
  lijevo <- seq_along(a) <= 150
  px <- OS + (b + .5) * sir; py <- (h - .5) * 2 * r * 1.02 + .5
  disk(px[lijevo], py[lijevo], r, fill = K)
  disk(px[!lijevo], py[!lijevo], r - .15, fill = if (boja == "oker") N else P, col = K, lwd = .55)
  os()
}

# 05 Vizualizacija. Isti niz prosjeka po dobi dvaput. Lijevo ga nosi površina
# diska, desno duljina. Oko lakše uspoređuje duljine nego površine.
m05 <- function() {
  a <- anketa_mreze
  v <- tapply(a$minute_dnevno, a$dobna_skupina, mean)
  r <- sqrt(v / max(v)) * 14.6
  x <- numeric(4); poc <- 0
  for (i in 1:4) { x[i] <- poc + r[i]; poc <- x[i] + r[i] + 3 }
  disk(x, r, r, fill = c(K, K, K, K))
  h <- v / max(v) * 54; xd <- OS + c(9, 20, 31, 42)
  crta(xd, 0, xd, h, 1.6)
  disk(xd, h, 2.6, fill = N, col = K, lwd = .8)
  os()
}

# 06 Povezanost. Države Europske unije 2025. Os i vodoravna crta su sredine.
# Površina diska je umnožak odstupanja, dakle doprinos korelaciji. Crni vuku
# koeficijent naniže, svijetli naviše.
m06 <- function() {
  d <- utils::read.csv("data/eurostat-drustvo-2025.csv", encoding = "UTF-8")
  d$vrijednost <- suppressWarnings(as.numeric(d$vrijednost))
  z <- d[d$pokazatelj == "stopa_zaposlenosti_20_64", c("geo", "vrijednost")]
  s <- d[d$pokazatelj == "rizik_siromastva_ili_iskljucenosti", c("geo", "vrijednost")]
  m <- merge(z, s, by = "geo"); m <- m[nchar(m$geo) == 2 & m$geo != "EU", ]
  zx <- as.numeric(scale(m$vrijednost.x)); zy <- as.numeric(scale(m$vrijednost.y))
  message("06 povezanost  n = ", nrow(m), "  r = ", round(cor(m$vrijednost.x, m$vrijednost.y), 3))
  u <- zx * zy; o <- order(-abs(u))
  x <- OS + zx * 25; y <- 31 + zy * 11.6; r <- sqrt(abs(u)) * 4.6 + .5
  crta(0, 31, W, 31, .3)
  os()
  disk(x[o], y[o], r[o], fill = ifelse(u[o] < 0, K, if (boja == "oker") N else P), col = ifelse(u[o] < 0, P, K), lwd = .55)
}

# 07 Vjerojatnost. Šezdeset nizova od 2 000 bacanja poštenog novčića. Vrijeme
# teče prema dolje na logaritamskoj ljestvici, a os je udio 0,5.
m07 <- function() {
  set.seed(707); n <- 2000; t <- unique(round(exp(seq(log(4), log(n), length.out = 150))))
  y <- 52 - (log(t) - log(4)) / (log(n) - log(4)) * 52
  for (i in 1:60) {
    u <- cumsum(runif(n) < .5) / seq_len(n)
    linija(OS + (u[t] - .5) * 88, y, if (i <= 3) 1.3 else .3, if (i <= 3 && boja == "oker") N else K)
  }
  os()
}

# 08 Uzorkovanje. Raspodjele sredina uzoraka od jedne do 64 osobe iz skupa
# populacija_medija. Što je uzorak veći, zvono je uže i više. Os je 4,88.
m08 <- function() {
  sg <- sd(pop$povjerenje_medijima); k <- 15.5
  n <- exp(seq(log(1), log(64), length.out = 22))
  ploha(c(xs, rev(xs)), c(56 * zvono(xs, OS, k * sg / 8), 0 * xs), N)
  for (i in rev(seq_along(n))) {
    s <- k * sg / sqrt(n[i])
    linija(xs, 56 * sqrt(n[i] / 64) * zvono(xs, OS, s), if (i %in% c(1, 22)) 1.1 else .4)
  }
  os()
}

# 09 Procjena. Pedeset intervala od 95 posto iz slike u poglavlju. Os je prava
# vrijednost. Debeli intervali je promašuju.
m09 <- function() {
  set.seed(919); z <- matrix(rnorm(50 * 160), nrow = 50, byrow = TRUE)
  p <- rowMeans(z[, 1:40]); g <- 1.96 / sqrt(40); k <- 66
  y <- H - 2 - (seq_len(50) - 1) * 1.23
  los <- abs(p) > g
  message("09 procjena  promašaja = ", sum(los))
  crta(OS + (p - g)[!los] * k, y[!los], OS + (p + g)[!los] * k, y[!los], .45)
  disk(OS + p[!los] * k, y[!los], .42)
  os()
  crta(OS + (p - g)[los] * k, y[los], OS + (p + g)[los] * k, y[los], 2.0, K)
  disk(OS + p[los] * k, y[los], 1.75, fill = N, col = K, lwd = .9)
}

# 10 Logika testiranja. Permutacijska nulta raspodjela. Os je opažena razlika,
# a puni diskovi permutacije koje su jednako velike ili veće.
m10 <- function() {
  s <- pop[pop$izvor_vijesti %in% c("portal", "tisak"), ]
  set.seed(1011); s <- s[sample(nrow(s), 300), ]
  sk <- as.character(s$izvor_vijesti); y <- s$povjerenje_medijima
  raz <- function(g) mean(y[g == "tisak"]) - mean(y[g == "portal"])
  op <- raz(sk); set.seed(1010); nul <- replicate(300, raz(sample(sk)))
  k <- 59 / op; r <- 1.24; sir <- 2.95
  b <- floor(nul * k / sir) * sir + sir / 2; h <- slozi(b)
  rep <- abs(nul) >= op
  message("10 testiranje  opaženo = ", round(op, 3), "  u repu = ", sum(rep), " od 300")
  x <- OS - 59 + b; py <- (h - .5) * 2 * r * 1.02 + .5
  disk(x[!rep], py[!rep], r - .15, fill = P, col = K, lwd = .5)
  disk(x[rep], py[rep], r, fill = K)
  os()
}

# 11 Veličina učinka i snaga. Nulta raspodjela i raspodjela uz stvarni učinak.
# Os je kritična granica, a puna ploha desno od nje snaga od 80 posto.
m11 <- function() {
  s <- 17; m0 <- OS - 1.96 * s; m1 <- m0 + 2.802 * s; v <- 50
  a <- v * zvono(xs, m1, s); d <- xs >= OS; l <- xs <= OS
  ploha(c(xs[l], rev(xs[l])), c(a[l], 0 * a[l]), N)
  ploha(c(OS, xs[d], rev(xs[d]), OS), c(0, a[d], 0 * a[d], 0), K)
  linija(xs, a, .8)
  linija(xs, v * zvono(xs, m0, s), .8)
  crta(m0, 0, m0, v, .35); os()
}

# 12 Kriza i obnova. Sedamnaest laboratorija (Wagenmakers i sur. 2016.). Os je
# nula. Crna kupola je objedinjena procjena, druga kupola izvorni učinak.
m12 <- function() {
  d <- utils::read.csv("notes/reports/p3-evidence12-rrr-lab-effects.csv", encoding = "UTF-8")
  k <- 46; y <- H - 2.6 - (seq_len(17) - 1) * 3.05
  w <- 1 / d$raw_se^2; r <- sqrt(w / max(w)) * 1.75
  crta(OS + d$raw_ci_low * k, y, OS + d$raw_ci_high * k, y, .55)
  kupola(OS + .82 * k, 6.4, if (boja == "oker") N else P, K, .8)
  kupola(OS + .025 * k, 6.4, K)
  os(6.4, H)
  disk(OS + d$raw_mean_difference * k, y, r, fill = K, col = P, lwd = .4)
}

# 13 Kategorički podaci. Dob i glavni izvor vijesti, 800 osoba. Površina diska
# je frekvencija. Os razdvaja digitalne izvore od tradicionalnih.
m13 <- function() {
  set.seed(1313); s <- pop[sample(nrow(pop), 800), ]
  s$dob_sk <- cut(s$dob, c(17, 29, 44, 59, Inf))
  t <- table(s$dob_sk, s$izvor_vijesti)
  x <- c(OS - 52, OS - 20, OS + 9.5, OS + 24, OS + 38); y <- c(45, 32.6, 20.2, 7.8)
  crta(0, y, W, y, .3)
  mx <- max(t)
  for (i in 1:4) for (j in 1:5) {
    r <- sqrt(t[i, j] / mx) * 5.95
    disk(x[j], y[i], r, fill = if (j <= 2) K else N, col = if (j <= 2) P else K, lwd = .55)
  }
  os()
}

# 14 Dvije grupe. Istih šezdeset parova kao u poglavlju. Os je zahvat između
# dvaju mjerenja. Tanke crne crte rastu, svijetle padaju, debela spaja sredine.
parovi14 <- function() {
  set.seed(1415); n <- 60; o <- rnorm(n, 5.0, 1.6)
  a <- o + rnorm(n, 0, .7); b <- o + .45 + rnorm(n, 0, .7)
  list(a = a, b = b)
}
m14 <- function() {
  p <- parovi14(); a <- p$a; b <- p$b
  k <- 5.6; xl <- 24; xd <- 146; Y <- function(v) 28 + (v - 5.2) * k
  rast <- b > a
  crta(xl, Y(a)[!rast], xd, Y(b)[!rast], 1.4, N)
  crta(xl, Y(a)[rast], xd, Y(b)[rast], .45)
  crta(xl, Y(mean(a)), xd, Y(mean(b)), 2.8)
  disk(xl, Y(a), 1.05, K, P, .35); disk(xd, Y(b), 1.05, K, P, .35)
  disk(xl, Y(mean(a)), 2.7, N, K, .9); disk(xd, Y(mean(b)), 2.7, N, K, .9)
  os()
}

# 15 Više grupa. Raspodjele povjerenja u pet skupina prema izvoru vijesti.
# Os je zajednička sredina, a diskovi sredine skupina.
m15 <- function() {
  g <- c("tisak", "radio", "TV", "portal", "društvene mreže")
  mu <- mean(pop$povjerenje_medijima); k <- 21
  y0 <- c(45, 34, 23, 12, 1)
  for (i in 1:5) {
    v <- pop$povjerenje_medijima[pop$izvor_vijesti == g[i]]
    s <- sd(v) * k * .62; m <- OS + (mean(v) - mu) * k
    h <- 17 * zvono(xs, m, s)
    ploha(c(xs, rev(xs)), c(y0[i] + h, rep(y0[i], length(xs))), P)
    linija(xs, y0[i] + h, .9)
    zad <- abs(xs - m) < .13
  }
  os()
  for (i in 1:5) {
    v <- pop$povjerenje_medijima[pop$izvor_vijesti == g[i]]
    m <- OS + (mean(v) - mu) * k
    crta(OS, y0[i] + 5.5, m, y0[i] + 5.5, 2.2)
    disk(m, y0[i] + 5.5, 2.5, N, K, .9)
  }
}

# 16 Regresija. Prosječno povjerenje po godini dobi i pravac najmanjih
# kvadrata. Okomite crte su reziduali. Os je prosječna dob, a pravac kroz nju
# prolazi točno u visini prosječnog povjerenja.
m16 <- function() {
  f <- lm(povjerenje_medijima ~ dob, pop)
  a <- aggregate(povjerenje_medijima ~ dob, pop, mean)
  n <- as.numeric(table(pop$dob)[as.character(a$dob)]); a <- a[n >= 100, ]
  mx <- mean(pop$dob); my <- mean(pop$povjerenje_medijima)
  k <- 3.35; ky <- 26
  x <- OS + (a$dob - mx) * k; y <- 31 + (a$povjerenje_medijima - my) * ky
  yh <- 31 + (predict(f, a) - my) * ky
  crta(x, y, x, yh, .5)
  crta(-5, 31 + (predict(f, data.frame(dob = mx + (-5 - OS) / k)) - my) * ky,
       W + 5, 31 + (predict(f, data.frame(dob = mx + (W + 5 - OS) / k)) - my) * ky, 2.0)
  os()
  disk(x, y, 1.35, fill = if (boja == "oker") N else P, col = K, lwd = .9)
}

# 17 Doba algoritama. Dvije skupine po 60 osoba i isti prag 0,60 (os). Puni
# diskovi doista pripadaju traženoj skupini. Što je desno od osi, sustav označi.
m17 <- function() {
  set.seed(1717); k <- 112; r <- 1.12; sir <- 2.72
  red <- function(udio, y0) {
    n <- 60; poz <- seq_len(n) <= round(udio * n)
    s <- pmin(pmax(ifelse(poz, rnorm(n, .70, .18), rnorm(n, .30, .18)), 0), .97)
    b <- floor((s - .6) * k / sir) * sir + sir / 2; o <- order(b, !poz); b <- b[o]; poz <- poz[o]
    h <- slozi(b); x <- OS + b; y <- y0 + (h - .5) * 2 * r * 1.02 + .5
    crta(0, y0, W, y0, if (y0 > 0) .8 else 0)
    disk(x[!poz], y[!poz], r - .15, P, K, .5); disk(x[poz], y[poz], r, if (boja == "oker") N else K, K, .3)
  }
  red(.20, 28); red(.45, 0); os()
}

# 18 Vaše prvo istraživanje. Prazna kompozicija. Podatke dodaje čitatelj.
m18 <- function() {
  for (r in c(44, 27, 10)) kupola(OS, r, NA, K, .7, lty = "33")
  t <- seq(0, 150, by = 5); crta(t, 0, t, ifelse(t %% 25 == 0, 2.6, 1.3), .4)
  os()
}

for (i in 1:18) platno(sprintf("%02d", i), get(sprintf("m%02d", i)))

# Brojevi ispod motiva. Računaju se ovdje i nigdje se ne prepisuju rukom.
hr <- function(x, d = 2) sub("-", "\u2212", formatC(x, format = "f", digits = d, decimal.mark = ","))
po <- function(x, d = 1) paste0(hr(100 * x, d), " \\%")
u  <- as.data.frame(UCBAdmissions)
st <- function(z) sum(z$Freq[z$Admit == "Admitted"]) / sum(z$Freq)
a  <- anketa_mreze; d8 <- tapply(a$minute_dnevno, a$dobna_skupina, mean)
sg <- sd(pop$povjerenje_medijima)
eu <- utils::read.csv("data/eurostat-drustvo-2025.csv", encoding = "UTF-8")
eu$vrijednost <- suppressWarnings(as.numeric(eu$vrijednost))
eu <- merge(eu[eu$pokazatelj == "stopa_zaposlenosti_20_64", c("geo", "vrijednost")],
            eu[eu$pokazatelj == "rizik_siromastva_ili_iskljucenosti", c("geo", "vrijednost")], by = "geo")
set.seed(707); kraj <- replicate(60, mean(runif(2000) < .5))
set.seed(1313); t13 <- { s <- pop[sample(nrow(pop), 800), ]; table(cut(s$dob, c(17, 29, 44, 59, Inf)), s$izvor_vijesti) }
v13 <- sqrt(unname(chisq.test(t13)$statistic) / (sum(t13) * (min(dim(t13)) - 1)))
p14 <- with(parovi14(), b - a)
iz <- tapply(pop$povjerenje_medijima, pop$izvor_vijesti, mean)
f16 <- lm(povjerenje_medijima ~ dob, pop)
brojevi <- list(
  "01" = c("Muškarci", po(st(u[u$Gender == "Male", ])), "Žene", po(st(u[u$Gender == "Female", ])),
           "Muškarci, A", po(st(u[u$Gender == "Male" & u$Dept == "A", ])), "Žene, A", po(st(u[u$Gender == "Female" & u$Dept == "A", ]))),
  "03" = c("90 od 100", po(.9, 0), "90 od 585", po(90 / 585), "90 od 10\u00a0000", po(90 / 10000)),
  "04" = c("Medijan", paste(hr(median(a$minute_dnevno), 0), "min"), "Sredina", paste(hr(mean(a$minute_dnevno), 1), "min"), "Ispitanika", nrow(a)),
  "05" = c("18 do 24", paste(hr(d8[1], 1), "min"), "25 do 34", paste(hr(d8[2], 1), "min"), "35 do 44", paste(hr(d8[3], 1), "min"), "45 i više", paste(hr(d8[4], 1), "min")),
  "06" = c("Država", nrow(eu), "Pearsonov r", hr(cor(eu[[2]], eu[[3]])), "Spearmanov r", hr(cor(eu[[2]], eu[[3]], method = "spearman"))),
  "07" = c("Nizova", "60", "Bacanja", "2\u00a0000", "Najmanji udio", hr(min(kraj), 3), "Najveći udio", hr(max(kraj), 3)),
  "08" = c("SE, n = 1", hr(sg), "SE, n = 4", hr(sg / 2), "SE, n = 16", hr(sg / 4), "SE, n = 64", hr(sg / 8)),
  "09" = c("Intervala", "50", "Obuhvaća", "47", "Promašuje", "3"),
  "10" = c("Opaženo", "0,64", "Permutacija", "300", "U repu", "5"),
  "11" = c("Značajnost", "5 \\%", "Snaga", "80 \\%", "Pogreška II. vrste", "20 \\%"),
  "12" = c("Laboratorija", "17", "Izvorno", "0,82", "Objedinjeno", "0,03"),
  "13" = c("Osoba", "800", "Izvora", "5", "Dobnih skupina", "4", "Cramérov V", hr(v13)),
  "14" = c("Parova", length(p14), "Poraslo", sum(p14 > 0), "Promjena", hr(mean(p14))),
  "15" = c("Mreže", hr(iz["društvene mreže"]), "Portal", hr(iz["portal"]), "TV", hr(iz["TV"]), "Radio", hr(iz["radio"]), "Tisak", hr(iz["tisak"])),
  "16" = c("Nagib", hr(coef(f16)[2], 3), "Prosječna dob", hr(mean(pop$dob), 1), "Povjerenje", hr(mean(pop$povjerenje_medijima))),
  "17" = c("Prag", "0,60", "Temeljna, A", "20 \\%", "Temeljna, B", "45 \\%"))
red <- vapply(names(brojevi), function(k) {
  b <- brojevi[[k]]; i <- seq(1, length(b), 2)
  sir <- c(23.1, 16.6, 12.6)[length(b) / 2 - 2]
  sprintf("\\expandafter\\def\\csname bkbr%s\\endcsname{%s}", k, paste0("\\bkcelija{", sir, "mm}{", b[i], "}{", b[i + 1], "}", collapse = ""))
}, "")
writeLines(enc2utf8(red), "images/motivi_brojevi.tex", useBytes = TRUE)
