// İki katmanlı ızgara yönlendirici çekirdeği (Dijkstra, yön durumlu, büküm cezalı)
// Durum = ((katman*H + y)*W + x)*9 + yön   (yön 8 = başlangıç)
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef struct { float f; int32_t s; } Node;
static Node *heap; static int hn, hcap;
static void push(float f, int32_t s) {
    if (hn >= hcap) { hcap = hcap ? hcap * 2 : 1 << 16; heap = realloc(heap, hcap * sizeof(Node)); }
    int i = hn++;
    while (i > 0) { int p = (i - 1) >> 1; if (heap[p].f <= f) break; heap[i] = heap[p]; i = p; }
    heap[i].f = f; heap[i].s = s;
}
static Node pop(void) {
    Node top = heap[0], last = heap[--hn]; int i = 0;
    for (;;) { int c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && heap[c + 1].f < heap[c].f) c++;
        if (heap[c].f >= last.f) break; heap[i] = heap[c]; i = c; }
    heap[i] = last; return top;
}
static const int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1};
static const int DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};

// free_: 2*W*H (1 = iz geçebilir), via_ok: W*H, src/tgt: 2*W*H
// out: hücre indeksleri (katman*W*H + y*W + x), kaynaktan hedefe. Dönüş: uzunluk, 0 = yol yok
int route(int W, int H, const uint8_t *free_, const uint8_t *via_ok, const uint8_t *src, const uint8_t *tgt,
          float via_cost, float bend45, float bend90, int32_t *out, int maxout, int maxexp) {
    int N = 2 * W * H, S = N * 9;
    float *g = malloc(sizeof(float) * S);
    int32_t *prev = malloc(sizeof(int32_t) * S);
    for (int i = 0; i < S; i++) g[i] = INFINITY;
    hn = 0;
    for (int c = 0; c < N; c++) if (src[c] && free_[c]) { int s = c * 9 + 8; g[s] = 0; prev[s] = -1; push(0, s); }
    int found = -1, exp = 0;
    while (hn) {
        Node nd = pop(); int s = nd.s; if (nd.f > g[s]) continue;
        int c = s / 9, d = s % 9;
        if (tgt[c]) { found = s; break; }
        if (++exp > maxexp) break;
        int L = c / (W * H), r = c % (W * H), y = r / W, x = r % W;
        for (int k = 0; k < 8; k++) {
            int nx = x + DX[k], ny = y + DY[k];
            if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
            int nc = L * W * H + ny * W + nx;
            if (!free_[nc]) continue;
            if (k & 1) { // çapraz: köşe hücreleri de serbest olmalı
                if (!free_[L * W * H + y * W + nx] || !free_[L * W * H + ny * W + x]) continue;
            }
            float cost = (k & 1) ? 1.41421f : 1.0f;
            if (d < 8 && d != k) { int t = abs(d - k); if (t > 4) t = 8 - t; cost += (t == 1) ? bend45 : (t == 2 ? bend90 : 50.0f); }
            int ns = nc * 9 + k; float ng = g[s] + cost;
            if (ng < g[ns]) { g[ns] = ng; prev[ns] = s; push(ng, ns); }
        }
        if (via_ok[r]) {
            int nc = (1 - L) * W * H + r;
            if (free_[nc]) { int ns = nc * 9 + 8; float ng = g[s] + via_cost;
                if (ng < g[ns]) { g[ns] = ng; prev[ns] = s; push(ng, ns); } }
        }
    }
    int n = 0;
    if (found >= 0) {
        int32_t *tmp = malloc(sizeof(int32_t) * maxout);
        for (int s = found; s >= 0 && n < maxout; s = prev[s]) tmp[n++] = s / 9;
        for (int i = 0; i < n; i++) out[i] = tmp[n - 1 - i];
        free(tmp);
    }
    free(g); free(prev);
    return n;
}
