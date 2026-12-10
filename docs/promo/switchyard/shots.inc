void turntable(F t) {
  // The first marble rebounds twice. Its lane opens into a nested set of orbits.
  F out = ramp(t, 1.38, 3.92), roll = ease(t, .63, 2.2);
  F phase = pi * .52f + max(t - .66f, 0.f) * roll * 1.02f;
  V subject = xy(phase) * 2.74f;
  F lift = 0;
  if (t < .55f)
    lift = (1 - sq(t / .55f)) * 1.25f;
  else if (t < .96f)
    lift = .28f * (1 - sq((t - .755f) / .205f));
  else if (t < 1.16f)
    lift = .068f * (1 - sq((t - 1.06f) / .10f));
  V pivot = mix(subject + z(.91f), V{-.28f, .02f, .63f}, out);
  studio(pivot, 4.0f + 7.7f * out - .27f * ease(t, 0, 1.2), -.19f - .59f * ease(t, 1, 4),
         .87f - .59f * out, cream);
  for (int i = 0; i < 7; i++) {
    F r = .92f + .91f * i, base = .49f - .055f * i;
    V c = (i == 1) ? ink : i == 4 ? orange : paper;
    auto path = [&](F u) { return xy(u * tau) * r + z(base); };
    chute(path, .404f, c, 200, .022f);
    F a = i == 2 ? phase : (i % 2 ? 1.f : -1.f) * t * (2.95f + .2f * i) / r + i * 1.32f;
    int count = max(3, int(4.44f * r));
    for (int j = 0; j < count; j++) {
      bool first = i == 2 && j == 0;
      F f = first ? 1 : ramp(t, 1.41f + i * .119f + j * .014f, 2.37f + i * .092f + j * .015f);
      if (f <= 0)
        continue;
      F rad = .335f * f;
      V p = xy(a + tau * j / count) * r + z(base + rad + (first ? lift : 0));
      V color = i == 2             ? orange
                : i == 1           ? mint
                : i == 4           ? cream
                : (i + j) % 5 == 0 ? butter
                : (i + j) % 3 == 0 ? ink
                                   : cream;
      ball(p, rad, color);
    }
  }
  drum({0, 0, 0}, .48f, .78f, ink);
  drum({0, 0, .78}, .38f, .115f, orange);
  for (int i = 0; i < 8; i++)
    bar(z(.904f), xy(pi * .25f * i + t) * (i % 2 ? .143f : .263f) + z(.904f), .028f, cream);
}
void glyph(V p, F size, int kind, V color) {
  auto X = [&](F x, F y) { return p + V{x * size, y * size, 0}; };
  F w = .078f * size;
  if (kind == 0) {
    ring(p, .68f * size, w, color);
    for (int s : {-1, 1})
      wire([&](F u) { return X(.30f * s * sinf(u * pi), -.68f * cosf(u * pi)); }, w * .74f, color, 35);
    bar(X(-.65, 0), X(.65, 0), w * .82f, color);
  } else if (kind == 1) {
    mesh(3, 1, {color, .1f},
         [&](F u, F v) { return Vertex{p + xy(u * tau) * (size * .75f * v), z(1)}; });
    for (int i = 0; i < 3; i++)
      bar(p + xy(i * tau / 3) * (.75f * size), p + xy((i + 1) * tau / 3) * (.75f * size), w, color);
  } else if (kind == 2) {
    ring(X(0, -.09), .57f * size, w, color);
    bar(X(-.32, .34), X(-.49, .65), w, color);
    bar(X(-.49, .65), X(.05, .46), w, color);
    for (int j = -1; j <= 1; j++)
      ball(X(j * .25f, -.07), w, color);
  } else {
    for (int j = 0; j < 3; j++)
      ring(X(0, .38), size * (.32f + .27f * j), w, color, -2.35f, -.79f, true);
    ball(X(0, .4), size * .105f, color);
  }
}
void apps(F t) {
  F f = ease(t, 4, 6.55);
  studio({-.96f + f * .57f, 0, .62f}, 12.6f - f * 1.1f, -.17f + f * .29f, .59f - .21f * f);
  for (int i = 0; i < 3; i++) {
    V c = i == 0 ? orange : i == 1 ? jade : ink;
    F h = .41f + .37f * ease(t, 4 + i * .105f, 4.65 + i * .105f), y = (i - 1) * 1.84f;
    V origin = {-.37f, y, h};
    slab(origin - z(h - .02f), 1.57, 1.57, .44f, h - .02f, c, .085f);
    glyph(origin + z(.028f), .614f, i, cream);
    auto path = [&](F u) {
      return V{.415f + u * 10.f, y + (i - 1) * 1.52f * ease(u, .10, .55),
               h - .36f + .30f * i * ease(u, .32, .75)};
    };
    chute(path, .345f, i == 2 ? cream : c, 56, .026f);
    for (int j = 0; j < 10; j++) {
      F u = (t - 4.f - .084f * i - .34f * j) * .36f;
      if (u < 0 || u > 1)
        continue;
      ball(path(u) + z(.28f), .279f, mix(c, cream, .20f));
    }
  }
}
void wifi(F t) {
  F f = ease(t, 12, 16), b = ramp(t, 12, 12.9f);
  studio({-2.33f, .0f, .66f}, 12.3f + .86f * f, .24f - .44f * f, .78f - .55f * b, ink);
  V hub{.52f, 1.72f, .02f};
  for (int i = 0; i < 3; i++) {
    F phase = 12.f + i * .19f;
    F e = ramp(t, phase, phase + .69f);
    F radius = 1.28f + i * 1.09f;
    F lo = -pi * .755f, hi = -pi * .245f;
    auto arc = [&](F u) {
      return hub + xy(lo + (hi - lo) * u) * radius + z(.31f + e * (.17f + .155f * i));
    };
    V c = i == 0 ? mint : i == 1 ? jade : cream;
    chute(arc, .345f, mix(rubber, c, e), 80, .037f);
    for (F u : {0.f, 1.f}) {
      V p = arc(u);
      drum({p.x, p.y, 0}, .385, p.z - .071f, rubber);
      ring(p - z(.12f), .38, .018, c);
    }
    int n = 2 + i * 2;
    for (int j = 0; j < n; j++) {
      F u = frac(j / F(n) + (t - phase) * 1.95f / radius);
      F rise = (ease(u, 0, .10f) * ease(1 - u, 0, .1f));
      F r = .276f * rise * e;
      ball(arc(u) + z(r), r, i == 2 ? orange : cream);
    }
  }
  drum(hub, .665, .31, rubber);
  drum(hub + z(.31f), .60, .26, orange, .075f);
  ball(hub + z(.56f), .29, butter);
  for (int i = 0; i < 29; i++) {
    F a = -pi * .785f + i * (pi * .57f / 28);
    V p = hub + xy(a) * 4.38f;
    drum(p, i % 4 ? .033f : .069f, .07f,
         mix(steel, orange, ease(t, 12.5f + .054f * i, 12.8f + .054f * i)));
  }
  for (int s : {-1, 1})
    for (int j = 0; j < 4; j++) {
      F r = 2.3f + j * .41f, exp = 1.2f * frac(.58f * t + j * .25f);
      F a = s > 0 ? -.65f : -pi + .018f;
      ring(hub, r + exp, .016f, mix(rubber, steel, .19f), a, a + .61f, true);
    }
}
void dial(F t) {
  F f = ease(t, 16, 19.9f), step = ramp(t, 16.63, 17.44) + ramp(t, 18.14, 18.87);
  studio({-2.21f + .58f * f, .12f, .78f}, 13.7f - 1.16f * f, -.24f + .34f * f, .55f - .33f * f, ink);
  V hub{.65f, 0, .01};
  drum(hub, 3.09, .19, rubber, .085f);
  drum(hub + z(.19), 2.97, .07, ink);
  ring(hub + z(.27), 2.82, .019f, steel);
  for (int i = 0; i < 90; i++) {
    F a = i * tau / 90.f, rad = i % 5 ? 2.6 : 2.52;
    bar(hub + xy(a) * rad + z(.285f), hub + xy(a) * 2.706f + z(.285f), i % 5 ? .012f : .021f,
        i % 5 ? steel : cream);
  }
  for (int i = 0; i < 3; i++) {
    F a = (i - 1) * 1.11f - .5f * pi;
    F active = 1 - smooth(fabsf(i - step));
    V p = hub + xy(a) * 2.18f + z(.275f);
    drum(p, .276, .105, mix(rubber, orange, active));
    ball(p + z(.11f), .163f, mix(steel, butter, active));
  }
  F a = (step - 1) * 1.11f - pi * .5f;
  drum(hub + z(.26), 1.75, .2, rubber);
  drum(hub + z(.46), 1.62, .55, cream, .09f, .33f);
  for (int i = 0; i < 100; i++) {
    V p = hub + xy(a + tau * i / 100) * 1.615f;
    bar(p + z(.51), p + z(.922), .018, steel);
  }
  ring(hub + z(1.011), 1.42, .016f, steel);
  bar(hub + xy(a) * .75f + z(1.015f), hub + xy(a) * 1.31f + z(1.015f), .085, orange);
  drum(hub + z(1.015), .54, .045, ink);
  mark(0, hub + z(1.072f));
  for (int i = 0; i < 11; i++)
    ball(hub + xy(-.28f * t + i * tau / 11) * 3.32f + z(.23f), .12f, (i % 3) ? steel : orange);
}
void retry(F t) {
  F f = ease(t, 20, 24), open = ramp(t, 21.38, 22.08);
  studio({-1.25f, 0, .7f}, 13.f - f * .63f, .13f - .14f * f, .49f - .37f * f, cream);
  F h = .58f;
  auto feed = [&](F u) { return V{-1.72f + u * 5.48f, -.95f, h}; };
  chute(feed, .35f, steel, 42, .03f);
  V wall{.92f, -.95f, .0f};
  slab(wall, .58f, 1.5f, .2f, 1.37f, red);
  for (int i = -1; i <= 1; i++)
    bar(wall + V{-.1f, -.11f + i * .38f, 1.39f}, wall + V{.10f, .11f + i * .38f, 1.39f}, .044f, cream);
  auto bridge = [&](F u) {
    return V{-1.72f + u * 5.48f, -.95f + 2.29f * (ease(u, 0, .40f) - ease(u, .6f, 1)), h};
  };
  for (int i = 0; i < 12; i++) {
    F lift = ease(t, 21.35f + i * .035f, 21.72f + i * .035f);
    if (lift > .001) {
      auto part = [&](F u) {
        F q = .053f + .894f * (i + u) / 12.f;
        return bridge(q) - z(1.15f * (1 - lift));
      };
      chute(part, .35f, orange, 12, .03f);
    }
  }
  V start = feed(0), end = feed(1);
  for (int i = 0; i < 2; i++) {
    V p = i ? end : start;
    drum({p.x, p.y, 0}, .65, .34, ink);
    drum({p.x, p.y, .34}, .58, .56, i ? mix(rubber, jade, ease(t, 23.4, 23.62)) : ink);
    if (i) {
      p = p + z(.291f);
      bar(p + V{-.25f, 0, .05f}, p + V{-.05f, .17f, .05f}, .048, cream);
      bar(p + V{-.05f, .17f, .05f}, p + V{.26f, -.18f, .05f}, .048, cream);
    }
  }
  F travel = 1.99f * ease(t, 20, 20.61f) * (1 - ease(t, 20.64f, 21.44f));
  V p = feed(travel / 5.48f);
  if (t >= 21.5)
    p = bridge(ease(t, 21.91f, 23.54f));
  F d = min(norm(p - start), norm(p - end));
  F r = .295f * (1 - ease(t, 23.32, 23.59));
  ball(p + z(.317f + .31f * ease(d, .94f, .43f)), r, orange);
}
void hero(F t) {
  F pull = ramp(t, 24.0f, 26.38f), end = ease(t, 26.5f, 28.f);
  studio({-2.5f * pull, .25f * (1 - pull), 1.1f}, 4.6f + 13.6f * pull - .5f * end,
         .78f - .94f * pull + .10f * end, .95f - .66f * pull, orange);
  V base{1.04f, 0, .05f};
  slab(base, 4.41, 8.58, .76, .54, ink, .137);
  slab(base + z(.535f), 4.15, 8.3, .64, .16, paper);
  bar(base + V{-.38f, -3.85f, .712f}, base + V{.38f, -3.85f, .712f}, .085, ink);
  bar(base + V{-.59f, 3.93f, .712f}, base + V{.59f, 3.93f, .712f}, .047, ink);
  for (int i = -1; i <= 1; i++) {
    F f = ramp(t, 24.3f + .16f * i, 25.87f + .16f * i);
    V c = i == -1 ? orange : i == 0 ? jade : ink;
    auto path = [&](F u) {
      return base +
             V{1.13f * i + .38f * sinf(u * tau), -2.38f + 4.73f * u, .81f + (1 - f) * (.52f + .22f * i)};
    };
    chute(path, .255f, c, 82, .018f);
    for (int j = 0; j < 5; j++) {
      F u = frac((t - 24) * .47f + .2f * j + .13f * i);
      F r = .199f * ease(u, 0, .07f) * ease(1 - u, 0, .075f);
      ball(path(u) + z(r), r, cream);
    }
    V p = base + V{1.13f * i, -2.94f, .694f};
    slab(p, .93, .93, .25, .23, c);
    glyph(p + z(.245f), .391f, i + 1, cream);
    p = base + V{1.13f * i, 2.96f, .7f};
    drum(p, .474, .205, steel);
    drum(p + z(.2), .443, .18, c);
    ball(p + z(.39f), .202f, cream);
  }
  for (int i = 0; i < 7; i++) {
    F a = i * tau / 7 + t * .27f;
    V p = base + xy(a) * (5.47f + i * .48f);
    if (p.x < -2.96f)
      continue;
    F r = .12f + (i % 3) * .12f;
    ball(p + z(r + .16f * sq(sinf(t * 3 + i))), r * ease(p.x, -2.96f, -2.1f), i % 2 ? cream : ink);
  }
}
void signature(F t) {
  studio({0, 0, 0}, 14, 0, .0f, cream);
  for (int s : {-1, 1}) {
    auto path = [&](F u) {
      return V{-8 + u * 16, s * (3.61f + .39f * cosf(u * tau + s * .32f * t)), .21f};
    };
    chute(path, .30f, s < 0 ? paper : steel, 94, .022f);
    for (int j = 0; j < 14; j++) {
      F u = frac(.07142f * j + s * .17f * (t - 28));
      ball(path(u) + z(.247f), .247f, (j % 4 == 1) ? orange : (j % 4 == 3) ? jade : j % 2 ? cream : ink);
    }
  }
}
void renderShot(F sec) {
  if (sec < 4)
    turntable(sec);
  else if (sec < 6.5)
    apps(sec);
  else if (sec < 12)
    routeSwitch(sec);
  else if (sec < 16)
    wifi(sec);
  else if (sec < 20)
    dial(sec);
  else if (sec < 24)
    retry(sec);
  else if (sec < 28)
    hero(sec);
  else
    signature(sec);
}
