#!/bin/bash
# Uso: bash render_quiz.sh <pasta_do_quiz> <saida.mp4>
# A pasta é uma cópia de modelo-quiz/ com quiz.json próprio. Faz: falas -> voz -> tempos -> 3D -> legenda Remotion -> mix.
set -e
P=$(realpath "$1"); OUT=$(realpath -m "$2"); REPO=$(cd "$(dirname "$0")/.." && pwd)
S=$(ls -d /root/.claude/skills/synced/*/videos-animados 2>/dev/null | head -1)
cd "$P"
[ -f lines.json ] || python3 quiz_build.py falas
[ -f voices/dur.json ] || python3 "$S/estilos/voz_eleven.py" lines.json voices --voz witty-fox-8958__design-voice-65875397 --velocidade 1.1
python3 quiz_build.py tempos
cd /root/lemo-opuscar
node core/render/events.mjs "$P" --size 1080x1920
node core/render/video.mjs "$P" --size 1080x1920 --fps 30 --workers 2 --out "$P/out/video.mp4"
cd "$P" && python3 mix.py
cd "$REPO/legendas-remotion"
[ -d node_modules ] || npm i --silent
cp "$P/out/video.mp4" public/video.mp4
python3 props.py "$P"
python3 -c "import json;p='public/props.json';d=json.load(open(p));d['y']=1720;[g.pop('y',None) for g in d['groups']];json.dump(d,open(p,'w'),ensure_ascii=False)"
rm -f out/leg.mp4
npx remotion render Legenda out/leg.mp4 --log=error --concurrency=1 --offthreadvideo-cache-size-in-bytes=400000000
python3 -c "import json,subprocess,sys;d=json.load(open('public/props.json'))['dur'];v=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','out/leg.mp4']));sys.exit(0 if abs(v-d)<.5 else 'legenda incompleta: %.1f de %.1f s'%(v,d))"
ffmpeg -nostdin -loglevel error -y -i out/leg.mp4 -i "$P/out/mix.wav" -map 0:v -map 1:a -c:v libx264 -crf 23 -preset veryfast -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "ok $OUT"
