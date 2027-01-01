// Aschenkrone · einrichtung.js: eigener Einrichtungsplan für einzelne Häuser, passend zu dem, der darin wohnt und arbeitet.
// Steht vor core.js: furnish() baut den Raum nach dem Plan, moebel3d.js stellt dort die genannten Modelle auf. Häuser ohne Plan bleiben wie bisher.
// Nach jeder Änderung: node werkzeuge/karten.mjs. Gleich viele Truhen (C) in gleicher Reihenfolge lassen, sonst verrutschen sie in alten Spielständen.
// Bei Häusern mit Balkon muss hinten ein Feld und das Feld davor frei bleiben (Stiege, balkon.js).
(function(){
'use strict';
// Farben
const EI=[.40,.29,.17],DK=[.30,.20,.12],WOLLE=[.42,.36,.26],MOOS=[.29,.31,.22],ROST=[.38,.24,.18],BLAU=[.22,.27,.34],LILA=[.27,.21,.29],SAND=[.62,.53,.37],GLOBUS=[.62,.52,.34];
// plan: ein Zeichen je Feld, '.' = frei, C = Truhe, sonst aus f oder die Kürzel LEG aus core.js.
// f: Zeichen → [Feldart für 2D, Wege und Tagesablauf, Modell (0 = gehört zum Nachbarfeld), Drehung, dx, dz, Größe, Farbe 1, Farbe 2]
// platz: feste Plätze aus core.js (Arbeit, Bett), die im neuen Plan woanders liegen: 'alt x,y' → [neu x,y]
// deko: [Modell, x, Höhe, z, Größe, Drehung, Farbe 1, Farbe 2] in Feldern ab der linken hinteren Raumecke, steht nicht im Weg
// Drehung: Vorderseite 0 nach vorn, 1 nach rechts, 2 nach hinten, 3 nach links. Modelle: e_ = stuben, h_ = hausrat, m_ = moebel
const HAUS={aldmark:{
 // Heilerin Mara: Krankenstube mit Stellschirm, Arbeitstisch an der Wand, Verbandsschrank
 healer:{beute:'healer',plan:['KFSkwP','T....p','t....s','.....B','Cb...q'],
  f:{K:['SHELF','e_regal_kraut'],F:['CAULDRON','e_kochstelle',0,0,0,1,[.42,.50,.30]],S:['SHELF','e_regal_salbe'],k:['SACK','e_korb_kraut'],w:['TROUGH','e_waschtisch'],P:['BED','e_pritsche',0,0,.5,1,WOLLE],p:['BED',0],
   T:['TABLE','e_kraeutertisch',1,0,.5],t:['TABLE',0],s:['STALL','e_paravent',0,0,.05],B:['BED','h_bett',0,0,.5,1,EI,MOOS],q:['BED',0],b:['PEW','e_bank',2,0,.12]},
  deko:[['e_auf_moerser',.5,.6,1.5,1,1],['e_auf_verband',.5,.6,2.45,1,1],['e_schemel',.5,0,3.22],['h_wandkraeuter',3.5,0,.02],['h_wandkraeuter',.02,0,2.0,1,1],['h_wandlicht',4.95,0,0],['m_rugs',3.55,0,3.1,1.5,1,MOOS,SAND],['e_schemel',4.25,0,1.3]]},
 // Trankmischerin Wenda: Brennkolben, Zauberbuch, Kristallkugel, Rabe und eine Theke mit Ware
 trank:{beute:'healer',platz:{'4,1':[3,2],'0,4':[7,0]},plan:['XFK..L.B','D......b','d.......','..Nnn..Q','.......a','C......R'],
  f:{X:['SHELF','e_regal_hexe'],F:['CAULDRON','e_hexenkessel',0,0,0,1,[.40,.70,.30]],K:['SHELF','e_regal_kraut'],L:['COUNTER','e_lesepult'],B:['BED','h_bett',0,0,.5,1,DK,LILA],b:['BED',0],D:['TABLE','e_brautisch',1,0,.5],d:['TABLE',0],N:['COUNTER','e_hexentheke',0,1],n:['COUNTER',0],
   Q:['COUNTER','e_kugeltisch'],R:['COUNTER','e_rabe'],a:['BARREL']},
  deko:[['e_auf_destille',.5,.6,1.45,1,1,[.36,.62,.34]],['e_auf_hexe',.5,.6,2.45,1,1],['e_schemel',.5,0,3.22],['e_auf_ware',3.5,.98,3.5],['h_auf_waage',2.5,.98,3.5,.9],['e_auf_krautware',4.45,.98,3.45],['e_schemel',6.45,0,3.9],
   ['h_wandkraeuter',.02,0,3.6,1,1],['h_wandkraeuter',3.2,0,.02,.9],['h_wandlicht',6.35,0,0],['h_wandlicht',8,0,2.5,1,3],['m_rugs',5.9,0,3.2,1.7,1,LILA,SAND],['e_katze',3.45,0,.55]]},
 // Kartograf Edwin: großer Kartentisch, Zeichenpult, Regal voller Rollen, Karte des Reichs an der Wand. Stallmeister Matthes schläft im zweiten Bett
 h3:{beute:'home',plan:['RMk..H.B','Z......b','G.......','..Tx....','.......A','C......b'],
  f:{R:['SHELF','e_regal_rollen'],M:['SHELF','e_regal_mess'],k:['SACK','e_korb_rollen'],H:['HEARTH','h_kamin'],B:['BED','h_bett',0,0,.5,1,EI,BLAU],A:['BED','h_bett',0,0,.5,1,DK,ROST],b:['BED',0],Z:['DESK','e_zeichenpult',1,.05],
   T:['TABLE','e_kartentisch',0,.5],x:['TABLE',0],G:['COUNTER','m_globe',0,0,0,1,GLOBUS,EI]},
  deko:[['e_wandkarte',2.96,0,.02],['e_schemel',1.5,0,1.5],['e_schemel',3.5,0,2.78],['e_schemel',2.5,0,4.24],['h_wandlicht',6.5,0,0],['h_wandlicht',0,0,3.55,1,1],['m_rug',3.0,0,3.5,1.55,0,ROST,SAND],['m_painting_0',7.97,.15,4.9,.85,3,DK,DK],['e_papierknaeuel',1.25,0,2.5],['e_buecherstapel',6.6,0,.55],['h_sattel',7.97,-.1,2.95,.9,3],['e_stiefel',6.6,0,5.2]]}
}};
window.AKE=(welt,id)=>{const e=HAUS[welt]&&HAUS[welt][id];if(!e)return null;if(!e.feld){e.boden=e.boden||'WOOD';e.wand=e.wand||'IWALL';e.feld=(x,y)=>{const z=e.plan[y];return z&&e.f[z[x]]||null;};}return e;};
})();
