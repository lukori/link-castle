import re,sys
# Builds map.html (the medieval-map skin) from index.html: python3 tools/make_map.py index.html map.html
src, dst = sys.argv[1], sys.argv[2]; s=open(src).read()
def R(a,b):
    global s
    assert a in s, a[:60]; s=s.replace(a,b)

# ---- page, fonts, labels, panel
R('<title>ממלכת הלינקים</title><link rel="icon" href="data:,">',
  '<title>ממלכת הלינקים · מפה</title><link rel="icon" href="data:,">\n<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Pirata+One&family=Alef:wght@400;700&display=swap" rel="stylesheet">')
R(':root{--ink:#2a2a1c;--soft:#6d6b55;--paper:#fbfaf3}', ':root{--ink:#3a2414;--soft:#7a5a3a;--paper:#efe0bc;--red:#a8321e;--map:"Pirata One","Alef",serif}')
R('background:#9db566;', 'background:#d9c79c;')
R(".tile{position:absolute;translate:-50% -50%;width:68px;height:68px;background:#fff;padding:5px;box-shadow:0 1px 1px rgba(60,50,20,.2),3px 5px 8px rgba(60,50,20,.25)}",
  ".tile{position:absolute;translate:-50% -50%;width:70px;height:70px;background:#f3e6c4;padding:5px;border:1.5px solid var(--ink);outline:1px solid var(--ink);outline-offset:2px;box-shadow:3px 5px 8px rgba(60,40,10,.3)}")
R(".tile img{width:100%;height:100%;object-fit:cover;display:block}", ".tile img{width:100%;height:100%;object-fit:cover;display:block;filter:sepia(.35) contrast(.95)}")
R(".name{position:absolute;translate:-50% 0;width:120px;text-align:center;font-size:12.5px;line-height:1.16;color:var(--ink);text-shadow:0 0 3px #fbf1d8,0 0 5px #fbf1d8,0 0 8px #fbf1d8}",
  ".name{position:absolute;translate:-50% 0;width:150px;text-align:center;font:500 17px/1.05 var(--map);letter-spacing:.01em;color:var(--ink);text-shadow:0 0 3px #ecdcb4,0 0 6px #ecdcb4,0 0 10px rgba(236,220,180,.8)}\n.name::first-letter{color:var(--red);font-size:1.25em}")
R("#panel{position:fixed;top:14px;right:14px;background:var(--paper);padding:12px 16px 14px;width:220px;display:flex;flex-direction:column;gap:10px;box-shadow:0 2px 10px rgba(50,50,20,.12)}",
  "#panel{position:fixed;top:14px;right:14px;background:var(--paper);padding:12px 16px 14px;width:220px;display:flex;flex-direction:column;gap:10px;border:1.5px solid var(--ink);outline:1px solid var(--ink);outline-offset:3px;box-shadow:0 4px 14px rgba(60,40,10,.25)}")
R("#panel h1{margin:0;font-size:17px;font-weight:600}", "#panel h1{margin:0;font:400 24px/1 var(--map);color:var(--ink)}#panel h1::first-letter{color:var(--red)}")
R("#help{position:fixed;left:0;right:0;bottom:22px;width:max-content;max-width:90vw;margin:0 auto;background:var(--paper);",
  "#help{position:fixed;left:0;right:0;bottom:22px;width:max-content;max-width:90vw;margin:0 auto;background:var(--paper);border:1px solid var(--ink);")

# ---- scene
R("scene.background = new THREE.Color().setRGB(lin(.62), lin(.72), lin(.42));", "scene.background = new THREE.Color().setRGB(lin(.88), lin(.80), lin(.60));")
R("const hemi = new THREE.HemisphereLight(0xd6e4f2, 0x7a8450, 1.3);", "const hemi = new THREE.HemisphereLight(0xfff4dc, 0xa08a60, 1.75);")
R("sun.intensity = lowSun ? 3.4 : 3.2; hemi.intensity = lowSun ? 1.1 : 1.3;", "sun.intensity = lowSun ? 2.8 : 2.5; hemi.intensity = lowSun ? 1.55 : 1.75;")

R("const sun = new THREE.DirectionalLight(0xffe7c4, 3.2);", "const sun = new THREE.DirectionalLight(0xfff1d6, 2.8);")

R("const FOREST = true;", "const FOREST = false;")
R("const BANNERS = true;", "const BANNERS = false;")

# ---- the ground, as a map on parchment
a=s.index("vec3 groundColor() {"); b=s.index("}`;\nconst SIZE")
s=s[:a]+r'''vec3 groundColor() {
  vec2 p = vW.xz; float D = vLand.x, hf = vLand.y, h = vLand.z - (${WATER}.);
  vec4 n1 = nz(p, 1500.), n3 = nz(p, 170.), gr = nz(p, 96.), fi = nz(p, 37.);
  float blot = n1.x * .6 + n3.y * .4, slope = 1. - normalize(vWN).y, edge = (n3.x - .5) * 5. + (gr.x - .5) * 3.5, fine = fineMarks();
  vec3 ink = vec3(.25, .16, .09), red = vec3(.68, .20, .12);
  /* water: the blue of the old maps, with pale combed waves */
  float dep = -h;
  vec3 c = mix(vec3(.34, .48, .66), vec3(.17, .28, .52), smoothstep(1., 20., dep)); c *= .92 + .14 * blot;
  float wv = p.y / 11. + sin(p.x / 15. + n3.x * 6.) * .8 + (n1.y - .5) * 5. + sin(uT * .35) * .08;
  float wf = abs(fract(wv) - .5), wd = fract(p.x / 70. + h21(vec2(floor(wv), 1.))); float wl = smoothstep(.40, .455, wf) * smoothstep(0., .12, wd) * smoothstep(.72, .55, wd);
  c = mix(c, vec3(.62, .72, .84), wl * .45 * smoothstep(1.5, 6., dep));
  /* parchment */
  vec3 parch = mix(vec3(.94, .87, .69), vec3(.88, .78, .57), n1.y * .7 + n3.y * .3); parch *= .96 + .08 * gr.z;
  float wash = smoothstep(.38, .66, n1.z * .7 + n3.z * .3);                                             /* a faded green wash, uneven like watercolour */
  vec3 g = mix(parch, mix(vec3(.76, .77, .53), vec3(.68, .70, .47), fi.y), wash * .6);
  g = mix(g, g * vec3(.93, .9, .82), smoothstep(.6, .75, fi.x * .6 + gr.y * .4) * .5);
  /* hills: ochre slopes, ink hachures, a contour at the foot */
  float sl = smoothstep(.015, .09, slope + (fi.x - .5) * .03); g = mix(g, mix(vec3(.84, .74, .52), vec3(.76, .68, .46), n3.y), sl * .55);
  g = mix(g, ink, (1. - smoothstep(.0, .02, abs(hf - .5 - (n3.x - .5) * .12) - .003)) * .32 * (1. - smoothstep(.3, .4, slope)));   /* a fainter second contour half way up */
  float rocky = smoothstep(.22, .32, slope + (gr.z - .5) * .14); g = mix(g, mix(vec3(.80, .74, .62), vec3(.66, .60, .50), fi.z), rocky * .8);
  g = mix(g, ink, (1. - smoothstep(.0, .022, abs(hf - .045) - .004)) * .75 * (1. - smoothstep(.2, .6, hf)));
  /* tilled ochre fields with rows, and stippled earth */
  float ev = n3.z * .55 + fi.z * .25 + n1.w * .3, e = smoothstep(.70, .725, ev) * (1. - hf);
  vec3 soil = mix(vec3(.80, .64, .42), vec3(.72, .56, .37), gr.y); soil = mix(soil, soil * .86, step(.6, fract(dot(p, vec2(.7, .7)) / 5.)) * .5 * fine);
  g = mix(g, soil, e); g = mix(g, ink, (1. - smoothstep(0., .006, abs(ev - .703))) * (1. - hf) * .8);
  vec2 sc = floor(p / 5.), sh = h22(sc + 4.); float dot1 = (1. - smoothstep(.35, .75, length(p - (sc + .2 + .6 * sh) * 5.))) * step(.93, sh.y) * smoothstep(.5, .62, n3.w);
  g = mix(g, ink, dot1 * .55 * fine);
  /* little ink grass marks and vermilion flowers */
  vec2 tc = vec2(16., 11.), ti = floor(p / tc), th = h22(ti + 3.), tf = p - (ti + .25 + .5 * th) * tc;
  float tuft = (1. - smoothstep(.35, .8, abs(abs(tf.x) - tf.y * .45 - .2))) * (1. - smoothstep(0., 3.5, tf.y)) * step(0., tf.y) * step(.80, th.y) * (1. - e) * (1. - rocky);
  g = mix(g, ink * 1.4, tuft * .6 * fine);
  vec2 fc = floor(p / 9.), fh = h22(fc + 21.); float fl = (1. - smoothstep(.5, .9, length(p - (fc + .2 + .6 * fh) * 9.))) * step(.93, fh.y) * smoothstep(.55, .66, n3.y) * (1. - e);
  g = mix(g, fh.x < .6 ? red : vec3(.30, .38, .60), fl * .85 * fine);
  /* the trodden yard round the castles */
  float cl = smoothstep(-6., -26., D + (n3.x - .5) * 24.); g = mix(g, mix(vec3(.90, .83, .66), vec3(.84, .76, .58), gr.y), cl * .9);
  /* shore: ochre sand, then the double ink line the scribes drew round water */
  float line = h + edge * .12, onland = smoothstep(-.35, .35, line);
  vec3 sand = mix(vec3(.92, .83, .60), vec3(.86, .74, .52), n3.y); vec3 ld = mix(sand, g, smoothstep(.5, 3.5, h + edge * .2));
  c = mix(c, ld, onland);
  c = mix(c, ink, (1. - smoothstep(.2, .6, abs(line))) * .9);
  c = mix(c, ink * 1.3, (1. - smoothstep(.15, .45, abs(line + 2.8))) * .55 * (1. - onland));
  c *= mix(vec3(1.), vec3(.55, .48, .40), dragonShadow(vW));
  return c;
'''+s[b:]

# ---- the open card: parchment, ink, a double rule, blackletter
R("const CARD = { font: 'Assistant, sans-serif', titleW: 600, bg: '#ffffff', ink: '#111111', soft: '#444444', meta: '#777777', border: false };",
  "const CARD = { font: '\"Pirata One\", \"Alef\", serif', titleW: 400, bg: '#f1e3c0', ink: '#3a2414', soft: '#5a4028', meta: '#7a5a3a', border: true };")

# ---- castles in the map's colours
R("diffuseColor.rgb = mix(diffuseColor.rgb, s, stone);", "diffuseColor.rgb = mix(diffuseColor.rgb, s * vec3(1.12, 1.02, .80), stone);")
R("const ROOFS = [[.40, .46, .58], [.72, .36, .27], [.33, .36, .44], [.64, .30, .27], [.47, .52, .56]];", "const ROOFS = [[.74, .24, .15], [.26, .37, .62], [.80, .58, .26], [.62, .20, .16], [.30, .42, .58]];")
R("flag: [.80, .22, .18] };", "flag: [.74, .20, .13] };")
# trees / stones in faded map greens
R("mix(.30, .41, tint), mix(.44, .55, tint), mix(.33, .36, tint)", "mix(.34, .44, tint), mix(.42, .50, tint), mix(.24, .27, tint)")
R("mix(.44, .56, tint), mix(.58, .66, tint), mix(.34, .37, tint)", "mix(.50, .60, tint), mix(.56, .62, tint), mix(.30, .33, tint)")
R("mix(.50, .62, tint), mix(.62, .68, tint), mix(.36, .38, tint)", "mix(.58, .68, tint), mix(.62, .66, tint), mix(.36, .38, tint)")
R("mix(.84, .63, lt), mix(.825, .625, lt), mix(.78, .61, lt)", "mix(.86, .68, lt), mix(.80, .62, lt), mix(.68, .52, lt)")

# ---- ink and paper: the 3D picture is drawn over in ink, then aged
R("/* ================= loop ================= */", r'''/* ================= ink and parchment: outline the picture, age it ================= */
const RT = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 }); RT.depthTexture = new THREE.DepthTexture(1, 1); RT.depthTexture.type = THREE.FloatType;
const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), postScene = new THREE.Scene();
const post = new THREE.ShaderMaterial({ uniforms: { tColor: { value: RT.texture }, tDepth: { value: RT.depthTexture }, uNoise: { value: NOISE }, uRes: { value: new THREE.Vector2() }, uDpr: { value: 1 }, uSpan: { value: 7999 }, uView: { value: new THREE.Vector2() }, uZoom: { value: 1 } },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
  fragmentShader: `uniform sampler2D tColor, tDepth, uNoise; uniform vec2 uRes, uView; uniform float uDpr, uSpan, uZoom; varying vec2 vUv;
    vec2 h22(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
    vec4 nzp(vec2 u) { return clamp(.5 + (texture2D(uNoise, u) + texture2D(uNoise, mat2(.8, -.6, .6, .8) * u / 1.618 + .37) - 1.) * .72, 0., 1.); }
    float dp(vec2 u) { return texture2D(tDepth, u).x * uSpan; }
    float lu(vec2 u) { vec3 c = texture2D(tColor, u).rgb; return sqrt(dot(c, vec3(.3, .59, .11))); }
    void main() {
      vec2 px = 1. / uRes, sp = vUv * uRes / uDpr, wp = (sp - uRes / uDpr * .5) / uZoom + vec2(uView.x, -uView.y);
      vec2 jit = (nzp(wp / 46.).xy - .5) * 1.8 * px * uDpr; vec2 u = vUv + jit; float r = 1.15 * uDpr;
      float dx = abs(dp(u + vec2(px.x * r, 0.)) - dp(u - vec2(px.x * r, 0.))), dy = abs(dp(u + vec2(0., px.y * r)) - dp(u - vec2(0., px.y * r)));
      float de = smoothstep(3.5 / max(uZoom, .5), 9. / max(uZoom, .5), max(dx, dy));
      float lx = abs(lu(u + vec2(px.x * r, 0.)) - lu(u - vec2(px.x * r, 0.))), ly = abs(lu(u + vec2(0., px.y * r)) - lu(u - vec2(0., px.y * r)));
      float le = smoothstep(.14, .26, max(lx, ly)) * step(dp(u), uSpan * .999);
      float pressure = .75 + .35 * nzp(wp / 130.).z;                       /* the pen presses harder and softer */
      float ink = clamp(max(de, le * .75) * pressure, 0., 1.);
      vec3 s = pow(max(texture2D(tColor, vUv).rgb, 0.), vec3(1. / 2.2));
      float L = dot(s, vec3(.3, .59, .11)); s = mix(s, vec3(L * 1.06, L * .94, L * .72) + vec3(.03, .02, 0.), .22);   /* faded, warm */
      s = mix(s, s * vec3(1., .94, .82), .35);
      s = mix(s, vec3(.22, .14, .08), ink * .85);
      /* paper: fibre, water stains with a tide-line, foxing, grime at the edges */
      float grain = nzp(wp / 7.).w, fib = nzp(wp * vec2(1., .12) / 5.).w; s *= .92 + .1 * grain + .04 * fib;
      float sv = nzp(wp / 1100. + .3).x * .7 + nzp(wp / 300.).y * .3;
      s = mix(s, s * vec3(.80, .68, .50), smoothstep(.62, .76, sv) * .4); s *= 1. - (1. - smoothstep(0., .01, abs(sv - .64))) * .14;
      vec2 fc = floor(wp / 60.), fh = h22(fc); float fd = length(wp - (fc + .2 + .6 * fh) * 60.);
      s = mix(s, s * vec3(.76, .60, .42), (1. - smoothstep(.8, 3. + 4. * fh.x, fd)) * step(.94, fh.y) * .55);
      vec2 q = vUv - .5; float vig = smoothstep(.32, .9, length(q * vec2(1., .85)) * 1.25 + (texture2D(uNoise, vUv * 1.3).x - .5) * .25);
      s = mix(s, s * vec3(.66, .50, .32), vig * .6);
      gl_FragColor = vec4(s, 1.); }`, depthWrite: false, depthTest: false });
postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post));
function draw() {
  const dpr = renderer.getPixelRatio(), w = Math.round(innerWidth * dpr), h = Math.round(innerHeight * dpr);
  if (RT.width !== w || RT.height !== h) RT.setSize(w, h);
  post.uniforms.uRes.value.set(w, h); post.uniforms.uDpr.value = dpr; post.uniforms.uZoom.value = view.zoom; post.uniforms.uView.value.set(view.x, view.z); post.uniforms.uSpan.value = cam.far - cam.near;
  renderer.setRenderTarget(RT); renderer.render(scene, cam); renderer.setRenderTarget(null); renderer.render(postScene, postCam);
}

/* ================= loop ================= */''')
R("renderer.setSize(innerWidth, innerHeight, false); renderer.render(scene, cam); placeTags();", "renderer.setSize(innerWidth, innerHeight, false); draw(); placeTags();")
open(dst,'w').write(s)
