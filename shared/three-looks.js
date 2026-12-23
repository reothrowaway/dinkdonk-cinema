// The cinema's filters (owner, 22 Dec 2026: "remove all the old filters from dinkdonk and add these"), from the Anything Else?
// club (../mrmouton/club/3d-looks.js). Each takes the finished 3D picture off the canvas and draws it again: lines, ink, heat,
// brush strokes, water, old film. Names and speech bubbles are drawn over the result and stay as they are, so chat stays readable.
// Nothing here moves the picture more than a few pixels: the names must still sit under their chatters.
// Different from the club: the chatters come as a mask drawn from their own cards (crowd()), and the picture's transparency is
// kept, so the film OBS shows through the auditorium's screen is never touched.
// The choice is page-look.js's (#stage data-cinema-filter of the room on screen); this file only draws it.
import * as THREE from 'three';

const W = 1920, H = 1080;
const VS = 'varying vec2 st; void main() { st = uv; gl_Position = vec4(position.xy, 0., 1.); }';
// s = a point in stage pixels, from the top left
const HEAD = `varying vec2 st;
  uniform sampler2D pic, folk, buf, hud; uniform float t, beat, dt, masked, lift;   // lift: the dark of the auditorium read brighter, bright parts as they are (0 in the lobby)
  #define STAGE vec2(st.x * 1920., (1. - st.y) * 1080.)
  vec2 uvOf(vec2 s) { return vec2(s.x / 1920., 1. - s.y / 1080.); }
  vec3 P(vec2 s) { vec3 c = textureLod(pic, uvOf(s), 0.).rgb; return c * (1. + lift) / (1. + lift * max(c.r, max(c.g, c.b))); }
  vec3 soft(vec2 s, float r) { return .25 * (P(s + vec2(-r, -r)) + P(s + vec2(r, -r)) + P(s + vec2(-r, r)) + P(s + vec2(r, r))); }
  float down(float lo, float hi, float x) { return 1. - smoothstep(lo, hi, x); }
  float luma(vec3 c) { return dot(c, vec3(.299, .587, .114)); }
  float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
`;
const shader = (body) => `${HEAD}${body}`;
// the last pass of a filter: onto the canvas, as see-through as the picture was (the opening for the film)
const last = (code) => code.replace('void main()', 'void look()') + `
  void main() { look(); float a = textureLod(pic, st, 0.).a; gl_FragColor = vec4(clamp(gl_FragColor.rgb, 0., 1.) * a, a); }`;
// how much of a chatter is at a point (0 everywhere when their mask is missing)
const BODY = `float body(vec2 s) { return masked * textureLod(folk, uvOf(s), 0.).r; }
  // nobody within 16 screen pixels: a search for a chatter's outline round this point would find nothing (perf, 23 Dec 2026)
  uniform sampler2D near;
  bool quiet() { return masked < .5 || texelFetch(near, ivec2(st * vec2(textureSize(folk, 0))) / 16, 0).r < .5; }`;
// 1 where the picture has a neon tube (its nearly white core too) or a small coloured light such as the screen's letters
const LAMP = `float lamp(vec2 s) {
    vec3 c = .4 * P(s) + .6 * soft(s, 1.6), w = .5 * soft(s, 3.) + .5 * soft(s, 6.);
    float hi = max(c.r, max(c.g, c.b)), sat = (hi - min(c.r, min(c.g, c.b))) / max(hi, .02), wh = max(w.r, max(w.g, w.b)), ws = (wh - min(w.r, min(w.g, w.b))) / max(wh, .02), round = luma(soft(s, 8.));
    float tube = max(step(.72, hi) * step(.42, sat), step(.80, hi) * step(.58, wh) * step(.40, ws)) * step(.10, hi - luma(soft(s, 15.)));
    // (the cinema's own sign and its bulbs are nearly white: anything bright that stands out from the dark around it)
    tube = max(tube, step(.66, hi) * step(.26, luma(c) - luma(soft(s, 15.))));
    return max(tube, step(.045, luma(c) - round) * step(.50, sat) * step(.34, hi) * step(luma(w), .34)); }`;

// ---------- 1 · Neon lines: only the glowing outlines of everything, on black, with a wave of light on the beat ----------
const LINES = shader(`
  ${BODY}
  void main() {
    vec2 s = STAGE; const float r = 2.;
    vec3 c = soft(s, 1.), l = soft(s - vec2(r, 0.), 1.), q = soft(s + vec2(r, 0.), 1.), u = soft(s - vec2(0., r), 1.), d = soft(s + vec2(0., r), 1.);
    vec3 gx = q - l, gy = d - u;
    float e = smoothstep(.20, .72, sqrt(dot(gx, gx) + dot(gy, gy)));
    // the line takes the brighter side's colour, washed clean of grey
    vec3 m = max(c, max(max(l, q), max(u, d)));
    float hi = max(m.r, max(m.g, m.b)), lo = min(m.r, min(m.g, m.b));
    vec3 hue = (m - lo * .8) / max(hi - lo * .8, .05);
    // chatters: their own colours and a third of the light, so a crowd doesn't burn out into one white patch
    float who = body(s);
    hue = mix(hue, min(m * 1.25, vec3(1.)), who * .8);
    gl_FragColor = vec4(hue * e * mix(1., .34, who), e * (1. - who));
  }`);
const BLUR = (dir) => shader(`
  void main() {
    vec2 d = vec2(${dir}) / vec2(480., 270.);
    vec4 c = texture2D(buf, st) * .227;
    c += (texture2D(buf, st + d * 1.385) + texture2D(buf, st - d * 1.385)) * .316;
    c += (texture2D(buf, st + d * 3.231) + texture2D(buf, st - d * 3.231)) * .0703;
    gl_FragColor = c;
  }`);
const NEON = shader(`
  ${BODY}
  uniform sampler2D glow;
  void main() {
    vec2 s = STAGE;
    vec4 e = texture2D(buf, st), g = texture2D(glow, st);
    float far = length((s - vec2(620., 700.)) * vec2(1., 1.5));
    float wave = exp(-pow((far - fract(beat / 4.) * 2100.) / 150., 2.));
    float who = body(s);
    vec3 c = vec3(.010, .005, .030) + P(s) * mix(vec3(.055, .045, .085), vec3(.72), who);
    c += e.rgb * mix(.85 + 1.0 * wave, 2.1, who) + vec3(.30 * e.a * e.a) * (.6 + wave);
    c += g.rgb * (.95 + 1.6 * wave) * mix(1., .25, who);
    gl_FragColor = vec4(c, 1.);
  }`);

// ---------- 2 · Comic book: ink outlines, flat print colours and halftone dots ----------
const COMIC = shader(`
  ${BODY}
  float dots(vec2 s, float size) { vec2 h = mat2(.7071, -.7071, .7071, .7071) * s / 8.; return down(size - .07, size + .07, length(fract(h) - .5)); }
  float ring(vec2 s, float r) { float m = 0.; if (!quiet()) for (int i = 0; i < 8; i++) { float a = float(i) * .7854; m = max(m, body(s + r * vec2(cos(a), sin(a)))); } return m; }
  void main() {
    vec2 s = STAGE;
    vec3 c = .4 * P(s) + .6 * soft(s, 2.2);
    vec3 l = soft(s - vec2(2., 0.), 1.), q = soft(s + vec2(2., 0.), 1.), u = soft(s - vec2(0., 2.), 1.), d = soft(s + vec2(0., 2.), 1.);
    vec3 gx = q - l, gy = d - u;
    float ink = smoothstep(.26, .52, sqrt(dot(gx, gx) + dot(gy, gy)));
    float hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b)), sat = (hi - lo) / max(hi, .02), L = luma(c);
    const vec3 INK = vec3(.055, .035, .13), NAVY = vec3(.13, .17, .47), BLUE = vec3(.16, .52, .86), SUN = vec3(1., .80, .24), PAPER = vec3(1., .955, .85), PINK = vec3(1., .13, .48), AQUA = vec3(.10, .84, .90), RED = vec3(.86, .13, .20);
    vec3 o;
    if (masked > .5) {
      // the room in five flat inks, dots only where one goes over into the next
      float v = pow(L, .72);
      o = mix(NAVY, BLUE, max(step(.44, v), dots(s, clamp((v - .24) * 2.9, 0., .52))));
      o = mix(o, SUN, max(step(.74, v), dots(s, clamp((v - .56) * 2.6, 0., .52)) * step(.56, v)));
      o = mix(o, PAPER, step(.88, v));
      // the cinema's red: carpets, curtains, seats and doors in an ink of their own, dotted into the dark
      vec3 f = soft(s, 4.); float red = step(.10, f.r) * step(max(f.g * 1.75, f.b * 1.45), f.r);
      o = mix(o, mix(NAVY * .9, RED, max(step(.34, pow(f.r, .8)), dots(s, clamp((pow(f.r, .8) - .10) * 2.6, 0., .52)))), red);
      // the neon keeps its own two inks, solid to the core (whose own colour is nearly white: ask a little around it)
      vec3 w = .5 * soft(s, 3.) + .5 * soft(s, 6.);
      float wh = max(w.r, max(w.g, w.b)), wl = min(w.r, min(w.g, w.b)), ws = (wh - wl) / max(wh, .02);
      float neon = max(step(.72, hi) * step(.42, sat), step(.80, hi) * step(.58, wh) * step(.40, ws));
      float letter = step(.045, L - luma(soft(s, 8.))) * step(.50, sat) * step(.34, hi) * step(luma(w), .34);
      float bulb = step(.66, hi) * step(.24, L - luma(soft(s, 15.)));   // the cinema's sign and its bulbs, nearly white themselves
      neon = max(max(neon, letter), bulb);
      o = mix(o, SUN, bulb);
      o = mix(o, PINK, neon * step(w.g, w.r * .82) * step(w.g, w.b));
      o = mix(o, AQUA, neon * step(w.r, w.g * .86));
      o = mix(o, INK, ink * (1. - neon));
      // the chatters: flat full colours, no dots, a black line and a white sticker edge
      float m = body(s), near = ring(s, 2.5), far = ring(s, 6.);
      vec3 man = pow(P(s), vec3(.80)); float ml = luma(man);
      man = clamp(mix(vec3(ml), man, 1.45), 0., 1.); man = mix(man, floor(man * 5. + .5) / 5., .75);
      o = mix(o, PAPER, step(.5, far)); o = mix(o, INK, step(.5, near)); o = mix(o, man, step(.5, m));
    } else {
      // no mask of the chatters: the picture's own colours, lifted and flat
      o = pow(c, vec3(.62)) * 1.06; float k = luma(o);
      o = max(vec3(0.), mix(vec3(k), o, 1.55)) * clamp((floor(k * 5. + .35) + .5) / 5.5 / max(k, .04), .55, 1.6);
      o = mix(o, o * vec3(.34, .22, .52), dots(s, .60 * sqrt(clamp(1.05 - k * 1.45, 0., 1.))) * .7);
      o = mix(o, INK, ink * .9);
    }
    gl_FragColor = vec4(o, 1.);
  }`);

// ---------- 3 · Heat camera: the room is cold, the chatters are hot ----------
const HEAT = shader(`
  vec3 iron(float v) {
    v = clamp(v, 0., 1.);
    vec3 c = mix(vec3(.01, .0, .07), vec3(.16, .02, .46), smoothstep(0., .20, v));
    c = mix(c, vec3(.62, .04, .52), smoothstep(.18, .42, v));
    c = mix(c, vec3(.95, .33, .08), smoothstep(.40, .62, v));
    c = mix(c, vec3(1., .78, .10), smoothstep(.60, .80, v));
    return mix(c, vec3(1., 1., .90), smoothstep(.80, 1., v));
  }
  ${BODY}
  void main() {
    vec2 s = STAGE;
    float m = 0.;
    if (!quiet()) {
      m = body(s) * 2.;
      for (int i = 0; i < 8; i++) { float a = float(i) * .7854; m += body(s + 3.5 * vec2(cos(a), sin(a))); }
      m = smoothstep(.12, .62, m / 10.);
    }
    float L = luma(.4 * P(s) + .6 * soft(s, 3.));
    float room = .05 + .50 * pow(L, .85);
    float v = mix(room, .66 + .36 * L, m);
    v += (hash(floor(s / 2.) + floor(t * 12.)) - .5) * .035;
    gl_FragColor = vec4(iron(v), 1.);
  }`);

// ---------- 4 · Pocket console: four shades of green on a 480 x 270 screen ----------
const POCKET = shader(`
  float bayer(vec2 p) {
    p = mod(p, 4.); vec2 a = mod(p, 2.), b = floor(p / 2.);
    float lo = mod(3. * a.x + 2. * a.y, 4.) , hi = mod(3. * b.x + 2. * b.y, 4.);
    return (4. * lo + hi + .5) / 16.;
  }
  ${BODY}
  // a cold white tube on dark: the letters of the cinema's sign
  float tube(vec2 s) { vec3 c = P(s); return step(.52, c.g) * step(c.r * 1.12, c.b) * step(c.r * 1.08, c.g) * step(.24, luma(c) - luma(soft(s, 13.))); }
  float who(vec2 m) { return .25 * (body(m + vec2(-1., -1.)) + body(m + vec2(1., -1.)) + body(m + vec2(-1., 1.)) + body(m + vec2(1., 1.))); }
  void main() {
    vec2 s = STAGE, cell = floor(s / 4.), mid = cell * 4. + 2.;
    vec3 c = soft(mid, 1.);
    float v = .62 * luma(c) + .38 * max(c.r, max(c.g, c.b));
    v = clamp((v - .10) * 1.32, 0., 1.);
    // the room keeps to the darker shades; the lightest one belongs to the chatters, who aren't dithered: light with dark
    // features and a dark outline (without their mask: all four shades for everything)
    float m = step(.5, who(mid)), near = max(max(who(mid + vec2(4., 0.)), who(mid - vec2(4., 0.))), max(who(mid + vec2(0., 4.)), who(mid - vec2(0., 4.))));
    float room = masked > .5 ? min(2., floor(clamp((v - .13 + .05 * min(lift, 1.5)) * 2.7 + .1 + bayer(cell) * .55, 0., 2.9))) : floor(clamp(v * 3. + bayer(cell) * .8, 0., 3.));
    if (masked > .5) room = max(room, 2. * max(tube(mid - vec2(1., 0.)), max(tube(mid + vec2(1., 0.)), tube(mid + vec2(0., 1.)))));   // the sign's thin letters keep their strokes
    float k = luma(c), cut = length(vec2(luma(soft(mid + vec2(4., 0.), 1.)) - luma(soft(mid - vec2(4., 0.), 1.)), luma(soft(mid + vec2(0., 4.), 1.)) - luma(soft(mid - vec2(0., 4.), 1.))));
    float y = .5 * k + .5 * v, man = y > .47 ? 3. : y > .27 ? 2. : y > .14 ? 1. : 0.;
    man = max(0., man - step(.46, cut));
    gl_FragColor = vec4((m > .5 ? man : near > .5 ? 0. : room) / 3., 0., 0., 1.);
  }`);
// (one shade for each cell of 4 x 4 stage pixels: worked out once per cell, 23 Dec 2026, not once per screen pixel)
const CELLS = shader(`
  void main() {
    vec2 s = STAGE;
    float q = 3. * texelFetch(buf, ivec2(int(s.x / 4.), 269 - int(s.y / 4.)), 0).r;
    vec3 o = q < .5 ? vec3(.043, .125, .075) : q < 1.5 ? vec3(.153, .345, .192) : q < 2.5 ? vec3(.498, .659, .235) : vec3(.800, .878, .420);
    vec2 f = abs(fract(s / 4.) - .5);
    o *= 1. - .16 * step(.38, max(f.x, f.y));
    gl_FragColor = vec4(o, 1.);
  }`);

// ---------- 5 · Rave trails: everything bright leaves a trail that drifts outward and changes colour ----------
const HUE = `vec3 turn(vec3 c, float a) { const vec3 k = vec3(.57735); float n = cos(a); return max(vec3(0.), c * n + cross(k, c) * sin(a) + k * dot(k, c) * (1. - n)); }`;
const TRAIL = shader(`${HUE}
  ${BODY}
  void main() {
    vec2 s = STAGE, o = vec2(900., 640.);
    vec3 c = soft(s, 1.);
    float hi = max(c.r, max(c.g, c.b)), lo = min(c.r, min(c.g, c.b)), m = body(s);
    // the chatters smear in full colour, the room only with its strongest neon
    vec3 room = c * smoothstep(.80, 1., hi) * smoothstep(.45, .85, hi - lo) * .55;
    vec3 man = max(vec3(0.), mix(vec3(luma(c)), c, 1.7)) * (.35 + .65 * hi);
    c = mix(room, man, m);
    vec2 back = o + (s - o) * (1. - .20 * dt) + vec2(sin(t * .9 + s.y * .008) * 60., cos(t * .7 + s.x * .006) * 46. + 34.) * dt;
    vec3 old = turn(texture2D(buf, uvOf(back)).rgb, 2.6 * dt) * exp(-1.25 * dt);
    gl_FragColor = vec4(max(c, old), 1.);
  }`);
const RAVE = shader(`${HUE}
  ${BODY}
  void main() {
    vec2 s = STAGE;
    float kick = exp(-3.2 * fract(beat)), side = 1.5 + 5. * kick;
    vec2 d = normalize(s - vec2(900., 640.) + .01) * side;
    vec3 c = vec3(P(s + d).r, P(s).g, P(s - d).b);
    float L = luma(c), m = body(s);
    c = max(vec3(0.), mix(vec3(L), c, 1.5));
    c *= mix(.34 + .16 * kick, .95, m);   // the lights go down, the crowd stays lit
    vec3 g = turn(texture2D(buf, st).rgb, .9 * sin(t * .23)) * (.85 + .45 * kick) * (1. - .75 * m);
    gl_FragColor = vec4(1. - (1. - clamp(c, 0., 1.)) * (1. - clamp(g, 0., .95)), 1.);
  }`);

// ---------- 6 · Security camera ----------
const CCTV = shader(`
  ${BODY}
  void main() {
    vec2 s = STAGE; float f = floor(t * 15.);
    float line = floor(s.y / 3.);
    float tear = step(.9988, hash(vec2(floor(s.y / 14.), f))) * (hash(vec2(f, 3.)) - .5) * 14.;
    float roll = mod(t * 95., 1500.) - 200., bar = exp(-pow((s.y - roll) / 70., 2.));
    vec2 p = vec2(floor(s.x / 2.5) * 2.5 + tear + bar * 2.5 * sin(s.y * .35), line * 3. + 1.);
    float L = luma(.5 * P(p) + .25 * P(p + vec2(3., 0.)) + .25 * P(p - vec2(3., 0.)));
    L += .22 * max(0., L - luma(soft(p, 5.)));
    L = pow(clamp(L * 1.42, 0., 1.), .78);
    L = clamp((L - .5) * 1.16 + .47, 0., 1.);
    if (masked > .5) L = mix(L * .46, clamp(luma(P(p)) * 1.02 + .25 + (L - pow(clamp(luma(P(p)) * 1.42, 0., 1.), .78)) * .5, .05, .97), smoothstep(.3, .7, body(p)));   // the room in the dark, the people lit
    L += (hash(floor(p / 2.) + f * 7.3) - .5) * (.13 + .10 * bar) + .07 * bar;
    L *= .86 + .14 * step(.5, fract(s.y / 6.));
    vec2 v = (st - .5) * vec2(1.05, 1.);
    L *= 1. - smoothstep(.22, .62, dot(v, v) * 1.55);
    vec3 c = L * vec3(.83, 1.0, .90) + vec3(.010, .022, .018);
    // the text: the canvas's upper half along the top, its lower half along the bottom
    vec2 h = vec2(s.x / 1920., -1.);
    if (s.y > 34. && s.y < 98.) h.y = (s.y - 34.) / 128.;
    if (s.y > 982. && s.y < 1046.) h.y = .5 + (s.y - 982.) / 128.;
    if (h.y >= 0.) { vec4 x = texture2D(hud, vec2(h.x, 1. - h.y)); c = mix(c, x.rgb / max(x.a, .01), x.a * .92); }
    gl_FragColor = vec4(c, 1.);
  }`);

// ---------- 7 · Code rain: the picture seen through falling green characters, the chatters in their own colours ----------
const CODE = shader(`
  ${BODY}
  void main() {
    vec2 s = STAGE, size = vec2(8., 13.), cell = floor(s / size), f = fract(s / size), mid = (cell + .5) * size;
    float col = hash(vec2(cell.x, 7.)), speed = 5. + 11. * col, head = fract(hash(vec2(cell.x, 3.)) + t * speed / 90.) * 90.;
    float behind = head - cell.y; behind += behind < 0. ? 90. : 0.;
    float tail = exp(-behind / (7. + 12. * hash(vec2(cell.x, 11.))));
    float id = floor(hash(cell + floor(t * (.6 + 5. * step(.93, hash(cell.yx))) + 9. * hash(cell))) * 64.);
    float g = texture2D(hud, vec2((mod(id, 16.) + f.x) / 16., 1. - (floor(id / 16.) + f.y) / 4.)).r;
    float m = max(body(s), .7 * body(mid));
    vec3 c = soft(s, 1.6), k = mix(c, soft(mid, 4.), .35); vec3 gx = soft(s + vec2(2., 0.), 1.) - soft(s - vec2(2., 0.), 1.), gy = soft(s + vec2(0., 2.), 1.) - soft(s - vec2(0., 2.), 1.);
    float edge = smoothstep(.16, .55, sqrt(dot(gx, gx) + dot(gy, gy))), L = pow(smoothstep(.10, .78, .6 * luma(k) + .4 * max(k.r, max(k.g, k.b))), 1.15);
    vec3 green = mix(vec3(.01, .30, .10), vec3(.55, 1., .62), L) * (.05 + 1.55 * L);
    green += vec3(.08, .50, .20) * tail * (.16 + .6 * L) + vec3(.75, 1., .85) * step(behind, 1.) * .55;
    vec3 own = P(s), man = max(vec3(0.), mix(vec3(luma(own)), own, 1.3)) * 1.22 + .02;
    vec3 o = mix(green * mix(.16, 1.05, g) + vec3(.0, .022, .010) + vec3(.10, .95, .38) * edge * .62, man * mix(.90, 1.06, g), smoothstep(.2, .6, m));
    gl_FragColor = vec4(o, 1.);
  }`);

// ---------- 8 · Starry night: long strokes that follow a swirling wind, ultramarine and gold ----------
const WIND = shader(`
  // the wind: a slow drift and eight whirls (over the windows, the lamps, the floor and the street)
  vec2 windAt(vec2 s) {
    vec2 v = vec2(1., .30 * sin(s.x * .0045 + 1.) + .26 * sin(s.y * .009));
    for (int i = 0; i < 8; i++) {
      float k = float(i); vec2 c = vec2(150. + 1700. * hash(vec2(k, 1.)), 60. + 960. * fract(k * .381 + .1)), d = s - c; float r = 105. + 105. * hash(vec2(k, 5.)), w = exp(-dot(d, d) / (r * r * 1.7));
      v = mix(v, (mod(k, 2.) * 2. - 1.) * vec2(-d.y, d.x) / (length(d) + 8.), clamp(w * 1.35, 0., 1.));
    }
    return normalize(v);
  }
  void main() { gl_FragColor = vec4(windAt(STAGE), 0., 1.); }`);
const COPY = shader('void main() { gl_FragColor = vec4(texture2D(buf, st).rgb, 1.); }');
const STARRY = shader(`
  ${BODY}
  vec2 wind(vec2 s) { return textureLod(buf, uvOf(s), 0.).rg; }
  void main() {
    vec2 s = STAGE; float m = body(s);
    // along the wind: the picture smeared into a stroke, and noise combed into bristles
    vec3 c = vec3(0.); float n = 0., far = 0., sum = 0.; vec2 a = s, b = s; float len = mix(3.4, 1.0, m);
    for (int i = 0; i < 7; i++) {
      float near = exp(-.34 * float(i)); c += (P(a) + P(b)) * near; sum += 2. * near; vec2 u = wind(a), v = wind(b);
      n += hash(floor(a / 3.4)) + hash(floor(b / 3.4)); far += hash(floor(a / 7.5) + 40.) + hash(floor(b / 7.5) + 40.);
      a += u * len; b -= v * len;
    }
    c /= sum; n = clamp((n / 14. - .5) * 3.2, -1., 1.); far = clamp((far / 14. - .5) * 2.6, -1., 1.);
    float L = pow(clamp(luma(c) * 1.42, 0., 1.), .80), warm = clamp((c.r - c.b) * 1.6 + .12, 0., 1.);
    float v = clamp(L + far * .13 + n * .07, 0., 1.);
    vec3 night = mix(vec3(.035, .06, .20), vec3(.09, .20, .53), smoothstep(.05, .34, v));
    night = mix(night, vec3(.25, .50, .74), smoothstep(.32, .56, v));
    night = mix(night, vec3(.62, .78, .70), smoothstep(.54, .72, v));
    night = mix(night, vec3(.98, .80, .27), smoothstep(.68, .86, v));
    night = mix(night, vec3(1., .95, .66), smoothstep(.88, 1., v));
    night = mix(night, vec3(.94, .66, .16) * (.35 + .8 * v), warm * .55);
    night = mix(night, c * vec3(.75, .85, 1.15), .16);
    // the drawing under the paint: dark blue contours, and the neon in clean gold
    vec3 e = soft(s, 1.2), gx = soft(s + vec2(2., 0.), 1.2) - soft(s - vec2(2., 0.), 1.2), gy = soft(s + vec2(0., 2.), 1.2) - soft(s - vec2(0., 2.), 1.2);
    float hi = max(e.r, max(e.g, e.b)), line = smoothstep(.20, .50, sqrt(dot(gx, gx) + dot(gy, gy))), neon = smoothstep(.62, .86, hi) * smoothstep(.10, .30, hi - luma(soft(s, 14.)));
    night = mix(night, vec3(.02, .035, .13), line * (1. - neon) * .78);
    night = mix(night, vec3(1., .86, .38), neon * .85);
    vec3 man = pow(P(s) * .55 + c * .45, vec3(.86)); float ml = luma(man); man = max(vec3(0.), mix(vec3(ml), man, 1.35));
    vec3 o = mix(night * (1. + .30 * n), man * (1. + .12 * n), smoothstep(.25, .7, m));
    float ring = 0.; for (int i = 0; i < 8; i++) { float k = float(i) * .7854; ring = max(ring, body(s + 3. * vec2(cos(k), sin(k)))); }
    o = mix(o, vec3(.02, .03, .10), (1. - smoothstep(.25, .6, m)) * smoothstep(.4, .7, ring) * .85);
    gl_FragColor = vec4(o, 1.);
  }`);

// ---------- 9 · Stained glass: leaded panes lit from behind ----------
const GLASS = shader(`
  ${BODY}
  ${LAMP}
  // nearest seed and the distance to the border between the two nearest
  vec3 pane(vec2 s, float n) {
    vec2 g = floor(s / n), f = fract(s / n), at = vec2(0.); float a = 9., b = 9.;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 o = vec2(float(x), float(y)), q = o + .15 + .7 * vec2(hash(g + o), hash(g + o + 57.)); float d = length(q - f);
      if (d < a) { b = a; a = d; at = g + q; } else if (d < b) b = d;
    }
    return vec3(at * n, (b - a) * n);
  }
  void main() {
    vec2 s = STAGE; float m = step(.5, body(s));
    vec3 v = pane(s, 24.); float lit = (1. - m) * lamp(s);
    vec3 c = m > .5 ? .8 * P(s) + .2 * soft(s, 1.5) : .38 * soft(v.xy, 4.) + .62 * soft(s, 1.6);
    c = pow(c, vec3(.74)); float L = luma(c); c = max(vec3(0.), mix(vec3(L), c, 1.6));
    float shine = .84 + .32 * hash(floor(v.xy)) + .16 * sin(t * .5 + v.x * .01) * sin(v.y * .013 - t * .3);
    c *= mix(shine, 1.12, m); c += .05 * c * hash(floor(s / 2.));
    float edge = 0.; if (!quiet()) for (int i = 0; i < 8; i++) { float a = float(i) * .7854; edge = max(edge, abs(step(.5, body(s + 2.4 * vec2(cos(a), sin(a)))) - m)); }
    float lead = max((1. - m) * (1. - smoothstep(1.0, 2.2, v.z)), edge);
    vec3 gx = soft(s + vec2(2.5, 0.), 1.2) - soft(s - vec2(2.5, 0.), 1.2), gy = soft(s + vec2(0., 2.5), 1.2) - soft(s - vec2(0., 2.5), 1.2);
    lead = max(lead * (m > .5 ? 1. : .86), (1. - m) * smoothstep(.42, .72, sqrt(dot(gx, gx) + dot(gy, gy))) * .9) * (1. - .85 * lit);
    c = mix(c, min(P(s) * 1.35 + .10, vec3(1.)), lit * .85);
    vec3 metal = vec3(.030, .026, .045) + .10 * down(.2, 1.2, v.z) * (1. - m);
    gl_FragColor = vec4(mix(c, metal, lead), 1.);
  }`);

// ---------- 10 · Flooded cinema: under water, with sun rays, bubbles and a few fish ----------
const FLOOD = shader(`
  ${BODY}
  float caustic(vec2 p) {
    p = mod(p, 6.2832) - 250.; vec2 i = p; float c = 1.;
    for (int n = 0; n < 4; n++) { float k = t * .55 * (1. - 3.5 / float(n + 1)); i = p + vec2(cos(k - i.x) + sin(k + i.y), sin(k - i.y) + cos(k + i.x)); c += 1. / length(vec2(p.x / (sin(i.x + k) / .005), p.y / (cos(i.y + k) / .005))); }
    return clamp(pow(abs(1.17 - pow(c / 4., 1.4)), 8.), 0., 1.);
  }
  void main() {
    vec2 s = STAGE;
    vec2 w = vec2(sin(s.y * .021 + t * 1.5), cos(s.x * .017 + t * 1.2)) * 3. + vec2(sin(s.y * .06 - t * 2.), 0.);
    vec3 c = .55 * P(s + w) + .45 * soft(s + w, 2.); float m = body(s + w), L = luma(c);
    float deep = st.y;
    vec3 water = mix(vec3(.0, .10, .20), vec3(.02, .36, .44), deep);
    vec3 o = mix(vec3(L), c, .55) * mix(vec3(.30, .72, .82), vec3(.45, .95, 1.), deep) * 1.05 + water * .42;
    o = mix(o, c * vec3(.80, 1.02, 1.05) + water * .16, m * .72);
    o += vec3(.45, .95, .85) * caustic(vec2(s.x * .0115, s.y * .021)) * (.30 + .55 * L) * (1. - .55 * m);
    float x = s.x + s.y * .42, ray = .5 + .5 * sin(x * .008 + t * .21) * sin(x * .0213 - t * .13);
    o += vec3(.30, .85, .85) * pow(ray, 3.) * down(0., 1000., s.y) * .26;
    // bubbles in strips, each strip its own size and speed
    for (int i = 0; i < 3; i++) {
      float n = 74. + 46. * float(i), sp = 62. + 26. * float(i); vec2 q = vec2(s.x, s.y + t * sp) / n, g = floor(q); float h = hash(g + float(i) * 31.);
      if (h > .80) { vec2 ctr = vec2(.5 + .28 * sin(t * 1.6 + h * 40.), .5); float r = .05 + .10 * fract(h * 57.), d = length(fract(q) - ctr);
        o += vec3(.60, .95, 1.) * (down(.0, .030, abs(d - r)) * .55 + down(.0, .035, length(fract(q) - ctr + r * .42)) * .8 + step(d, r) * .07); }
    }
    for (int i = 0; i < 7; i++) {
      float k = float(i), side = mod(k, 2.) * 2. - 1., z = 17. + 9. * hash(vec2(k, 2.));
      vec2 q = s - vec2(side > 0. ? mod(t * (46. + 9. * k) + k * 420., 2200.) - 140. : 2060. - mod(t * (38. + 8. * k) + k * 510., 2200.), 170. + 122. * k + 26. * sin(t * .8 + k * 2.1));
      q.x *= side; if (abs(q.x) > z * 2.6 || abs(q.y) > z * 1.4) continue;
      q = floor(q / 3.) * 3. + 1.5; q.y += 2.2 * sin(t * 7. + q.x * .10 + k);
      float inside = step(length(q / vec2(z * 1.25, z * .58)), 1.), fin = step(abs(q.y), (-q.x - z * .95) * .62) * step(-z * 2.05, q.x);
      vec3 skin = k < 2. ? vec3(1., .55, .12) : k < 4. ? vec3(1., .86, .22) : k < 6. ? vec3(.98, .36, .62) : vec3(.40, .95, .80);
      float stripe = step(abs(q.x - z * .25), 3.) + step(abs(q.x + z * .35), 3.);
      if (inside + fin > .5) o = mix(skin * (.62 + .38 * step(q.y, 0.)), vec3(1.), clamp(stripe, 0., 1.) * inside * .85);
      if (length(q - vec2(z * .80, -z * .12)) < 3.2) o = vec3(.02, .03, .06);
    }
    gl_FragColor = vec4(o, 1.);
  }`);

// ---------- 11 · Banknote: engraved in green ink, darker where the lines swell ----------
const MONEY = shader(`
  ${BODY}
  ${LAMP}
  float cut(float x, float dark) { float d = abs(fract(x) - .5) * 2.; return down(dark - .16, dark + .16, d) * smoothstep(.02, .12, dark); }
  void main() {
    vec2 s = STAGE; float m = step(.5, body(s));
    vec3 c = .5 * P(s) + .5 * soft(s, 1.5); float L = luma(c);
    float lit = (1. - m) * lamp(s), tone = m > .5 ? smoothstep(.04, .52, L) : clamp(pow(L * 1.5, .72) * .92 - .02, 0., .92);
    float dark = 1. - tone, n = m > .5 ? 3.4 : 5.2;
    vec2 q = s + vec2(0., 7. * tone + 1.6 * sin(s.x * .045 + s.y * .01));
    float ink = cut((q.y + q.x * .16) / n, m > .5 ? (dark - .22) * 1.25 : dark * 1.04);
    ink = max(ink, cut((q.x - q.y * .42) / n, (dark - .50) * 1.35));
    ink = max(ink, cut((q.x + q.y * .95) / n, (dark - .76) * 1.8));
    vec3 gx = soft(s + vec2(1.8, 0.), .8) - soft(s - vec2(1.8, 0.), .8), gy = soft(s + vec2(0., 1.8), .8) - soft(s - vec2(0., 1.8), .8);
    ink = max(ink, smoothstep(.34, .62, sqrt(dot(gx, gx) + dot(gy, gy))) * mix(.75, .95, m));
    float ring = 0., rim = 0.; if (!quiet()) for (int i = 0; i < 8; i++) { float a = float(i) * .7854; vec2 o = vec2(cos(a), sin(a)); ring = max(ring, body(s + 5.5 * o)); rim = max(rim, body(s + 2.2 * o)); }
    ink *= 1. - .95 * lit; ink *= 1. - (1. - m) * step(.5, ring);   // bare paper round every chatter,
    ink = max(ink, (1. - m) * step(.5, rim));   // and a dark line next to them
    vec3 paper = vec3(.905, .925, .800) - .035 * hash(floor(s / 3.)) - .05 * smoothstep(.1, .5, dot(st - .5, st - .5));
    paper = mix(paper, vec3(.80, .88, .70), .5 * (1. - m) * smoothstep(.0, .5, dark));
    vec3 green = mix(vec3(.05, .235, .15), vec3(.035, .11, .10), m);
    gl_FragColor = vec4(mix(paper, green, ink * .94), 1.);
  }`);

// ---------- 12 · Silent film ----------
const SILENT = shader(`
  ${BODY}
  void main() {
    float f = floor(t * 16.);
    vec2 s = STAGE + vec2(hash(vec2(f, 1.)) - .5, hash(vec2(f, 2.)) - .5) * 1.6;
    vec3 c = .6 * P(s) + .4 * soft(s, 1.6), h = .5 * soft(s, 6.) + .5 * soft(s, 11.); float m = body(s);
    float L = dot(c, vec3(.18, .62, .20)), H = luma(h);
    float ring = 0.; if (!quiet()) for (int i = 0; i < 8; i++) { float a = float(i) * .7854; ring = max(ring, body(s + 3.2 * vec2(cos(a), sin(a)))); }
    L = mix(pow(clamp(L * 1.5, 0., 1.), .95) * mix(1., .60, masked), clamp(L * 1.25 + .16, 0., 1.), m) + .24 * H * H * (1. - m);
    L *= 1. - .82 * (1. - smoothstep(.2, .6, m)) * smoothstep(.35, .65, ring);
    L = clamp((L - .46) * 1.18 + .48, 0., 1.);
    L *= .975 + .05 * hash(vec2(f, 9.));
    L += (hash(floor(s / 1.6) + f * 3.1) - .5) * .13;
    // scratches that stay for a moment, dust that lasts one frame
    for (int i = 0; i < 3; i++) { float k = float(i), e = floor(t * .7 + k * .37); float x = hash(vec2(e, k + 4.)) * 1920. + 3. * sin(t * 2. + s.y * .004); L += (hash(vec2(e, k)) > .35 ? .22 : 0.) * down(.2, 1.3, abs(s.x - x)) * (.5 + .5 * hash(vec2(floor(s.y / 40.), f))); }
    vec2 g = floor(s / 160.), q = fract(s / 160.) - .5; float d = hash(g + f * 1.7);
    if (d > .965) L += (d > .985 ? -.55 : .45) * down(.02, .055, length((q + .3 * vec2(hash(g + f) - .5, hash(g - f) - .5)) * vec2(1., 1.6)));
    vec2 v = (st - .5) * vec2(1.78, 1.);
    L *= 1. - .93 * smoothstep(.66, 1.06, length(v) + .012 * hash(vec2(f, 5.)));
    vec3 o = mix(vec3(.060, .036, .020), vec3(1., .915, .735), clamp(L, 0., 1.));
    gl_FragColor = vec4(o, 1.);
  }`);

// roomDepth: the room's depth as a texture (three-post.js), so a chatter behind the counter isn't in the mask
export function makeLooks({ renderer, roomDepth, uniforms: house }) {
  const gl = renderer.getContext(), cam = new THREE.Camera(), quad = new THREE.PlaneGeometry(2, 2), size = new THREE.Vector2();
  const U = { pic: { value: null }, folk: { value: null }, buf: { value: null }, glow: { value: null }, hud: { value: null }, near: { value: null }, t: { value: 0 }, beat: { value: 0 }, dt: { value: 0 }, masked: { value: 0 }, lift: { value: 0 } };

  const pass = (fragmentShader) => { const m = new THREE.Mesh(quad, new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader, depthTest: false, depthWrite: false, toneMapped: false })); m.frustumCulled = false; return m; };
  const target = (w, h) => new THREE.WebGLRenderTarget(w, h, { depthBuffer: false });
  const grab = (old) => {   // the canvas as a texture, at its size now
    renderer.getDrawingBufferSize(size);
    if (!old || old.image.width !== size.x || old.image.height !== size.y) {
      old?.dispose(); old = new THREE.FramebufferTexture(size.x, size.y); old.minFilter = old.magFilter = THREE.LinearFilter; old.generateMipmaps = false;
    }
    renderer.copyFramebufferToTexture(old);
    return old;
  };
  const draw = (mesh, to) => { renderer.setRenderTarget(to || null); renderer.render(mesh, cam); renderer.setRenderTarget(null); };
  let full = null, before = 0, fresh = true, turned = false;
  // Which tiles of 16 x 16 screen pixels have a chatter in them or next door (quiet() above). Every search reaches 6 stage
  // pixels at most, 12 of the screen at 4K.
  const spot = (body) => pass(`uniform sampler2D from; void main() { ivec2 at = ivec2(gl_FragCoord.xy), end = textureSize(from, 0) - 1; float hit = 0.; ${body} gl_FragColor = vec4(hit); }`);
  const tiles = () => new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  const here = tiles(), near = tiles();
  const find = spot('for (int i = 0; i < 256; i++) if (texelFetch(from, min(at * 16 + ivec2(i % 16, i / 16), end), 0).r > 0.) { hit = 1.; break; }');
  const widen = spot('for (int i = 0; i < 9; i++) hit = max(hit, texelFetch(from, clamp(at + ivec2(i % 3 - 1, i / 3 - 1), ivec2(0), end), 0).r);');
  find.material.uniforms = { from: { value: null } }; widen.material.uniforms = { from: { value: here.texture } };
  U.near.value = near.texture;
  function findPeople() {
    const w = Math.ceil(size.x / 16), h = Math.ceil(size.y / 16);
    here.setSize(w, h); near.setSize(w, h);
    draw(find, here); draw(widen, near);
  }

  const looks = {
    neon: () => {
      const edge = pass(LINES), bx = pass(BLUR('1.6, 0.')), by = pass(BLUR('0., 1.6')), end = pass(last(NEON)), A = target(W, H), B = target(480, 270), C = target(480, 270);
      return { parts: [[edge, A], [bx, B], [by, C], [end]], targets: [A, B, C], draw() {
        draw(edge, A); U.buf.value = A.texture; draw(bx, B); U.buf.value = B.texture; draw(by, C);
        U.buf.value = A.texture; U.glow.value = C.texture; draw(end);
      } };
    },
    comic: () => { const end = pass(last(COMIC)); return { seeks: true, parts: [[find, here], [widen, near], [end]], draw: () => draw(end) }; },
    heat: () => { const end = pass(last(HEAT)); return { seeks: true, parts: [[find, here], [widen, near], [end]], draw: () => draw(end) }; },
    pocket: () => {
      const cells = pass(POCKET), end = pass(last(CELLS)), A = target(480, 270);
      return { parts: [[cells, A], [end]], targets: [A], draw() { draw(cells, A); U.buf.value = A.texture; draw(end); } };
    },
    rave: () => {
      const trail = pass(TRAIL), end = pass(last(RAVE)); let A = target(960, 540), B = target(960, 540);
      return { parts: [[trail, A], [end]], targets: [A, B], draw() {
        if (fresh) for (const x of [A, B]) { renderer.setRenderTarget(x); renderer.clear(); renderer.setRenderTarget(null); }
        U.buf.value = A.texture; draw(trail, B); U.buf.value = B.texture; draw(end); [A, B] = [B, A];
      } };
    },
    cctv: () => {
      const end = pass(last(CCTV)), cv = document.createElement('canvas'); cv.width = 960; cv.height = 64;
      const g = cv.getContext('2d'), tex = new THREE.CanvasTexture(cv); tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false;
      const clock = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', month: 'short', day: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' });
      let shown = '';
      return { parts: [[end]], textures: [tex], draw(now) {
        const sec = Math.floor(Date.now() / 1000), where = place === 'city' ? 'CAM 07  THE CITY' : place === 'hall' ? 'CAM 02  SCREEN 1' : 'CAM 01  THE LOBBY', key = sec + where;
        if (key !== shown) {
          shown = key; g.clearRect(0, 0, 960, 64); g.font = 'bold 19px Consolas, "Courier New", monospace'; g.textBaseline = 'middle';
          const put = (s, x, y, right) => { g.textAlign = right ? 'right' : 'left'; g.fillStyle = 'rgba(0,0,0,.75)'; g.fillText(s, x + 1.5, y + 1.5); g.fillStyle = '#eafff2'; g.fillText(s, x, y); };
          if (sec % 2) { g.fillStyle = '#ff4a4a'; g.beginPath(); g.arc(30, 16, 6, 0, 7); g.fill(); }
          put('REC', 44, 17); put(where, 936, 17, true); put('DINK DONK CINEMAS SECURITY', 24, 48); put(clock.format(Date.now()).toUpperCase(), 936, 48, true);
          tex.needsUpdate = true;
        }
        U.hud.value = tex; draw(end);
      } };
    },
  };
  const plain = (code, seeks) => () => { const end = pass(last(code)); return { seeks, parts: seeks ? [[find, here], [widen, near], [end]] : [[end]], draw: () => draw(end) }; };
  Object.assign(looks, { glass: plain(GLASS, true), flood: plain(FLOOD), money: plain(MONEY, true), silent: plain(SILENT, true),
    code: () => {   // 64 characters in 16 x 4 cells
      const end = pass(last(CODE)), cv = document.createElement('canvas'); cv.width = 16 * 20; cv.height = 4 * 32;
      const g = cv.getContext('2d'), tex = new THREE.CanvasTexture(cv); tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
      g.fillStyle = '#000'; g.fillRect(0, 0, cv.width, cv.height); g.fillStyle = '#fff'; g.font = 'bold 25px "MS Gothic", "Noto Sans Mono CJK JP", Consolas, monospace'; g.textAlign = 'center'; g.textBaseline = 'middle';
      [...'\uff71\uff72\uff73\uff74\uff75\uff76\uff77\uff78\uff79\uff7a\uff7b\uff7c\uff7d\uff7e\uff7f\uff80\uff81\uff82\uff83\uff84\uff85\uff86\uff87\uff88\uff89\uff8a\uff8b\uff8c\uff8d\uff8e\uff8f\uff90\uff91\uff92\uff93\uff94\uff95\uff96\uff97\uff98\uff99\uff9a0123456789:=*+<>|DGGXZ'].slice(0, 64).forEach((ch, i) => g.fillText(ch, (i % 16) * 20 + 10, Math.floor(i / 16) * 32 + 17));
      tex.needsUpdate = true;
      return { parts: [[end]], textures: [tex], draw() { U.hud.value = tex; draw(end); } };
    },
    starry: () => {
      const wind = pass(WIND), end = pass(last(STARRY)), copy = pass(last(COPY)), A = new THREE.WebGLRenderTarget(480, 270, { type: THREE.HalfFloatType, depthBuffer: false }), B = target(W, H); let blown = false;
      return { parts: [[wind, A], [end, B], [end], [copy]], targets: [A, B], draw() {
        if (!blown) { blown = true; draw(wind, A); }
        U.buf.value = A.texture;
        if (size.x <= W) { draw(end); return; }
        draw(end, B); U.buf.value = B.texture; draw(copy);   // painted at 1080p above that size: strokes gain nothing there
      } };
    } });
  const made = {};
  // its programs, each for where it is drawn (three.js builds another one for a target than for the canvas)
  async function build(L) {
    for (const [mesh, to] of L.parts) {
      renderer.setRenderTarget(to || null);
      const done = renderer.compileAsync(mesh, cam);
      renderer.setRenderTarget(null);
      await done;
      // (checked here: at its first use the world would take a broken program for its own and reload the page)
      const program = renderer.properties.get(mesh.material).currentProgram?.program;
      if (program && !gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program) || 'filter shader');
    }
    L.built = true;
  }
  let on = null, name = 'off', want = 'off', place = 'lobby';
  const show = (key) => { on = made[key] || null; name = on ? key : 'off'; fresh = true; };
  function pick(next) {
    if (!looks[next]) next = 'off';
    if (next === want) return;
    want = next;
    if (next === 'off') { show(next); return; }
    const L = made[next] ||= looks[next]();
    if (L.built) { show(next); return; }
    // built beside the running picture, which stays as it is until the new one is ready: no stop, no plain frame between
    (L.ready ||= build(L)).then(() => { if (want === next) show(next); }).catch((e) => { console.warn('filter', next, e); if (want === next) show('off'); });
  }
  // the chatters' mask: a picture of its own, drawn with the room's depth in front of it
  const mask = { tex: new THREE.ExternalTexture(), fbo: null, picture: null, depth: null, w: 0, h: 0, good: false };
  function maskReady() {
    const depth = renderer.properties.get(roomDepth).__webglTexture, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    if (!depth) return false;
    if (mask.depth === depth && mask.w === w && mask.h === h) return mask.good;
    if (mask.picture) gl.deleteTexture(mask.picture);
    mask.fbo ||= gl.createFramebuffer();
    mask.picture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, mask.picture);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindFramebuffer(gl.FRAMEBUFFER, mask.fbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, mask.picture, 0);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, depth, 0);
    const good = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    Object.assign(mask, { depth, w, h, good });
    mask.tex.sourceTexture = mask.picture;
    if (!good) { console.warn('filters: no mask of the chatters'); }
    return good;
  }
  U.folk.value = find.material.uniforms.from.value = mask.tex;
  return {
    get current() { return on ? name : ''; }, names: Object.keys(looks),
    // The room is drawn, its people are not yet. look: the filter wanted now. where: 'lobby', 'city' or 'hall'.
    // True when a filter will be drawn: the lobby then leaves its names out until present() is done.
    begin(look, where) {
      pick(look);
      if ((where === 'hall') !== (place === 'hall')) fresh = turned = true;
      place = where;   // (no trails from one room in the other)
      U.masked.value = 0;
      return !!on;
    },
    // draw(): the people's cards once more, their cover in red (three-crowd.js, three-aud-cards.js)
    crowd(draw) {
      if (!on) return;
      renderer.resetState();
      if (!maskReady()) { renderer.resetState(); return; }
      gl.bindFramebuffer(gl.FRAMEBUFFER, mask.fbo);
      gl.viewport(0, 0, mask.w, mask.h);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      try { draw(); U.masked.value = 1; }
      finally { gl.bindFramebuffer(gl.FRAMEBUFFER, null); renderer.resetState(); }
    },
    // the finished picture is on the canvas: draw it again in the filter
    present(now) {
      if (!on) return;
      U.dt.value = fresh ? 0 : Math.min(0.1, (now - before) / 1000); before = now;
      const dark = place === 'hall' ? .7 + 2.3 * (house?.down?.value || 0) : 0;   // (house.down: 1 with the lights down)
      U.lift.value = fresh && !turned ? dark : U.lift.value + (dark - U.lift.value) * (1 - Math.exp(-1.6 * U.dt.value)); turned = false;
      U.t.value = (now / 1000) % 3600; U.beat.value = (now / 500) % 4096;   // a steady 120 beats a minute
      U.pic.value = full = grab(full);
      const auto = renderer.autoClear; renderer.autoClear = false;   // (every pass covers its whole picture; the canvas keeps its depth)
      try { if (U.masked.value && on.seeks) findPeople(); on.draw(now); } finally { renderer.autoClear = auto; }
      fresh = false; U.masked.value = 0;
    },
  };
}
