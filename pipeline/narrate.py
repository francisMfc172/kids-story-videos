import sys, json, soundfile as sf, os
from kokoro_onnx import Kokoro
d, chunks, voice, speed, out = sys.argv[1:6]
k = Kokoro(d+"/kokoro-v1.0.int8.onnx", d+"/voices-v1.0.bin")
os.makedirs(out, exist_ok=True)
for i,(scene,text) in enumerate(json.load(open(chunks))):
    p=f"{out}/{i:02d}.wav"
    if os.path.exists(p): continue
    t = text.replace('"', '').replace("Musée d'Orsay", "Musay dorsay").replace("Christmascene", "Christmas-seen").replace("Phaethon", "Fay-uh-thon").replace("T37", "T thirty-seven").replace("Miipuvuchi", "Me-poo-vooch").replace("Goppel-Toperngpong", "Goppel Toperng-pong").replace("Almería", "Al-meh-ree-ah").replace("Giménez", "Hee-meh-nez").replace("Los Pericos no abandonan", "Loss Peh-ree-koss, no ah-bahn-doh-nahn").replace("Atrociraptor", "Atro-see-raptor").replace("Zelenitsky", "Zeh-leh-nit-skee")
    s, sr = k.create(t, voice=voice, speed=float(speed), lang="en-gb" if voice.startswith("b") else "en-us")
    sf.write(p+".tmp.wav", s, sr); os.rename(p+".tmp.wav", p)
    print(i, round(len(s)/sr,1), flush=True)
