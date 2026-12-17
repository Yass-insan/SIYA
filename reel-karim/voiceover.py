# Voix off + sous-titres mot par mot + bruitages pour le réel « Voici Karim »
import subprocess, json, os
from faster_whisper import WhisperModel
os.chdir("/home/user/reel")
def sh(c): subprocess.run(c,shell=True,check=True)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
LINES=[ # fichier, debut, fin max, texte affiché
("vo/l1.wav",0.25,2.95,"Voici Karim."),
("vo/l2.wav",3.1,5.95,"Il a la meilleure boucherie halal du quartier."),
("vo/l3.wav",6.1,8.95,"Mais sur Google, il est introuvable."),
("vo/l4.wav",9.1,11.95,"Ses clients vont chez le concurrent."),
("vo/l5.wav",12.1,14.95,"Un jour, Karim tombe sur SIYA."),
("vo/l6.wav",15.1,17.95,"En 3 jours, son site est en ligne."),
("vo/l7.wav",18.1,21.95,"Les clients le trouvent..."),
("vo/l8.wav",22.1,25.95,"commandent et reviennent."),
("vo/l9.wav",26.15,29.9,"Ton site web dès 100 €, livré en 3 jours. Lien en bio !"),
]
m=WhisperModel("small",device="cpu",compute_type="int8")
# ligne 1 : extraite de l'essai de voix
segs,_=m.transcribe("vo/test_andre.wav",word_timestamps=True,language="fr")
ws=[w for s in segs for w in s.words]
end1=[w.end for w in ws if "karim" in w.word.lower()][0]
sh(f"ffmpeg -v error -y -i vo/test_andre.wav -t {end1+0.12:.3f} -ar 48000 -ac 1 vo/l1.wav")
events=[]; parts=[]
TRIM="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
for i,(f,st,en,text) in enumerate(LINES):
    sh(f"ffmpeg -v error -y -i {f} -af '{TRIM}' -ar 48000 -ac 1 vo/p{i}_raw.wav")
    d=dur(f"vo/p{i}_raw.wav"); win=en-st; tempo=1.0
    if d>win: tempo=min(d/win,1.35)
    sh(f"ffmpeg -v error -y -i vo/p{i}_raw.wav -af atempo={tempo:.4f} vo/p{i}.wav")
    d=dur(f"vo/p{i}.wav"); print(f, round(d,2), "tempo", round(tempo,3))
    segs,_=m.transcribe(f"vo/p{i}.wav",word_timestamps=True,language="fr")
    tw=[w for s in segs for w in s.words]
    words=text.split()
    if len(tw)==len(words):
        times=[(w.start,w.end) for w in tw]
    else:  # répartit selon la longueur des mots
        L=sum(len(w) for w in words); t=0; times=[]
        for w in words:
            dd=d*len(w)/L; times.append((t,t+dd)); t+=dd
    for w,(a,b) in zip(words,times): events.append((st+a,st+b,w,i))
    parts.append((f"vo/p{i}.wav",st))
json.dump(events,open("vo/words.json","w"),ensure_ascii=False)
# voix off complète
inp=" ".join(f"-i {p}" for p,_ in parts)
fc=";".join(f"[{k}:a]adelay={int(st*1000)}|{int(st*1000)}[d{k}]" for k,(p,st) in enumerate(parts))
fc+=";"+"".join(f"[d{k}]" for k in range(len(parts)))+f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:30[out]"
sh(f"ffmpeg -v error -y {inp} -filter_complex '{fc}' -map '[out]' -ar 48000 -ac 1 vo/voix.wav")
# sous-titres ASS : 3 mots max à l'écran, mot en cours en bleu SIYA
def ts(t):
    h=int(t//3600); mm=int(t%3600//60); s=t%60
    return f"{h}:{mm:02d}:{s:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat ExtraBold,72,&H00FFFFFF,&H00FFFFFF,&H00111111,&H80000000,0,0,0,0,100,100,0,0,1,7,3,2,60,60,700,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines=[]
by={}
for e in events: by.setdefault(e[3],[]).append(e)
for li,ev in by.items():
    chunks=[]; cur=[]
    for e in ev:
        cur.append(e)
        if len(cur)==3 or e[2].endswith((".",",","!")): chunks.append(cur); cur=[]
    if cur: chunks.append(cur)
    lineend=LINES[li][2]
    for ci,ch in enumerate(chunks):
        nxt=chunks[ci+1][0][0] if ci+1<len(chunks) else lineend
        for wi,e in enumerate(ch):
            a=e[0]; b=ch[wi+1][0] if wi+1<len(ch) else nxt
            txt=[]
            for wj,e2 in enumerate(ch):
                if wj==wi: txt.append("{\\1c&HFF4023&\\3c&HFFFFFF&\\fscx112\\fscy112}"+e2[2]+"{\\r}")
                else: txt.append(e2[2])
            lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,"+" ".join(txt))
open("vo/subs.ass","w").write(hdr+"\n".join(lines)+"\n")
# bruitages : whoosh aux changements de titre, pop à l'apparition des cartes
wh=[3,6,9,12,15,18,22,26]; pops=[6.3,12.3,15.3,18.3,22.2,23.0,23.8]
sh("ffmpeg -v error -y -f lavfi -i 'anoisesrc=d=0.45:c=pink:a=0.9' -af \"bandpass=f=1800:w=1600,afade=t=in:d=0.25:curve=exp,afade=t=out:st=0.25:d=0.2,volume=0.9\" -ar 48000 -ac 1 vo/whoosh.wav")
sh("ffmpeg -v error -y -f lavfi -i \"aevalsrc='0.8*sin(2*PI*(500+900*t*10)*t)*exp(-38*t)':s=48000:d=0.12\" -ac 1 vo/pop.wav")
inp="-i vo/whoosh.wav "*len(wh)+"-i vo/pop.wav "*len(pops)
fc=[]; k=0
for t in wh: fc.append(f"[{k}:a]adelay={int((t-0.28)*1000)}[s{k}]"); k+=1
for t in pops: fc.append(f"[{k}:a]adelay={int(t*1000)}[s{k}]"); k+=1
fc.append("".join(f"[s{j}]" for j in range(k))+f"amix=inputs={k}:normalize=0,apad,atrim=0:30[out]")
sh(f"ffmpeg -v error -y {inp} -filter_complex '{';'.join(fc)}' -map '[out]' -ar 48000 -ac 1 vo/sfx.wav")
print("ok", len(lines), "sous-titres")
