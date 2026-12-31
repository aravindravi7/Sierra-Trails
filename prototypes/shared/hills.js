// A WebGL2 model of the real hills around the villa: 16 km across, one height sample
// every 50 m, drawn as contours with a sea of cloud at whatever level you choose.

const SIZE = 321; // height samples per side in media/hills.webp
const HALF_METRES = 8000;
const STRETCH = 1.75; // heights are exaggerated a little, as on any relief model
const PIVOT = 860; // metres above the sea that the camera turns around

const VERTEX = `#version 300 es
precision highp float;
uniform highp sampler2D hills;
uniform mat4 camera;
uniform float cloud, drift;
uniform int stride;
uniform bool wall;
out float land, metres;
out vec2 at;
out vec3 normal;
const ivec2 CORNER[6] = ivec2[](ivec2(0,0), ivec2(0,1), ivec2(1,0), ivec2(1,0), ivec2(0,1), ivec2(1,1));

float height(ivec2 p) {
  vec2 c = texelFetch(hills, clamp(p, ivec2(0), ivec2(${SIZE - 1})), 0).rg * 255.0;
  return (c.r * 256.0 + c.g) * 0.25;
}
void main() {
  int cells = ${SIZE - 1} / stride;
  ivec2 p;
  float low = 0.0;
  if (wall) {
    int cell = gl_VertexID / 6;
    ivec2 corner = CORNER[gl_VertexID % 6];
    int along = (cell % cells + corner.x) * stride;
    int side = cell / cells;
    p = side == 0 ? ivec2(along, ${SIZE - 1}) : side == 1 ? ivec2(${SIZE - 1}, along) : side == 2 ? ivec2(along, 0) : ivec2(0, along);
    low = float(corner.y);
  } else {
    p = ivec2(gl_VertexID % (cells + 1), gl_VertexID / (cells + 1)) * stride;
  }
  land = height(p);
  at = vec2(p) / ${(SIZE - 1).toFixed(1)};
  float swell = sin(at.x * 21.0 + drift) * sin(at.y * 17.0 - drift * 0.7) * 9.0 + sin(at.x * 57.0 - drift) * sin(at.y * 49.0 + drift) * 4.0;
  metres = mix(max(land, cloud + swell), -120.0, low);
  float e = float(stride) * 50.0 * 2.0;
  normal = normalize(vec3(height(p - ivec2(stride, 0)) - height(p + ivec2(stride, 0)), e / ${STRETCH}, height(p - ivec2(0, stride)) - height(p + ivec2(0, stride))));
  gl_Position = camera * vec4(at.x * 2.0 - 1.0, (metres - ${PIVOT.toFixed(1)}) * ${(STRETCH / HALF_METRES).toFixed(8)}, at.y * 2.0 - 1.0, 1.0);
}`;

const FRAGMENT = `#version 300 es
precision highp float;
uniform float cloud, drift;
uniform bool wall;
in float land, metres;
in vec2 at;
in vec3 normal;
out vec4 colour;

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float billow(vec2 p) { return noise(p) * 0.55 + noise(p * 2.3 + 7.0) * 0.3 + noise(p * 5.1 + 3.0) * 0.15; }

vec3 ground(float m) {
  vec3 c = mix(vec3(0.035, 0.27, 0.19), vec3(0.09, 0.43, 0.27), smoothstep(100.0, 700.0, m));
  c = mix(c, vec3(0.36, 0.62, 0.30), smoothstep(700.0, 1000.0, m));
  c = mix(c, vec3(0.73, 0.79, 0.44), smoothstep(1000.0, 1230.0, m));
  return mix(c, vec3(0.97, 0.93, 0.74), smoothstep(1230.0, 1460.0, m));
}
float contour(float m, float every, float width) {
  float a = m / every, w = fwidth(a);
  float line = 1.0 - smoothstep(width - 0.6, width + 0.6, abs(fract(a - 0.5) - 0.5) / w);
  return line * (1.0 - smoothstep(0.25, 0.6, w));
}
void main() {
  if (wall) {
    vec3 rock = mix(vec3(0.03, 0.17, 0.12), vec3(0.07, 0.29, 0.20), smoothstep(0.0, 1400.0, metres));
    rock = mix(rock, vec3(0.45, 0.68, 0.50), contour(metres, 200.0, 0.8) * 0.5);
    vec3 mist = mix(vec3(0.66, 0.82, 0.90), vec3(0.93, 0.97, 0.99), smoothstep(0.0, 380.0, metres - land));
    colour = vec4(mix(rock, mist, step(land + 1.0, metres)), 1.0);
    return;
  }
  float sun = dot(normalize(normal), normalize(vec3(-0.55, 0.62, -0.5)));
  vec3 c = ground(land) * (0.42 + 0.86 * max(sun, 0.0));
  c = mix(c, vec3(0.02, 0.14, 0.10), max(contour(land, 40.0, 0.5) * 0.3, contour(land, 200.0, 1.0) * 0.55));

  float puff = billow(at * 22.0 + drift * 0.12);
  float cover = smoothstep(-14.0, 46.0, cloud + (puff - 0.5) * 60.0 - land);
  float lit = billow(at * 22.0 + drift * 0.12 + vec2(0.16, 0.14)) - puff;
  vec3 sea = mix(vec3(0.80, 0.90, 0.95), vec3(0.99), clamp(0.5 + puff * 0.55 + lit * 2.4, 0.0, 1.0));
  colour = vec4(mix(c, sea, cover), 1.0);
}`;

async function program(gl) {
  const id = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(id, shader);
  }
  gl.linkProgram(id);
  // Where the browser can compile in the background, let the page stay responsive meanwhile.
  const background = gl.getExtension('KHR_parallel_shader_compile');
  while (background && !gl.getProgramParameter(id, background.COMPLETION_STATUS_KHR)) {
    await new Promise((resume) => setTimeout(resume, 16));
  }
  if (!gl.getProgramParameter(id, gl.LINK_STATUS)) throw new Error('This device could not draw the hills');
  return id;
}

/** Two triangles per cell that share their corners, so each height is worked out once. */
function triangles(cells) {
  const index = new Uint32Array(cells * cells * 6);
  let i = 0;
  for (let row = 0; row < cells; row++) {
    for (let column = 0; column < cells; column++) {
      const near = row * (cells + 1) + column;
      const far = near + cells + 1;
      for (const corner of [near, far, near + 1, near + 1, far, far + 1]) index[i++] = corner;
    }
  }
  return index;
}

/** Column-major matrix for a camera that orbits the middle of the model. */
function cameraMatrix({ turn, tilt, distance, shift }, aspect) {
  const lens = 1 / Math.tan(0.26);
  const near = 0.5;
  const far = 20;
  const [ct, st, cp, sp] = [Math.cos(turn), Math.sin(turn), Math.cos(tilt), Math.sin(tilt)];
  // World to eye: turn about the vertical, tilt towards the viewer, then step back.
  const x = [ct, 0, st, 0];
  const y = [st * sp, cp, -ct * sp, 0];
  const z = [-st * cp, sp, ct * cp, -distance];
  const depth = (far + near) / (near - far);
  return new Float32Array(
    [0, 1, 2, 3].flatMap((i) => [
      (lens / aspect) * x[i] - shift[0] * z[i],
      lens * y[i] - shift[1] * z[i],
      depth * z[i] + (i === 3 ? (2 * far * near) / (near - far) : 0),
      -z[i],
    ]),
  );
}

/** Where a spot on the model lands on the canvas, as fractions of its width and height. */
function place(matrix, [u, v], metres) {
  const p = [u * 2 - 1, ((metres - PIVOT) * STRETCH) / HALF_METRES, v * 2 - 1, 1];
  const [x, y, , w] = [0, 1, 2, 3].map((row) => p.reduce((sum, value, column) => sum + value * matrix[column * 4 + row], 0));
  return [(x / w + 1) / 2, (1 - y / w) / 2];
}

/**
 * Draws the hills into `canvas`. `view` holds turn, tilt, distance, shift, cloud and drift:
 * change it, then call the returned draw(). `onDraw` receives place() for moving labels.
 */
export async function drawHills(canvas, source, view, onDraw) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, powerPreference: 'low-power' });
  if (!gl) throw new Error('This browser has no WebGL2');
  const file = await (await fetch(source)).blob();
  // Heights are packed into red and green, so the browser must not adjust the colours.
  const image = await createImageBitmap(file, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const id = await program(gl);
  gl.useProgram(id);
  gl.bindVertexArray(gl.createVertexArray());
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, image);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  gl.enable(gl.DEPTH_TEST);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  let meshCells = 0;
  const uniform = Object.fromEntries(['camera', 'cloud', 'drift', 'stride', 'wall'].map((name) => [name, gl.getUniformLocation(id, name)]));

  return function draw() {
    const small = canvas.clientWidth < 760;
    const ratio = Math.min(devicePixelRatio, small ? 2 : 1.75);
    const w = Math.round(canvas.clientWidth * ratio);
    const h = Math.round(canvas.clientHeight * ratio);
    if (canvas.width !== w || canvas.height !== h) Object.assign(canvas, { width: w, height: h });
    const stride = small ? 2 : 1;
    const cells = (SIZE - 1) / stride;
    if (cells !== meshCells) {
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, triangles(cells), gl.STATIC_DRAW);
      meshCells = cells;
    }
    const matrix = cameraMatrix(view, w / h);
    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniformMatrix4fv(uniform.camera, false, matrix);
    gl.uniform1f(uniform.cloud, view.cloud);
    gl.uniform1f(uniform.drift, view.drift);
    gl.uniform1i(uniform.stride, stride);
    gl.uniform1i(uniform.wall, 0);
    gl.drawElements(gl.TRIANGLES, cells * cells * 6, gl.UNSIGNED_INT, 0);
    gl.uniform1i(uniform.wall, 1);
    gl.drawArrays(gl.TRIANGLES, 0, cells * 4 * 6);
    onDraw((spot, metres) => place(matrix, spot, metres));
  };
}
