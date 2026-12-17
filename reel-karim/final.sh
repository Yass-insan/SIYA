# Mixe ambiance + voix + bruitages et incruste les sous-titres
cd /home/user/reel
ffmpeg -v error -y -i reel-voici-karim.mp4 -i vo/voix.wav -i vo/sfx.wav -filter_complex \
"[0:a]volume=0.35[amb];[1:a]aformat=channel_layouts=stereo,volume=1.0[v];[2:a]aformat=channel_layouts=stereo,volume=0.35[s];[amb][v][s]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[a];[0:v]subtitles=vo/subs.ass:fontsdir=/usr/share/fonts/truetype/higgsfield[vv]" \
-map "[vv]" -map "[a]" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 30 reel-voici-karim-voix-off.mp4
echo done
