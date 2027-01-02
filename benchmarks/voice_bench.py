#!/usr/bin/env python3
"""The same 30 phrases in every voice, for blind listening.

    PY=.cache/venv/bin/python
    $PY voice_bench.py say ru piper-denis ...   speak the phrases; without names, every voice of the language
    $PY voice_bench.py check ru                 how well a recognizer understands each voice, pitch, speed
    $PY voice_bench.py check el --by cohere-nano   the same by another recognizer, and the longest pause
    $PY voice_bench.py phone M2101K7AG          lay out the sound collected by phone/run_phone.py, then `check` it
    $PY voice_bench.py page                     one page with hidden names; the key stays in out/voices/key.json
    $PY voice_bench.py page --greek             the second page: Greek only, seven voices
    $PY voice_bench.py site                     samples for the documentation site
    $PY voice_bench.py selftest

The models run with the network closed (sandbox-exec). Times are from the Mac and say nothing about phones.
Piper gets its sounds from the espeak-ng program installed on this Mac. It is GPL and only used here.
Silero has no digits and no stress of its own: it gets numbers as words and stress from Pokka's dictionary.
"""
import argparse
import base64
import gzip
import json
import os
import random
import re
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from asr_bench import MODELS, ROOT, measure

OUT = ROOT / "benchmarks" / "out" / "voices"
PHRASES = json.loads((ROOT / "benchmarks/fixtures/voice-phrases.json").read_text())["phrases"]
SUPERTONIC = {f"supertonic-{i}": ("supertonic", i) for i in range(10)}
VOICES = {
    "el": {**SUPERTONIC, **{f"supertonic-{i}-{n}steps": ("supertonic", i, n) for i in (8, 4) for n in (5, 4, 3, 2)}, "piper-rapunzelina": ("piper", "el/el_GR/rapunzelina/medium/el_GR-rapunzelina-medium", 0),
           "pocket-eleni": ("pocket", "eleni"), "pocket-kostas": ("pocket", "kostas")},
    "ru": {**SUPERTONIC, "piper-denis": ("piper", "ru/ru_RU/denis/medium/ru_RU-denis-medium", 0),
           "piper-natasha": ("piper", "ru/ru_RU/natasha/medium/ru_RU-natasha-medium", 0),
           "pokka-m": ("pokka", "ru"), "pokka-f": ("pokka", "ru-f"),
           **{f"silero-{n}": ("silero", i) for n, i in (("ekaterina", 16), ("vika", 18), ("dmitriy", 14), ("roman", 43), ("eduard", 58), ("zinaida", 57))}},
    "en": {**SUPERTONIC, **{f"pokka-{v}": ("pokka", v) for v in ("en-us-f", "en-us-m2", "en-gb-f", "en-gb-m2")}},
    "es": {**SUPERTONIC, "piper-sharvard-m": ("piper", "es/es_ES/sharvard/medium/es_ES-sharvard-medium", 0),
           "piper-sharvard-f": ("piper", "es/es_ES/sharvard/medium/es_ES-sharvard-medium", 1),
           "pokka-m": ("pokka", "es-m"), "pokka-f": ("pokka", "es")},
}
WORDS = {"45": "сорок пять", "85 000": "восемьдесят пять тысяч", "7:45": "семь сорок пять", "15%": "пятнадцать процентов",
         "3 марта": "третьего марта", "1987 году": "тысяча девятьсот восемьдесят седьмом году", "2 таб": "две таб", "8 часов": "восемь часов"}


def supertonic(lang, sid, steps=8):
    import sherpa_onnx as s
    h = str(MODELS / "csukuangfj2/sherpa-onnx-supertonic-3-tts-int8-2026-05-11") + "/"
    model = s.OfflineTtsSupertonicModelConfig(h + "duration_predictor.int8.onnx", h + "text_encoder.int8.onnx", h + "vector_estimator.int8.onnx",
                                              h + "vocoder.int8.onnx", h + "tts.json", h + "unicode_indexer.bin", h + "voice.bin")
    tts = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=model, num_threads=4)))

    def say(text):
        g = s.GenerationConfig()
        g.sid, g.num_steps, g.speed, g.extra = sid, steps, 1.0, {"lang": lang}
        a = tts.generate(text, g)
        return a.samples, a.sample_rate
    return say


def piper(lang, name, speaker):
    import numpy as np
    import onnxruntime as ort
    path = MODELS / "rhasspy/piper-voices" / (name + ".onnx")
    conf, model = json.loads(Path(str(path) + ".json").read_text()), ort.InferenceSession(str(path))
    ids, inf = conf["phoneme_id_map"], conf["inference"]

    def sounds(text):
        # espeak drops punctuation, the voice needs it: speak clause by clause
        result = ""
        for clause, mark in re.findall(r"([^.,!?;:]+(?:[.,:]\d+[^.,!?;:]*)*)([.,!?;:]*)", text):
            out = subprocess.run(["espeak-ng", "-q", "--ipa", "-v", conf["espeak"]["voice"], clause.strip("¿¡ ")], capture_output=True, text=True, check=True).stdout
            result += re.sub(r"\([a-z-]+\)", "", " ".join(out.split())) + (mark[:1] + " " if mark else "")
        return result.strip()

    def say(text):
        import unicodedata
        seq = [1, 0]
        for c in unicodedata.normalize("NFD", sounds(text)):
            if c in ids:
                seq += [*ids[c], 0]
        seq.append(2)
        feed = {"input": np.array([seq], np.int64), "input_lengths": np.array([len(seq)], np.int64),
                "scales": np.array([inf["noise_scale"], inf["length_scale"], inf["noise_w"]], np.float32)}
        if conf["num_speakers"] > 1:
            feed["sid"] = np.array([speaker], np.int64)
        return model.run(None, feed)[0].squeeze(), conf["audio"]["sample_rate"]
    return say


def pokka(lang, voice):
    from pokka import PokkaTTS
    tts = PokkaTTS.from_pretrained(str(MODELS / "bgub/pokka/pokka-mini-q8"), backend="cpu")

    def say(text):
        return tts.generate(text, lang=lang, voice=voice)[0], tts.SAMPLE_RATE
    return say


def pocket(lang, voice):
    """Greek Pocket TTS, step by step as in the pocket-tts library: voice sample, text, then frames of 80 ms."""
    import numpy as np
    import onnxruntime as ort
    import sentencepiece
    import soundfile as sf
    h = MODELS / "iezekiel/pocket-tts-greek-onnx/onnx/greek"
    conf = json.loads((h / "bundle.json").read_text())
    o = ort.SessionOptions()
    o.intra_op_num_threads = 4
    main, flow, decoder, encoder, texts = (ort.InferenceSession(str(h / f"{n}_int8.onnx"), o) for n in ("flow_lm_main", "flow_lm_flow", "mimi_decoder", "mimi_encoder", "text_conditioner"))
    tokens = sentencepiece.SentencePieceProcessor(model_file=str(h / conf["tokenizer_file"]))
    fill = {"nan": np.nan, "empty": 0, "zeros": 0, "ones": 1}

    def fresh(manifest):
        return {m["input_name"]: np.full(m["shape"], fill[m["fill"]], m["dtype"]) for m in manifest}

    def step(model, state, **feed):
        names = [x.name for x in model.get_outputs()]
        out = dict(zip(names, model.run(None, {**feed, **state})))
        state.update({k[4:]: v for k, v in out.items() if k.startswith("out_")})
        return out

    nothing, silent = np.zeros((1, 0, 32), np.float32), np.zeros((1, 0, 1024), np.float32)
    sample, rate = sf.read(MODELS / f"myned-ai/pocket-tts-greek/voices/{voice}.wav", dtype="float32")
    assert rate == conf["sample_rate"]
    sample = sample[:len(sample) // 1920 * 1920]
    bos = np.load(h / conf["bos_before_voice_file"]).reshape(1, -1, 1024).astype(np.float32)
    heard = np.concatenate([bos, encoder.run(None, {"audio": sample[None, None]})[0]], 1)
    ready = fresh(conf["flow_lm_state_manifest"])
    step(main, ready, sequence=nothing, text_embeddings=heard)
    chance = np.random.default_rng(1)

    def say(text):
        text = text[0].upper() + text[1:]
        state, sound_state = dict(ready), fresh(conf["mimi_state_manifest"])
        ids = np.array([tokens.encode(text)], np.int64)
        step(main, state, sequence=nothing, text_embeddings=texts.run(None, {"token_ids": ids})[0])
        last, left, sound = np.full((1, 1, 32), np.nan, np.float32), None, []
        for _ in range(int(ids.shape[1] / 3 * 12.5 + 25)):  # the library's limit: a third of a second per token and 2 s more
            out = step(main, state, sequence=last, text_embeddings=silent)
            if left is None and out["eos_logit"].item() > -4:
                left = 5 if len(text.split()) <= 4 else 3
            x = chance.normal(0, conf["temperature"] ** .5, (1, 32)).astype(np.float32)
            x = x + flow.run(None, {"c": out["conditioning"], "s": np.zeros((1, 1), np.float32), "t": np.ones((1, 1), np.float32), "x": x})[0]
            last = x[None]
            sound.append(step(decoder, sound_state, latent=last)["audio_frame"].ravel())
            if left is not None:
                left -= 1
                if left <= 0:
                    break
        else:
            print("no end of speech:", text)
        return np.concatenate(sound), rate
    return say


def stressed(text, known):
    def mark(m):
        w = m[0]
        at = known.get(w.lower())
        return w if at is None or sum(c in "аеёиоуыэюя" for c in w.lower()) < 2 else w[:at] + "+" + w[at:]
    return re.sub(r"[а-яёА-ЯЁ]+", mark, text)


def silero_ids(text, known):
    # Table and special marks: frontend.json of LeCogito/tts-silero-v5-cis-base
    ids = {c: i + 2 for i, c in enumerate("|!'+,-.:;?hабвгдежзийклмнопрстуфхцчшщъыьэюяёєіїјўґғҕҗҙқҝҡңҥҫүұҳҷҹһӑӗәӝӟӣӥӧөӯӱӳӵӏ—… ")}
    for a, b in WORDS.items():
        text = text.replace(a, b)
    return [2, *(ids[c] for c in stressed(text, known).lower() if c in ids), 1]


def stress():
    return json.load(gzip.open(MODELS / "bgub/pokka/pokka-mini-q8/assets/ru_stress.json.gz"))


def silero(lang, speaker):
    import numpy as np
    import onnxruntime as ort
    from scipy.signal import istft
    h = MODELS / "ttsfree/silero-v5-cis-base-nostress-onnx"
    acoustic, vocoder = (ort.InferenceSession(str(h / f"{n}.fp16.onnx")) for n in ("acoustic", "vocoder"))
    known = stress()

    def say(text):
        seq = silero_ids(text, known)
        one = np.ones((1, len(seq)), np.float32)
        mel, _ = acoustic.run(None, {"sequence": np.array([seq]), "speaker_ids": np.array([speaker]), "durs_rate": one, "pitch_coefs": one})
        mag, x, y = vocoder.run(None, {"mel": mel})
        # 1201 bins give a window of 2400; the step of 600 is our reading, it gives a normal pace of speech
        return istft((mag * (x + 1j * y))[0], 48000, "hann", 2400, 1800, input_onesided=True)[1].astype("float32"), 48000
    return say


def pocket_files(voice, folder):
    """Greek Pocket TTS for a phone: the models, the voice already encoded, and the list of states as plain text."""
    import numpy as np
    import onnxruntime as ort
    import soundfile as sf
    h = MODELS / "iezekiel/pocket-tts-greek-onnx/onnx/greek"
    conf = json.loads((h / "bundle.json").read_text())
    sample, _ = sf.read(MODELS / f"myned-ai/pocket-tts-greek/voices/{voice}.wav", dtype="float32")
    sample = sample[:len(sample) // 1920 * 1920]
    heard = ort.InferenceSession(str(h / "mimi_encoder_int8.onnx")).run(None, {"audio": sample[None, None]})[0]
    np.concatenate([np.load(h / conf["bos_before_voice_file"]).reshape(1, -1, 1024), heard], 1).astype("<f4").tofile(folder / "voice.f32")
    (folder / "state.txt").write_text("".join(f"{model} {m['input_name']} {m['dtype']} {m['fill']} {' '.join(map(str, m['shape']))}\n"
                                              for model, key in (("main", "flow_lm_state_manifest"), ("decoder", "mimi_state_manifest")) for m in conf[key]))
    return {"main": h / "flow_lm_main_int8.onnx", "flow": h / "flow_lm_flow_int8.onnx", "decoder": h / "mimi_decoder_int8.onnx", "texts": h / "text_conditioner_int8.onnx"}


def numbers(lang, name):
    """What a phone gets instead of text, one line per phrase: the text is prepared here, and the phone only speaks."""
    import unicodedata
    kind, voice, *_ = VOICES[lang][name]
    if kind == "pocket":
        import sentencepiece
        tokens = sentencepiece.SentencePieceProcessor(model_file=str(MODELS / "iezekiel/pocket-tts-greek-onnx/onnx/greek/tokenizer.model"))
        return [" ".join(map(str, [5 if len(x.split()) <= 4 else 3, *tokens.encode(x[0].upper() + x[1:])])) for x in (p[lang] for p in PHRASES)]
    if kind == "silero":
        known = stress()
        return [" ".join(map(str, silero_ids(p[lang], known))) for p in PHRASES]
    if kind == "supertonic":  # the part of sherpa-onnx's text preparation that our phrases need
        import numpy as np
        table = np.fromfile(MODELS / "csukuangfj2/sherpa-onnx-supertonic-3-tts-int8-2026-05-11/unicode_indexer.bin", np.int32)
        return [" ".join(str(table[ord(c)]) for c in f"<{lang}>{unicodedata.normalize('NFKD', p[lang].strip())}</{lang}>") for p in PHRASES]
    from pokka import PokkaTTS
    tts = PokkaTTS.from_pretrained(str(MODELS / "bgub/pokka/pokka-mini-q8"), backend="cpu")
    engine, parts = tts.model.engine, []

    class Listen:
        def __getattr__(self, name):
            return getattr(engine, name)

        def synthesize_with_latents(self, ids, latents, **k):
            assert (k["chunk_frames"], k["seed"], k["temp"]) == (4, 470, 0.25), k  # what bench_pokka_speak uses
            parts.append(" ".join(map(str, [k["max_steps"], k["max_silence_samples"] or 0, *ids])))
            return engine.synthesize_with_latents(ids, latents, **k)

    tts.model.engine, lines = Listen(), []
    for p in PHRASES:
        parts.clear()
        tts.generate(p[lang], lang=lang, voice=voice)
        lines.append("|".join(parts))
    return lines


def say(a):
    if not os.environ.get("VOICES_OFFLINE"):
        rule = "(version 1)(allow default)(deny network*)"
        sys.exit(subprocess.run(["sandbox-exec", "-p", rule, sys.executable, *sys.argv], env={**os.environ, "VOICES_OFFLINE": "1", "ORT_DISABLE_TELEMETRY": "1", "HF_HUB_OFFLINE": "1"}).returncode)
    import numpy as np
    import soundfile as sf
    for name in a.voices or VOICES[a.lang]:
        kind, *args = VOICES[a.lang][name]
        speak, folder, log = globals()[kind](a.lang, *args), OUT / a.lang / name, []
        folder.mkdir(parents=True, exist_ok=True)
        speak(PHRASES[0][a.lang])  # the first run is slower and is not counted
        for p in PHRASES:
            start = time.perf_counter()
            sound, rate = speak(p[a.lang])
            spent, sound = time.perf_counter() - start, np.asarray(sound, np.float32)
            sf.write(folder / f"{p['id']}.wav", sound / max(1, abs(sound).max()), rate, subtype="PCM_16")
            log.append({"id": p["id"], "ms": round(spent * 1000, 1), "seconds": round(len(sound) / rate, 2)})
        (folder / "log.json").write_text(json.dumps(log))
        print(a.lang, name, f"{sum(x['ms'] for x in log) / 1000:.1f} s of work for {sum(x['seconds'] for x in log):.0f} s of sound", flush=True)


def pitch(pcm, rate=16000):
    """Median voice pitch in Hz by autocorrelation."""
    import numpy as np
    found = []
    for i in range(0, len(pcm) - 1024, 800):
        w = pcm[i:i + 1024] * np.hanning(1024)
        if (w ** 2).mean() < 1e-4:
            continue
        c = np.correlate(w, w, "full")[1023:]
        k = rate // 400 + int(c[rate // 400:rate // 65].argmax())
        if c[k] > .4 * c[0]:
            found.append(rate / k)
    return statistics.median(found) if found else 0


def check_by(a):
    """The same check by another recognizer of asr_bench.py, and the longest pause inside a phrase."""
    import tempfile

    import numpy as np
    import soundfile as sf
    from scipy.signal import resample_poly

    from asr_bench import ENGINE
    folders = [f for f in sorted((OUT / a.lang).iterdir()) if (f / "log.json").exists() and (not a.voices or f.name in a.voices)]
    with tempfile.TemporaryDirectory() as d:
        files, pauses = [], {f: [] for f in folders}
        for f in folders:
            for p in PHRASES:
                x, rate = sf.read(f / f"{p['id']}.wav", dtype="float32")
                x = resample_poly(x, 160, rate // 100)
                level = [float(np.sqrt((x[i:i + 320] ** 2).mean())) for i in range(0, len(x) - 320, 320)]
                on = [i for i, v in enumerate(level) if v > max(level) / 50]
                pauses[f].append(max([b - a - 1 for a, b in zip(on, on[1:])] or [0]) * .02)
                files.append(f"{d}/{f.name}_{p['id']}.wav")
                sf.write(files[-1], np.concatenate([np.zeros(4800), x, np.zeros(8000)]), 16000, subtype="PCM_16")
        heard = [text for text, _ in ENGINE[a.by][0](a.by, a.lang, files)]
    for i, f in enumerate(folders):
        t = measure([{"reference": p[a.lang], "output": x} for p, x in zip(PHRASES, heard[i * len(PHRASES):])], a.lang)
        print(f"{a.lang} {f.name:<20} {a.by} misheard {100 * t['errors'] / t['words']:5.1f}%, numbers lost {t['numbersMissed']}/{t['numbers']}, longest pause {max(pauses[f]):.2f} s")


def check(a):
    if a.by:
        return check_by(a)
    import numpy as np
    import soundfile as sf
    from scipy.signal import resample_poly

    from chunk_bench import TinyASR, plain
    asr = TinyASR(a.lang, 4)
    for folder in sorted((OUT / a.lang).iterdir()):
        if a.voices and folder.name not in a.voices:
            continue
        if not (folder / "log.json").exists():
            continue
        data, pitches, log = [], [], json.loads((folder / "log.json").read_text())
        for p in PHRASES:
            x, rate = sf.read(folder / f"{p['id']}.wav", dtype="float32")
            x = resample_poly(x, 160, rate // 100).astype(np.float32)
            pitches.append(pitch(x))
            data.append({"id": p["id"], "reference": p[a.lang], "output": plain(asr(np.concatenate([np.zeros(4800, np.float32), x, np.zeros(8000, np.float32)])))})
        (folder / "heard.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
        t, sound = measure(data, a.lang), sum(x["seconds"] for x in log)
        print(f"{a.lang} {folder.name:<20} misheard {100 * t['errors'] / t['words']:5.1f}%, numbers lost {t['numbersMissed']}/{t['numbers']}, "
              f"{statistics.median(pitches):4.0f} Hz, {sound:4.0f} s of speech, work/sound {sum(x['ms'] for x in log) / 1000 / sound:.3f}")


PAGE = """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Голоса Akovio: слепое прослушивание</title>
<style>
:root{color-scheme:light dark;--bg:#f7f7f5;--card:#fff;--ink:#1d1f22;--dim:#63686f;--line:#dcdedb;--on:#0b6b57;--onink:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#16181a;--card:#202326;--ink:#eceeef;--dim:#a2a8ae;--line:#363b40;--on:#57c9ab;--onink:#10211c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.45 system-ui,sans-serif}main{max-width:720px;margin:auto;padding:20px 16px 120px}
h1{font-size:24px;margin:0 0 8px}h2{font-size:19px;margin:28px 0 8px}p{margin:0 0 12px}.dim{color:var(--dim);font-size:15px}
button{font:inherit;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:10px;min-height:44px;min-width:44px;padding:6px 14px;cursor:pointer}
button:focus-visible{outline:3px solid var(--on);outline-offset:2px}button[aria-pressed=true],button.now{background:var(--on);color:var(--onink);border-color:var(--on)}
.row{display:flex;flex-wrap:wrap;gap:8px}.phrase,.voice{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 0 12px}.phrase b{display:block;font-size:19px;margin:0 0 12px;font-weight:600}
.voice .row{align-items:center}.voice strong{flex-basis:100%}textarea{width:100%;margin-top:10px;font:inherit;color:inherit;background:transparent;border:1px solid var(--line);border-radius:10px;padding:8px;min-height:44px}
#out{display:none;min-height:160px}
</style><main><h1>Какой голос вам нравится?</h1>
<p>Названия скрыты. Слушайте одну фразу разными голосами, потом поставьте оценки. В каждом языке буквы означают разные голоса.</p>
<div class="row" id="langs"></div>
<h2>Фраза <span id="n"></span> из 30</h2><div class="phrase"><b id="text"></b><div class="row" id="play"></div></div>
<div class="row"><button id="prev">← Назад</button><button id="next">Дальше →</button></div>
<h2>Оценки</h2><p class="dim">1 — слушать нельзя, 5 — слушал бы час. Оценки хранятся только на этом устройстве.</p><div id="voices"></div>
<button id="copy">Показать мои ответы</button><textarea id="out" readonly aria-label="Мои ответы"></textarea></main>
<script>
const D=__DATA__,N={ru:"Русский",en:"Английский",el:"Греческий",es:"Испанский"},$=i=>document.getElementById(i),A=new Audio();
let L=Object.keys(D.sounds)[0],P=0,S={};try{S=JSON.parse(localStorage.akovioVoices||"{}")}catch(e){}
const keep=()=>{try{localStorage.akovioVoices=JSON.stringify(S)}catch(e){}},of=v=>(S[L+v]??={});
function btn(t,f,on){const b=document.createElement("button");b.textContent=t;b.onclick=()=>f(b);if(on!==undefined)b.setAttribute("aria-pressed",on);return b}
function play(v,b){document.querySelectorAll(".now").forEach(x=>x.classList.remove("now"));b.classList.add("now");A.src="data:audio/mp4;base64,"+D.sounds[L][v][P];A.onended=()=>b.classList.remove("now");A.play()}
function draw(){A.pause();$("langs").replaceChildren(...Object.keys(D.sounds).map(l=>btn(N[l],()=>{L=l;draw()},l===L)));
$("n").textContent=P+1;$("text").textContent=D.phrases[P][L];$("text").lang=L;
$("play").replaceChildren(...Object.keys(D.sounds[L]).map(v=>{const b=btn(v,b=>play(v,b));b.setAttribute("aria-label","Слушать голос "+v);return b}));
$("voices").replaceChildren(...Object.keys(D.sounds[L]).map(v=>{const c=document.createElement("div"),r=document.createElement("div"),s=document.createElement("strong"),t=document.createElement("textarea");
c.className="voice";r.className="row";s.textContent="Голос "+v;r.append(s,...[1,2,3,4,5].map(k=>{const b=btn(k,()=>{of(v).mark=k;keep();r.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x===b))},of(v).mark===k);b.setAttribute("aria-label","Голос "+v+", оценка "+k);return b}));
t.placeholder="Что не понравилось (можно пропустить)";t.setAttribute("aria-label","Заметка о голосе "+v);t.value=of(v).note||"";t.oninput=()=>{of(v).note=t.value;keep()};c.append(r,t);return c}))}
$("prev").onclick=()=>{P=(P+29)%30;draw()};$("next").onclick=()=>{P=(P+1)%30;draw()};
$("copy").onclick=()=>{const o=$("out");o.value=Object.keys(D.sounds).map(l=>N[l]+": "+(Object.keys(D.sounds[l]).filter(v=>S[l+v]?.mark||S[l+v]?.note).map(v=>v+" "+(S[l+v].mark||"—")+(S[l+v].note?" ("+S[l+v].note+")":"")).join(", ")||"не слушал")).join("\\n");o.style.display="block";o.focus();o.select();navigator.clipboard?.writeText(o.value).catch(()=>{})};
draw();
</script></html>"""
# What goes to the page: the best understood man and woman of every engine, see `check`.
SHOWN = {"ru": ["supertonic-4", "supertonic-5", "piper-denis", "piper-natasha", "pokka-m", "pokka-f", "silero-ekaterina", "silero-eduard"],
         "en": ["supertonic-3", "supertonic-5", "pokka-en-us-f", "pokka-en-us-m2", "pokka-en-gb-f", "pokka-en-gb-m2"],
         "el": ["supertonic-0", "supertonic-4", "supertonic-6", "supertonic-8", "piper-rapunzelina"],
         "es": ["supertonic-3", "supertonic-5", "piper-sharvard-m", "piper-sharvard-f", "pokka-m", "pokka-f"]}


# A later page: Greek again with the voices that came after the first page. New letters, so nobody can tell which are new.
GREEK = {"el": [*SHOWN["el"], "pocket-eleni", "pocket-kostas"]}


def loudness(wav):
    """Gain in dB that brings a recording to -20 LUFS. Otherwise the louder voice wins."""
    level = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "apad=pad_dur=1,ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return -20 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", level)[-1])


def site(_):
    """Samples for the documentation site: the voices and phrases of docs/data/voices.json."""
    data, folder = json.loads((ROOT / "docs/data/voices.json").read_text()), ROOT / "docs/public/voices"

    def write(job):
        v, p = job
        wav, mp3 = OUT / v["lang"] / v["id"] / f"{p['id']}.wav", folder / v["lang"] / f"{v['id']}-{p['id']}.mp3"
        mp3.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", wav, "-map_metadata", "-1", "-af", f"volume={loudness(wav)}dB,alimiter=limit=0.9:level=false",
                        "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "48k", "-metadata", "comment=Machine-generated speech", mp3], check=True)
        return mp3.stat().st_size
    with ThreadPoolExecutor(6) as pool:
        sizes = list(pool.map(write, [(v, p) for v in data["voices"] for p in data["phrases"]]))
    print(len(sizes), "samples", f"{sum(sizes) / 1e6:.1f} MB")


def phone(a):
    """out/phone/PHONE/sound as voices named voice@PHONE. Number 0 is the warm-up."""
    import numpy as np
    import soundfile as sf
    home = ROOT / "benchmarks/out/phone" / a.name
    for run in sorted(home.glob("voice_*_2threads.json")):  # the last run of a voice, its sound is the one that stayed
        r = json.loads(run.read_text())
        _, name, lang, _ = r["run"].split("_")
        kind, *voice = VOICES[lang][name]
        folder, log = OUT / lang / f"{name}@{a.name}", []
        folder.mkdir(parents=True, exist_ok=True)
        for i, line in enumerate(r["lines"][1:], 1):
            said, pcm = json.loads(line["outputs"][0]), np.fromfile(home / "sound" / f"{kind}_{'-'.join(map(str, [lang, *voice]))}_{i}.pcm", "<i2")
            sf.write(folder / f"{line['id']}.wav", pcm, round(len(pcm) / said["seconds"] / 50) * 50)
            log.append({"id": line["id"], "ms": said["ms"], "seconds": said["seconds"]})
        (folder / "log.json").write_text(json.dumps(log))
        print(lang, folder.name, len(log))


def page(a):
    """No names anywhere in the file."""
    shown, letters, seed, end = (GREEK, "PQRSTUV", 3, "-el") if a.greek else (SHOWN, "ABCDEFGHIJ", 20270102, "")
    key, sounds, box = {}, {}, random.Random(seed)
    for lang, names in shown.items():
        names = box.sample(names, len(names))
        key[lang], sounds[lang] = dict(zip(letters, names)), {}
        for letter, name in key[lang].items():
            def loud(p):
                wav = OUT / lang / name / f"{p['id']}.wav"
                sound = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", wav, "-map_metadata", "-1", "-af", f"volume={loudness(wav)}dB,alimiter=limit=0.9:level=false",
                                        "-ar", "24000", "-ac", "1", "-c:a", "aac", "-b:a", "40k", "-movflags", "frag_keyframe+empty_moov", "-f", "mp4", "-"], capture_output=True, check=True).stdout
                return base64.b64encode(sound).decode()
            with ThreadPoolExecutor(6) as pool:
                sounds[lang][letter] = list(pool.map(loud, PHRASES))
    (OUT / f"key{end}.json").write_text(json.dumps(key, indent=1))
    data = {"phrases": [{x: p[x] for x in shown} for p in PHRASES], "sounds": sounds}
    file = OUT / f"voices{end}.html"
    file.write_text(PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    print(file, f"{file.stat().st_size / 1e6:.1f} MB")


def selftest(_):
    import numpy as np
    assert stressed("Таблетки тут, да", {"таблетки": 4, "тут": 1}) == "Табл+етки тут, да"
    for hz in (110, 220):
        got = pitch(np.sin(2 * np.pi * hz * np.arange(16000) / 16000) + .3 * np.sin(4 * np.pi * hz * np.arange(16000) / 16000))
        assert abs(got - hz) < 5, got
    assert len(PHRASES) == 30 and all(p[x] for p in PHRASES for x in ("ru", "en", "el", "es"))
    print("ok")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    for name, fn in (("say", say), ("check", check), ("phone", phone), ("page", page), ("site", site), ("selftest", selftest)):
        q = s.add_parser(name)
        q.set_defaults(fn=fn)
        if name == "page":
            q.add_argument("--greek", action="store_true")
        if name == "phone":
            q.add_argument("name")
        if name in ("say", "check"):
            q.add_argument("lang", choices=VOICES)
        if name in ("say", "check"):
            q.add_argument("voices", nargs="*")
            q.add_argument("--by", help="check: another recognition model instead of TinyASR")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
