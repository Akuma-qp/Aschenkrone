# Glättet die Felder für die Oberweite (modelle/brust.json aus aussehen.py): runde Form ohne Falten und Grate.
# Aufruf: python3 brust_rund.py QUELLE.json ZIEL.json   (immer von der Ausgabe von aussehen.py ausgehen)
import sys, json, base64
import numpy as np
j = json.load(open(sys.argv[1]))
# je Körper: Höhe der Kuppe, Abstand zur Mitte, Vorwölbung je Stufe (0, .35, .7, 1)
FORM = {'f': (.415, .088, (-.012, .008, .030, .052)), 'm': (.405, .088, (0, .016, .032, .050))}
for g, (y0, x0, A) in FORM.items():
    F = j[g]; x = np.arange(F['nx']) * F['s']; y = F['y0'] + np.arange(F['ny']) * F['s']; X, Y = np.meshgrid(x, y); D = []
    print(g, 'alt', [round(float(np.abs(np.frombuffer(base64.b64decode(d), 'i1')).max() * F['k']), 4) for d in F['d']])
    for a in A:
        gr = 1 + max(0, a) * 3.0                                   # größer heißt auch breiter und etwas tiefer
        u = (X - x0) / (.070 * gr); v = Y - (y0 - max(0, a) * .35)
        v = np.where(v > 0, v / (.115 * gr), v / (.068 * gr)); r2 = u * u + v * v
        kuppe = np.exp(-r2 * .9) * (1 + .35 * np.exp(-r2 * 2.2)) / 1.35    # voll in der Mitte, weich auslaufend
        stoff = .30 * np.exp(-(X / .075) ** 2) * np.exp(-(v * .95) ** 2)     # Stoff spannt sich zwischen beiden Seiten
        D.append(a * np.minimum(1, kuppe + stoff * (1 - kuppe)))
    F['k'] = .0005; F['d'] = [base64.b64encode(np.round(d / F['k']).clip(-127, 127).astype('i1').tobytes()).decode() for d in D]
json.dump(j, open(sys.argv[2], 'w'), separators=(',', ':'))
