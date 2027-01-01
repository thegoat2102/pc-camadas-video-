#!/bin/bash
# Uso: bash render_short.sh <pasta> <saida.mp4>   (pasta = base + film.js, spec.json, lines.json do item)
set -e
P=$(realpath "$1"); OUT=$(realpath -m "$2"); REPO=/home/claude/pc-camadas-video-
S=$(ls -d /root/.claude/skills/synced/*/videos-animados 2>/dev/null | head -1)
cd "$P"
[ -f voices/dur.json ] || python3 "$S/estilos/voz_eleven.py" lines.json voices --voz witty-fox-8958__design-voice-65875397 --velocidade 1.1
python3 tempos.py
cd /root/lemo-opuscar
node core/render/events.mjs "$P" --size 1080x1920
node core/render/video.mjs "$P" --size 1080x1920 --fps 30 --workers 2 --out "$P/out/video.mp4"
cd "$P" && python3 mix.py
# Bob (personagem 2D na cena 3D) quando o spec tem "pisos" (ROTINA.md, "Bob na produção")
BASE="$P/out/video.mp4"
if python3 -c "import json,sys;sys.exit(0 if json.load(open('$P/spec.json')).get('pisos') else 1)"; then
  python3 -c "import cairo, cv2" 2>/dev/null || pip install -q --break-system-packages pycairo opencv-python-headless
  AM=$(python3 -c "import json;print(json.load(open('$P/spec.json')).get('altura_mundo',3.0))")
  if python3 "$REPO/tools/personagem_cena3d.py" "$P" "$P/out/video.mp4" "$P/out/video_p.mp4" --altura-mundo "$AM"; then
    BASE="$P/out/video_p.mp4"; rm -f "$P/personagem_falhou.txt"
  else
    echo "AVISO: o Bob falhou; o vídeo segue sem personagem" | tee "$P/personagem_falhou.txt"
  fi
fi
cd "$REPO/legendas-remotion"
[ -d node_modules ] || npm i --silent
cp "$BASE" public/video.mp4
python3 props.py "$P" ${KW}
LY=$(python3 -c "import json;print(json.load(open('$P/spec.json')).get('legenda_y',1720))")
python3 -c "import json;p='public/props.json';d=json.load(open(p));d['y']=$LY;[g.pop('y',None) for g in d['groups']];json.dump(d,open(p,'w'),ensure_ascii=False)"
rm -f out/leg.mp4
npx remotion render Legenda out/leg.mp4 --log=error --concurrency=1 --offthreadvideo-cache-size-in-bytes=400000000
python3 -c "import json,subprocess,sys;d=json.load(open('public/props.json'))['dur'];v=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','out/leg.mp4']));sys.exit(0 if abs(v-d)<.5 else 'legenda incompleta: %.1f de %.1f s'%(v,d))"
ffmpeg -nostdin -loglevel error -y -i out/leg.mp4 -i "$P/out/mix.wav" -map 0:v -map 1:a -c:v libx264 -crf 23 -preset veryfast -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "ok $OUT"
