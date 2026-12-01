import sys, json, numpy as np, librosa, soundfile as sf
def analyse(path, words_json=None, lang=None):
    y, sr = sf.read(path); y = y.mean(1) if y.ndim > 1 else y
    y = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000); sr = 16000
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=300, sr=sr, frame_length=1024, hop_length=160)
    f0 = f0[vf & ~np.isnan(f0)]
    st = 12 * np.log2(f0 / np.median(f0))
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=160)[0]
    act = rms > 0.1 * np.percentile(rms, 95)
    # syllable rate from energy-envelope peaks during voiced speech
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=160)
    peaks = librosa.util.peak_pick(env, pre_max=3, post_max=3, pre_avg=5, post_avg=5, delta=0.5, wait=8)
    speech_s = act.sum() * 0.01
    return dict(median_hz=round(float(np.median(f0)), 1), pitch_sd_semitones=round(float(np.std(st)), 2),
                pitch_range_p5_p95=round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1),
                speech_time_s=round(speech_s, 1), syll_per_s=round(len(peaks) / speech_s, 2),
                loud_dynamics_db=round(float(np.std(20 * np.log10(rms[act] + 1e-9))), 1))
for p in sys.argv[1:]: print(p.split('/')[-1], analyse(p))
