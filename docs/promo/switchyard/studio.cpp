// MagicNet / Switchyard. Orthographic product studio, Z up. All dimensions illustrative.
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <array>
using namespace std;
using F = float;
const F pi = M_PI, tau = 2 * pi;
F sat(F x) { return min(1.f, max(0.f, x)); }
F smooth(F x) {
  x = sat(x);
  return x * x * (3 - 2 * x);
}
F ease(F t, F l, F r) { return smooth((t - l) / (r - l)); }
F ramp(F t, F l, F r) {
  F u = sat((t - l) / (r - l));
  return u < .5 ? 4 * u * u * u : 1 - 4 * (1 - u) * (1 - u) * (1 - u);
}
F frac(F t) { return t - floorf(t); }
struct V {
  F x = 0, y = 0, z = 0;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(F b) const { return {x * b, y * b, z * b}; }
  V operator*(V b) const { return {x * b.x, y * b.y, z * b.z}; }
};
F dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
F norm(V a) { return sqrtf(dot(a, a)); }
V unit(V a) { return a * (1.f / max(.000001f, norm(a))); }
V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
V xy(F a) { return {cosf(a), sinf(a), 0}; }
V z(F d) { return {0, 0, d}; }
V mix(V a, V b, F u) { return a + (b - a) * u; }
const V paper{245, 241, 231}, cream{253, 250, 241}, steel{170, 173, 173}, ink{30, 38, 52},
    rubber{51, 59, 70}, orange{252, 94, 33}, red{221, 56, 18}, jade{47, 153, 147}, mint{127, 210, 190},
    blue{49, 93, 217}, butter{255, 192, 66}, white{255, 255, 255};
struct View {
  V X, Y, Z, C;
  F scale, w, h;
  void set(V center, F span, F yaw, F pitch, F width, F height) {
    C = center;
    X = xy(-yaw);
    Y = xy(pi * .5f - yaw) * cosf(pitch) - z(sinf(pitch));
    Z = cross(X, Y);
    scale = width / span;
    w = width * .5f;
    h = height * .5f;
  }
  V screen(V p) const {
    p = p - C;
    return {w + dot(p, X) * scale, h + dot(p, Y) * scale, dot(p, Z)};
  }
  V world(F x, F y, F depth) const {
    return C + (X * (x - w) + Y * (y - h)) * (1.f / scale) + Z * depth;
  }
} cam, lamp;
struct Pixel {
  V n, c;
  F d, gloss;
};
struct Vertex {
  V p, n;
};
int W, H, S, quality;
vector<Pixel> buffer;
vector<F> shadow;
F *marks;
void mark(int i, V p) {
  V q = cam.screen(p);
  marks[2 * i] = q.x / W;
  marks[2 * i + 1] = q.y / H;
}
struct Material {
  V c;
  F gloss = .12;
};
V ground;
F bottom;
template <bool depth> void tri(Vertex a, Vertex b, Vertex c, Material m) {
  const View &v = depth ? lamp : cam;
  int w = depth ? S : W, h = depth ? S : H;
  V p = v.screen(a.p), q = v.screen(b.p), r = v.screen(c.p);
  int x0 = max(0, int(min({p.x, q.x, r.x}))), x1 = min(w - 1, int(max({p.x, q.x, r.x})));
  int y0 = max(0, int(min({p.y, q.y, r.y}))), y1 = min(h - 1, int(max({p.y, q.y, r.y})));
  if (x0 > x1 || y0 > y1)
    return;
  V u = q - p, t = r - p;
  F det = u.x * t.y - u.y * t.x;
  if (fabsf(det) < 1e-7f)
    return;
  F ux = t.y / det, uy = -t.x / det, vx = -u.y / det, vy = u.x / det;
  for (int y = y0; y <= y1; y++) {
    F i0 = (y + .5f - p.y) * uy, j0 = (y + .5f - p.y) * vy;
    for (int x = x0; x <= x1; x++) {
      F i = i0 + (x + .5f - p.x) * ux, j = j0 + (x + .5f - p.x) * vx;
      if (min({i, j, 1 - i - j}) < -.00002f)
        continue;
      F d = p.z + u.z * i + t.z * j;
      int o = y * w + x;
      if constexpr (depth) {
        shadow[o] = max(shadow[o], d);
      } else if (d > buffer[o].d) {
        buffer[o] = {a.n + (b.n - a.n) * i + (c.n - a.n) * j, m.c, d, m.gloss};
      }
    }
  }
}
void quad(Vertex a, Vertex b, Vertex c, Vertex d, Material m) {
  tri<false>(a, b, c, m);
  tri<false>(a, c, d, m);
  tri<true>(a, b, c, m);
  tri<true>(a, c, d, m);
}
template <class G> void mesh(int n, int k, Material m, G fn) {
  vector<Vertex> prev(k + 1), cur(k + 1);
  for (int i = 0; i <= n; i++) {
    for (int j = 0; j <= k; j++)
      cur[j] = fn(F(i) / n, F(j) / k);
    if (i)
      for (int j = 0; j < k; j++)
        quad(prev[j], cur[j], cur[j + 1], prev[j + 1], m);
    prev.swap(cur);
  }
}
void ball(V p, F r, V color, F gloss = .88) {
  if (r <= .0001f)
    return;
  int n = min(100, max(20, int(10 * sqrtf(r * cam.scale))));
  mesh(n, n / 2, {color, gloss}, [&](F u, F v) {
    F a = (v - .5f) * pi;
    V N = xy(u * tau) * cosf(a) + z(sinf(a));
    return Vertex{p + N * r, N};
  });
}
void lathe(V p, V side, F r0, F z0, F r1, F z1, V c, F gloss = .15, F start = 0, F end = tau) {
  int n = clamp(int((end - start) * sqrtf(max(.001f, max(r0, r1)) * cam.scale) * 1.4f), 16, 240);
  mesh(n, 1, {c, gloss}, [&](F u, F v) {
    V a = xy(start + u * (end - start));
    return Vertex{p + a * (r0 + v * (r1 - r0)) + z(z0 + v * (z1 - z0)), a * side.x + z(side.z)};
  });
}
void drum(V p, F r, F h, V c, F bevel = .035f, F gloss = .19f) {
  bevel = min({bevel, h * .49f, r * .42f});
  lathe(p, {1, 0, 0}, r, 0, r, h - bevel, c, gloss);
  int n = clamp(int(9 * sqrtf(r * cam.scale)), 24, 240);
  mesh(n, 6, {c, gloss}, [&](F u, F v) {
    V a = xy(u * tau);
    V N = a * cosf(v * pi * .5f) + z(sinf(v * pi * .5f));
    return Vertex{p + z(h - bevel) + a * (r - bevel) + N * bevel, N};
  });
  lathe(p, z(1), r - bevel, h, 0, h, c, gloss);
}
template <class G>
void wire(G path, F radius, V color, int n = 72, int k = 12, F gloss = .24f, bool caps = true) {
  if (radius <= 0)
    return;
  V prev, up;
  mesh(n, k, {color, gloss}, [&](F u, F v) {
    if (v == 0) {
      V d = unit(path(u + .0001f) - path(u - .0001f));
      prev = unit(cross(d, fabsf(d.z) < .999 ? z(1) : V{1, 0, 0}));
      up = cross(prev, d);
    }
    V N = prev * cosf(v * tau) + up * sinf(v * tau);
    return Vertex{path(u) + N * radius, N};
  });
  if (caps) {
    ball(path(0), radius, color, gloss);
    ball(path(1), radius, color, gloss);
  }
}
void bar(V a, V b, F r, V c) {
  wire([&](F t) { return mix(a, b, t); }, r, c, 1, 16);
}
void ring(V p, F r, F thick, V c, F first = 0, F last = tau, bool caps = false) {
  wire([&](F t) { return p + xy(first + (last - first) * t) * r; }, thick, c,
       clamp(int((last - first) * sqrtf(r * cam.scale) * 1.6f), 24, 260), 16, .26, caps);
}
// A fluted U channel. The centreline is the floor of the channel.
template <class G> void chute(G path, F w, V c, int n = 84, F lip = .020f) {
  V across, up;
  mesh(n, 30, {c, .21f}, [&](F u, F v) {
    if (v == 0) {
      V d = unit(path(u + .0001f) - path(u - .0001f));
      across = unit(cross(d, z(1)));
      up = cross(across, d);
    }
    F a = (v - .5f) * 2.77f;
    V N = up * cosf(a) - across * sinf(a);
    return Vertex{path(u) + (up - N) * w, N};
  });
  mesh(n, 22, {c, .15f}, [&](F u, F v) {
    if (v == 0) {
      V d = unit(path(u + .0001f) - path(u - .0001f));
      across = unit(cross(d, z(1)));
      up = cross(across, d);
    }
    F a = (v - .5f) * 2.77f;
    V N = across * sinf(a) - up * cosf(a);
    return Vertex{path(u) + up * w + N * (w + lip * 2), N};
  });
  for (F sign : {-1.f, 1.f}) {
    wire(
        [&](F u) {
          V d = unit(path(u + .0001f) - path(u - .0001f));
          V f = unit(cross(d, z(1)));
          V g = cross(f, d);
          return path(u) + g * w + (f * (.98279f * sign) - g * .18473f) * (w + lip);
        },
        lip, c, n, 10, .35, false);
  }
  for (F u : {0.f, 1.f}) {
    V d = unit(path(u + .0001f) - path(u - .0001f));
    V f = unit(cross(d, z(1)));
    V g = cross(f, d);
    mesh(32, 1, {c, .18f}, [&](F a, F v) {
      a = (a - .5f) * 2.77f;
      return Vertex{path(u) + g * w + (f * sinf(a) - g * cosf(a)) * (w + lip * 2 * v), d * (u * 2 - 1)};
    });
  }
}
void slab(V center, F width, F height, F corner, F deep, V c, F bevel = .045f) {
  // Superposed round corners, straight walls, a soft top bevel.
  F b = min(deep * .47f, bevel);
  auto loc = [&](int j, F a) {
    return center +
           V{(j == 0 || j == 3 ? 1.f : -1.f) * (width * .5f - corner),
             (j < 2 ? 1.f : -1.f) * (height * .5f - corner), 0} +
           xy(a) * corner;
  };
  auto strip = [&](auto edge, auto outward, int n) {
    mesh(n, 8, {c, .16f}, [&](F u, F v) {
      V d = outward(u);
      V p = edge(u);
      if (v == 0)
        return Vertex{p, d};
      F a = (v * 8 - 1) / 7 * pi * .5f;
      V N = d * cosf(a) + z(sinf(a));
      return Vertex{p - d * b + z(deep - b) + N * b, N};
    });
    mesh(n, 1, {c, .16f},
         [&](F u, F v) { return Vertex{mix(edge(u) - outward(u) * b, center, v) + z(deep), z(1)}; });
  };
  for (int j = 0; j < 4; j++) {
    strip([&](F u) { return loc(j, (j + u) * pi * .5f); }, [&](F u) { return xy((j + u) * pi * .5f); },
          24);
    F a = (j + 1) * pi * .5f;
    strip([&](F u) { return mix(loc(j, a), loc((j + 1) % 4, a), u); }, [&](F) { return xy(a); }, 1);
  }
}
void studio(V center, F span, F yaw, F pitch, V color = paper, F floor = 0) {
  cam.set(center, span, yaw, pitch, W, H);
  ground = color;
  bottom = floor;
  lamp.set(center, span * 1.48, -.66f, -.64f, S, S);
}
F sq(F x) { return x * x; }
F pow4(F x) { return sq(x * x); }
F pow8(F x) { return sq(pow4(x)); }
F softbox(V r, V dir, F width, F height) {
  V tangent = unit(cross(dir, z(1)));
  V n = cross(tangent, dir);
  F l = dot(r, dir);
  if (l < 0)
    return 0;
  return sat((width * l - fabsf(dot(tangent, r))) * 14) * sat((height * l - fabsf(dot(n, r))) * 18);
}
V reflectStudio(V n, V eye, V tint, F g) {
  V R = n * (2 * dot(n, eye)) - eye;
  F edge = pow4(1 - sat(dot(n, eye)));
  F a = softbox(R, unit({-.66, -.36, .83}), .83, .27);
  F b = softbox(R, unit({.94, .37, .34}), .12, 1.1);
  F c = softbox(R, unit({.34, -.6, .65}), .6, .055);
  F sky = sat(.47f + .53f * R.z);
  F shine = pow8(sat(dot(R, lamp.Z)));
  V s = V{255, 248, 220} * (.95f * a + .17f * c + .54f * sq(shine)) +
        V{211, 229, 255} * (.5f * b + .24f * edge);
  return (tint * (.10f * sky - .08f) + s) * g;
}
struct Tap {
  F x, y, k;
};
Tap taps[48];
void shade(uint8_t *out) {
  int count = quality ? 24 : 10;
  for (int i = 0; i < count; i++) {
    F theta = i * 2.399963f;
    F k = (i + .5f) / count;
    taps[i] = {cosf(theta), sinf(theta), k};
  }
  F scale = cam.scale;
  for (int y = 0; y < H; y++)
    for (int x = 0; x < W; x++) {
      Pixel &p = buffer[y * W + x];
      if (p.d < -999.f) {
        p.d = (bottom - cam.world(x + .5f, y + .5f, 0).z) / cam.Z.z;
        p.n = z(1);
        p.gloss = 0;
        p.c = ground;
      }
    }
  for (int y = 0; y < H; y++)
    for (int x = 0; x < W; x++) {
      int idx = y * W + x;
      Pixel p = buffer[idx];
      V n = unit(p.n);
      F d = p.d;
      V w = cam.world(x + .5f, y + .5f, d), l = lamp.screen(w);
      V sn = {dot(n, cam.X), dot(n, cam.Y), dot(n, cam.Z)};
      F blocked = 0, ao = 0;
      uint32_t seed = uint32_t(idx) * 1664525u + 1013904223u;
      seed = (seed ^ (seed >> 15)) * 2246822519u;
      F co = ((seed & 65535) / 32767.5f - 1),
        si = sqrtf(max(0.f, 1 - co * co)) * (seed & 65536 ? -1 : 1);
      F bias = 1.6f / lamp.scale;
      F L = dot(n, lamp.Z);
      F dist = 0;
      if (l.x > 0 && l.x < S && l.y > 0 && l.y < S)
        dist = shadow[int(l.y) * S + int(l.x)] - l.z;
      F rad = lamp.scale * min(.52f, .035f + max(.015f, dist) * .21f);
      for (int i = 0; i < count; i++) {
        Tap h = taps[i];
        F dx = h.x * co - h.y * si, dy = h.x * si + h.y * co;
        F radius = rad * sqrtf(h.k);
        int a = int(l.x + dx * radius), b = int(l.y + dy * radius);
        if (unsigned(a) < unsigned(S) && unsigned(b) < unsigned(S)) {
          F dl = shadow[b * S + a] - l.z;
          F slant = dot(n, lamp.X) * dx + dot(n, lamp.Y) * dy;
          if (dl > bias && dl * L + radius / lamp.scale * slant > bias)
            blocked += sat((dl - bias) * 11);
        }
        F ar = (.018f + .63f * h.k * h.k) * scale;
        int ix = roundf(dx * ar), iy = roundf(dy * ar);
        if (unsigned(x + ix) < unsigned(W) && unsigned(y + iy) < unsigned(H)) {
          V v = {ix / scale, iy / scale, buffer[idx + iy * W + ix].d - d};
          F len = norm(v);
          ao += sat((dot(v, sn) - .002f) / (len + .001f)) * sat(1.f - len * 1.38f);
        }
      }
      ao = 1.f - min(.58f, ao * 1.74f / count);
      F light = sat(L) * (1 - blocked / count);
      V key = V{1, .987, .952} * (light * .34f);
      V fill = V{.68, .701, .739} * (.805f + .195f * n.z);
      V col = p.c * (key + fill) * ao;
      col = col + V{16, 9, 4} * (sat(-n.z) * ao);
      if (p.gloss > 0)
        col = col + reflectStudio(n, cam.Z, p.c, p.gloss) * (.55f + light * .45f);
      F vignette = 1 - .064f * (sq((x - cam.w) / cam.w) + sq((y - cam.h) / cam.h));
      col = col * vignette + V{1, 1, 1} * ((int(seed >> 24) - 128) * .009f);
      auto tone = [](F a) {
        if (a > 235) {
          F f = a - 235;
          a = 235 + 20 * f / (20 + f);
        }
        return uint8_t(max(0.f, a) + .5f);
      };
      out[3 * idx] = tone(col.x);
      out[3 * idx + 1] = tone(col.y);
      out[3 * idx + 2] = tone(col.z);
    }
}
void routeSwitch(F t) {
  F change = ramp(t, 7.88, 8.24), drift = ease(t, 5, 12);
  studio({-1.85f + .6f * drift, .08f, .45f}, 12.4f - 1.4f * drift, .18f - .27f * drift,
         .59f - .36f * drift);
  V base{1.03f, 0, .02f};
  slab(base, 6.6, 4.08, .78, .24, cream, .095);
  slab(base + z(.24), 6.21, 3.72, .66, .085, ink);
  for (int s : {-1, 1}) {
    V color = s < 0 ? orange : jade;
    F open = s < 0 ? 1 - change : change;
    auto path = [&](F u) { return V{1.4f + u * 8.f, s * (1.01f + .45f * ease(u, .52, .78)), .68f}; };
    chute(path, .36, mix(steel, color, .63f + .37f * open), 40, .035);
    for (int i = -8; i < 19; i++) {
      F dt = t - 8.35f - i * .413f;
      if (i == -1 || dt < .3 || dt > 3.6 || (i < 0 ? -1 : 1) != s)
        continue;
      auto p = path((dt - .3f) * .47f);
      ball(p + z(.295f), .294f, s < 0 ? orange : mint);
    }
  }
  auto feeder = [](F u) { return V{-10 + u * 8.55f, 0, .68f}; };
  chute(feeder, .36, cream, 4, .036);
  F dest = (2 * change - 1) * 1.01f;
  auto switcher = [&](F u) { return V{-1.45f + u * 2.85f, dest * smooth(u), .68f}; };
  drum({-1.45, 0, .31}, .73, .24, steel);
  drum({-1.45, 0, .55}, .64, .08, rubber);
  chute(switcher, .36, butter, 48, .036);
  for (int i = -18; i < 18; i++) {
    F dt = t - 8.35f - i * .413f;
    if (i == -1 || dt >= .3 || dt < -2.7)
      continue;
    F u = (dt - .3f) * 3.76f;
    V p = u < -2.85 ? feeder(1 + (u + 2.85f) / 8.55f) : switcher(1 + u / 2.85f);
    ball(p + z(.295f), .294f, i < 0 ? orange : mint);
  }
  for (int i = 0; i < 2; i++) {
    F y = i ? 1.12f : -1.12f;
    drum({-.83f, y, .34}, .266, .08, rubber);
    drum({-.83f, y, .42}, .185, .04, mix(ink, i ? mint : orange, i ? change : 1 - change));
    mark(i, {2.75f, i ? 1.57f : -1.57f, 1.18f});
  }
}
#include "shots.inc"
extern "C" void draw(unsigned char *out, int width, int height, double sec, int finalQuality,
                     float *coords) {
  W = width;
  H = height;
  quality = finalQuality;
  marks = coords;
  S = int(W * 1.18f);
  buffer.assign(W * H, Pixel{{}, {}, -1000.f, 0});
  shadow.assign(S * S, -1000.f);
  renderShot(sec);

  shade(out);
}
