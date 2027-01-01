// Clouds for the skies of every 3D place, worked out once: see skies.py, which builds and runs this.
// skies W H sun_elevation_degrees cover towering wisps seed wide depth out.raw first_row last_row   -> three grey squares of W x H bytes:
//   [how much sun a cloud sends to the eye (square root, 1 = 255/SUN)], [how much light of the open sky], [how dense it is]
// Across: the compass round, the sun in the middle. Up: from the horizon (row 0) to overhead, elevation = 90 * v^1.5 degrees.
// A layer of cumulus from 1300 m up over a round earth, walked through step by step; the light reaches each step
// through the cloud between it and the sun, scattered many times (Wrenninge's octaves). Thin high cloud lies behind it at 8 km.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define R0 6371000.0
#define LOW 1300.0
#define TOP (LOW + DEPTH)
typedef struct { double x, y, z; } V;
static unsigned SEED; static double COVER, TOWER, WISPS, WIDE, DEPTH; // WIDE: metres between clouds, DEPTH: how thick the layer is
static inline unsigned hs(int x, int y, int z) { unsigned h = (unsigned)x * 374761393u + (unsigned)y * 668265263u + (unsigned)z * 2147483647u + SEED * 1274126177u; h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16); }
static inline double rn(int x, int y, int z) { return hs(x, y, z) / 4294967295.0; }
static inline double st(double a, double b, double x) { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }
static inline double cl(double x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static double noise(double x, double y, double z) { // gradient noise, 0 to 1
  int i = floor(x), j = floor(y), k = floor(z); double a = x - i, b = y - j, c = z - k, u = a * a * a * (a * (a * 6 - 15) + 10), v = b * b * b * (b * (b * 6 - 15) + 10), w = c * c * c * (c * (c * 6 - 15) + 10), s = 0;
  for (int q = 0; q < 8; q++) { int p = q & 1, r = q >> 1 & 1, t = q >> 2; unsigned h = hs(i + p, j + r, k + t); double f = a - p, g = b - r, e = c - t; static const signed char G[12][3] = {{1,1,0},{-1,1,0},{1,-1,0},{-1,-1,0},{1,0,1},{-1,0,1},{1,0,-1},{-1,0,-1},{0,1,1},{0,-1,1},{0,1,-1},{0,-1,-1}}; const signed char *d = G[h % 12]; s += (d[0] * f + d[1] * g + d[2] * e) * (p ? u : 1 - u) * (r ? v : 1 - v) * (t ? w : 1 - w); } return cl(s * .62 + .5); }
static double cells(double x, double y, double z) { // round billows: 1 in the middle of a cell, 0 between cells
  int i = floor(x), j = floor(y), k = floor(z); double m = 9; for (int c = -1; c < 2; c++) for (int b = -1; b < 2; b++) for (int a = -1; a < 2; a++) { unsigned h = hs(i + a, j + b, k + c); double dx = i + a + (h & 1023) / 1023. - x, dy = j + b + (h >> 10 & 1023) / 1023. - y, dz = k + c + (h >> 20 & 1023) / 1023. - z, d = dx * dx + dy * dy + dz * dz; if (d < m) m = d; } return cl(1 - sqrt(m)); }
static double fbm(double x, double y, double z, int n) { double s = 0, a = .5, t = 0; for (int i = 0; i < n; i++) { s += a * noise(x, y, z); t += a; x = x * 2.03 + 11.3; y = y * 2.03 + 5.1; z = z * 2.03 + 3.7; a *= .5; } return s / t; }
// density at a point: x, y across the land in metres, h from 0 (the flat foot of the clouds) to 1
static double dens(double x, double y, double h, int fine) {
  if (h <= 0 || h >= 1) return 0; double X = x / WIDE, Y = y / WIDE, w = fbm(X, Y, .5, 4), big = fbm(X * .31 + 7, Y * .31, 2.5, 3); w = w * .74 + big * .26; double clear = 1 - COVER + .16 * st(14000, 52000, sqrt(x * x + y * y)), much = st(clear, clear + .20, w); /* fewer toward the horizon, where they would crowd into a white wall */ if (much <= 0) return 0;
  double high = (.16 + .84 * TOWER) * (.35 + .65 * much), body = st(0, .05, h) * (1 - st(high * .55, high, h)); if (body <= 0) return 0;
  double f = WIDE / 4300, z = h * (TOP - LOW), wx = (noise(x / (420 * f), y / (420 * f), z / (420 * f)) - .5) * 260 * f, wy = (noise(x / (420 * f) + 40, y / (420 * f), z / (420 * f)) - .5) * 260 * f; x += wx; y += wy; z += .5 * (wx - wy); // the air stirs: no heap is quite round
  double b = .56 * cells(x / (800 * f), y / (800 * f), z / (700 * f)) + .44 * cells(x / (350 * f) + 3, y / (350 * f), z / (320 * f)), d = much * body * 1.25 - (1 - b) * .80; if (d <= 0) return 0; if (!fine) return cl(d * 2.2);
  double e = .42 * cells(x / (150 * f), y / (150 * f), z / (135 * f)) + .30 * cells(x / (64 * f) + 5, y / (64 * f), z / (60 * f)) + .28 * fbm(x / (90 * f), y / (90 * f), z / (90 * f), 4); return cl((d - .34 * (1 - e) * (1.15 - .4 * h)) * (2.5 - 1.1 * h)); }
static double phase(double c, double g) { return (1 - g * g) / (4 * M_PI * pow(1 + g * g - 2 * g * c, 1.5)); }
int main(int n, char **a) {
  if (n < 13) return 1; int W = atoi(a[1]), H = atoi(a[2]); double el = atof(a[3]) * M_PI / 180; COVER = atof(a[4]); TOWER = atof(a[5]); WISPS = atof(a[6]); SEED = atoi(a[7]); WIDE = atof(a[8]); DEPTH = atof(a[9]); int from = atoi(a[11]), to = atoi(a[12]);
  V S = {0, cos(el), sin(el)}; unsigned char *o = calloc(3 * W * (to - from), 1); const double SIG = .030, EYE = R0;
  for (int j = from; j < to; j++) for (int i = 0; i < W; i++) {
    double v = (j + .5) / H, e = pow(v, 1.5) * M_PI / 2, az = ((i + .5) / W - .5) * 2 * M_PI; V d = {sin(az) * cos(e), cos(az) * cos(e), sin(e)}; double c = d.x * S.x + d.y * S.y + d.z * S.z;
    double B = EYE * d.z, t0 = -B + sqrt(B * B + (R0 + LOW) * (R0 + LOW) - EYE * EYE), t1 = -B + sqrt(B * B + (R0 + TOP) * (R0 + TOP) - EYE * EYE); if (t0 > 90000) continue;
    int N = 90 + (int)(150 * (1 - d.z)); double dt = (t1 - t0) / N, T = 1, sun = 0, sky = 0; if (dt > 260) { dt = 260; } double jit = rn(i, j, 77);
    for (double t = t0 + dt * jit; t < t1 && T > .012; t += dt) {
      double x = d.x * t, y = d.y * t, z = sqrt(EYE * EYE + t * t + 2 * EYE * t * d.z) - R0, h = (z - LOW) / (TOP - LOW), q = dens(x, y, h, 1); if (q <= .004) continue;
      double tau = 0, s = 0, step = 34; for (int k = 0; k < 8; k++) { double m = s + step * .5; tau += dens(x + S.x * m, y + S.y * m, h + S.z * m / (TOP - LOW), k < 3) * step; s += step; step *= 1.55; } tau *= SIG;
      double L = 0, A = 1, Bk = 1, C = 1; for (int k = 0; k < 5; k++) { L += A * exp(-tau * Bk) * (.72 * phase(c, .80 * C) + .28 * phase(c, -.22 * C)); A *= .70; Bk *= .30; C *= .55; }
      double powder = 1 - .55 * exp(-tau * 2.2 - q * 3), up = 0; for (int k = 0; k < 3; k++) up += dens(x, y, h + (60 + 170 * k) / (TOP - LOW), 0) * (k ? 170 : 90); double amb = .46 + .54 * exp(-up * SIG * .20) * (.5 + .5 * st(0, .5, h)), ext = SIG * q, tr = exp(-ext * dt); sun += T * (1 - tr) * L * powder * 4 * M_PI; sky += T * (1 - tr) * amb; T *= tr; }
    double al = 1 - T; // thin high cloud behind: combed by the wind, in sheets
    if (WISPS > 0) { double t = -B + sqrt(B * B + (R0 + 8200.) * (R0 + 8200.) - EYE * EYE), x = d.x * t / 9000, y = d.y * t / 9000, r = x * .82 + y * .57, s = y * .82 - x * .57, b1 = fbm(r * .5 + 3, s * .5, 9, 4), q1 = fbm(r * .55 + 1.6 * b1, s * 2.6 + 2.2 * b1, 4, 6), q2 = fbm(r * 2.1 + 3 * b1, s * 7.5 + 3 * b1, 6, 4), w = st(.50 - .1 * WISPS, .80, q1 * .74 + q2 * .26) * st(.42, .66, b1) * WISPS, k = (1 - exp(-w * 1.15)) * st(1.5, 9, e * 57.3); sun += T * k * (.62 * phase(c, .78) + .38 * phase(c, .0)) * 4 * M_PI * .62; sky += T * k * .85; al += T * k; }
    if (al < .003) continue; double cap = sun / al, am = sky / al; size_t p = (size_t)(j - from) * W + i, Q = (size_t)W * (to - from); o[p] = 255 * sqrt(cl(cap / 4)); o[p + Q] = 255 * cl(am); o[p + 2 * Q] = 255 * cl(al); }
  FILE *f = fopen(a[10], "wb"); fwrite(o, 1, 3 * (size_t)W * (to - from), f); fclose(f); return 0; }
