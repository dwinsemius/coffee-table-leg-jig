# Software z-buffer render of preview_mesh.csv (base R; no GL needed).
args <- commandArgs(TRUE); csv <- args[1]; out <- args[2]
D <- read.csv(csv)
cols <- c(leg = "#b88a5a", jigL = "#2f86d6", jigR = "#e8902a")
view <- function(az, el) {
  a <- az*pi/180; ph <- el*pi/180 - pi/2
  Rz <- matrix(c(cos(a),-sin(a),0, sin(a),cos(a),0, 0,0,1), 3, byrow=TRUE)
  Rx <- matrix(c(1,0,0, 0,cos(ph),-sin(ph), 0,sin(ph),cos(ph)), 3, byrow=TRUE)
  Rx %*% Rz
}
render <- function(d, az, el, W = 800, Hh = 800, crop = NULL) {
  M <- view(az, el)
  V <- lapply(1:3, function(k) t(M %*% t(as.matrix(d[, paste0(c("x","y","z"), k)]))))
  allx <- unlist(lapply(V, function(v) v[,1])); ally <- unlist(lapply(V, function(v) v[,2]))
  if (is.null(crop)) crop <- c(range(allx), range(ally))
  pad <- 0.03 * max(diff(crop[1:2]), diff(crop[3:4]))
  xl <- c(crop[1]-pad, crop[2]+pad); yl <- c(crop[3]-pad, crop[4]+pad)
  sc <- min(W/diff(xl), Hh/diff(yl))
  zb <- matrix(-Inf, Hh, W); img <- array(1, c(Hh, W, 3))
  base <- t(col2rgb(cols[as.character(d$grp)]))/255
  for (i in seq_len(nrow(d))) {
    p <- sapply(1:3, function(k) V[[k]][i, ])           # 3 x 3 (sx,sy,dp) by vertex
    px <- (p[1,] - xl[1]) * sc; py <- Hh - (p[2,] - yl[1]) * sc
    u <- p[,2]-p[,1]; v <- p[,3]-p[,1]
    nrm <- c(u[2]*v[3]-u[3]*v[2], u[3]*v[1]-u[1]*v[3], u[1]*v[2]-u[2]*v[1]); l <- sqrt(sum(nrm^2)); if (l == 0) next
    nrm <- nrm/l; if (nrm[3] < 0) nrm <- -nrm
    zw <- mean(c(d$z1[i], d$z2[i], d$z3[i])); zt <- max(d$z1, d$z2, d$z3)
    dim <- if (d$grp[i] == "leg") max(0.25, 1 - 0.22 * (zt - zw)) else 1   # pits (slots, bore) read darker
    sh <- dim * (0.30 + 0.70 * max(0, 0.55*nrm[3] + 0.45*(-nrm[1]*0.6 + nrm[2]*0.8)))
    x0 <- max(1, floor(min(px))); x1 <- min(W, ceiling(max(px)))
    y0 <- max(1, floor(min(py))); y1 <- min(Hh, ceiling(max(py)))
    if (x1 < x0 || y1 < y0) next
    g <- expand.grid(x = x0:x1, y = y0:y1)
    den <- (py[2]-py[3])*(px[1]-px[3]) + (px[3]-px[2])*(py[1]-py[3]); if (abs(den) < 1e-9) next
    l1 <- ((py[2]-py[3])*(g$x-px[3]) + (px[3]-px[2])*(g$y-py[3]))/den
    l2 <- ((py[3]-py[1])*(g$x-px[3]) + (px[1]-px[3])*(g$y-py[3]))/den
    l3 <- 1 - l1 - l2; ins <- l1 >= -0.01 & l2 >= -0.01 & l3 >= -0.01
    if (!any(ins)) next
    g <- g[ins,]; z <- (l1*p[3,1] + l2*p[3,2] + l3*p[3,3])[ins]
    cur <- zb[cbind(g$y, g$x)]; w <- z > cur
    if (!any(w)) next
    g <- g[w,]; zb[cbind(g$y, g$x)] <- z[w]
    for (c in 1:3) img[cbind(g$y, g$x, c)] <- min(1, base[i,c]*sh)
  }
  list(img = img, crop = crop)
}
show <- function(r, title) {
  par(mar = c(0, 0, 2, 0)); H <- dim(r$img)[1]; W <- dim(r$img)[2]
  plot(c(0, W), c(0, H), type = "n", asp = 1, axes = FALSE, xlab = "", ylab = "", main = title, cex.main = 1.2)
  rasterImage(as.raster(r$img), 0, 0, W, H)
}
png(out, 2000, 1500, res = 150)
par(mfrow = c(2, 2))
for (j in c("jigL", "jigR")) {
  d <- D[D$grp %in% c("leg", j), ]
  r <- render(d, 215, 38); show(r, paste0("East leg + jig ", sub("jig", "", j), " (oblique)"))
}
lg <- D[D$grp == "leg", ]
r0 <- render(lg, 0, 90); show(r0, "Leg top, no jig: slots and 5/8in bore")
d <- D[D$grp %in% c("leg", "jigL"), ]
show(render(d, 0, 90, crop = r0$crop), "Same view with jig L on (slits are the thin dark lines)")
dev.off()
