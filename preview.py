"""Gera as prévias hiper-realistas do AI Brain em PNG e GIF.

Cérebro de 100.000 partículas finas e densas no total: superfície
cortical com giros e sulcos (deslocamento por ruído em crista),
sombreamento por profundidade e pela altura do giro, cores suaves por
região (não confete aleatório), cerebelo listrado, tronco encefálico e
núcleo interno difuso. Renderização aditiva com glow cinematográfico
em superamostragem 2x.

Saídas (interface mínima: só um chip com a contagem e as abas):
- ai_brain.png        desktop, 1400x1000
- ai_brain_mobile.png celular, 780x1688, cérebro centrado sem corte
- ai_brain.gif        cérebro girando, 700x500
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

rng = np.random.default_rng(7)
SS = 2                     # superamostragem das imagens estáticas

# Distribuição das partículas — a soma é exatamente 100.000.
N_CORTEX = 75_000
N_CEREBELLUM = 9_000
N_BRAINSTEM = 3_000
N_CORE = 13_000
N_TOTAL = N_CORTEX + N_CEREBELLUM + N_BRAINSTEM + N_CORE
assert N_TOTAL == 100_000


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cortical_points(n):
    """Pontos na superfície do córtex, com giros/sulcos e cor por região."""
    # amostragem uniforme na esfera
    u = rng.uniform(0, math.tau, n)
    v = np.arccos(rng.uniform(-1, 1, n))
    sx, sy, sz = np.sin(v) * np.cos(u), np.cos(v), np.sin(v) * np.sin(u)

    # --- sulcos: ruído em crista em duas escalas (giros largos + finos) ---
    f1 = np.sin(6.2 * sx + 3.1 * np.sin(4.3 * sy + 1.7) + 4.6 * sz
                + 2.0 * np.sin(5.1 * sz - 2.0 * sy))
    f2 = np.sin(11.5 * sy + 4.0 * np.sin(7.0 * sx) - 6.5 * sz + 1.3)
    f3 = np.sin(17.0 * sz + 6.0 * np.sin(9.0 * sy + 3.0 * sx))
    groove = (0.105 * np.exp(-(f1 / 0.30) ** 2)
              + 0.062 * np.exp(-(f2 / 0.26) ** 2)
              + 0.026 * np.exp(-(f3 / 0.24) ** 2))
    crest = np.clip(1.0 - groove / 0.13, 0, 1)          # 1 = topo do giro
    r = 1.0 - groove + 0.012 * np.sin(23 * sx + 19 * sy)  # microtextura

    # --- forma anatômica de perfil ---
    x = sx * r * 1.40
    y = sy * r * 1.06
    z = sz * r * 0.80
    # topo arqueado, base mais plana
    y = np.where(y < 0, y * 0.72, y * (1.0 - 0.08 * np.clip(x / 1.40, 0, 1) ** 2))
    # lobo frontal (direita) um pouco mais baixo e arredondado
    y -= 0.08 * smoothstep(0.45, 1.40, x) * smoothstep(-0.2, 0.7, y)
    # occipital (esquerda) levemente pontudo
    x -= 0.08 * smoothstep(-0.85, -1.40, x) * (1 - np.abs(y))
    # fissura longitudinal: afasta os hemisférios do plano médio
    z = np.sign(z) * (0.055 + np.abs(z) * 0.94)
    # lobo temporal: saliência inferior centro-frontal
    y -= 0.13 * np.exp(-((x - 0.42) / 0.55) ** 2) * smoothstep(0.05, -0.55, y)
    x += 0.03 * np.sin(2.2 * y)

    # --- cor suave por região (gradiente contínuo, sem confete) ---
    # frontal âmbar -> parietal ciano -> occipital violeta; temporal rosa
    t = np.clip((x / 1.40 + 1) / 2, 0, 1)               # 0 occipital, 1 frontal
    stops = np.array([[196, 116, 255],                    # violeta
                      [64, 205, 255],                    # ciano
                      [45, 242, 205],                    # verde-água
                      [255, 184, 92]], float)           # âmbar
    pos = np.clip((t - 0.04) / 0.88, 0, 1) * 3
    lo = np.floor(pos).astype(int).clip(0, 2)
    frac = (pos - lo)[:, None]
    col = stops[lo] * (1 - frac) + stops[lo + 1] * frac
    temporal = smoothstep(0.05, -0.45, y) * smoothstep(-1.1, -0.2, x) \
        * smoothstep(1.3, 0.5, x)
    col = col * (1 - temporal[:, None] * 0.75) \
        + np.array([255, 105, 180], float) * (temporal[:, None] * 0.75)
    # variação sutil por partícula (não troca a cor, só o brilho)
    col *= rng.uniform(0.86, 1.12, (n, 1))
    bright = 0.30 + 1.28 * crest ** 2.0                 # sulco escuro, giro claro
    return np.stack([x, y, z], 1), col, bright


def cerebellum_points(n):
    u = rng.uniform(0, math.tau, n)
    v = np.arccos(rng.uniform(-1, 1, n))
    sx, sy, sz = np.sin(v) * np.cos(u), np.cos(v), np.sin(v) * np.sin(u)
    stripes = 0.5 + 0.5 * np.sin(46 * sy + 3 * sx)      # folia do cerebelo
    r = 1 - 0.045 * np.exp(-((stripes - 0.5) / 0.16) ** 2)
    x = -1.00 + sx * r * 0.35
    y = -0.72 + sy * r * 0.24
    z = sz * r * 0.31
    col = np.tile(np.array([205, 120, 255], float), (n, 1))
    col *= rng.uniform(0.85, 1.1, (n, 1))
    return np.stack([x, y, z], 1), col, 0.18 + 1.05 * stripes ** 2


def brainstem_points(n):
    t = rng.uniform(0, 1, n)
    a = rng.uniform(0, math.tau, n)
    rad = 0.135 * (1 - 0.40 * t) * np.sqrt(rng.uniform(0, 1, n))
    x = -0.44 - 0.30 * t * t + np.cos(a) * rad
    y = -0.55 - 0.60 * t
    z = np.sin(a) * rad
    col = np.tile(np.array([120, 200, 255], float), (n, 1))
    col *= rng.uniform(0.85, 1.1, (n, 1))
    return np.stack([x, y, z], 1), col, np.full(n, 0.55)


def inner_points(n):
    """Núcleo difuso interno: dá profundidade sem virar nuvem."""
    p, col, _ = cortical_points(n)
    p *= rng.uniform(0.45, 0.88, (n, 1))
    return p, col, np.full(n, 0.16)


def build():
    parts = [cortical_points(N_CORTEX), cerebellum_points(N_CEREBELLUM),
             brainstem_points(N_BRAINSTEM), inner_points(N_CORE)]
    pos = np.vstack([p for p, _, _ in parts])
    col = np.vstack([c for _, c, _ in parts])
    bri = np.concatenate([b for _, _, b in parts])
    assert len(pos) == N_TOTAL == 100_000
    size = rng.uniform(0.55, 1.25, len(pos))
    size[:N_CORTEX] = rng.uniform(0.7, 1.5, N_CORTEX)
    spark = rng.uniform(0, 1, len(pos)) > 0.985  # cintilação branca rara
    col[spark] = col[spark] * 0.35 + 255 * 0.65
    bri[spark] *= 2.1
    size[spark] *= 1.7
    return pos, col, bri, size


POS, COL, BRI, SIZE = build()
# Campo de estrelas fixo (não cintila entre os quadros do GIF).
STARS = rng.uniform(0, 1, (900, 3))


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default()


def render(angle, width, height, scale, cx_frac=0.5, cy_frac=0.48,
           tilt=0.30, ss=SS, mobile=False):
    """Renderiza o cérebro girado de `angle` numa imagem width x height.

    `scale` é quantos pixels finais vale 1 unidade do modelo; o centro
    do cérebro fica em (cx_frac, cy_frac) da imagem.
    """
    w, h = width * ss, height * ss
    # fundo: preto azulado com vinheta centrada no cérebro e estrelas finas
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1 - 0.55 * (((xx / w - cx_frac) ** 2
                       + (yy / h - cy_frac) ** 2) / 0.55)
    img = np.zeros((h, w, 3), np.float32)
    img[..., 0] = 3 * vig
    img[..., 1] = 6 * vig
    img[..., 2] = 16 * vig
    sx = (STARS[:, 0] * w).astype(int)
    sy = (STARS[:, 1] * h).astype(int)
    img[sy, sx] += (40 + 90 * STARS[:, 2])[:, None] * np.array([0.75, 0.85, 1.0])

    cr, sr = math.cos(angle), math.sin(angle)
    ct, st = math.cos(tilt), math.sin(tilt)
    x, y, z = POS[:, 0], POS[:, 1], POS[:, 2]
    X = x * cr - z * sr
    Z = x * sr + z * cr
    Y = y * ct - Z * st
    Z = y * st + Z * ct
    persp = 4.2 / (4.2 + Z)
    px = w * cx_frac + X * scale * ss * persp
    py = h * cy_frac - Y * scale * ss * persp

    # luz direcional (alto-esquerda-frente) + profundidade
    depth = np.clip((1.35 - Z) / 2.7, 0, 1)
    light = 0.55 + 0.95 * depth ** 1.4
    inten = BRI * light * persp ** 2
    rgb = COL * inten[:, None] * 1.0

    order = np.argsort(-Z)                       # fundo -> frente
    px, py, rgb = px[order], py[order], rgb[order]
    rad = np.maximum(1, np.round(SIZE[order] * persp[order] * ss * 0.85)).astype(int)

    acc = np.zeros((h, w, 3), np.float32)
    for dx, dy, wgt in ((0, 0, 1.0), (1, 0, 0.45), (-1, 0, 0.45),
                        (0, 1, 0.45), (0, -1, 0.45)):
        ix = np.clip((px + dx * rad).astype(int), 0, w - 1)
        iy = np.clip((py + dy * rad).astype(int), 0, h - 1)
        np.add.at(acc, (iy, ix), rgb * wgt)
    # glow cinematográfico: blur largo somado por cima
    glow = Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8)) \
        .filter(ImageFilter.GaussianBlur(7 * ss))
    out = img + acc + np.asarray(glow, np.float32) * 0.85
    out = 255 * (1 - np.exp(-out / 190.0))       # tonemap suave, sem estourar
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)) \
        .resize((width, height), Image.LANCZOS)
    return draw_ui(im, mobile=mobile)


def draw_ui(im, mobile=False):
    """Interface mínima: chip da contagem no topo e abas embaixo.

    Nada mais sobre a imagem — sem painel, sem métricas, sem título.
    As abas encolhem a fonte se preciso para caberem sem sobreposição.
    """
    width, height = im.size
    d = ImageDraw.Draw(im, "RGBA")

    # --- chip pequeno com a contagem de partículas ---
    label = "100.000 partículas"
    chip_font = font(30 if mobile else 18)
    pad_x, pad_y = (26, 14) if mobile else (18, 9)
    dot_r = 7 if mobile else 5
    tw = d.textlength(label, font=chip_font)
    chip_w = pad_x * 2 + dot_r * 2 + 12 + tw
    chip_h = pad_y * 2 + (36 if mobile else 22)
    chip_x = (width - chip_w) / 2 if mobile else 28
    chip_y = 64 if mobile else 28
    d.rounded_rectangle([chip_x, chip_y, chip_x + chip_w, chip_y + chip_h],
                        chip_h / 2, fill=(5, 10, 26, 205),
                        outline=(90, 120, 180, 150), width=1)
    cy = chip_y + chip_h / 2
    d.ellipse([chip_x + pad_x, cy - dot_r,
               chip_x + pad_x + dot_r * 2, cy + dot_r],
              fill=(64, 205, 255, 255))
    d.text((chip_x + pad_x + dot_r * 2 + 12, cy), label, font=chip_font,
           fill=(225, 238, 255), anchor="lm")

    # --- abas inferiores centradas, sem sobrepor o cérebro nem a borda ---
    tabs = ["Cortex", "Andromeda", "Genome", "Oracle", "Singularity"]
    tab_h = 68 if mobile else 46
    bottom = 52 if mobile else 30
    gap = 10 if mobile else 10
    size = 26 if mobile else 17
    while size > 12:
        tab_font = font(size)
        pad = 30 if mobile else 44
        widths = [int(d.textlength(t, font=tab_font)) + pad for t in tabs]
        if sum(widths) + gap * (len(tabs) - 1) <= width - 32:
            break
        size -= 1
    total = sum(widths) + gap * (len(tabs) - 1)
    x = (width - total) / 2
    y0 = height - bottom - tab_h
    for i, (tab, wd) in enumerate(zip(tabs, widths)):
        d.rounded_rectangle([x, y0, x + wd, y0 + tab_h], tab_h / 2,
                            fill=(37, 99, 235, 255) if i == 0 else (5, 10, 26, 205),
                            outline=(90, 120, 180, 150), width=1)
        d.text((x + wd / 2, y0 + tab_h / 2), tab, font=tab_font,
               fill=(255, 255, 255), anchor="mm")
        x += wd + gap
    return im


if __name__ == "__main__":
    here = Path(__file__).resolve().parent

    # Desktop: cérebro centrado e grande, chip no canto, abas embaixo.
    render(0.30, 1400, 1000, scale=330, cx_frac=0.5, cy_frac=0.47) \
        .save(here / "ai_brain.png")

    # Celular (proporção de iPhone): cérebro centrado cabendo na largura
    # com margem dos dois lados, chip no topo e abas legíveis embaixo.
    render(0.30, 780, 1688, scale=236, cx_frac=0.5, cy_frac=0.47,
           mobile=True).save(here / "ai_brain_mobile.png")

    # GIF: mesmo enquadramento desktop em tamanho moderado, girando.
    # Sem dithering na quantização para o arquivo não inchar.
    frames = [render(0.30 + i * 0.045, 700, 500, scale=154,
                     cx_frac=0.5, cy_frac=0.45)
              for i in range(24)]
    frames = [f.quantize(colors=128, method=Image.MEDIANCUT,
                         dither=Image.NONE) for f in frames]
    frames[0].save(here / "ai_brain.gif", save_all=True,
                   append_images=frames[1:], duration=90, loop=0,
                   optimize=True)
    print(f"{N_TOTAL:,} partículas (córtex {N_CORTEX:,}, cerebelo "
          f"{N_CEREBELLUM:,}, tronco {N_BRAINSTEM:,}, núcleo {N_CORE:,})")
    print("ai_brain.png, ai_brain_mobile.png e ai_brain.gif gerados")
