"""Genera la voz de Podarín con acento andaluz a partir del guion del episodio.
Uso:  python voz.py <episodio> <salida.wav> [--voz es-ES-AlvaroNeural] [--tono +14Hz] [--ritmo +9%]
Cada frase puede llevar "voz": lo mismo que "t" pero escrito como suena (mismo número de palabras).
Guarda también <salida.wav>.json con los tiempos exactos de cada palabra, que usa motor.py.
Necesita: pip install edge-tts"""
import sys, os, ssl, json, asyncio, argparse, subprocess, importlib, wave
import numpy as np, edge_tts, edge_tts.communicate as C
A = argparse.ArgumentParser(); A.add_argument("ep"); A.add_argument("sal"); A.add_argument("--voz", default="es-ES-AlvaroNeural"); A.add_argument("--tono", default="+14Hz"); A.add_argument("--ritmo", default="+9%"); A = A.parse_args()
ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"; px = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"); SR = 44100
if os.path.exists(ca): C.SSL_CTX.load_verify_locations(ca)
ep = importlib.import_module(A.ep)
async def frase(i, g):
    tx = g.get("voz", g["t"]); k = g.get("modo", {})
    for intento in range(4):
        try:
            au, pa = b"", []
            async for c in edge_tts.Communicate(tx, A.voz, rate=k.get("ritmo", A.ritmo), pitch=k.get("tono", A.tono), boundary="WordBoundary", proxy=px).stream():
                if c["type"] == "audio": au += c["data"]
                elif c["type"] == "WordBoundary": pa.append((c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7, c["text"]))
            return au, pa
        except Exception as e: err = e; await asyncio.sleep(2 + 2 * intento)
    raise err
async def main():
    R = await asyncio.gather(*[frase(i, g) for i, g in enumerate(ep.GUION)]); pista, T, t = [], [], .05; pista.append(np.zeros(int(SR * .05), np.float32))
    for g, (au, pa) in zip(ep.GUION, R):
        # un punto de dibujo animado: sube tono y timbre a la vez sin cambiar la duración
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-af", "rubberband=pitch=1.07:formant=shifted", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=au, capture_output=True, check=True).stdout, np.float32)
        v = np.abs(x) > .012; a = max(0, np.argmax(v) - int(.03 * SR)); b = min(len(x), len(x) - np.argmax(v[::-1]) + int(.06 * SR)); q = x[a:b]; d = a / SR; ps = g["t"].split(); pv = g.get("voz", g["t"]).split(); assert len(ps) == len(pv), (ps, pv)
        w = [(max(0, i - d) + t, max(0, f - d) + t) for i, f, _ in pa]
        if len(w) != len(ps): print("aviso: palabras distintas, tiempos a ojo en:", g["t"], [p[2] for p in pa]); w = None
        T.append(dict(ini=t, fin=t + len(q) / SR, palabras=w)); h = np.zeros(int(SR * g.get("pausa", .16)), np.float32); pista += [q, h]; t += (len(q) + len(h)) / SR
    y = np.concatenate(pista); y = y / np.abs(y).max() * .9; f = wave.open(A.sal, "wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y * 32767).astype(np.int16).tobytes()); f.close(); json.dump(T, open(A.sal + ".json", "w")); print("voz lista:", round(t, 1), "s")
asyncio.run(main())
