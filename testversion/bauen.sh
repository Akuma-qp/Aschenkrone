#!/bin/sh
# Baut die Testversion nach $1. Unterschiede zum Spiel: Testmenü, kein Service Worker, kein App-Manifest.
set -e
cd "$(dirname "$0")/.."; O=${1:?Zielordner fehlt}; mkdir -p "$O/fonts"
cp ./*.js held.css "$O/"; rm -f "$O/service-worker.js"; cp fonts/*.woff2 "$O/fonts/"; cp testversion/test.js "$O/"
python3 - "$O" <<'P'
import re,sys
s=open('index.html',encoding='utf-8').read()
def sub(p,r,s):
    s,n=re.subn(p,lambda m:r,s,count=1,flags=re.S);assert n==1,p;return s
s=sub(r'<title>.*?</title>','''<title>Aschenkrone Testversion</title>
<meta name="claude:search" content="Testversion eines mittelalterlichen Rollenspiels in 3D und 2D für Handy, Tablet und PC. Man erkundet eine offene Welt, kämpft in Dungeons und gegen Bosse, baut ein Haus aus und stellt Gegenstände her. Mit Direktstart in die Jägerhütte und Testmenü.">
<script>/* Ohne Browserspeicher läuft das Spiel trotzdem, merkt sich dann aber nichts */
for(const k of ['localStorage','sessionStorage'])try{window[k].setItem('ak_t','1');window[k].removeItem('ak_t');}catch(e){const m=new Map();Object.defineProperty(window,k,{value:{getItem:a=>m.has(a+'')?m.get(a+''):null,setItem:(a,v)=>{m.set(a+'',v+'');},removeItem:a=>{m.delete(a+'');},key:i=>[...m.keys()][i]??null,get length(){return m.size;}}});}</script>''',s)
s=sub(r'<link rel="manifest"[^>]*>\n','',s)
s=re.sub(r'<link rel="(icon|apple-touch-icon)"[^>]*>\n','',s)
s=sub(r'<!-- PWA: Service Worker.*?</script>','',s)
s=sub(r'(?=<script>\(function\(\)\{window\.__boot&&__boot\(100)','<script src="test.js"></script>\n',s)
s=re.sub(r'\?v=\d+','',s)
open(sys.argv[1]+'/index.html','w',encoding='utf-8').write(s)
P
