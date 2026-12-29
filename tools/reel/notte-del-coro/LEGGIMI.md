Reel "La Notte del Coro" (IT/EN), 1 bit, testi su strisce di telegramma.
`python3 coro.py it|en a` (audio), `... v 0 960 file.mp4` (video), `... t 60,310 2` (prove).
Serve VT323 in /tmp/nc/vt-latin-400.ttf (convertito dal woff2 di @fontsource/vt323). Il finale "In arrivo" e' nella lista L9.
Versione 2 (definitiva): coro2.py usa coro.py per le funzioni comuni; fumo: gcc -O3 -march=native -ffast-math fumo.c -o fumo -lm && ./fumo 400 6 70 150 335 f.raw
