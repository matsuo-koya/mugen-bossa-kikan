# 書き出した音(walzer/artifacts/<名前>-wasm.wav)の大きさと、ドラムの立ち上がりが 8 分の格子に乗っているかを測る。使い方: python3 tools/hakaru.py 速さ 名前...
import sys, numpy as np, wave
def rd(f):
    w = wave.open(f); ch = w.getnchannels(); sw = w.getsampwidth(); sr = w.getframerate(); b = w.readframes(w.getnframes())
    if sw == 2: x = np.frombuffer(b, '<i2').astype(float) / 32768
    elif sw == 3:
        a = np.frombuffer(b, np.uint8).reshape(-1, 3); x = ((a[:, 0].astype(np.int32)) | (a[:, 1].astype(np.int32) << 8) | (a[:, 2].astype(np.int8).astype(np.int32) << 16)) / 8388608
    else: x = np.frombuffer(b, '<f4').astype(float)
    return x.reshape(-1, ch).mean(axis=1), sr
db = lambda v: 20 * np.log10(v + 1e-12)
bpm = float(sys.argv[1])
for na in sys.argv[2:]:
    m, sr = rd(f'walzer/artifacts/{na}-wasm.wav'); seg = m[int(sr * 2):int(sr * 40)]
    print(f"{na:10s} rms {db(np.sqrt(np.mean(seg ** 2))):6.1f} dB  peak {db(np.abs(m).max()):6.1f} dB", end='')
    if na.endswith('drums'):
        hachi = 60 / bpm / 2; w = int(sr * 0.003); e = np.convolve(np.abs(m), np.ones(w) / w, 'same'); d = np.diff(e); thr = d.max() * 0.12; on = []; last = -10 ** 9
        for i in np.where(d > thr)[0]:
            if i - last > int(sr * 0.05): on.append(i / sr)
            last = i
        on = np.array(on); on = on[(on > 1) & (on < 30)]; fr = on / hachi - np.round(on / hachi); f2 = (fr - np.median(fr) + 0.5) % 1 - 0.5
        print(f"  立ち上がり {len(on)} 個、格子からのずれ 中央 {np.median(np.abs(f2)) * hachi * 1000:.1f} ms 最大 {np.abs(f2).max() * hachi * 1000:.1f} ms", end='')
    print()
