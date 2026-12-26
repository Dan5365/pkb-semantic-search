// Звёздное небо заметок: рисует и крутит карту, о содержимом заметок знает только подписи.
// Чёрную дыру и туманность рисует WebGL на нижнем холсте, звёзды, лучи и подписи — 2D на верхнем.

const TINTS = ['#cfe3ff', '#fff1d2', '#ffd3a6', '#ffc3bf', '#d9d3ff', '#c3efe8'];
const SPARK = '236,242,255';

const RS = .115; // радиус горизонта в единицах карты, тень дыры в 2,6 раза больше

const VERTEX = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const NOISE = `precision highp float;
float hash(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float v=0.,a=.5;for(int i=0;i<6;i++){v+=a*noise(p);p=p*2.03+7.1;a*=.5;}return v;}
`;
// Туманность и полосы диска тяжёлые, поэтому считаются один раз в текстуры
const NEBULA = NOISE + `uniform vec2 size;
void main(){
float lon=gl_FragCoord.x/size.x*6.28318,lat=(gl_FragCoord.y/size.y-.5)*3.14159;
vec3 d=vec3(cos(lat)*cos(lon),sin(lat),cos(lat)*sin(lon));
float h=dot(d,vec3(.25,.86,.45)),warp=fbm(d*2.2+3.),cloud=fbm(d*3.4+warp*1.9),lane=fbm(d*6.+vec3(9.,warp*2.,1.));
float band=exp(-pow((h+(warp-.5)*.5)*2.3,2.)),glow=band*smoothstep(.32,.8,cloud),dark=smoothstep(.42,.66,lane)*band;
vec3 c=vec3(.014,.017,.026)+vec3(.03,.055,.085)*smoothstep(.35,.85,fbm(d*1.7+20.));
vec3 mist=mix(vec3(.2,.27,.36),vec3(.62,.36,.24),smoothstep(.35,.65,fbm(d*2.6+40.)));
c+=mist*glow*.6*(1.-dark*.9);
c+=vec3(.55,.34,.2)*pow(band,3.)*smoothstep(.45,.85,fbm(d*9.+warp*3.))*.16;
gl_FragColor=vec4(sqrt(c),1.);}`;
const STREAKS = NOISE + `uniform vec2 size;
void main(){vec2 u=gl_FragCoord.xy/size;float a=u.x*6.28318;vec3 ring=vec3(cos(a),sin(a),0.);
float fine=fbm(ring*1.6+vec3(0.,0.,u.y*34.)),wide=fbm(ring*2.4+vec3(5.,3.,u.y*9.)),clump=fbm(ring*5.+vec3(1.,7.,u.y*14.));
gl_FragColor=vec4(fine,wide,clump,1.);}`;
// Луч огибает чёрную дыру по приближённой геодезической Шварцшильда и собирает свет диска
const HOLE = `precision highp float;
uniform sampler2D nebula,streaks;uniform vec2 centre;uniform vec3 eye;uniform float yaw,pitch,focus,time,dim,grain;
vec3 world(vec3 v){float cy=cos(yaw),sy=sin(yaw),cp=cos(pitch),sp=sin(pitch),z=-v.y*sp+v.z*cp;return vec3(v.x*cy+z*sy,v.y*cp+v.z*sp,-v.x*sy+z*cy);}
vec3 sky(vec3 d){vec3 c=texture2D(nebula,vec2(atan(d.z,d.x)/6.28318,asin(clamp(d.y,-1.,1.))/3.14159+.5)).rgb;return c*c;}
vec4 disk(vec3 p,vec3 d){
float r=length(p);if(r<2.7||r>10.)return vec4(0.);
float a=atan(p.z,p.x)/6.28318,w=.55*pow(r,-1.5),t=time*.12,f1=fract(t),f2=fract(t+.5),y=(r-2.7)/7.3;
vec3 n=mix(texture2D(streaks,vec2(a+w*(f2-.5)*8.,y)).rgb,texture2D(streaks,vec2(a+w*(f1-.5)*8.,y)).rgb,1.-abs(f1*2.-1.));
float edge=smoothstep(2.7,3.25,r)*smoothstep(10.,5.2,r),body=smoothstep(.22,.75,n.r)*(.55+n.g)+n.b*.22;
float heat=pow(3.1/r,1.7);vec3 tint=mix(vec3(.62,.21,.07),vec3(1.,.56,.25),smoothstep(.1,.42,heat));tint=mix(tint,vec3(1.,.9,.76),smoothstep(.4,.95,heat));
float speed=dot(normalize(vec3(-p.z,0.,p.x)),-d);float shift=1.+.55*speed*pow(3./r,.5);
return vec4(tint*body*(.35+heat*2.7)*shift*shift,clamp(body*1.25,0.,.96))*edge;}
void main(){
vec3 d=normalize(world(vec3((gl_FragCoord.x-centre.x)/focus,(centre.y-gl_FragCoord.y)/focus,1.))),o=d,p=eye;
float along=-dot(p,d),b=length(p+d*along);vec3 light=vec3(0.);float pass=1.,gone=0.,hits=0.;
if(b<13.&&along>0.){
p+=d*max(0.,along-sqrt(169.-b*b));vec3 L=cross(p,d);float h2=dot(L,L);
for(int i=0;i<84;i++){
float r=length(p);if(r<1.02){gone=1.;break;}if(r>13.6)break;
float s=clamp(r*.13,.045,1.1);vec3 q=p;d+=-1.5*h2*p/pow(r,5.)*s;p+=d*s;
if(q.y*p.y<0.&&hits<2.){hits+=1.;vec3 x=mix(q,p,q.y/(q.y-p.y));vec4 c=disk(x,normalize(d));light+=pass*c.rgb;pass*=1.-c.a;if(pass<.03)break;}
light+=pass*vec3(1.,.5,.2)*.0035*s*exp(-abs(p.y)*1.6)*smoothstep(12.,4.,r);
}
light+=pass*vec3(1.,.8,.55)*exp(-abs(b-2.64)*17.)*.9;
d=normalize(mix(o,normalize(d),smoothstep(13.,8.,b)));}
vec3 c=light*dim+(gone>.5?vec3(0.):sky(d)*pass*mix(.75,1.,dim));
c+=vec3(1.,.48,.2)*exp(-b*.33)*.055*dim*(1.-gone);
c=1.-exp(-c*1.35);c=sqrt(c);c=c*c*(1.08-.08*c);
gl_FragColor=vec4(c+(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)*.014*grain,1.);}`;

// Рисует фон. Качество само снижается, если компьютер не успевает
function createBackdrop(canvas) {
  const gl = canvas.getContext('webgl', {alpha: false, antialias: false, powerPreference: 'low-power'});
  if (!gl || gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT).precision < 20) return null;
  const build = source => {
    const program = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, source]]) { const shader = gl.createShader(type); gl.shaderSource(shader, text); gl.compileShader(shader); gl.attachShader(program, shader); }
    gl.bindAttribLocation(program, 0, 'p'); gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error('shader');
    return {program, at: name => gl.getUniformLocation(program, name)};
  };
  let hole;
  try {
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const bake = (unit, source, w, h) => {
      const {program, at} = build(source), texture = gl.createTexture(), target = gl.createFramebuffer();
      gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
      gl.useProgram(program); gl.uniform2f(at('size'), w, h); gl.viewport(0, 0, w, h); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    };
    bake(0, NEBULA, 1024, 512); bake(1, STREAKS, 512, 256); hole = build(HOLE);
  } catch { return null; }
  gl.useProgram(hole.program); gl.uniform1i(hole.at('nebula'), 0); gl.uniform1i(hole.at('streaks'), 1);
  const u = Object.fromEntries(['centre', 'eye', 'yaw', 'pitch', 'focus', 'time', 'dim', 'grain'].map(n => [n, hole.at(n)]));
  let quality = .7, last = 0, slow = 0; gl.enable(gl.SCISSOR_TEST);
  return (now, W, H, cam, eye, panes, dim) => {
    if (last && now - last < 200) { slow = slow * .95 + (now - last) * .05; if (slow > 30 && quality > .35) { quality -= .1; slow = 16; } }
    last = now;
    const w = Math.ceil(W * quality), h = Math.ceil(H * quality);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    gl.viewport(0, 0, w, h); gl.uniform3f(u.eye, ...eye.map(v => v / RS)); gl.uniform1f(u.yaw, cam.yaw); gl.uniform1f(u.pitch, cam.pitch); gl.uniform1f(u.time, cam.time); gl.uniform1f(u.dim, dim); gl.uniform1f(u.grain, 1);
    for (const p of panes) {
      const x = Math.floor(p.clip.x * quality), y = Math.floor((H - p.clip.y - p.clip.h) * quality);
      gl.scissor(x, y, Math.ceil(p.clip.w * quality) + 1, Math.ceil(p.clip.h * quality) + 1);
      gl.uniform2f(u.centre, p.cx * quality, (H - p.cy) * quality); gl.uniform1f(u.focus, p.scale * quality); gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
  };
}

function rgb(hex) { return [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16)).join(','); }

// Мягкая звезда с лучами дифракции, как на снимке в телескоп
function sprite(color, spikes) {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const x = c.getContext('2d'), r = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, `rgba(${color},1)`); r.addColorStop(.07, `rgba(${color},.6)`); r.addColorStop(.22, `rgba(${color},.16)`); r.addColorStop(.55, `rgba(${color},.035)`); r.addColorStop(1, `rgba(${color},0)`);
  x.fillStyle = r; x.fillRect(0, 0, 256, 256);
  if (spikes) for (const [a, l, w] of [[0, 126, 2.6], [Math.PI / 2, 126, 2.6], [Math.PI / 4, 52, 1.6], [-Math.PI / 4, 52, 1.6]]) {
    x.save(); x.translate(128, 128); x.rotate(a);
    const g = x.createLinearGradient(-l, 0, l, 0); g.addColorStop(0, `rgba(${color},0)`); g.addColorStop(.5, 'rgba(255,255,255,.95)'); g.addColorStop(1, `rgba(${color},0)`);
    x.fillStyle = g; x.beginPath(); x.moveTo(-l, 0); x.lineTo(0, -w); x.lineTo(l, 0); x.lineTo(0, w); x.fill(); x.restore();
  }
  return c;
}

export function createSky({canvas, backdrop, onPick, onGroup, onHover}) {
  const g = canvas.getContext('2d'), paintBackdrop = createBackdrop(backdrop);
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const plain = TINTS.map(t => sprite(rgb(t), false)), bright = new Map();
  let stars = new Map(), edges = [], names = {}, views = [], W = 0, H = 0, D = 1, raf = 0, drag = null, painted = '', dimmed = 1;
  let open = '', hover = '', hoverGroup = null, focusGroup = null, reveal = 1, birth = 0, spots = [];
  let area = {left: 0, right: 0, top: 60, ground: 200, narrow: false};
  const cam = {yaw: 1.9, pitch: .6, dist: 5, t: [0, 0, 0], time: 0}, goal = {yaw: 1.9, pitch: .13, dist: 2.9, t: [0, 0, 0]};

  // Далёкая пыль нужна только для глубины, заметок она не означает
  let seed = 7; const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const dust = Array.from({length: 1800}, (_, i) => {
    const a = random() * 6.283, h = i > 900 ? (random() + random() + random() - 1.5) * .42 : random() * 2 - 1, r = Math.sqrt(Math.max(0, 1 - h * h)), z = r * Math.sin(a);
    return {v: [r * Math.cos(a), h * .8 - z * .6, h * .6 + z * .8], s: random() ** 5 * 1.5 + .55, a: random() * .55 + .12};
  });

  // Пыль, которая медленно кружит вокруг дыры
  const orbit = Array.from({length: 1100}, () => { const r = .75 + random() ** 1.6 * 2.1; return {a: random() * 6.283, r, h: (random() + random() - 1) * .07 * r * r, s: random() ** 4 * 2 + .6, o: random() * .5 + .12, c: ['#ffd9b0', '#f0a06a', '#c9d3dd', '#a9794f'][random() * 4 | 0]}; });

  let cy, sy, cp, sp;
  const turn = v => { const x = v[0] * cy - v[2] * sy, z = v[0] * sy + v[2] * cy; return [x, v[1] * cp - z * sp, v[1] * sp + z * cp]; };

  // Звёзды созвездия соединяет кратчайшее дерево
  function link() {
    edges = []; const groups = {};
    for (const s of stars.values()) (groups[s.group] ||= []).push(s);
    for (const list of Object.values(groups)) {
      const inside = [list[0]], outside = list.slice(1);
      while (outside.length) {
        let best = null;
        for (const a of inside) outside.forEach((b, i) => { const d = Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]); if (!best || d < best.d) best = {d, a, b, i}; });
        edges.push([best.a, best.b]); inside.push(best.b); outside.splice(best.i, 1);
      }
    }
  }

  function viewBox(i, n) {
    const floor = H - area.ground, width = W - area.right;
    if (area.narrow) { const h = (floor - area.top) / n; return {x: 0, y: area.top + h * i, w: W, h, floor: area.top + h * (i + 1)}; }
    const w = (width - area.left) / n;
    return {x: area.left + w * i, y: area.top, w, h: floor - area.top, floor};
  }

  function frame(now) {
    raf = requestAnimationFrame(frame);
    if (!W || !H) return;
    const still = motion.matches, ease = still ? 1 : drag ? .5 : .07;
    if (!still && !views.length && !open && !drag && focusGroup === null) goal.yaw += .0005;
    for (const k of ['yaw', 'pitch', 'dist']) cam[k] += (goal[k] - cam[k]) * ease;
    cam.t = cam.t.map((v, i) => v + (goal.t[i] - v) * (still ? 1 : .07));
    reveal = still ? 1 : Math.min(1, reveal + .014); birth = still ? 1 : Math.min(1, birth + .008);
    cy = Math.cos(cam.yaw); sy = Math.sin(cam.yaw); cp = Math.cos(cam.pitch); sp = Math.sin(cam.pitch);
    if (!still) cam.time = (cam.time + Math.min(50, now - (cam.now || now)) / 1000) % 1000; cam.now = now;
    dimmed += ((views.length ? .5 : 1) - dimmed) * .06;
    const list = views.length ? views : [null], n = list.length, panes = list.map((_, i) => pane(i, n));
    // Положение глаза в координатах карты: дыра всегда в начале координат
    const ex = -cam.dist * sp, ez = -cam.dist * cp, eye = [cam.t[0] + ez * sy, cam.t[1] + ex, cam.t[2] + ez * cy];
    const key = [W, H, still, dimmed.toFixed(2), cam.yaw.toFixed(3), cam.pitch.toFixed(3), cam.dist.toFixed(3), n, area.left, area.right, area.ground].join();
    if (paintBackdrop) { if (!still || key !== painted) { painted = key; paintBackdrop(now, W, H, cam, eye, panes, dimmed); } }
    g.setTransform(D, 0, 0, D, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, W, H);
    spots = [];
    list.forEach((v, i) => { dustIn(panes[i]); scene(v, viewBox(i, n), panes[i], n, now); });
    g.globalAlpha = 1;
  }

  // Часть экрана одного неба: центр, масштаб и границы
  function pane(i, n) {
    const b = viewBox(i, n), clip = n === 1 ? {x: 0, y: 0, w: W, h: H} : area.narrow ? {x: 0, y: i ? b.y : 0, w: W, h: i === n - 1 ? H - b.y : b.h + (i ? 0 : b.y)} : {x: b.x, y: 0, w: b.w, h: H};
    const pane = {cx: b.x + b.w / 2, cy: b.y + b.h * .5, scale: Math.min(b.w, b.h * 1.35) * (n > 1 ? 1.1 : 1), clip};
    const v = turn(cam.t.map(x => -x)), z = v[2] + cam.dist;
    if (z > .3) Object.assign(pane, {hx: pane.cx + v[0] / z * pane.scale, hy: pane.cy + v[1] / z * pane.scale, shadow: RS * 2.6 / z * pane.scale, hz: z});
    else Object.assign(pane, {hx: pane.cx, hy: pane.cy, shadow: 0, hz: 0});
    return pane;
  }

  function dustIn(p) {
    const {clip} = p, focus = p.scale; g.save(); g.beginPath(); g.rect(clip.x, clip.y, clip.w, clip.h); g.clip();
    if (!paintBackdrop) { // без WebGL — простая дыра с кольцом
      g.globalAlpha = 1; g.strokeStyle = '#e8935a'; g.lineWidth = p.shadow * .16; g.beginPath(); g.ellipse(p.hx, p.hy, p.shadow * 2.4, p.shadow * .4, 0, 0, 7); g.stroke();
      g.fillStyle = '#000'; g.beginPath(); g.arc(p.hx, p.hy, p.shadow, 0, 7); g.fill(); g.beginPath(); g.arc(p.hx, p.hy, p.shadow * 1.1, 0, 7); g.stroke();
    }
    const seen = (x, y, far) => x > clip.x && x < clip.x + clip.w && y > clip.y && y < clip.y + clip.h && !(far && Math.hypot(x - p.hx, y - p.hy) < p.shadow * 1.35);
    g.fillStyle = '#e9edf2';
    for (const d of dust) { const v = turn(d.v); if (v[2] < .1) continue; const x = p.cx + v[0] / v[2] * focus, y = p.cy + v[1] / v[2] * focus; if (!seen(x, y, true)) continue; g.globalAlpha = d.a; g.fillRect(x, y, d.s, d.s); }
    for (const d of orbit) {
      const a = d.a + cam.time * .05 / d.r ** 1.5, v = turn([Math.cos(a) * d.r - cam.t[0], d.h - cam.t[1], Math.sin(a) * d.r - cam.t[2]]), z = v[2] + cam.dist; if (z < .25) continue;
      const x = p.cx + v[0] / z * focus, y = p.cy + v[1] / z * focus; if (!seen(x, y, z > p.hz)) continue;
      const s = Math.min(3, d.s * 2.6 / z); g.globalAlpha = d.o * (.4 + dimmed * .6); g.fillStyle = d.c; g.fillRect(x, y, s, s);
    }
    g.restore();
  }

  function scene(view, box, {cx, cy: my, scale, hx, hy, shadow, clip}, n, now) {
    const ranks = new Map(view ? view.hits.map(h => [h.id, h.rank]) : []), count = ranks.size;
    const at = new Map();
    g.save();
    if (n > 1) { g.beginPath(); g.rect(clip.x, clip.y, clip.w, clip.h); g.clip(); }
    let order = 0;
    for (const s of stars.values()) {
      const v = turn([s.p[0] - cam.t[0], s.p[1] - cam.t[1], s.p[2] - cam.t[2]]), z = v[2] + cam.dist, rank = ranks.get(s.id);
      const lit = rank && reveal * (count + 3) > rank + 1 ? 1 : 0, name = view?.key || '';
      if (name) s.glow[name] = (s.glow[name] || 0) + (lit - (s.glow[name] || 0)) * (motion.matches ? 1 : .1);
      s.born = Math.min(1, s.born + .03);
      const shown = s.born * Math.max(0, Math.min(1, birth * (stars.size + 40) / 20 - order++ / 20));
      if (z > .2) at.set(s.id, {x: cx + v[0] / z * scale, y: my + v[1] / z * scale, z, s, shown, lit: name ? s.glow[name] : 0});
    }
    const marked = open ? stars.get(open)?.group : focusGroup ?? (hover ? stars.get(hover)?.group : hoverGroup);
    g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
    for (const [a, b] of edges) {
      const p = at.get(a.id), q = at.get(b.id); if (!p || !q) continue;
      const strong = a.group === marked, gap = 9, l = Math.hypot(q.x - p.x, q.y - p.y); if (l < gap * 2.4) continue;
      const dx = (q.x - p.x) / l * gap, dy = (q.y - p.y) / l * gap;
      g.strokeStyle = TINTS[a.group % TINTS.length]; g.lineWidth = strong ? 1.6 : 1; g.globalAlpha = (strong ? .9 : view ? .1 : .34) * Math.min(1, 2.4 / p.z) * Math.min(p.shown, q.shown);
      g.beginPath(); g.moveTo(p.x + dx, p.y + dy); g.lineTo(q.x - dx, q.y - dy); g.stroke();
    }
    // Свет вырывается от края дыры к найденным звёздам, чем выше место, тем ярче луч
    if (view) for (const h of view.hits) {
      const p = at.get(h.id); if (!p) continue;
      const part = Math.max(0, Math.min(1, reveal * (count + 3) - h.rank + .2)); if (!part) continue;
      const vx = p.x - hx, vy = p.y - hy, far = Math.hypot(vx, vy) || 1, from = {x: hx + (vx * .75 + vy * .66) / far * shadow, y: hy + (vy * .75 - vx * .66) / far * shadow};
      const e = 1 - (1 - part) ** 3, mx = (from.x + p.x) / 2 + vy * .2, mY = (from.y + p.y) / 2 - vx * .2;
      const ax = from.x + (mx - from.x) * e, ay = from.y + (mY - from.y) * e, bx = mx + (p.x - mx) * e, by = mY + (p.y - mY) * e, tx = ax + (bx - ax) * e, ty = ay + (by - ay) * e;
      const top = 1 - (h.rank - 1) / Math.max(count, 1), hot = h.id === hover || h.id === open, ray = g.createLinearGradient(from.x, from.y, tx, ty);
      ray.addColorStop(0, `rgba(${rgb(view.color)},${.1 + top * .12})`); ray.addColorStop(1, `rgba(${rgb(view.color)},${hot ? 1 : .3 + top * .6})`);
      g.globalAlpha = 1; g.strokeStyle = ray; g.lineWidth = hot ? 3 : .8 + top * 1.9; g.beginPath(); g.moveTo(from.x, from.y); g.quadraticCurveTo(ax, ay, tx, ty); g.stroke();
    }
    if (view && !bright.has(view.color)) bright.set(view.color, sprite(rgb(view.color), true));
    if (!bright.has('')) bright.set('', sprite(SPARK, true));
    for (const {x, y, z, s, shown, lit} of [...at.values()].sort((a, b) => b.z - a.z)) {
      const near = Math.min(2.2, 2.6 / z), twinkle = motion.matches ? 1 : .86 + .14 * Math.sin(now / 650 + s.phase), hot = s.id === open || s.id === hover;
      const quiet = view ? .42 : marked != null && s.group !== marked ? .55 : 1;
      const r = 13 * s.size * near * twinkle * (hot ? 1.5 : 1);
      g.globalAlpha = Math.min(1, quiet * shown); g.drawImage(plain[s.group % TINTS.length], x - r, y - r, r * 2, r * 2);
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, Math.max(.8, 1.25 * s.size * near), 0, 7); g.fill();
      const flare = Math.max(lit, hot ? .55 : 0);
      if (flare > .02) {
        const top = ranks.has(s.id) ? 1 - (ranks.get(s.id) - 1) / Math.max(count, 1) : .3, R = (34 + top * 46) * Math.min(1.5, near) * (n > 1 ? .72 : 1) * twinkle * flare;
        g.globalAlpha = flare; g.drawImage(bright.get(lit > .02 && view ? view.color : ''), x - R, y - R, R * 2, R * 2);
      }
      if (y < H - area.ground + 14) spots.push({x, y, id: s.id});
    }
    labels(view, at, box, n, marked, ranks);
    g.restore();
  }

  function labels(view, at, box, n, marked, ranks) {
    g.globalCompositeOperation = 'source-over'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    const used = [], put = (text, x, y, font, color, side, target, alpha = 1) => {
      g.font = font; const w = g.measureText(text).width;
      for (const [px, py] of side ? [[x + side, y], [x - side - w, y], [x - w / 2, y + side + 8], [x - w / 2, y - side - 8]] : [[x - w / 2, y]]) {
        if (px < box.x + 8 || px + w > box.x + box.w - 8 || py < box.y - 6 || py > box.floor - 14 || used.some(u => px < u[2] + 8 && px + w > u[0] - 8 && py - 12 < u[3] && py + 12 > u[1])) continue;
        used.push([px, py - 12, px + w, py + 12]);
        g.globalAlpha = alpha * .62; g.lineWidth = 5; g.strokeStyle = '#07080c'; g.strokeText(text, px, py); g.globalAlpha = alpha; g.fillStyle = color; g.fillText(text, px, py);
        if (target) spots.push({...target, box: [px - 4, py - 14, px + w + 4, py + 14]});
        return true;
      }
      return false;
    };
    const cut = (t, l) => t.length > l ? t.slice(0, l).replace(/[\s,.:;—]+\S*$/, '') + '…' : t;
    const hot = hover && at.get(hover);
    if (hot) put((ranks.has(hover) ? ranks.get(hover) + '  ' : '') + cut(hot.s.label, n > 1 ? 30 : 58), hot.x, hot.y, '500 16px "Commissioner Variable",sans-serif', '#fff', 20, {id: hover});
    if (view) for (const h of view.hits) {
      const p = at.get(h.id); if (!p || p.lit < .5 || h.id === hover) continue;
      const full = h.rank <= 3 && !(n > 1 && area.narrow);
      if (!full || !put(`${h.rank}  ${cut(p.s.label, n > 1 ? 22 : 34)}`, p.x, p.y, '500 15px "Commissioner Variable",sans-serif', '#fff', 20, {id: h.id})) put(String(h.rank), p.x, p.y, '21px Forum,serif', '#fff', 16, {id: h.id});
    }
    if (view && !open) return;
    const groups = {};
    for (const p of at.values()) { const c = groups[p.s.group] ||= {x: 0, y: -1e9, z: 0, n: 0, a: 1}; c.x += p.x; c.y = Math.max(c.y, p.y); c.z += p.z; c.n++; c.a = Math.min(c.a, p.shown); }
    Object.entries(groups).map(([k, c]) => [+k, c.x / c.n, c.y, c.z / c.n, c.a, c.n]).sort((a, b) => (b[0] === marked) - (a[0] === marked) || a[3] - b[3]).forEach(([k, x, y, z, a, size]) => {
      if (size < 2 || !names[k] || view && k !== marked) return;
      const near = Math.max(0, Math.min(1, (3.4 - z) / 1.6));
      put(names[k], x, y + 24, `${Math.round((area.narrow ? 17 : 20) + near * 5)}px Forum,serif`, k === marked ? '#fff' : TINTS[k % TINTS.length], 0, {group: k}, a * (k === marked ? 1 : .7 + near * .3));
    });
  }

  function resize() {
    W = canvas.clientWidth; H = canvas.clientHeight; D = Math.min(2, devicePixelRatio || 1);
    canvas.width = Math.round(W * D); canvas.height = Math.round(H * D); painted = '';
  }
  const watcher = new ResizeObserver(resize); watcher.observe(canvas); resize();

  const pointers = new Map();
  function pick(x, y) {
    for (const s of spots) if (s.box && x > s.box[0] && x < s.box[2] && y > s.box[1] && y < s.box[3]) return s;
    let best = null, d = 24;
    for (const s of spots) if (!s.box) { const l = Math.hypot(s.x - x, s.y - y); if (l < d) { d = l; best = s; } }
    return best;
  }
  const place = e => { const b = canvas.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
  const zoom = k => { goal.dist = Math.max(.7, Math.min(5, goal.dist * k)); };
  const events = {
    pointerdown(e) { canvas.setPointerCapture(e.pointerId); pointers.set(e.pointerId, place(e)); drag = {far: pointers.size > 1 ? 99 : 0, gap: 0}; },
    pointermove(e) {
      const [x, y] = place(e), old = pointers.get(e.pointerId);
      if (!old) {
        if (e.pointerType !== 'mouse') return;
        const s = pick(x, y), id = s?.id || ''; hoverGroup = s?.group ?? null; canvas.style.cursor = s ? 'pointer' : 'grab';
        if (id !== hover) { hover = id; onHover?.(id); }
        return;
      }
      const dx = x - old[0], dy = y - old[1]; pointers.set(e.pointerId, [x, y]); drag.far += Math.abs(dx) + Math.abs(dy);
      if (pointers.size > 1) { const [a, b] = [...pointers.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (drag.gap && d) zoom(drag.gap / d); drag.gap = d; return; }
      if (drag.far > 5) { canvas.style.cursor = 'grabbing'; hover = ''; goal.yaw -= dx * .0045; goal.pitch = Math.max(-1.3, Math.min(1.3, goal.pitch + dy * .0045)); }
    },
    pointerup(e) {
      pointers.delete(e.pointerId);
      if (drag && drag.far <= 5) { const s = pick(...place(e)); if (s?.group != null) onGroup?.(s.group); else onPick?.(s?.id || ''); }
      if (!pointers.size) { drag = null; canvas.style.cursor = 'grab'; }
    },
    pointercancel(e) { pointers.delete(e.pointerId); if (!pointers.size) drag = null; },
    pointerleave() { hover = ''; hoverGroup = null; onHover?.(''); },
  };
  for (const [name, fn] of Object.entries(events)) canvas.addEventListener(name, fn);
  const wheel = e => { e.preventDefault(); zoom(Math.exp(e.deltaY * .0012)); };
  canvas.addEventListener('wheel', wheel, {passive: false});
  for (const font of ['21px Forum', '500 15px "Commissioner Variable"']) document.fonts?.load(font, 'яR').catch(() => {});
  raf = requestAnimationFrame(frame);

  const home = () => { goal.t = [0, 0, 0]; goal.dist = area.narrow ? 3.4 : 2.9; };
  function fit(ids) {
    const list = ids.map(i => stars.get(i)?.p).filter(Boolean); if (!list.length) return home();
    goal.t = [0, 1, 2].map(j => list.reduce((s, p) => s + p[j], 0) / list.length * .8);
    goal.dist = 1.5 + Math.max(.35, ...list.map(p => Math.hypot(p[0] - goal.t[0], p[1] - goal.t[1], p[2] - goal.t[2]))) * 1.1;
  }
  return {
    // stars: [{id, p: [x, y, z], group, label}]; прежние звёзды сохраняют свечение, новые загораются
    setStars(list, groupNames) {
      const old = stars; names = groupNames;
      stars = new Map(list.map((s, i) => { const was = old.get(s.id); return [s.id, {...s, size: .85 + (i * 37 % 11) / 22, phase: i * 2.4, glow: was?.glow || {}, born: was || !old.size ? 1 : 0}]; }));
      if (!old.size) birth = 0;
      link();
    },
    // views: [{key, color, hits: [{id, rank}]}] — одно небо или несколько рядом
    setViews(next) { views = next; reveal = 0; for (const s of stars.values()) s.glow = {}; },
    setArea(next) { area = {...area, ...next}; painted = ''; },
    setOpen(id) { open = id; }, setHover(id) { hover = id; }, setGroup(k) { focusGroup = k; },
    fly(id) { const s = stars.get(id); if (s) { goal.t = [...s.p]; goal.dist = area.narrow ? 1.9 : 1.6; } },
    fit, home, zoom,
    viewBox,
    destroy() { cancelAnimationFrame(raf); watcher.disconnect(); for (const [name, fn] of Object.entries(events)) canvas.removeEventListener(name, fn); canvas.removeEventListener('wheel', wheel); },
  };
}
