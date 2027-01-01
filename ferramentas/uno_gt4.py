#!/usr/bin/env python3
"""Converte o Uno CDR do NPC Brasil (KN5 do Assetto Corsa) para os .glb que o GT4 Revisited lê.

uso: python3 uno_gt4.py <pasta ez_uno_cdr_89> <pasta do mod>

Precisa de: numpy, pillow, texture2ddecoder, meshoptimizer
"""
import ctypes, io, json, os, struct, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kn5 import load, walk
from tex import dec
import meshoptimizer
from meshoptimizer._loader import lib as _mo

# o pacote nao declara os tipos desta funcao, e sem eles ela quebra em 64 bits
_z, _p = ctypes.c_size_t, ctypes.c_void_p
_mo.meshopt_simplifyWithAttributes.argtypes = [_p, _p, _z, _p, _z, _z, _p, _z, _p, _z, _p, _z, ctypes.c_float, ctypes.c_uint, _p]
_mo.meshopt_simplifyWithAttributes.restype = _z

SRC, OUT = sys.argv[1], sys.argv[2]
# AC: eixos em z = +1,192 e -1,175. O GT4 quer a origem no chao, no meio do entre-eixos.
SHIFT = np.array([0.0, 0.008, -(1.192 - 1.175) / 2])

# ---- texturas ------------------------------------------------------------------------------------
tex, _, _ = load(f"{SRC}/ez_uno_cdr_89.kn5")
tex["EXT_Pintura.png"] = open(f"{SRC}/skins/prata_cdr/EXT_Pintura.png", "rb").read()
IMG = {}


def img(name):
    if name not in IMG:
        IMG[name] = dec(tex[name])
    return IMG[name]


def bleed(im, rounds=24):
    """Espalha a cor das ilhas de UV sobre o fundo preto, para o mipmap nao escurecer as bordas."""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    known = a.max(2) > 1
    for _ in range(rounds):
        if known.all():
            break
        s = np.zeros_like(a)
        n = np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(known, (dy, dx), (0, 1))
            s += np.roll(a, (dy, dx), (0, 1)) * k[..., None]
            n += k
        new = ~known & (n > 0)
        a[new] = s[new] / n[new][:, None]
        known = known | new
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8))


def tone(im, gain):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    return Image.fromarray((a * gain).clip(0, 255).astype(np.uint8))


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


STICKERS = ["AD_aliados", "AD_km100", "AD_lixospec", "AD_speed032", "AD_udr", "AD_bomba", "AD_distancia", "AD_soviet",
            "AD_tristeza", "AD_uniao", "AD_guerreiros", "AD_vao", "AD_brasil", "AD_fe", "AD_yoki", "PaddockLogo"]
MARKS = ["AD_raspao", "amassado", "AD_rasgo", "AD_riscos", "AD_lascapc"]
SWATCHES = {}  # cores chapadas (texturas 4x4) no canto do atlas


def pack(names, width, scale):
    """Atlas simples em prateleiras. Devolve a imagem e, por nome, (u0, v0, du, dv)."""
    ims = []
    for n in names:
        f = next(k for k in tex if k.rsplit(".", 1)[0] == n)
        i = img(f)
        ims.append((n, i.resize((max(8, round(i.width * scale)), max(8, round(i.height * scale))), Image.LANCZOS)))
    ims.sort(key=lambda t: -t[1].height)
    x = y = shelf = 0
    pos = {}
    for n, i in ims:
        if x + i.width + 8 > width:
            x, y, shelf = 0, y + shelf + 8, 0
        pos[n] = (x + 4, y + 4, i)
        x += i.width + 8
        shelf = max(shelf, i.height)
    need = y + shelf + 8 + 24
    height = 64
    while height < need:
        height *= 2
    at = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    where = {}
    for n, (px, py, i) in pos.items():
        for d in (4, 2, 0):  # repete a borda em volta
            at.paste(i.resize((i.width + 2 * d, i.height + 2 * d)), (px - d, py - d))
        where[n] = (px / width, py / height, i.width / width, i.height / height)
    return at, where


def atlases(scale):
    a, w = pack(STICKERS, 1024 if scale < 0.5 else 2048, scale)
    m, wm = pack(MARKS, 1024, scale)
    return a, w, m, wm


# ---- materiais -----------------------------------------------------------------------------------
LENS = {"VID_CristalGomo", "VID_CristalGradeX", "VID_CristalGradeZ", "VID_CristalLado", "VID_LenteCristal",
        "VID_PiscaCristal", "VID_RefletorCristal", "VID_VidroFarol"}
METAL = {"EXT_Cromo", "EXT_LetraCromo", "EXT_LetraClara", "EXT_MolduraPlaca", "EXT_TravessaPrata", "EXT_Escape", "EXT_Abafador"}
BLACK = {"EXT_AvessoPreto", "EXT_int_AbaPreta"}


def target(mat, night):
    """Material do KN5 -> material do .glb. Os nomes decidem como o jogo trata cada um."""
    n = mat["name"]
    if n == "EXT_Pintura":
        return "paint_prata"
    if n in METAL:
        return "chrome_ext"
    if n == "EXT_RefletorVelho":
        return "lamp_farol" if night else "farol"
    if n == "EXT_MioloFreio":
        return "brake_freio"
    if n == "EXT_MioloPos":
        return "brake_pos" if night else "miolo"
    if n in BLACK:
        return "preto"
    if n in LENS:
        return "lente_" + n[4:].lower()
    if n in ("VID_Vidro", "VID_VidroFrente"):
        return "glass_frente" if n.endswith("Frente") else "glass_vidro"
    if n == "ESPELHO":
        return "chrome_espelho"
    if n.startswith("AD") and not n.startswith("ADV"):
        t = mat["tex"]["txDiffuse"].rsplit(".", 1)[0]
        return "marcas" if t in MARKS else "adesivos"
    if n == "ADV_Paddock":
        return "adesivos"
    d = mat["tex"]["txDiffuse"]
    if d == "EXT_D.png":
        return "acabamento"
    if d == "INT_D.png":
        return "cabine"
    if d == "ROD_D.png":
        return "roda"
    return "miolo" if n.startswith("EXT") else "cor_cabine"


def linear(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


# ordem de desenho: opacos, marcas, lentes, vidros
ORDER = ["preto", "acabamento", "paint", "chrome", "cabine", "cor_cabine", "miolo", "farol", "lamp", "brake", "adesivos",
         "marcas", "lente", "glass"]


def rank(name):
    return next((i for i, o in enumerate(ORDER) if name.startswith(o)), 99), name


# ---- malhas --------------------------------------------------------------------------------------
def collect(kn5, night=False, skip=()):
    """Junta as malhas do KN5 por material do .glb: {nome: [(pos, nor, uv, idx, cor)]}"""
    _, mats, root = load(kn5)
    parts = {}
    for n, M, path in walk(root):
        if n["cls"] == 1 or "WHEEL_" in path or "SUSP_" in path or any(s in path for s in skip):
            continue
        mat = mats[n["mat"]]
        name = target(mat, night)
        v = n["v"]
        p = (np.c_[v[:, :3], np.ones(len(v))] @ M)[:, :3] + SHIFT
        nn = v[:, 3:6] @ M[:3, :3]
        nn = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        uv = v[:, 6:8].copy()
        t = mat["tex"]["txDiffuse"].rsplit(".", 1)[0]
        color = None
        if name in ("adesivos", "marcas"):
            w = (AT_W if name == "adesivos" else MK_W)[t]
            uv = np.clip(uv, 0.002, 0.998) * [w[2], w[3]] + [w[0], w[1]]
        elif img(mat["tex"]["txDiffuse"]).size == (4, 4):
            color = [linear(c) for c in img(mat["tex"]["txDiffuse"]).getpixel((0, 0))[:3]]
        parts.setdefault(name, []).append((p, nn, uv, n["idx"].astype(np.int64), color))
    out = {}
    for name, l in parts.items():
        base, P, N, U, I, C = 0, [], [], [], [], []
        for p, nn, uv, i, c in l:
            P.append(p), N.append(nn), U.append(uv), I.append(i + base)
            C.append(np.tile(c if c else [1, 1, 1], (len(p), 1)))
            base += len(p)
        out[name] = [np.concatenate(x) for x in (P, N, U, I, C)]
    return out


def simplify(part, ratio, err=0.01):
    """meshoptimizer: junta arestas mantendo costuras de UV e quinas; `err` e a fracao do tamanho do carro."""
    P, N, U, I, C = part
    if ratio >= 1 or len(I) < 40:
        return part
    out = np.zeros(I.size, np.uint32)
    lo = P.min(0)
    n = meshoptimizer.simplify_with_attributes(
        out, I.reshape(-1).astype(np.uint32), (P - lo).astype(np.float32), np.c_[N, U * 4].astype(np.float32),
        np.array([0.05, 0.05, 0.05, 0.1, 0.1], np.float32), target_index_count=int(len(I) * ratio) * 3,
        target_error=float(err * 3.7 / np.ptp(P, axis=0).max()), options=meshoptimizer.SIMPLIFY_PRUNE)
    return [P, N, U, out[:n].reshape(-1, 3).astype(np.int64), C]


def weld(part):
    P, N, U, I, C = part
    key = np.round(np.c_[P * 20000, N * 200, U * 8192, C * 255]).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    I = inv.reshape(-1)[I]
    I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    used = np.unique(I)
    back = np.zeros(len(first), np.int64)
    back[used] = np.arange(len(used))
    first = first[used]
    return [P[first], N[first], U[first], back[I], C[first]]


# ---- glb -----------------------------------------------------------------------------------------
class Glb:
    def __init__(self):
        self.bin = bytearray()
        self.j = dict(asset=dict(version="2.0", generator="uno_gt4.py (NPC Brasil)"), scene=0, scenes=[dict(nodes=[])], nodes=[],
                      meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987)],
                      accessors=[], bufferViews=[], buffers=[])
        self.m, self.t = {}, {}

    def view(self, b, tgt=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        v = dict(buffer=0, byteOffset=len(self.bin), byteLength=len(b))
        if tgt:
            v["target"] = tgt
        self.bin += b
        self.j["bufferViews"].append(v)
        return len(self.j["bufferViews"]) - 1

    def acc(self, a, ct, ty, tgt, mm=False, norm=False):
        d = dict(bufferView=self.view(a.tobytes(), tgt), componentType=ct, count=a.size if ty == "SCALAR" else len(a), type=ty)
        if norm:
            d["normalized"] = True
        if mm:
            d["min"], d["max"] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def texture(self, name, im):
        if name not in self.t:
            self.j["images"].append(dict(name=name, mimeType="image/png", bufferView=self.view(png(im))))
            self.j["textures"].append(dict(sampler=0, source=len(self.j["images"]) - 1))
            self.t[name] = len(self.j["textures"]) - 1
        return self.t[name]

    def material(self, name, tex=None, base=(1, 1, 1, 1), mode=None, cut=None, two=False, lighting=None, flags=None):
        if name not in self.m:
            d = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=list(base), metallicFactor=0, roughnessFactor=0.8))
            if tex is not None:
                d["pbrMetallicRoughness"]["baseColorTexture"] = dict(index=tex)
            if mode:
                d["alphaMode"] = mode
            if cut:
                d["alphaCutoff"] = cut
            if two:
                d["doubleSided"] = True
            if lighting:
                d["extras"] = dict(gt3r=dict(flags=flags or [], lighting=lighting))
            self.j["materials"].append(d)
            self.m[name] = len(self.j["materials"]) - 1
        return self.m[name]

    def prim(self, part, mat, color):
        P, N, U, I, C = part
        a = dict(POSITION=self.acc(P.astype("<f4"), 5126, "VEC3", 34962, True), NORMAL=self.acc(N.astype("<f4"), 5126, "VEC3", 34962),
                 TEXCOORD_0=self.acc(U.astype("<f4"), 5126, "VEC2", 34962))
        if color:
            c = np.c_[C, np.ones(len(C))]
            a["COLOR_0"] = self.acc((c * 65535).round().astype("<u2"), 5123, "VEC4", 34962, norm=True)
        i = I.reshape(-1)
        i = self.acc(i.astype("<u2"), 5123, "SCALAR", 34963) if len(P) < 65535 else self.acc(i.astype("<u4"), 5125, "SCALAR", 34963)
        return dict(attributes=a, indices=i, material=mat)

    def node(self, name, prims):
        self.j["meshes"].append(dict(name=name, primitives=prims))
        self.j["nodes"].append(dict(name=name, mesh=len(self.j["meshes"]) - 1))
        self.j["scenes"][0]["nodes"].append(len(self.j["nodes"]) - 1)

    def save(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.j["buffers"] = [dict(byteLength=len(self.bin))]
        for k in ("textures", "images"):
            if not self.j[k]:
                del self.j[k]
        js = json.dumps(self.j, separators=(",", ":")).encode()
        js += b" " * (-len(js) % 4)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(self.bin)))
            f.write(struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(self.bin), 0x004E4942) + self.bin)
        print(f"{path}: {os.path.getsize(path) / 1e6:.1f} MB")


_cache = {}


def picture(kind, size):
    if (kind, size) not in _cache:
        if kind == "ext":
            i = bleed(img("EXT_D.png"))
        elif kind == "paint":
            i = tone(bleed(img("EXT_Pintura.png")), PAINT_GAIN)
        elif kind == "int":
            i = tone(bleed(img("INT_D.png").convert("RGB").resize((2048, 2048), Image.LANCZOS)), 1.15)
        elif kind == "rod":
            i = tone(bleed(img("ROD_D.png")), 1.0)
        elif kind == "adesivos":
            i = AT
        elif kind == "marcas":
            i = MK
        elif kind.startswith("vid_"):
            i = img(kind)
            size = i.width
        else:
            i = img(kind + ".png")
            size = i.width
        if i.width != size:
            i = i.resize((size, round(size * i.height / i.width)), Image.LANCZOS)
        _cache[(kind, size)] = i
    return _cache[(kind, size)]


PAINT_GAIN = 1.0
RED = dict(ambient=[1, 1, 1], diffuse=[1, 1, 1], specular=[0, 0, 0], shininess=0)
VID = {("lente_" + k[4:].lower()): "vid_" + k[4:] + ".png" for k in LENS}


def add_body(g, parts, node, res, night):
    prims = []
    for name in sorted(parts, key=rank):
        # dos dois lados: os LODs do AC tem uns triangulos virados, que apareceriam como furos
        kw, color = dict(two=name in ("paint_prata", "acabamento", "chrome_ext", "cabine")), False
        if name == "paint_prata":
            kw["tex"] = g.texture("uno_pintura", picture("paint", res["paint"]))
        elif name in ("acabamento", "chrome_ext"):
            kw["tex"] = g.texture("uno_acabamento", picture("ext", res["ext"]))
        elif name == "cabine":
            kw["tex"] = g.texture("uno_cabine", picture("int", res["int"]))
        elif name in ("farol", "lamp_farol"):
            kw["tex"] = g.texture("uno_farol", picture("farol_uno", 0))
        elif name == "adesivos":
            kw.update(tex=g.texture("uno_adesivos", picture("adesivos", AT.width)), mode="MASK", cut=0.5)
        elif name == "marcas":
            kw.update(tex=g.texture("uno_marcas", picture("marcas", MK.width)), mode="BLEND")
        elif name in VID:
            kw.update(tex=g.texture("uno_" + name, picture(VID[name], 0)), mode="BLEND")
        elif name == "glass_frente":
            kw.update(tex=g.texture("uno_vidro_frente", picture("vid_frente.png", 0)), mode="BLEND")
        elif name == "glass_vidro":
            kw.update(base=(0.004, 0.005, 0.005, 70 / 255), mode="BLEND")
        elif name.startswith("brake_"):
            color = True
            # luz de freio ambar-avermelhada das lanternas de cristal; a noite a posicao fica acesa fraca
            glow = dict(emission=[0, 0, 0], lampEmission=[2.0, 0.75, 0.2]) if name == "brake_freio" else \
                dict(emission=[1.1, 0.38, 0.08], lampEmission=[0.9, 0.35, 0.1])
            if night and name == "brake_freio":
                glow["emission"] = [0.25, 0.08, 0.02]
            kw["lighting"] = dict(RED, **glow)
        else:
            color = True
        part = parts[name]
        if name == "glass_vidro":
            part = part[:4] + [np.ones_like(part[4])]
        prims.append(g.prim(part, g.material(name, **kw), color))
    g.node(node, prims)
    return sum(len(p[3]) for p in parts.values())


def face_out(part):
    """Os LODs do AC tem uns triangulos virados ao contrario, que apareceriam como furos: seguem a normal."""
    P, N, U, I, C = part
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    bad = (f * N[I].sum(1)).sum(1) < 0
    return [P, N, U, np.where(bad[:, None], I[:, ::-1], I), C]


def lod(kn5, ratios, default, err=0.01, **kw):
    parts = collect(kn5, **kw)
    for name in list(parts):
        r = next((v for k, v in ratios.items() if name.startswith(k)), default)
        if r == 0:
            del parts[name]
        else:
            parts[name] = weld(face_out(simplify(face_out(parts[name]), r, err)))
    return parts


def backed(P, I, reach=0.05):
    """Triangulos com outra chapa logo atras (tampa e portas sao duplas): ali o avesso nao aparece e nao faz falta."""
    A, e1, e2 = P[I[:, 0]], P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]
    n = np.cross(e1, e2)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    mid, out = P[I].mean(1), np.zeros(len(I), bool)
    for k in range(0, len(I), 256):
        d, o = -n[k:k + 256][:, None], mid[k:k + 256][:, None]
        h = np.cross(d, e2[None])
        det = (e1[None] * h).sum(-1)
        with np.errstate(divide="ignore", invalid="ignore"):
            f, t0 = 1 / det, o - A[None]
            u = f * (t0 * h).sum(-1)
            q = np.cross(t0, e1[None])
            v, t = f * (d * q).sum(-1), f * (e2[None] * q).sum(-1)
            hit = (abs(det) > 1e-14) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > -0.006) & (t < reach)
            hit[np.arange(len(hit)), np.arange(k, k + len(hit))] = False  # (ele mesmo)
            out[k:k + 256] = hit.any(1)
    return out


def inside(parts):
    """O avesso preto da lataria: a propria pintura virada para dentro, 3 mm atras."""
    P, N, U, I, C = parts["paint_prata"]
    k = np.round(P * 5000).astype(np.int64)
    _, inv = np.unique(k, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    s = np.zeros((inv.max() + 1, 3))
    np.add.at(s, inv, N)
    s = s[inv]
    s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
    J = I[~backed(P, I)]
    parts["preto"] = weld([P - s * 0.003, -N, U * 0, J[:, ::-1], np.full_like(C, linear(9))])
    return parts


def one_lens(parts):
    """Longe, as oito lentes viram uma so: menos desenhos por carro."""
    ls = [n for n in parts if n.startswith("lente_")]
    if ls:
        P, N, U, I, C, base = [], [], [], [], [], 0
        for n in ls:
            p = parts.pop(n)
            P.append(p[0]), N.append(p[1]), U.append(p[2] * 0 + 0.5), I.append(p[3] + base), C.append(p[4] * 0 + 1)
            base += len(p[0])
        parts["lente_cristallado"] = [np.concatenate(x) for x in (P, N, U, I, C)]
    return parts


# ---- roda ----------------------------------------------------------------------------------------
def rim(path, kn5, ratio, size):
    """Roda do Tempra no formato do jogo: raio 1, eixo em X, face externa em x = 0."""
    _, mats, root = load(kn5)
    P, N, U, I, base = [], [], [], [], 0
    for n, M, p in walk(root):
        if n["cls"] == 1 or "/WHEEL_LF/" not in p or "PNEU" in p:
            continue
        v = n["v"]
        q = (np.c_[v[:, :3], np.ones(len(v))] @ M)[:, :3] - [0, 0.269, 1.192]
        P.append(q), N.append(v[:, 3:6] @ M[:3, :3]), U.append(v[:, 6:8]), I.append(n["idx"].astype(np.int64) + base)
        base += len(v)
    P, N, U, I = (np.concatenate(x) for x in (P, N, U, I))
    r = np.hypot(P[:, 1], P[:, 2]).max()
    s = 1.02 / r
    P = P * s
    P[:, 0] -= P[:, 0].max()
    part = weld(simplify([P, N, U, I, np.ones_like(P)], ratio))
    g = Glb()
    t = g.texture("uno_roda", picture("rod", size))
    g.node("roda", [g.prim(part, g.material("roda_areia", tex=t, two=True), False)])
    print("roda: raio %.3f m, %d triangulos, fundo %.2f" % (r, len(part[3]), P[:, 0].min()))
    g.save(path)


def rim_blur(path, kn5):
    """A roda girando rapido: em cada raio, a cor media e a profundidade media de uma volta."""
    _, mats, root = load(kn5)
    t = np.asarray(bleed(img("ROD_D.png"))).astype(np.float32)
    pts, cols, rng = [], [], np.random.default_rng(1)
    for n, M, p in walk(root):
        if n["cls"] == 1 or "/WHEEL_LF/" not in p or "PNEU" in p:
            continue
        v, i = n["v"], n["idx"].astype(np.int64)
        q = (np.c_[v[:, :3], np.ones(len(v))] @ M)[:, :3] - [0, 0.269, 1.192]
        a = np.linalg.norm(np.cross(q[i[:, 1]] - q[i[:, 0]], q[i[:, 2]] - q[i[:, 0]]), axis=1)
        k = rng.choice(len(i), 1500000, p=a / a.sum())
        w = rng.dirichlet([1, 1, 1], len(k))
        pts.append(np.einsum("ij,ijk->ik", w, q[i[k]]))
        uv = np.einsum("ij,ijk->ik", w, v[i[k]][:, :, 6:8])
        x = (uv % 1 * (len(t) - 1)).astype(int)
        cols.append(t[x[:, 1], x[:, 0]])
    P, C = np.concatenate(pts), np.concatenate(cols)
    r = np.hypot(P[:, 1], P[:, 2])
    s = 1.02 / r.max()
    x = (P[:, 0] - P[:, 0].max()) * s
    r = r * s
    R, A = 40, 360
    cell = np.minimum((r / 1.02 * R).astype(int), R - 1) * A + (np.arctan2(P[:, 1], P[:, 2]) / 2 / np.pi * A % A).astype(int) % A
    o = np.lexsort((-x, cell))
    c, first = np.unique(cell[o], return_index=True)
    ring, depth, col = c // A, x[o][first], C[o][first]
    # o vao entre os raios aparece escuro la no fundo
    col = col * np.clip(1 + (depth + 0.12) * 1.4, 0.25, 1)[:, None]
    d = np.array([depth[ring == k].clip(-0.35).mean() if (ring == k).any() else -0.2 for k in range(R)])
    m = np.array([col[ring == k].mean(0) if (ring == k).any() else [90, 88, 84] for k in range(R)])
    seg = 48
    th = np.arange(seg) / seg * 2 * np.pi
    rad = np.r_[0, (np.arange(R) + 0.5) / R * 1.02, 1.02]
    d, m = np.r_[d[:1], d, d[-1:]], np.r_[m[:1], m, m[-1:]]
    V = np.stack([np.tile(d[:, None], seg), rad[:, None] * np.sin(th), rad[:, None] * np.cos(th)], -1).reshape(-1, 3)
    col = np.repeat(np.vectorize(linear)(m), seg, 0)
    slope = np.gradient(d, rad)
    N = np.stack([np.ones((len(rad), seg)), -slope[:, None] * np.sin(th), -slope[:, None] * np.cos(th)], -1).reshape(-1, 3)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    I = []
    for k in range(len(rad) - 1):
        for j in range(seg):
            a, b, c2, e = k * seg + j, k * seg + (j + 1) % seg, (k + 1) * seg + j, (k + 1) * seg + (j + 1) % seg
            I += [[a, c2, b], [b, c2, e]]
    I = np.array(I)
    f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])[:, 0]
    I[f < 0] = I[f < 0][:, ::-1]
    g = Glb()
    g.node("roda_giro", [g.prim(weld([V, N, V[:, :2] * 0, I, col]), g.material("roda_giro", two=True), True)])
    g.save(path)


# ---- monta tudo ----------------------------------------------------------------------------------
if __name__ == "__main__":
    B, C_, D = (f"{SRC}/ez_uno_cdr_89_LOD_{x}.kn5" for x in "BCD")
    # showroom e garagem: LOD_B, cabine completa
    AT, AT_W, MK, MK_W = atlases(0.62)
    _cache.clear()
    g = Glb()
    n = add_body(g, inside(lod(B, {}, 1)), "uno_menu", dict(paint=2048, ext=2048, int=2048), False)
    print("menu", n)
    g.save(f"{OUT}/models/uno_cdr_menu.glb")
    # corrida: LOD_C, e dois niveis mais leves tirados do LOD_D
    AT, AT_W, MK, MK_W = atlases(0.36)
    _cache.clear()
    for night in (False, True):
        g = Glb()
        res = dict(paint=1024, ext=1024, int=1024)
        # (o volante sai: na corrida o piloto do jogo ja segura o dele)
        l0 = inside(lod(C_, {"cabine": 0.6}, 1, 0.002, night=night, skip=("VOLANTE",)))
        l1 = inside(one_lens(lod(C_, {"paint": 0.45, "acabamento": 0.22, "cabine": 0.15, "adesivos": 1, "glass": 1}, 0.4, 0.008,
                                 night=night, skip=("VOLANTE",))))
        l2 = inside(one_lens(lod(D, {"paint": 0.16, "acabamento": 0.10, "marcas": 0, "glass": 1, "adesivos": 1}, 0.2, 0.03, night=night)))
        for k, l in enumerate((l0, l1, l2)):
            print("corrida", "noite" if night else "dia", "LOD", k, add_body(g, l, f"LOD {k}", res, night), {a: len(b[3]) for a, b in l.items() if len(b[3]) > 400})
        g.save(f"{OUT}/models/uno_cdr_{'noite' if night else 'corrida'}.glb")
    rim(f"{OUT}/models/roda_tempra_menu.glb", B, 1, 1024)
    rim(f"{OUT}/models/roda_tempra_corrida.glb", C_, 0.6, 512)
    rim_blur(f"{OUT}/models/roda_tempra_giro.glb", f"{SRC}/ez_uno_cdr_89.kn5")
