# It Was Only a Dream (music video)

School-project music video cut to "La La La" (Naughty Boy ft. Sam Smith).

- `edl.py`: every shot (song time, clip, in-point, speed, grade, effects) and the on-screen text
- `build.py`: renders the shots with FFmpeg, beat-snaps the cuts, adds the letterbox, titles,
  crash sound design and the song, and writes `it_was_only_a_dream.mp4` (1920x1080, 30 fps)

## Render
```bash
mkdir -p musicvideo/fonts && cd musicvideo/fonts
curl -sSfLo Cormorant.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf"
curl -sSfLo Montserrat.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"
cd ../..
pip install librosa   # beat detection -> beats.json ({"beats": [...]})
python3 musicvideo/build.py <raw_clips_dir> <song.mp3> <work_dir> <beats.json>
```
Raw clips (IMG_2479–IMG_2514, IMG_7539/7540, the three car-window .mov files) and the song are not in git.
