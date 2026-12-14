"""쇼릴(약 41초, 무음) 렌더링: python reel/render.py --tmp <임시폴더>
재료: assets/shots/*.webp, assets/video/semi-ai-demo.mp4 → assets/reel/showreel.mp4, poster.webp
필요: Pillow, ffmpeg, Windows 한글 글꼴(맑은 고딕)"""
import argparse, math, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1280, 720, 24
BG, CARD, LINE = (250, 252, 245), (255, 255, 255), (225, 231, 212)
INK, MUTED, ACC, TINT = (26, 35, 18), (95, 106, 82), (77, 124, 15), (238, 246, 220)
BAD = (220, 38, 38)
F = "C:/Windows/Fonts/"
def font(name, size): return ImageFont.truetype(F + name, size)
KR, KRB, MONO = "malgun.ttf", "malgunbd.ttf", "consola.ttf"

SCENES = [  # (이름, 길이 s, 라벨)
    ("title", 4.0, ""), ("bearing", 11.0, "개인 프로젝트"), ("fw", 10.0, "팀 → 개인 확장 · 최우수상"),
    ("semi", 12.0, "5인 팀 · 조장"), ("end", 4.0, ""),
]
TOTAL = sum(s[1] for s in SCENES)

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def seg(t, a, b): return ease((t - a) / (b - a))

def text(img, xy, s, f, fill, alpha=1.0, anchor="la"):
    if alpha <= 0: return
    if alpha >= 1:
        ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor=anchor); return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, s, font=f, fill=fill + (int(255 * alpha),), anchor=anchor)
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"))

def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); return m

def paste_card(img, im, xy, alpha=1.0, r=14, border=True):
    im = im.convert("RGB"); m = rounded(im, r)
    if alpha < 1: m = m.point(lambda v: int(v * alpha))
    img.paste(im, xy, m)
    if border and alpha > 0.5: ImageDraw.Draw(img).rounded_rectangle((xy[0], xy[1], xy[0] + im.width, xy[1] + im.height), r, outline=LINE)

def chrome(img, t, scene_i, label):
    d = ImageDraw.Draw(img)
    d.text((56, 44), "이유림", font=font(KRB, 24), fill=INK)
    d.text((56 + 82, 48), "쇼릴 2026", font=font(KR, 20), fill=MUTED)
    d.text((W - 56, 50), "yurim6263.github.io", font=font(MONO, 18), fill=MUTED, anchor="ra")
    if label: d.text((56, H - 62), label, font=font(KR, 18), fill=MUTED)
    mm, ss = divmod(t, 60); d.text((W - 56, H - 62), f"{int(mm):02d}:{ss:05.2f}", font=font(MONO, 18), fill=MUTED, anchor="ra")
    x0, x1, y = 56, W - 56, H - 36
    d.line((x0, y, x1, y), fill=LINE, width=3)
    d.line((x0, y, x0 + (x1 - x0) * t / TOTAL, y), fill=ACC, width=3)
    acc = 0
    for s in SCENES[:-1]:
        acc += s[1]; xx = x0 + (x1 - x0) * acc / TOTAL; d.line((xx, y - 5, xx, y + 5), fill=LINE, width=2)

def stat(img, x, y, w, lab, val_s, sub, color, a):
    if a <= 0: return
    layer = Image.new("RGB", (w, 150), CARD); d = ImageDraw.Draw(layer)
    d.rounded_rectangle((0, 0, w - 1, 149), 14, outline=LINE, fill=CARD)
    d.text((22, 18), lab, font=font(KR, 18), fill=MUTED); d.text((22, 46), val_s, font=font(KRB, 52), fill=color); d.text((22, 116), sub, font=font(KR, 17), fill=MUTED)
    paste_card(img, layer, (x, y), a, 14, border=False)

def load_demo_frames(tmp):
    d = tmp / "demo"; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ROOT / "assets/video/semi-ai-demo.mp4"), "-vf", f"fps={FPS},scale=640:360",
                    str(d / "%04d.png")], check=True)
    return d

def render(tmp, only=None):
    shots = ROOT / "assets/shots"
    bearing = Image.open(shots / "bearing-random-vs-time.webp").convert("RGB"); bearing = bearing.resize((700, round(bearing.height * 700 / bearing.width)))
    fw = Image.open(shots / "five-weathers-dashboard.webp").convert("RGB")
    demo = load_demo_frames(tmp)
    frames = tmp / "frames"; shutil.rmtree(frames, ignore_errors=True); frames.mkdir(parents=True)
    n = int(TOTAL * FPS); starts = []; acc = 0
    for s in SCENES: starts.append(acc); acc += s[1]
    big, med, small = font(KRB, 56), font(KRB, 40), font(KR, 24)
    for i in range(n):
        t = i / FPS
        si = max(k for k, s0 in enumerate(starts) if t >= s0 - 1e-9); name, dur, label = SCENES[si]; lt = t - starts[si]
        img = Image.new("RGB", (W, H), BG); fade_out = 1 - seg(lt, dur - 0.4, dur)
        if name == "title":
            text(img, (96, 250), "좋은 숫자보다,", big, INK, seg(lt, 0.2, 1.0))
            text(img, (96, 322), "믿을 수 있는 숫자를 만듭니다.", big, INK, seg(lt, 0.7, 1.5))
            text(img, (98, 420), "AI / 데이터 분석 · 분석 → 모델링 → 검증 → 서비스 연결", small, ACC, seg(lt, 1.6, 2.4))
        elif name == "bearing":
            text(img, (96, 130), "Bearing RUL Prediction", med, INK, seg(lt, 0.0, 0.6))
            text(img, (98, 190), "시간 순서 검증으로 센서 모델의 한계를 분석", small, MUTED, seg(lt, 0.3, 0.9))
            a1 = seg(lt, 1.0, 1.6); v1 = 0.998 * seg(lt, 1.0, 2.6)
            stat(img, 96, 260, 300, "Random split", f"R² {v1:.3f}", "RMSE 0.0116", ACC, a1)
            a2 = seg(lt, 3.2, 3.8); v2 = -15.01 * seg(lt, 3.4, 5.2)
            stat(img, 96, 430, 300, "Time-based split", f"R² {v2:.2f}", "RMSE 0.2079", BAD, a2)
            paste_card(img, bearing, (500, 236), seg(lt, 2.0, 3.0))
            text(img, (96, 614), "같은 모델, 같은 데이터. 검증 방식만 바꿨습니다.", font(KRB, 24), INK, seg(lt, 5.8, 6.6) * (1 - seg(lt, 8.4, 8.8)))
            text(img, (96, 614), "→ Walk-forward 평균 RMSE 약 0.1049, 단일 trajectory 한계를 명시", font(KRB, 24), ACC, seg(lt, 8.8, 9.4))
        elif name == "fw":
            text(img, (96, 130), "Five Weathers", med, INK, seg(lt, 0.0, 0.6))
            text(img, (98, 190), "기상·지형 위험을 반영한 UGV 편성·경로 추천", small, MUTED, seg(lt, 0.3, 0.9))
            z = 1.0 + 0.06 * (lt / dur); fw_w = 560; im = fw.resize((round(fw_w * z), round(fw_w * z * fw.height / fw.width)))
            cx, cy = (im.width - fw_w) // 2, 0; crop = im.crop((cx, cy, cx + fw_w, cy + round(fw_w * 0.62)))
            paste_card(img, crop, (664, 240), seg(lt, 0.4, 1.2))
            lines = [("ConvLSTM 직접 구현", ACC, 1.4), ("평균 오차는 지속성보다 낮음\n(18칸 중 18)", INK, 2.8),
                     ("강한 비 탐지는 더 나쁨\n→ 한계로 기록", INK, 4.6), ("구간이 겹치는 최적화 이득은\n단정하지 않음", INK, 6.4)]
            for k, (s, c, a0) in enumerate(lines):
                for j, ln in enumerate(s.split("\n")): text(img, (96, 250 + k * 92 + j * 30), ln, font(KRB, 24), c, seg(lt, a0, a0 + 0.7))
            text(img, (96, 620), "최종 프로젝트 최우수상", font(KRB, 22), ACC, seg(lt, 7.6, 8.4))
        elif name == "semi":
            text(img, (96, 130), "semi-ai · AI 운영 비서 \"이브\"", med, INK, seg(lt, 0.0, 0.6))
            text(img, (98, 190), "데이터/ML: 같은 seed면 같은 결과가 나오는 데이터 생성기", small, MUTED, seg(lt, 0.3, 0.9))
            clip_t = [2.0, 16.0, 32.0][min(2, int(lt // 4))] + (lt % 4)
            fidx = max(1, min(len(list(demo.glob("*.png"))), int(clip_t * FPS) + 1))
            paste_card(img, Image.open(demo / f"{fidx:04d}.png"), (96, 236), seg(lt, 0.4, 1.2))
            items = [("정답 절 인용", "73/75", 2.0), ("DB 시험", "47/47", 4.2), ("전 주소 호출 오류", "0건 / 129", 6.4), ("동시 100명 중앙값", "0.5초", 8.4)]
            for k, (lab, v, a0) in enumerate(items):
                yy = 236 + k * 92; a = seg(lt, a0, a0 + 0.6)
                text(img, (800, yy), lab, font(KR, 20), MUTED, a); text(img, (800, yy + 26), v, font(KRB, 40), ACC, a)
            text(img, (96, 614), "초안은 AI가, 확정은 사람이. 한계도 함께 기록했습니다.", font(KRB, 24), INK, seg(lt, 9.6, 10.4))
        elif name == "end":
            text(img, (96, 250), "좋은 숫자보다, 믿을 수 있는 숫자를.", big, INK, seg(lt, 0.2, 1.0))
            text(img, (98, 340), "이유림 · AI / 데이터 분석", small, ACC, seg(lt, 0.8, 1.5))
            text(img, (98, 400), "yurim6263.github.io   ·   github.com/yurim6263", font(MONO, 24), MUTED, seg(lt, 1.4, 2.0))
        if name in ("bearing", "fw", "semi") and fade_out < 1:
            img = Image.blend(img, Image.new("RGB", (W, H), BG), 1 - fade_out)
        chrome(img, t, si, label)
        img.save(frames / f"{i:05d}.png")
        if i % 120 == 0: print("frame", i, "/", n, flush=True)
    return frames

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--tmp", required=True); a = ap.parse_args()
    tmp = Path(a.tmp); tmp.mkdir(parents=True, exist_ok=True)
    frames = render(tmp)
    out = ROOT / "assets/reel"; out.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "%05d.png"), "-c:v", "libx264", "-crf", "24",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out / "showreel.mp4")], check=True)
    Image.open(frames / f"{int(9.5 * FPS):05d}.png").save(out / "poster.webp", "WEBP", quality=82)
    print("done", out)
