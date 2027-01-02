"""La voz de Podarín: de dibujo animado, clara y siempre la misma (Qwen3-TTS, licencia Apache 2.0).
Uso:  python voz.py <episodio> <salida.wav> [--tomas 4] [--minimo 2] [--dibujo 1.14] [--ritmo 1.0] [--solo 3,7]
Imita piezas/voz_podarin.wav, una voz inventada que no es de nadie. Cada frase se graba, se transcribe para
comprobar que se entiende y se repite si sale mal. De las tomas buenas se queda con la más expresiva. --dibujo la acelera como una cinta (más aguda y pequeña, sin sonar robótica); 1 la deja natural.
Guarda <salida.wav>.json con el tiempo de cada palabra.
Si una frase se pronuncia distinto de como se escribe, añadir "voz": lo mismo que "t" escrito como suena (mismo número de palabras).
Necesita: pip install qwen-tts faster-whisper opencv-python-headless   (unos 5 GB de modelos la primera vez; 5-10 min por vídeo)"""
import sys, os, gc, json, time, argparse, importlib, difflib, subprocess, unicodedata, re
import numpy as np
A = argparse.ArgumentParser(); A.add_argument("ep"); A.add_argument("sal"); A.add_argument("--tomas", type=int, default=4); A.add_argument("--minimo", type=int, default=2); A.add_argument("--dibujo", type=float, default=1.14); A.add_argument("--ritmo", type=float, default=1.0); A.add_argument("--solo"); A = A.parse_args()
BUENA = .84; HERE = os.path.dirname(os.path.abspath(__file__)); MD = os.environ.get("PODARIN_MODELOS", ""); SR = 44100
GUION = importlib.import_module(A.ep).GUION; TMP = A.sal + "_tomas"; os.makedirs(TMP, exist_ok=True)
def norm(t): t = unicodedata.normalize("NFD", t.lower()); return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip()
def laxo(w):
    """iguala lo escrito y lo dicho en andaluz: er/el, asúca/azúcar, tó/todo, cuñao/cuñado, do/dos"""
    w = norm(w).replace(" ", ""); w = {"para": "pa", "2": "do", "1": "uno", "todo": "to", "nada": "na", "yo": "illo", "hijo": "illo"}.get(w, w); w = re.sub(r"ad([oa])s?$", r"a\1", w); w = re.sub(r"(?<=[a-z])s$", "", w); w = re.sub(r"c(?=[ei])|z", "s", w).replace("h", ""); w = re.sub(r"[lr](?=[^aeioulr])", "l", w); return re.sub(r"(?<=[aeiou])r$", "", w) if len(w) > 3 else re.sub(r"r$", "l", w)
def normal(w): w = norm(w).replace(" ", ""); return {"2": "dos", "1": "uno"}.get(w, w)
def leer(p, sr, ex=()): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, *ex, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def recorta(x, sr):
    v = np.convolve(np.abs(x), np.ones(sr // 100) / (sr // 100), "same") > .012 * max(.2, np.abs(x).max()); a = max(0, int(np.argmax(v)) - int(.03 * sr)); b = min(len(x), len(x) - int(np.argmax(v[::-1])) + int(.10 * sr)); return x[a:b]
def nota(p, g):
    """parecido entre lo que se oye y el guion (0..1) y tiempos de palabra"""
    L_ = laxo if "voz" in g else normal; x = leer(p, 16000); s, _ = W.transcribe(x, language="es", word_timestamps=True, beam_size=5, initial_prompt="Hola, soy Podarín. Finiquito, albahaca, brotes, cuñado."); w = [(L_(q.word), q.start, q.end) for k in s for q in k.words]
    ps = [L_(q) for q in g["t"].split()]; r = difflib.SequenceMatcher(None, " ".join(ps), " ".join(q[0] for q in w)).ratio(); d = len(x) / 16000; pal = [None] * len(ps)
    for a, b, n in difflib.SequenceMatcher(None, ps, [q[0] for q in w], autojunk=False).get_matching_blocks():
        for k in range(n): pal[a + k] = [w[b + k][1], w[b + k][2]]
    i = 0                                   # rellena las que no casan, repartiendo el hueco
    while i < len(pal):
        if pal[i] is None:
            j = i
            while j < len(pal) and pal[j] is None: j += 1
            a = pal[i - 1][1] if i else .03; b = pal[j][0] if j < len(pal) else d - .08; L = np.array([len(q) + 1. for q in ps[i:j]]); c = a + np.concatenate([[0], np.cumsum(L)]) / L.sum() * max(.05, b - a)
            for k in range(i, j): pal[k] = [float(c[k - i]), float(c[k - i + 1])]
            i = j
        else: i += 1
    vel = len(norm(g["t"])) / d; return r - (.25 if vel < 8 or vel > 24 else 0), pal, d
def recorrido(p):
    """semitonos entre lo más grave y lo más agudo: cuánto actúa la voz"""
    x = leer(p, 16000); x = x / np.abs(x).max(); o = []
    for i in range(0, len(x) - 800, 240):
        s = x[i:i + 800]
        if np.sqrt((s ** 2).mean()) < .04: continue
        s = s - s.mean(); c = np.correlate(s, s, "full")[799:]; k = np.argmax(c[27:220]) + 27
        if c[k] > .5 * c[0]: o.append(12 * np.log2(16000 / k))
    return float(np.percentile(o, 95) - np.percentile(o, 5)) if len(o) > 8 else 0.
valor = lambda b: min(b[0], .93) + .012 * min(b[4], 16)
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
E_ = os.path.join(TMP, "elegidas.json"); best = {int(k): v for k, v in json.load(open(E_)).items()} if os.path.exists(E_) else {}
pend = [int(v) for v in A.solo.split(",")] if A.solo else [i for i in range(len(GUION)) if i not in best or best[i][0] < BUENA]
for i in pend if A.solo else []: best.pop(i, None)
if pend:
    torch.set_num_threads(os.cpu_count() or 4)
    W = WhisperModel(os.path.join(MD, "whisper") if MD else "small", device="cpu", compute_type="int8")
    M = Qwen3TTSModel.from_pretrained(os.path.join(MD, "base") if MD else "Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
    pr = M.create_voice_clone_prompt(ref_audio=os.path.join(HERE, "piezas", "voz_podarin.wav"), ref_text=open(os.path.join(HERE, "piezas", "voz_podarin.txt")).read().strip())
for n in range(A.tomas):
    if not pend: break
    t = time.time()
    for z in range(0, len(pend), 3):        # de 3 en 3: más a la vez agota la memoria
        lote = pend[z:z + 3]; torch.manual_seed(int(time.time()) % 99991); tx = [GUION[i].get("voz", GUION[i]["t"]) for i in lote]
        with torch.inference_mode(): au, sr = M.generate_voice_clone(text=tx, language=["Spanish"] * len(tx), voice_clone_prompt=pr * len(tx) if isinstance(pr, list) else pr, max_new_tokens=170)
        for i, x in zip(lote, au):
            p = os.path.join(TMP, f"{i:02d}_{int(time.time())}_{n}.wav"); sf.write(p, recorta(np.asarray(x, np.float32), sr), sr); r, pal, d = nota(p, GUION[i]); q = [r, p, pal, d, recorrido(p)]; print(f"toma {n + 1} frase {i:2d} nota {r:.2f} gracia {q[4]:4.1f} {d:4.1f} s", flush=True)
            if i not in best or valor(q) > valor(best[i]): best[i] = q
        del au; gc.collect(); json.dump(best, open(E_, "w"))
    pend = [i for i in pend if best[i][0] < BUENA or n + 1 < A.minimo]; print(f"-- {time.time() - t:.0f} s, por repetir: {pend}", flush=True)
pista, T, t = [np.zeros(int(SR * .05), np.float32)], [], .05
for i, g in enumerate(GUION):
    r, p, pal, d, _ = best[i]; v = A.ritmo * A.dibujo; x = leer(p, SR, ("-af", f"asetrate={round(sf.info(p).samplerate * A.dibujo)}" + (f",aresample=48000,rubberband=tempo={A.ritmo}" if A.ritmo != 1 else ""))); x = x / (np.sqrt((x[np.abs(x) > .02] ** 2).mean()) + 1e-6) * .13; h = np.zeros(int(SR * g.get("pausa", .14)), np.float32)
    f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); T.append(dict(ini=t, fin=t + len(x) / SR, palabras=[[t + a / v, t + b / v] for a, b in pal])); pista += [x, h]; t += (len(x) + len(h)) / SR
y = np.concatenate(pista); y = np.tanh(y / np.abs(y).max() * 1.1) * .9; sf.write(A.sal, y, SR); json.dump(T, open(A.sal + ".json", "w")); print("voz lista:", round(t, 1), "s · nota mínima", round(min(b[0] for b in best.values()), 2))
