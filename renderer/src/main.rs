use std::{
    env, fs,
    io::Write,
    path::Path,
    sync::{
        atomic::{AtomicUsize, Ordering},
        Arc,
    },
};
const W: usize = 480;
const H: usize = 270;
const SS: usize = 2;
#[derive(Clone, Copy, Debug, Default)]
struct V {
    x: f64,
    y: f64,
    z: f64,
}
impl V {
    fn new(x: f64, y: f64, z: f64) -> Self {
        Self { x, y, z }
    }
    fn dot(self, b: Self) -> f64 {
        self.x * b.x + self.y * b.y + self.z * b.z
    }
    fn cross(self, b: Self) -> Self {
        Self::new(
            self.y * b.z - self.z * b.y,
            self.z * b.x - self.x * b.z,
            self.x * b.y - self.y * b.x,
        )
    }
    fn len(self) -> f64 {
        self.dot(self).sqrt()
    }
    fn norm(self) -> Self {
        self / self.len().max(1e-12)
    }
}
impl std::ops::Add for V {
    type Output = Self;
    fn add(self, b: Self) -> Self {
        Self::new(self.x + b.x, self.y + b.y, self.z + b.z)
    }
}
impl std::ops::Sub for V {
    type Output = Self;
    fn sub(self, b: Self) -> Self {
        Self::new(self.x - b.x, self.y - b.y, self.z - b.z)
    }
}
impl std::ops::Mul<f64> for V {
    type Output = Self;
    fn mul(self, b: f64) -> Self {
        Self::new(self.x * b, self.y * b, self.z * b)
    }
}
impl std::ops::Div<f64> for V {
    type Output = Self;
    fn div(self, b: f64) -> Self {
        self * (1.0 / b)
    }
}
#[derive(Clone)]
struct Box3 {
    id: u8,
    lo: V,
    hi: V,
}
#[derive(Clone)]
struct Frame {
    name: String,
    eye: V,
    target: V,
    fov: f64,
    roll: f64,
    boxes: Vec<Box3>,
}
fn num(s: Option<&str>) -> Result<f64, String> {
    let x = s
        .ok_or("missing number")?
        .parse::<f64>()
        .map_err(|_| "invalid number")?;
    if !x.is_finite() {
        return Err("non-finite number".into());
    }
    Ok(x)
}
fn vec3<'a>(it: &mut impl Iterator<Item = &'a str>) -> Result<V, String> {
    Ok(V::new(num(it.next())?, num(it.next())?, num(it.next())?))
}
fn parse(s: &str) -> Result<Vec<Frame>, String> {
    let mut frames = vec![];
    let mut cur: Option<Frame> = None;
    for (line_no, line) in s.lines().enumerate() {
        let mut t = line.split('#').next().unwrap().split_whitespace();
        let Some(cmd) = t.next() else { continue };
        let result = (|| -> Result<(), String> {
            match cmd {
                "frame" => {
                    if cur.is_some() {
                        return Err("expected end before frame".into());
                    }
                    let name = t.next().ok_or("missing name")?.to_string();
                    if name == "." || name == ".." || name.contains('/') || name.contains('\\') {
                        return Err("invalid frame name".into());
                    }
                    let eye = vec3(&mut t)?;
                    let target = vec3(&mut t)?;
                    let fov = num(t.next())?;
                    let roll = num(t.next())?;
                    if !(1.0..179.0).contains(&fov) || (eye - target).len() < 1e-8 {
                        return Err("invalid camera".into());
                    }
                    cur = Some(Frame {
                        name,
                        eye,
                        target,
                        fov,
                        roll,
                        boxes: vec![],
                    });
                }
                "box" => {
                    let f = cur.as_mut().ok_or("box outside frame")?;
                    let id = t
                        .next()
                        .ok_or("missing ID")?
                        .parse::<u8>()
                        .map_err(|_| "invalid ID")?;
                    if id == 0 || id == 255 {
                        return Err("ID must be 1..254".into());
                    }
                    let c = vec3(&mut t)?;
                    let size = vec3(&mut t)?;
                    if size.x <= 0. || size.y <= 0. || size.z <= 0. {
                        return Err("box sizes must be positive".into());
                    }
                    if f.boxes.iter().any(|b| b.id == id) {
                        return Err("duplicate box ID".into());
                    }
                    f.boxes.push(Box3 {
                        id,
                        lo: c - size * 0.5,
                        hi: c + size * 0.5,
                    });
                }
                "end" => {
                    frames.push(cur.take().ok_or("end outside frame")?);
                }
                _ => return Err(format!("unknown command {cmd}")),
            }
            if t.next().is_some() {
                return Err("extra fields".into());
            }
            Ok(())
        })();
        result.map_err(|e| format!("line {}: {e}", line_no + 1))?;
    }
    if cur.is_some() {
        return Err("missing end".into());
    }
    let mut names = std::collections::HashSet::new();
    if frames.iter().any(|f| !names.insert(f.name.clone())) {
        return Err("duplicate frame name".into());
    }
    Ok(frames)
}
struct Camera {
    eye: V,
    right: V,
    up: V,
    forward: V,
    focal: f64,
}
impl Camera {
    fn new(f: &Frame) -> Self {
        let forward = (f.target - f.eye).norm();
        let worldup = if forward.y.abs() > 0.999 {
            V::new(0., 0., 1.)
        } else {
            V::new(0., 1., 0.)
        };
        let r = forward.cross(worldup).norm();
        let u = r.cross(forward).norm();
        let a = f.roll.to_radians();
        Self {
            eye: f.eye,
            right: r * a.cos() + u * a.sin(),
            up: u * a.cos() - r * a.sin(),
            forward,
            focal: (H * SS) as f64 * 0.5 / (f.fov.to_radians() * 0.5).tan(),
        }
    }
    fn view(&self, p: V) -> V {
        let q = p - self.eye;
        V::new(q.dot(self.right), q.dot(self.up), q.dot(self.forward))
    }
}
fn hit(p: V, d: V, b: &Box3) -> bool {
    let mut near: f64 = 0.;
    let mut far = f64::INFINITY;
    for (o, v, a, z) in [
        (p.x, d.x, b.lo.x, b.hi.x),
        (p.y, d.y, b.lo.y, b.hi.y),
        (p.z, d.z, b.lo.z, b.hi.z),
    ] {
        if v.abs() < 1e-10 {
            if o < a || o > z {
                return false;
            }
        } else {
            let t0 = (a - o) / v;
            let t1 = (z - o) / v;
            near = near.max(t0.min(t1));
            far = far.min(t0.max(t1));
            if far < near {
                return false;
            }
        }
    }
    far > 0.0001
}
fn shadow(p: V, n: V, boxes: &[Box3], skip: u8, light: V) -> f64 {
    let origin = p + n * 0.0005;
    for b in boxes {
        if b.id != skip && hit(origin, light, b) {
            return 0.;
        }
    }
    1.
}
fn color(p: V, n: V, id: u8, boxes: &[Box3], light: V) -> [f64; 3] {
    let s = shadow(p, n, boxes, id, light);
    let diffuse = n.dot(light).max(0.);
    let shade = 0.57 + 0.40 * diffuse * (0.30 + 0.70 * s) + 0.045 * n.y;
    [244. * shade, 240. * shade, 229. * shade]
}
#[derive(Clone, Copy)]
struct Vert {
    v: V,
    p: V,
}
fn clip(poly: &[Vert]) -> Vec<Vert> {
    let mut out = Vec::with_capacity(5);
    let near = 0.025;
    for i in 0..poly.len() {
        let a = poly[i];
        let b = poly[(i + 1) % poly.len()];
        let ai = a.v.z >= near;
        let bi = b.v.z >= near;
        if ai {
            out.push(a)
        }
        if ai != bi {
            let t = (near - a.v.z) / (b.v.z - a.v.z);
            out.push(Vert {
                v: a.v + (b.v - a.v) * t,
                p: a.p + (b.p - a.p) * t,
            });
        }
    }
    out
}
fn edge(a: (f64, f64), b: (f64, f64), p: (f64, f64)) -> f64 {
    (p.0 - a.0) * (b.1 - a.1) - (p.1 - a.1) * (b.0 - a.0)
}
struct Surface {
    rgb: Vec<[f64; 3]>,
    depth: Vec<f64>,
    ids: Vec<u8>,
}
fn triangle(s: &mut Surface, cam: &Camera, v: [Vert; 3], n: V, id: u8, boxes: &[Box3], light: V) {
    let w = W * SS;
    let h = H * SS;
    let a = v.map(|v| {
        (
            w as f64 * 0.5 + v.v.x * cam.focal / v.v.z,
            h as f64 * 0.5 - v.v.y * cam.focal / v.v.z,
        )
    });
    let area = edge(a[0], a[1], a[2]);
    if area.abs() < 1e-9 {
        return;
    }
    let minx = a
        .iter()
        .map(|p| p.0)
        .fold(f64::INFINITY, f64::min)
        .floor()
        .max(0.) as usize;
    let maxx = a
        .iter()
        .map(|p| p.0)
        .fold(f64::NEG_INFINITY, f64::max)
        .ceil()
        .min(w as f64) as usize;
    let miny = a
        .iter()
        .map(|p| p.1)
        .fold(f64::INFINITY, f64::min)
        .floor()
        .max(0.) as usize;
    let maxy = a
        .iter()
        .map(|p| p.1)
        .fold(f64::NEG_INFINITY, f64::max)
        .ceil()
        .min(h as f64) as usize;
    for y in miny..maxy {
        for x in minx..maxx {
            let p = (x as f64 + 0.5, y as f64 + 0.5);
            let b0 = edge(a[1], a[2], p) / area;
            let b1 = edge(a[2], a[0], p) / area;
            let b2 = 1. - b0 - b1;
            if b0 < -1e-9 || b1 < -1e-9 || b2 < -1e-9 {
                continue;
            }
            let q = [b0 / v[0].v.z, b1 / v[1].v.z, b2 / v[2].v.z];
            let z = 1. / (q[0] + q[1] + q[2]);
            let idx = y * w + x;
            if z >= s.depth[idx] {
                continue;
            }
            let pos = (v[0].p * q[0] + v[1].p * q[1] + v[2].p * q[2]) * z;
            s.depth[idx] = z;
            s.ids[idx] = id;
            s.rgb[idx] = color(pos, n, id, boxes, light);
        }
    }
}
#[link(name = "z")]
extern "C" {
    fn compressBound(n: std::os::raw::c_ulong) -> std::os::raw::c_ulong;
    fn compress2(
        dst: *mut u8,
        len: *mut std::os::raw::c_ulong,
        src: *const u8,
        n: std::os::raw::c_ulong,
        level: std::os::raw::c_int,
    ) -> std::os::raw::c_int;
}
fn crc32(bytes: &[u8]) -> u32 {
    let mut crc = !0u32;
    for &b in bytes {
        crc ^= b as u32;
        for _ in 0..8 {
            crc = (crc >> 1) ^ ((0u32.wrapping_sub(crc & 1)) & 0xedb88320);
        }
    }
    !crc
}
fn chunk(png: &mut Vec<u8>, kind: &[u8; 4], data: &[u8]) {
    png.extend_from_slice(&(data.len() as u32).to_be_bytes());
    let start = png.len();
    png.extend_from_slice(kind);
    png.extend_from_slice(data);
    let crc = crc32(&png[start..]);
    png.extend_from_slice(&crc.to_be_bytes());
}
fn png_write(path: &Path, data: &[u8], gray: bool) -> Result<(), String> {
    let stride = W * if gray { 1 } else { 3 };
    let mut filtered = Vec::with_capacity(data.len() + H);
    for row in data.chunks(stride) {
        filtered.push(0);
        filtered.extend_from_slice(row);
    }
    let mut len = unsafe { compressBound(filtered.len() as _) };
    let mut packed = vec![0; len as usize];
    let status = unsafe {
        compress2(
            packed.as_mut_ptr(),
            &mut len,
            filtered.as_ptr(),
            filtered.len() as _,
            1,
        )
    };
    if status != 0 {
        return Err(format!("zlib error {status}"));
    }
    packed.truncate(len as usize);
    let mut png = b"\x89PNG\r\n\x1a\n".to_vec();
    let mut ihdr = Vec::new();
    ihdr.extend_from_slice(&(W as u32).to_be_bytes());
    ihdr.extend_from_slice(&(H as u32).to_be_bytes());
    ihdr.extend_from_slice(&[8, if gray { 0 } else { 2 }, 0, 0, 0]);
    chunk(&mut png, b"IHDR", &ihdr);
    chunk(&mut png, b"IDAT", &packed);
    chunk(&mut png, b"IEND", &[]);
    let mut f = fs::File::create(path).map_err(|e| e.to_string())?;
    f.write_all(&png).map_err(|e| e.to_string())
}

fn render(f: &Frame, out: &Path) -> Result<(), String> {
    let cam = Camera::new(f);
    let w = W * SS;
    let h = H * SS;
    let light = V::new(-0.5, 1., 0.65).norm();
    let floor = f.boxes.iter().map(|b| b.lo.y).fold(0., f64::min);
    let mut s = Surface {
        rgb: vec![[0.; 3]; w * h],
        depth: vec![f64::INFINITY; w * h],
        ids: vec![0; w * h],
    };
    for y in 0..h {
        for x in 0..w {
            let idx = y * w + x;
            let d = cam.forward
                + cam.right * ((x as f64 + 0.5 - w as f64 * 0.5) / cam.focal)
                + cam.up * ((h as f64 * 0.5 - y as f64 - 0.5) / cam.focal);
            let t = (floor - cam.eye.y) / d.y;
            let grad = y as f64 / h as f64;
            s.rgb[idx] = [66. + 12. * grad, 77. + 12. * grad, 90. + 12. * grad];
            if d.y.abs() > 1e-9 && t > 0.025 {
                let p = cam.eye + d * t;
                let mut occlusion: f64 = 0.;
                for b in &f.boxes {
                    let height = (b.hi.y - floor).max(0.1);
                    let offset = height * 0.18;
                    let cx = (b.lo.x + b.hi.x) * 0.5 - light.x * offset;
                    let cz = (b.lo.z + b.hi.z) * 0.5 - light.z * offset;
                    let dx = ((p.x - cx).abs() - (b.hi.x - b.lo.x) * 0.5).max(0.);
                    let dz = ((p.z - cz).abs() - (b.hi.z - b.lo.z) * 0.5).max(0.);
                    let spread = 0.13 + height * 0.13;
                    let contact = (-((dx * dx + dz * dz) / (spread * spread))).exp() * 0.40;
                    occlusion = occlusion.max(contact);
                }
                let sh = shadow(p, V::new(0., 1., 0.), &f.boxes, 0, light);
                let shade = 1. - occlusion - 0.16 * (1. - sh);
                s.rgb[idx] = [101. * shade, 111. * shade, 121. * shade];
                s.depth[idx] = t;
            }
        }
    }
    for b in &f.boxes {
        let l = b.lo;
        let h = b.hi;
        let pts = [
            V::new(l.x, l.y, l.z),
            V::new(h.x, l.y, l.z),
            V::new(h.x, h.y, l.z),
            V::new(l.x, h.y, l.z),
            V::new(l.x, l.y, h.z),
            V::new(h.x, l.y, h.z),
            V::new(h.x, h.y, h.z),
            V::new(l.x, h.y, h.z),
        ];
        for (ix, n) in [
            ([0, 3, 2, 1], V::new(0., 0., -1.)),
            ([4, 5, 6, 7], V::new(0., 0., 1.)),
            ([0, 4, 7, 3], V::new(-1., 0., 0.)),
            ([1, 2, 6, 5], V::new(1., 0., 0.)),
            ([0, 1, 5, 4], V::new(0., -1., 0.)),
            ([3, 7, 6, 2], V::new(0., 1., 0.)),
        ] {
            if n.dot(cam.eye - pts[ix[0]]) <= 0. {
                continue;
            }
            let poly = clip(&ix.map(|i| Vert {
                v: cam.view(pts[i]),
                p: pts[i],
            }));
            for k in 1..poly.len().saturating_sub(1) {
                triangle(
                    &mut s,
                    &cam,
                    [poly[0], poly[k], poly[k + 1]],
                    n,
                    b.id,
                    &f.boxes,
                    light,
                );
            }
        }
    }
    let mut rgb = vec![0; W * H * 3];
    let mut ids = vec![0; W * H];
    for y in 0..H {
        for x in 0..W {
            let mut c = [0.; 3];
            for dy in 0..SS {
                for dx in 0..SS {
                    let p = s.rgb[(y * SS + dy) * w + x * SS + dx];
                    for k in 0..3 {
                        c[k] += p[k];
                    }
                }
            }
            let i = y * W + x;
            for k in 0..3 {
                rgb[i * 3 + k] = (c[k] / (SS * SS) as f64).round().clamp(0., 255.) as u8;
            }
            ids[i] = s.ids[(y * SS + SS / 2) * w + x * SS + SS / 2];
        }
    }
    png_write(&out.join(format!("{}.png", f.name)), &rgb, false)?;
    png_write(&out.join(format!("{}.id.png", f.name)), &ids, true)
}
fn run() -> Result<(), String> {
    let a: Vec<_> = env::args().collect();
    if a.len() != 3 {
        return Err("usage: shotlab-renderer input.txt outdir".into());
    }
    let frames = Arc::new(parse(
        &fs::read_to_string(&a[1]).map_err(|e| e.to_string())?,
    )?);
    fs::create_dir_all(&a[2]).map_err(|e| e.to_string())?;
    let out = Path::new(&a[2]);
    let next = AtomicUsize::new(0);
    let errors = std::sync::Mutex::new(Vec::new());
    std::thread::scope(|scope| {
        for _ in 0..std::thread::available_parallelism()
            .map(|n| n.get())
            .unwrap_or(1)
            .min(8)
            .min(frames.len())
        {
            let frames = &frames;
            let next = &next;
            let errors = &errors;
            scope.spawn(move || loop {
                let i = next.fetch_add(1, Ordering::Relaxed);
                if i >= frames.len() {
                    break;
                }
                if let Err(e) = render(&frames[i], out) {
                    errors.lock().unwrap().push(e);
                }
            });
        }
    });
    let errs = errors.into_inner().unwrap();
    if !errs.is_empty() {
        return Err(errs.join("\n"));
    }
    eprintln!("Rendered {} frames", frames.len());
    Ok(())
}
fn main() {
    if let Err(e) = run() {
        eprintln!("{e}");
        std::process::exit(1)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn frame(roll: f64) -> Frame {
        Frame {
            name: "test".into(),
            eye: V::new(0., 0., 5.),
            target: V::default(),
            fov: 45.,
            roll,
            boxes: vec![],
        }
    }
    #[test]
    fn camera_roll_and_handedness() {
        let c = Camera::new(&frame(0.));
        assert!(c.right.x > 0.999 && c.up.y > 0.999);
        let c = Camera::new(&frame(90.));
        assert!(c.right.y > 0.999 && c.up.x < -0.999);
    }
    #[test]
    fn near_plane_clips_intersections() {
        let p = [V::new(-1., 0., -1.), V::new(1., 0., 1.), V::new(0., 1., 1.)]
            .map(|v| Vert { v, p: v });
        let q = clip(&p);
        assert_eq!(q.len(), 4);
        assert!(q.iter().all(|v| v.v.z >= 0.025 - 1e-12));
    }
    #[test]
    fn parse_validates_ids_and_camera() {
        assert!(parse("frame a 0 0 5 0 0 0 45 0\nbox 254 0 0 0 1 1 1\nend").is_ok());
        assert!(parse("frame a 0 0 5 0 0 0 45 0\nbox 0 0 0 0 1 1 1\nend").is_err());
        assert!(parse("frame a 0 0 0 0 0 0 45 0\nend").is_err());
    }
}
