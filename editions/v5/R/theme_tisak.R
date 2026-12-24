# theme_tisak.R -------------------------------------------------------------
# Tiskarska inačica teme grafova. Učitava je R/setup.R samo za LaTeX izlaz,
# nakon theme_book.R, pa poglavlja ostaju ista. Mijenja tri stvari.
#   1. Boje. Umjesto tamnomodre i okera, koji u jednobojnom tisku postaju dvije
#      gotovo jednake sive, grafovi dobivaju čistu crnu i četiri razdvojene sive.
#   2. Naglasak. skala_naglasak() daje punu crnu (ili drugu tintu), a sve ostalo
#      uzmiče u svijetlu sivu. Ono što graf želi pokazati vidi se odmah.
#   3. Veličinu slova. Natpisi izlaze u istoj veličini na svim slikama, bez
#      obzira na to kolika je širina platna zadana u bloku koda.
#
#   Varijabla okoline KNJIGA_TINTA=oker uključuje drugu tintu.
# ---------------------------------------------------------------------------
.dvije <- identical(Sys.getenv("KNJIGA_TINTA", "crna"), "oker")
OKER   <- "#E8B343"
.sir   <- 112 / 25.4                               # širina stupca u inčima

.tisak <- c(paper = "#FFFFFF", `paper-soft` = "#FFFFFF", surface = "#FFFFFF",
  ink = "#000000", `ink-soft` = "#000000", `ink-mute` = "#000000", `ink-faint` = "#000000",
  rule = "#9C9C9C", `rule-soft` = "#C8C8C8",
  accent = if (.dvije) OKER else "#000000", `on-accent` = "#000000",
  `accent-deep` = "#000000", `accent-dark` = "#000000", `accent-wash` = "#EBEBEB",
  concept = "#000000", error = "#000000", alert = "#000000",
  `data-1` = "#000000", `data-2` = "#4A4A4A", `data-3` = "#7D7D7D",
  `data-4` = "#A6A6A6", `data-5` = "#CFCFCF",
  `brand-mustard` = OKER, `brand-navy` = "#000000", `brand-cream` = "#FFFFFF",
  `brand-red` = "#000000", `brand-ink` = "#000000")
tok <- .tisak
tok_boja <- function(ime, varijanta = "svijetla") {
  if (!ime %in% names(.tisak)) stop("Nepoznat token boje: ", ime)
  unname(.tisak[[ime]])
}
sivo <- c("#000000", "#4A4A4A", "#8A8A8A", "#B4B4B4", "#D6D6D6")
.paleta_diskretna <- function(varijanta = "svijetla")
  c(tinta = "#000000", modra = "#5A5A5A", zemlja = "#8A8A8A", siva = "#B4B4B4", blijeda = "#D6D6D6")
boje_knjige <- .paleta_diskretna()
# Tonovi ovise o broju razina. Dvije skupine dobivaju crnu i jedinu sivu knjige.
.ton_ploha <- function(n) switch(min(n, 5), "#000000", c("#000000", "#B8B8B8"),
  c("#000000", "#8A8A8A", "#D0D0D0"), c("#000000", "#6A6A6A", "#A6A6A6", "#D6D6D6"), sivo)
.ton_znak  <- function(n) switch(min(n, 5), "#000000", c("#000000", "#8A8A8A"),
  c("#000000", "#000000", "#8A8A8A"), c("#000000", "#4A4A4A", "#7D7D7D", "#A6A6A6"), sivo)
scale_fill_sivo   <- function(...) discrete_scale("fill", palette = .ton_ploha, ...)
scale_color_sivo  <- function(...) discrete_scale("colour", palette = .ton_znak, ...)
scale_colour_sivo <- scale_color_sivo

# Tanka siva crta u offsetu postaje niz točaka. Zato je svaka tanka crta crna,
# a ono što treba uzmaknuti postaje tanje, ne svjetlije.
.je_siva <- function(z) is.character(z) && length(z) == 1 && !is.na(z) && {
  r <- tryCatch(grDevices::col2rgb(z)[, 1], error = function(e) c(0, 0, 0)); diff(range(r)) < 3 && r[1] > 0 && r[1] < 250 }
.tvrdo <- function(a) {
  b <- if (is.null(a$colour)) a$color else a$colour
  if (.je_siva(b) && (is.null(a$linewidth) || a$linewidth <= 1)) {
    a$colour <- "#000000"; a$color <- NULL
    a$linewidth <- max(.28, .55 * (if (is.null(a$linewidth)) .5 else a$linewidth))
  }
  a
}
geom_vline   <- function(...) do.call(ggplot2::geom_vline, .tvrdo(list(...)))
geom_hline   <- function(...) do.call(ggplot2::geom_hline, .tvrdo(list(...)))
geom_segment <- function(...) do.call(ggplot2::geom_segment, .tvrdo(list(...)))
annotate <- function(geom, ...) {
  a <- list(...); if (identical(geom, "text")) { a$color <- NULL; a$colour <- "#000000" }
  do.call(ggplot2::annotate, c(list(geom), a))
}

# Koliko se platno smanjuje kad uđe u stupac od 112 mm.
.k <- function() {
  w <- tryCatch(knitr::opts_current$get("fig.width"), error = function(e) NULL)
  if (is.null(w) || !is.numeric(w)) 1 else w[[1]] / .sir
}
.pt <- function(x) x / 2.13                        # točke u linewidth

theme_knjiga <- function(base_size = 9, mreza = "y", varijanta = "svijetla") {
  k <- .k(); b <- 8.4 * k; crna <- "#000000"
  t <- theme_minimal(base_size = b, base_family = .pismo("sucelje")) + theme(
    text = element_text(colour = crna),
    plot.background = element_rect(fill = NA, colour = NA),
    panel.background = element_rect(fill = NA, colour = NA),
    panel.border = element_blank(), panel.grid.minor = element_blank(),
    panel.grid.major = element_line(colour = crna, linewidth = .pt(.3) * k, linetype = "13"),
    axis.line.x = element_line(colour = crna, linewidth = .pt(.9) * k),
    axis.line.y = element_blank(), axis.ticks.y = element_blank(),
    axis.ticks.x = element_line(colour = crna, linewidth = .pt(.45) * k),
    axis.ticks.length.x = unit(2.6 * k, "pt"),
    axis.text = element_text(family = .pismo("mono"), size = 7.2 * k, colour = crna),
    axis.text.x = element_text(margin = margin(t = 2.4 * k)),
    axis.text.y = element_text(margin = margin(r = 4 * k)),
    axis.title = element_text(size = 8.2 * k, colour = crna, hjust = 0),
    axis.title.x = element_text(margin = margin(t = 5 * k)),
    axis.title.y = element_text(margin = margin(r = 6 * k), angle = 90),
    plot.title = element_text(face = "bold", size = 9 * k, hjust = 0, margin = margin(b = 4 * k)),
    plot.subtitle = element_text(size = 8.2 * k, hjust = 0, margin = margin(b = 8 * k)),
    plot.title.position = "plot", plot.margin = margin(3 * k, 3 * k, 2 * k, 1 * k),
    legend.position = "top", legend.justification = "left", legend.direction = "horizontal",
    legend.title = element_blank(), legend.text = element_text(size = 8.2 * k, colour = crna),
    legend.key = element_blank(), legend.key.height = unit(9 * k, "pt"),
    legend.margin = margin(0, 0, 5 * k, 0), legend.box.spacing = unit(0, "pt"),
    strip.background = element_blank(),
    strip.text = element_text(face = "bold", size = 8.6 * k, colour = crna, hjust = 0,
                              margin = margin(b = 7 * k)),
    panel.spacing = unit(13 * k, "pt"))
  if (mreza == "y")   t <- t + theme(panel.grid.major.x = element_blank())
  if (mreza == "x")   t <- t + theme(panel.grid.major.y = element_blank())
  if (mreza == "bez") t <- t + theme(panel.grid.major = element_blank())
  t
}

# Hrvatski zapis brojeva vrijedi i na osima kojima poglavlje nije zadalo natpise.
hr_os <- function(x) {
  y <- x[is.finite(x)]
  d <- Find(function(d) all(abs(round(y, d) - y) < 1e-9), 0:4)
  out <- formatC(x, format = "f", digits = if (is.null(d)) 2 else d, big.mark = "\u00a0", decimal.mark = ",")
  out <- sub("-", "\u2212", out); out[!is.finite(x)] <- NA; out
}
# Poglavlja zaokružuju natpise osi na zadani broj decimala, pa oznaka na 0,025
# dobije natpis 0,03. Ovdje se natpis provjerava prema vrijednosti na kojoj
# stoji. Broj decimala je najmanji koji svaku oznaku prikazuje točno.
.uredi_natpise <- function(f, os) {
  if (!is.function(f)) return(f)
  function(x) {
    l <- f(x); ok <- is.finite(x)
    if (!is.character(l) || !any(ok)) return(l)
    g <- gsub("[[:space:]\u00a0\u202f\u2009.]", "", l[ok]); g <- gsub("\u2212", "-", g)
    posto <- all(grepl("%$", g)); v <- if (posto) 100 * x else x
    n <- suppressWarnings(as.numeric(sub(",", ".", sub("%$", "", g), fixed = TRUE)))
    if (anyNA(n)) return(l)
    raz <- diff(range(v[ok])); e <- max(abs(n - v[ok]))
    if (e > max(.5, .1 * raz)) return(l)
    if (e > 1e-6) cat(knitr::opts_current$get("label"), os, paste(l[ok], collapse = "  "),
      paste(signif(v[ok], 6), collapse = "  "), sep = ";", file = "images/osi_zaokruzene.csv", append = TRUE, fill = TRUE)
    o <- hr_os(v); if (posto) o[ok] <- paste0(o[ok], "\u00a0%"); o
  }
}
.neprekidna <- function(fun, os) function(...) {
  a <- list(...); a$labels <- if ("labels" %in% names(a)) .uredi_natpise(a$labels, os) else hr_os
  do.call(fun, a)
}
scale_y_continuous <- .neprekidna(ggplot2::scale_y_continuous, "y")
scale_x_continuous <- .neprekidna(ggplot2::scale_x_continuous, "x")
boja_isticanja <- if (.dvije) OKER else "#000000"

# Naglasak je puna crna (ili oker), ostalo uzmiče.
skala_naglasak <- function(istaknuto, razine, boja = NULL, ostalo = NULL,
                           tip = c("colour", "fill"), varijanta = "svijetla") {
  tip <- match.arg(tip)
  v <- stats::setNames(rep(if (is.null(ostalo)) "#ABABAB" else ostalo, length(razine)), razine)
  v[istaknuto] <- if (tip == "fill" && .dvije) OKER else "#000000"
  if (tip == "fill") scale_fill_manual(values = v) else scale_color_manual(values = v)
}

# Os s diskom. Referentna vrijednost uvijek izgleda kao os na korici.
geom_os <- function(x, natpis = NULL, desno = TRUE, velicina = 2.6) {
  k <- .k(); d <- data.frame(x = x, y = Inf)
  l <- list(
    ggplot2::geom_vline(xintercept = x, linewidth = .pt(.8) * k, colour = "#000000"),
    ggplot2::geom_point(data = d, ggplot2::aes(x = x, y = y), inherit.aes = FALSE, shape = 21,
      size = velicina * k, stroke = .5 * k, colour = "#000000",
      fill = if (.dvije) OKER else "#000000", alpha = 1),
    ggplot2::coord_cartesian(clip = "off"))
  if (!is.null(natpis))
    l <- c(l, list(ggplot2::annotate("text", x = x, y = Inf, label = natpis,
      hjust = if (desno) -.12 else 1.12, vjust = .4, size = 7.6 * k / ggplot2::.pt,
      family = .pismo("mono"), colour = "#000000")))
  l
}
geom_text <- function(...) {
  a <- list(...); k <- .k()
  if (!is.null(a$size) && is.numeric(a$size)) a$size <- max(a$size, 7.2 * k / ggplot2::.pt)
  do.call(ggplot2::geom_text, a)
}
postavi_temu <- function(varijanta = "svijetla", base_size = 9) {
  ggplot2::theme_set(theme_knjiga())
  u <- function(g, v) try(ggplot2::update_geom_defaults(g, v), silent = TRUE)
  u("point", list(colour = "#000000", fill = NA, size = 2, alpha = 1))
  u("line", list(colour = "#000000", linewidth = .65))
  u("path", list(colour = "#000000", linewidth = .65))
  for (g in c("segment", "abline", "hline", "vline", "errorbar", "linerange", "pointrange"))
    u(g, list(colour = "#000000", linewidth = .5))
  for (g in c("bar", "col", "boxplot", "violin")) u(g, list(fill = tok_boja("data-4")))
  u("density", list(colour = "#000000", fill = tok_boja("data-5"), linewidth = .65, alpha = .6))
  u("ribbon", list(fill = tok_boja("data-5"), alpha = .6))
  u("area", list(fill = tok_boja("data-5"), alpha = 1))
  u("smooth", list(colour = "#000000", fill = tok_boja("data-5"), linewidth = .8, alpha = .5))
  u("text", list(family = .pismo("mono"), size = 3.1, colour = "#000000"))
  u("label", list(family = .pismo("mono"), size = 3.1, colour = "#000000", fill = "#FFFFFF"))
  invisible(TRUE)
}
postavi_temu()
