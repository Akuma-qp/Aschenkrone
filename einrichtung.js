// Aschenkrone · einrichtung.js: eigener Einrichtungsplan für einzelne Häuser, passend zu dem, der darin wohnt und arbeitet.
// Steht vor core.js: furnish() baut den Raum nach dem Plan, moebel3d.js stellt dort die genannten Modelle auf. Häuser ohne Plan bleiben wie bisher.
// Nach jeder Änderung: node werkzeuge/karten.mjs. Gleich viele Truhen (C) in gleicher Reihenfolge lassen, sonst verrutschen sie in alten Spielständen.
// Bei Häusern mit Balkon muss hinten ein Feld und das Feld davor frei bleiben (Stiege, balkon.js).
(function(){
'use strict';
// Farben
const EI=[.40,.29,.17],DK=[.30,.20,.12],WOLLE=[.42,.36,.26],MOOS=[.29,.31,.22],ROST=[.38,.24,.18],BLAU=[.22,.27,.34],LILA=[.27,.21,.29],SAND=[.62,.53,.37],GLOBUS=[.62,.52,.34],GOLDH=[.52,.40,.20];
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
  deko:[['e_wandkarte',2.96,0,.02],['e_schemel',1.5,0,1.5],['e_schemel',3.5,0,2.78],['e_schemel',2.5,0,4.24],['h_wandlicht',6.5,0,0],['h_wandlicht',0,0,3.55,1,1],['m_rug',3.0,0,3.5,1.55,0,ROST,SAND],['m_painting_0',7.97,.15,4.9,.85,3,DK,DK],['e_papierknaeuel',1.25,0,2.5],['e_buecherstapel',6.6,0,.55],['h_sattel',7.97,-.1,2.95,.9,3],['e_stiefel',6.6,0,5.2]]},
 // Schloss Eichenhain: Küche mit großem Herd, Thronsaal, Waffenkammer, Festsaal, Flur mit Ahnengalerie, Gemach des Fürsten und Bibliothek. Mauern, Durchgänge, Truhen und Wachen wie in core.js (bigKeep)
 keep:{beute:'keep',name:'Schloss Eichenhain',boden:'STONEF',wand:'SWALL',zonen:[[9,0,26,10,'Thronsaal'],[0,0,7,10,'Schlossküche'],[28,0,35,10,'Waffenkammer'],[0,12,12,23,'Festsaal'],[14,12,21,23,'Schlossflur'],[23,12,35,17,'Gemach des Fürsten'],[23,19,35,23,'Bibliothek']],
  plan:['ABA.DA.E#CQ..............QC#b.d.e.f.',
   '........#......__RS__......#........',
   '.......F#........__........#.......Q',
   'G.......#T.U.....__.....U.V#...gJ...',
   'H..IJ...#........__........#........',
   '..............U..__..U..............',
   'K.......#W.......__........#...h...Q',
   '...LJ...#X.U.....__.....U.Y#........',
   '........#Z.......__.......a#i.......',
   'M......N#........__........#......j.',
   'MO.....P#........__........#kl.....m',
   '####.############..#################',
   'no..pq..rH..s#z..__..z#....3..4567.8',
   '.............#...__...#...9....66...',
   '..tuuuuuuuv..#.U.__.U...............',
   '.............#...__...#............<',
   '.................__...#.>X.......=+.',
   'Q................__..a#*............',
   '.............#...__...########.#####',
   '.............#.U.__.U.#.H&H.%..H!H.?',
   '...tuuuuuv...#...__.................',
   'w............#0..__...#...:J.....;..',
   'x..........y.#...__...#.............',
   'w...........N#1..__..2#.~......^|..('],
  f:{A:['OVEN',0],B:['OVEN','e_kuechenherd'],D:['OVEN','e_steinofen',0,.5],E:['TROUGH','e_waschtisch'],F:['SHELF','e_regal_vorrat',3],G:['SHELF','e_geschirrschrank',1,0,.5],H:['SHELF',0],I:['TABLE','e_kuecheninsel',0,.5],J:['TABLE',0],K:['BARREL','e_butterfass',1],L:['TABLE','e_backtrog',0,.5],M:['SACK','e_mehlsaecke'],N:['BARREL'],O:['SACK','e_korb_kraut'],P:['BARREL','e_kornkiste',3],Q:['ARMOR'],R:['THRONE','e_fuerstenthron',0,.5,0,1,[.34,.05,.07]],S:['THRONE',0],T:['COUNTER','e_ritterstatue',1],U:['PILLAR'],V:['COUNTER','e_ritterstatue',3],W:['DESK','e_skriptorium',1,0,.5],X:['DESK',0],Y:['COUNTER','e_vitrine',3],Z:['COUNTER','e_heiligenfigur',1],a:['COUNTER','e_statue',3],b:['RACK','e_waffenregal'],d:['RACK','e_speere'],e:['RACK','e_turnierlanzen'],f:['SHELF','e_regal_helm'],g:['TABLE','e_kartentisch',0,.5],h:['DUMMY'],i:['TROUGH','e_loeschtrog'],j:['COUNTER','e_sattelbock',3],k:['ANVIL'],l:['CRATE','e_kohlekiste'],m:['CRATE','e_warenstapel'],n:['COUNTER','m_harp',0,0,0,1,GOLDH,GOLDH],o:['STALL','e_notenpult'],p:['HEARTH','e_bratkamin',0,.5],q:['HEARTH',0],r:['SHELF','e_geschirrschrank',0,.5,0,1,[.38,.09,.07]],s:['SHELF','h_regal_wein'],t:['TABLE','h_tisch_l'],u:['TABLE','h_tisch_m'],v:['TABLE','h_tisch_r'],w:['BARREL',0],x:['BARREL','e_fasslager',1],y:['BARREL','e_fasstisch'],z:['COUNTER','m_vase'],'0':['BENCH','e_bank',1],'1':['COUNTER','e_zitronenbaum'],'2':['COUNTER','e_rosenstock'],'3':['HEARTH','e_kachelofen'],'4':['COUNTER','e_nachttisch'],'5':['BED','e_fuerstenbett',0,.5,.5,1,[.34,.05,.07]],'6':['BED',0],'7':['COUNTER','e_nachttisch',3],'8':['SHELF','e_garderobe',3],'9':['DIVAN','e_ohrensessel',1,0,0,1,[.30,.07,.08]],'<':['COUNTER','e_schminktisch',3],'>':['DESK','e_prunkschreibtisch',0,.5],'=':['STALL','e_paravent',1],'+':['TROUGH','e_zuber'],'*':['COUNTER','m_vase',1,0,0,.9],'&':['SHELF','e_buecherwand'],'%':['SHELF','e_regal_rollen'],'!':['SHELF','e_buecherschrank'],'?':['SHELF','e_regal_mess'],':':['TABLE','e_lesetisch',0,.5],';':['COUNTER','e_armillar'],'~':['DIVAN','h_sessel',1,0,0,1,[.10,.19,.13],GOLDH],'^':['DESK','e_lesepult',2],'|':['CRATE','e_korb_rollen',2],'(':['COUNTER','m_globe',0,0,0,1,GLOBUS,EI]},
  deko:[// Küche
   ['e_wildhaken',0.02,0,7.9,1,1],['e_schinken',3.5,.1,.02],['e_auf_backwaren',3.95,.8,7.5],['h_wandlicht',0,0,1.9,1,1],['h_wandlicht',6.55,0,0],['e_schemel',2.5,0,5.5],['e_schemel',5.6,0,7.6],['e_binsenmatte',4.5,0,10.3],
   // Thronsaal
   ['e_gobelin',13.3,0,.02,1,0,[.07,.12,.24]],['e_gobelin_burg',22.7,0,.02,1,0,[.34,.05,.07]],['m_banner',11.5,0,.02,1,0,[.34,.05,.07],GOLDH],['m_banner',24.5,0,.02,1,0,[.07,.12,.24],GOLDH],['e_kerzenbaum',16.1,0,3.4],['e_kerzenbaum',19.9,0,3.4],['e_kerzenbaum',16.3,0,9.5],['e_kerzenbaum',19.7,0,9.5],
   ['e_kirchenbank',13.2,0,9.4,.9],['e_kirchenbank',22.8,0,9.4,.9],['e_schemel',10.4,0,6.95],['h_wandlicht',9,0,2.2,1,1],['h_wandlicht',27,0,2.2,1,3],['h_wandlicht',9,0,10,1,1],['h_wandlicht',27,0,10,1,3],['h_wandlicht',16,0,0],['h_wandlicht',20,0,0],
   // Waffenkammer
   ['h_wandschwerter',29.5,0,.02],['h_wandschwerter',33.6,0,.02,.9],['e_zielscheibe',35.97,0,8.3,1,3],['h_wandlicht',31.5,0,0],['h_wandlicht',35.9,0,1.5,1,3],['h_wandlicht',28.02,0,7.3,1,1],['e_trommel',35.5,0,.75],['e_stiefel',28.6,0,2.4],['e_schemel',33.6,0,4.3],['h_fell',31.5,0,7.4,1.1,0,[.34,.24,.15]],
   // Festsaal
   ['m_trophy_0',7.5,.15,11.66,1,0,EI,EI],['e_trophaee',8.6,.1,11.66,.8],['m_banner',3.1,0,11.66,1,0,[.34,.05,.07],GOLDH],['m_banner',11.6,0,11.66,1,0,[.07,.12,.24],GOLDH],['h_wandlicht',2.4,0,11.63],['h_wandlicht',12.3,0,11.63],['h_wandlicht',0,0,15.5,1,1],['h_wandlicht',0,0,19.4,1,1],['e_trommel',.6,0,13.6],['m_stool',1.35,0,13.2],
   ['e_auf_bankett',4,.6,14.5],['e_auf_bankett',8.9,.6,14.5],['h_auf_essen',6.45,.6,14.5],['e_auf_gelage',5,.6,20.5],['e_auf_brotzeit',7,.6,20.5],['h_auf_krug',8.1,.6,20.5],['e_auf_wache',8.8,.6,20.5,.9],['h_auf_kerze',2.5,.6,14.4],['h_auf_kerze',10.5,.6,14.4],
   ['m_chair',3.1,0,13.75,.95,0,DK,[.34,.05,.07]],['m_chair',4.6,0,13.75,.95,0,DK,[.34,.05,.07]],['h_sessel',6.45,0,13.6,.95,0,[.34,.05,.07],GOLDH],['m_chair',8.2,0,13.75,.95,0,DK,[.34,.05,.07]],['m_chair',9.7,0,13.75,.95,0,DK,[.34,.05,.07]],['e_bank',3.4,0,15.45,1.15,2],['e_bank',5.3,0,15.45,1.15,2],['e_bank',7.7,0,15.45,1.15,2],['e_bank',9.6,0,15.45,1.15,2],
   ['e_bank',4.2,0,19.5,1.15],['e_bank',6.2,0,19.5,1.15],['e_schemel',8.4,0,19.55],['e_bank',5.0,0,21.45,1.15,2],['e_schemel',7.1,0,21.4],['e_schemel',8.6,0,21.5],['e_schemel',10.7,0,22.9],['m_rug',6.5,0,17.5,2.4,0,[.34,.05,.07],SAND],
   // Flur mit Ahnengalerie
   ['e_ahnenbild',13.66,0,13.6,1,1,[.07,.12,.24]],['e_ahnenbild',13.66,0,15.1,.9,1,[.10,.19,.13]],['e_ahnenbild',13.66,0,19.2,1,1,[.34,.05,.07]],['e_ahnenbild',22.34,0,17.3,1,3,[.24,.16,.07]],['e_ahnenbild',22.34,0,18.9,.9,3,[.07,.12,.24]],['m_mirror',22.34,.1,22.3,.9,3,GOLDH,GOLDH],['h_wandlicht',13.63,0,18.2,1,1],['h_wandlicht',22.37,0,13.1,1,3],['h_wandlicht',22.37,0,16.2,1,3],['h_wandlicht',13.63,0,22.3,1,1],['m_banner',15.7,0,11.66,1,0,[.34,.05,.07],GOLDH],['m_banner',20.3,0,11.66,1,0,[.07,.12,.24],GOLDH],
   // Gemach
   ['e_ahnenbild',29.0,0,11.66,.9,0,[.34,.05,.07]],['m_painting_3',24.6,.1,11.66,1,0,GOLDH,GOLDH],['h_wandlicht',25.9,0,11.63],['h_wandlicht',30.1,0,11.63],['h_wandlicht',34.5,0,11.63],['m_rug',28.9,0,15.2,1.9,0,[.34,.05,.07],SAND],['m_chair',25,0,15.45,1,0,DK,[.34,.05,.07]],['e_polstertruhe',32,0,14.55,1,0,[.34,.05,.07]],['e_buecherstapel',26.3,0,16.5],['e_stiefel',30.4,0,13.7],['h_fell',27.5,0,13.75,1,0,[.34,.24,.15]],['h_wandlicht',35.97,0,16.9,1,3],
   // Bibliothek
   ['e_wandkarte',35.97,0,21.9,1,3],['h_wandlicht',27.4,0,18.63],['h_wandlicht',34.8,0,18.63],['m_rugs',27,0,21.75,2.1,0,[.10,.19,.13],SAND],['m_chair',26.5,0,22.35,1,2,DK,[.10,.19,.13]],['m_chair',27.6,0,20.7,1,0,DK,[.10,.19,.13]],['e_teppich_rund',33.5,0,21.5,1.5,0,[.07,.12,.24],SAND],['e_buecherstapel',25.3,0,23.5],['e_papierknaeuel',31.0,0,22.7],['e_katze',28.6,0,22.6],['h_wandlicht',35.97,0,20.5,1,3]]},
 // Taverne: links der Ausschank mit Fasslager und Luke zum Keller, hinten der große Kamin mit Spanferkel, vorn Stammtisch und lange Tafel. Oben fünf Kammern: Barde Lukas, ein Wanderer, das Bad mit der Stiege, Wirt Bodo, das Gästezimmer
 tavern:{beute:'tavern',platz:{'6,5':[1,7]},zonen:[[16,0,19,3,'Gästezimmer']],gast:[16,0,19,3],
  plan:['B.w#A.p#Z.^#G.l#Ee.H','b..#a..#...#g..#ee..','...#...#...#...#...S','m..#..q#V..#o..#u...','#.###.###.###.###.##','...........Kk......h','F.N.................','f.n..Tt.........Q...','f.n..tt....LMR......','..................X.','.....X.......D......','y...............W.C.'],
  f:{B:['BED','h_bett',0,0,.5,1,EI,ROST],A:['BED','h_bett',0,0,.5,1,DK,[.44,.38,.22]],G:['BED','h_bett',0,0,.5,1,EI,[.20,.30,.22]],E:['BED','h_dbett',0,.5,.5,1,DK,[.40,.12,.14]],a:['BED',0],b:['BED',0],g:['BED',0],e:['BED',0],
   w:['STALL','e_notenpult'],p:['CRATE','e_reisegepaeck',0,0,0,1,[.42,.20,.14]],Z:['TROUGH','e_zuber',0,0,.1,1,[.50,.46,.36]],l:['SHELF','h_regal_wein'],H:['HEARTH','e_kamin_ziegel'],S:['SHELF','h_regal_buch',3],m:['COUNTER','e_nachttisch',1],q:['COUNTER','e_nachttisch',3],V:['CRATE','e_polstertruhe',1,0,0,.9,ROST],o:['DESK','h_pult',1],u:['DIVAN','h_sessel',1,0,0,1,[.30,.09,.09],GOLDH],
   K:['HEARTH','e_bratkamin',0,.5],k:['HEARTH',0],h:['COUNTER','m_harp',0,0,0,1,GOLDH,GOLDH],F:['BARREL','e_fasslager',1,0,1],f:['BARREL',0],N:['COUNTER','e_ausschank',1,0,1],n:['COUNTER',0],T:['TABLE','e_wirtstisch',0,.5,.5],t:['TABLE',0],Q:['TABLE','e_kartenspiel'],L:['TABLE','h_tisch_l'],M:['TABLE','h_tisch_m'],R:['TABLE','h_tisch_r'],D:['TABLE','h_tisch_e'],X:['BARREL','e_fasstisch'],W:['SACK'],y:['CRATE']},
  deko:[['h_wandlaute',2.25,0,.02],['h_wandlicht',1.4,0,0],['h_wandlicht',5.5,0,0],['h_wandlicht',9.45,0,0],['h_wandlicht',13.6,0,0],['h_wandlicht',18.3,0,0],['e_stiefel',5.4,0,1.5],['e_binsenmatte',9.0,0,2.55,1],['e_teppich_rund',13.9,0,2.4,1.1,0,[.24,.30,.22],SAND],['e_flickenteppich',5.5,0,2.6,1,1,[.44,.38,.22],[.40,.20,.14]],['m_rugs',18.3,0,2.3,1.5,0,[.40,.12,.14],SAND],['m_painting_2',15.97,.1,2.4,.8,1,GOLDH,GOLDH],['m_mirror',17.45,.1,.03,.7,0,GOLDH,GOLDH],
   ['e_speisetafel',4.12,0,4.66,.95],['e_zielscheibe',14.9,0,4.66,.9],['m_trophy_0',7,.15,4.66,1,0,EI,EI],['h_wandlicht',2.85,0,4.63],['h_wandlicht',8.2,0,4.63],['h_wandlicht',16.3,0,4.63],['e_kellerluke',1.1,0,9.75],['h_fell',12,0,6.55,1.1,0,[.34,.24,.15]],['m_rug',6,0,8,2,0,[.34,.13,.09],SAND],
   ['e_schemel',4.75,0,7.5],['e_schemel',6.1,0,6.75],['e_schemel',7.3,0,7.9],['e_schemel',5.2,0,9.2],['e_schemel',6.9,0,9.15],['e_auf_gelage',12.5,.6,8.5],['e_auf_wache',13.5,.6,10.5,.8],['e_schemel',12.75,0,10.6],['e_schemel',14.3,0,10.35],['e_bank',11.75,0,7.5],['e_bank',13.2,0,7.5],['e_bank',11.75,0,9.45,1,2],['e_bank',13.2,0,9.45,1,2],['m_chair',16.5,0,6.85,.86,0,DK,ROST],['m_chair',16.5,0,8.2,.86,2,DK,ROST],['e_schemel',18.45,0,6.1],['e_trommel',18.1,0,5.3,.8]]},
 // Kirche: Hochaltar, Kanzel und Taufstein vorn, sechs Reihen langer Bänke, Orgel, Beichtstuhl, Opferkerzen und bunte Fenster. Hinten links eine Ruhebank für Pilger
 chapel:{beute:'chapel',boden:'STONEF',wand:'SWALL',
  plan:['I...Xx...sCI','.....__.....','.k...__..t..','I....__....I','.....__....O','..QEE__QEE.o','.....__....o','I.QEE__QEE.I','.....__.....','..QEE__QEE..','.....__.....','I.QEE__QEE.I','.....__.....','..QEE__QEE..','.....__.....','I.QEE__QEE.I','b....__....f','d....__.....','B....__.....','p....__....I'],
  f:{X:['ALTAR','e_hochaltar',0,.5],x:['ALTAR',0],Q:['PEW','e_kirchenbank',0,1],E:['PEW',0],s:['STALL','e_heiligenfigur'],k:['COUNTER','e_kanzel'],t:['TROUGH','e_taufstein'],O:['COUNTER','e_orgel',3,0,1],o:['COUNTER',0],b:['STALL','e_beichtstuhl',1,0,.5],d:['STALL',0],f:['COUNTER','e_opferkerzen',3],B:['BED','e_pritsche',0,0,.5,1,[.34,.27,.18]],p:['BED',0]},
  deko:[['e_glasfenster',3.3,0,.03],['e_glasfenster',8.1,0,.03],['e_glasfenster',.03,0,5.5,1,1],['e_glasfenster',.03,0,9.5,1,1],['e_glasfenster',.03,0,13.5,1,1],['e_glasfenster',11.97,0,9.5,1,3],['e_glasfenster',11.97,0,13.5,1,3],['e_kerzenbaum',4.25,0,1.5],['e_kerzenbaum',7.75,0,1.5],['h_wandlicht',0,0,2,1,1],['h_wandlicht',12,0,2,1,3],['h_wandlicht',0,0,7.9,1,1],['h_wandlicht',12,0,12.4,1,3],['h_wandlicht',0,0,12.4,1,1],['h_wandlicht',12,0,17.4,1,3],['e_binsenmatte',1.7,0,18.9,1,1]]},
 // Casino: Automaten, drei Spieltische und das Glücksrad, rechts die Bar mit Spiegelwand, hinten das Büro mit Tresor. Automaten, Filztische und Roulette bleiben auf ihren Feldern (core.js sucht sie dort)
 casino:{beute:'tavern',platz:{'16,2':[17,1]},zonen:[[13,0,21,3,'Büro des Inhabers']],roul:[9,8],
  plan:['$.$.$.$.$.$.#Z..v..S_C','............#.........','.__________.#F...Pp..D','____........#U.......d','____........####.#####','g...JJJI..........Qqq.','....JJJ...............','..................Nnnn','V.JJJ....JJJ..........','V.JJJ....JJJ...k......','..........___.....k...','M..I...I..___..I.....M','z.........___........z'],
  f:{Z:['CRATE','e_tresor',0,0,.1],v:['SHELF','e_vitrine'],S:['SHELF','h_regal_buch'],F:['DIVAN','h_sessel',1,0,0,1,[.20,.08,.16],GOLDH],P:['DESK','e_prunkschreibtisch',0,.5],p:['DESK',0],U:['COUNTER','e_bueste'],D:['BED','h_bett',0,0,.5,1,DK,[.28,.10,.20]],d:['BED',0],g:['STALL','e_gluecksrad',1],Q:['SHELF','e_barschrank',0,1],q:['SHELF',0],N:['COUNTER','e_bartresen',0,1.5,0,.97,[.34,.07,.09]],n:['COUNTER',0],V:['DIVAN','h_sessel',1,0,0,1,[.34,.07,.09],GOLDH],k:['TABLE','e_kartenspiel'],z:['STALL','e_zitronenbaum']},
  deko:[['h_wandlicht',1,0,0],['h_wandlicht',5,0,0],['h_wandlicht',9,0,0],['h_wandlicht',15.3,0,0],['h_wandlicht',18.4,0,0],['m_painting_3',7.5,.15,.03,.9,0,GOLDH,GOLDH],['m_painting_4',3.5,.15,.03,.9,0,GOLDH,GOLDH],['m_banner',0,.1,3.4,1,1,[.34,.07,.09],GOLDH],['m_banner',0,.1,10.5,1,1,[.34,.07,.09],GOLDH],['h_wandlicht',13.6,0,4.63],['h_wandlicht',17.3,0,4.63],['h_wandlicht',22,0,9.5,1,3],['m_rug',17.6,0,2.5,1.7,0,[.28,.10,.20],GOLDH],['m_rugs',20.4,0,2.9,1.1,1,[.28,.10,.20],GOLDH],
   ['m_stool',18.6,0,8.3,1,0,DK,ROST],['m_stool',19.6,0,8.35,1,0,DK,ROST],['m_stool',20.6,0,8.3,1,0,DK,ROST],['m_stool',21.5,0,8.35,1,0,DK,ROST],['m_stool',4.6,0,7.35,1,0,DK,ROST],['m_stool',5.5,0,7.3,1,0,DK,ROST],['m_stool',6.4,0,7.35,1,0,DK,ROST],['m_stool',2.5,0,10.35,1,0,DK,ROST],['m_stool',3.6,0,10.3,1,0,DK,ROST],['m_stool',4.5,0,10.35,1,0,DK,ROST],['m_stool',9.3,0,10.3,1,0,DK,ROST],['m_stool',12.4,0,8.8,1,0,DK,ROST],
   ['m_chair',15.5,0,8.85,.86,0,DK,ROST],['m_chair',15.5,0,10.2,.86,2,DK,ROST],['m_chair',18.5,0,9.85,.86,0,DK,ROST],['m_chair',18.5,0,11.2,.86,2,DK,ROST],['e_kerzenbaum',13.3,0,5.5],['m_rugs',1.6,0,8.9,1.2,1,[.28,.10,.20],GOLDH]]},
 // Villa Fortunato: Himmelbett, gedeckte Festtafel, Klavier, Vitrine mit Pokalen und die eigene Büste
 cas1:{beute:'home',plan:['B.v.....K.U','b..........','...........','G..LMR....S','..........S','P..........','p.........C'],
  f:{B:['BED','h_himmel',0,0,.5,1,GOLDH,[.28,.12,.30]],b:['BED',0],v:['SHELF','e_vitrine'],K:['HEARTH','e_kamin_ziegel'],U:['COUNTER','e_bueste'],G:['DESK','m_piano',1],L:['TABLE','h_tisch_l'],M:['TABLE','h_tisch_m'],R:['TABLE','h_tisch_r'],S:['DIVAN','h_sessel',3,0,0,1,[.24,.11,.27],GOLDH],P:['DESK','e_prunkschreibtisch',1,0,.5],p:['DESK',0]},
  deko:[['e_auf_bankett',4.5,.6,3.5,1,0,[.28,.12,.30]],['m_chair',3.5,0,2.85,.86,0,DK,LILA],['m_chair',4.5,0,2.85,.86,0,DK,LILA],['m_chair',5.5,0,2.85,.86,0,DK,LILA],['m_chair',3.5,0,4.2,.86,2,DK,LILA],['m_chair',4.5,0,4.2,.86,2,DK,LILA],['m_chair',5.5,0,4.2,.86,2,DK,LILA],['m_rug',8.3,0,3.7,1.8,0,[.28,.12,.30],GOLDH],['m_painting_1',3.85,.15,.03,.95,0,GOLDH,GOLDH],['m_painting_3',6.95,.15,.03,.95,0,GOLDH,GOLDH],['m_mirror',0,.1,2.6,.9,1,GOLDH,GOLDH],['m_vase',9.5,0,.5,.8,0,[.45,.47,.52],GOLDH],['h_wandlicht',1.45,0,0],['h_wandlicht',9.4,0,0],['h_wandlicht',11,0,5.2,1,3],['m_harp',6.6,0,6.4,.8,0,GOLDH,GOLDH],['m_stool',1.25,0,3.5,.9,0,DK,LILA],['m_chair',1.3,0,6,.86,3,DK,LILA]]},
 // Handwerkshof: links Holgers Schreinerei, in der Mitte Floras Gartenkunst mit Springbrunnen, rechts Baldurs Bauplatz, vorn Schaufenster und Annahme
 werk:{beute:'home',zonen:[[0,0,6,5,'Schreinerei Holger'],[8,0,15,5,'Gartenkunst Flora'],[17,0,23,5,'Baumeister Baldur'],[0,7,7,10,'Schaufenster']],show:[[1,7],[4,7]],
  plan:['L.Dd..S#T..G..R.#M..Kk.Y','.......#........#.......','.......#..Ff....#.......','.......#..ff...X#......Z','W..Uu..#........#..Hh...','b.....s#x......z#c.....y','###.########.#####.#####','________................','________.......Nn.......','________............t.B.','________..............qf'],
  f:{L:['STALL','e_holzlager'],D:['BENCH','e_drechselbank',0,.5],d:['BENCH',0],S:['STALL','e_schrank_roh'],W:['STALL','e_wiege',1],U:['BENCH','e_hobelbank',0,.5],u:['BENCH',0],b:['CRATE','h_brettstapel',1],s:['STALL','e_saegebock',3],
   T:['STALL','e_blumentreppe'],G:['STALL','e_gartengeraet'],R:['STALL','e_rosenstock'],F:['TROUGH','e_springbrunnen',0,.5,.5],f:['TROUGH',0],X:['STALL','e_formgehoelz',3],x:['STALL','e_statue',1],z:['STALL','e_zitronenbaum'],
   Y:['SHELF','h_regal_zeug'],M:['STALL','e_messzeug'],K:['STALL','e_mauerprobe',0,.5],k:['STALL',0],y:['STALL','e_kranmodell',3],Z:['DESK','e_zeichenpult',3],H:['TABLE','e_hausmodell',0,.5],h:['TABLE',0],c:['CRATE'],N:['COUNTER','h_theke_l'],n:['COUNTER','h_theke_r'],t:['TABLE','h_tisch_e'],B:['BED','e_pritsche',0,0,.5,1,WOLLE],q:['BED',0]},
  deko:[['h_wandwerkzeug',5,0,.02],['h_wandlicht',1.45,0,0],['h_wandlicht',9.6,0,0],['h_wandlicht',13.4,0,0],['h_wandlicht',19.45,0,0],['e_bauplan',18.6,0,.03],['h_wandkraeuter',12.7,0,.02],['e_schemel',5.6,0,4.5],['e_schemel',22.1,0,3.5],['e_korb_kraut',13.4,0,5.4],['e_papierknaeuel',21.9,0,4.5],['h_auf_plan',15.5,.98,8.5],['h_auf_waage',16.5,.98,8.5,.9],['h_auf_krug',20.5,.6,9.5],['m_chair',19.7,0,9.5,.86,1,EI,MOOS],['m_chair',21.3,0,9.6,.86,3,EI,MOOS],['e_binsenmatte',12.6,0,9.4,1.2],['h_wandlicht',9.3,0,6.63],['h_wandlicht',15.3,0,6.63],['h_wandlicht',21.5,0,6.63],['e_bank',20.3,0,7.2,1],['e_stiefel',21.5,0,10.6]]},
 // Scheune: Heu bis unter das Dach, Räderpflug, Erntewagen und eine Legekiste mit Hennen
 barn:{beute:'home',boden:'STRAW',plan:['hhh.S.nhh','hh......h','h........','b.Pp..Wwk','b.......k','cc......C'],
  f:{S:['SHELF','h_regal_zeug'],n:['STALL','e_huehnernest'],P:['STALL','e_pflug',0,.5],p:['STALL',0],W:['CART'],w:['CART']},
  deko:[['h_wandwerkzeug',3.5,0,.02],['e_gartengeraet',5.5,0,.45],['h_stalllaterne',4.5,1.75,5.4],['h_sattel',0,0,2.5,.9,1],['e_korb_kraut',2.6,0,5.4],['e_schemel',7.4,0,5.4]]},
 // Stallungen von Matthes: vier Boxen, Putzplatz, Sättel auf Böcken
 stable:{beute:'home',boden:'STRAW',plan:['thlthlthlth','..l..l..l..','..l..l..l..','...........','..........C','Q.........S','h........sk'],
  f:{t:['TROUGH'],l:['STALL'],Q:['CRATE','e_putzplatz',1,0,0,1,[.28,.33,.24],SAND],S:['STALL','e_sattelbock',3,0,0,1,[.38,.20,.14]],s:['STALL','e_sattelbock',0,0,0,1,[.24,.30,.38]]},
  deko:[['h_stalllaterne',2,1.75,6.4],['h_stalllaterne',9,1.75,6.4],['h_sattel',0,0,3.6,.9,1],['e_schemel',1.3,0,5.9],['h_wandwerkzeug',11,0,3.6,.9,3]]},
 // Burgstall: Pferde der Wache, Amboss zum Beschlagen, Lanzen und Rüstzeug
 cstab:{beute:'home',boden:'STRAW',plan:['thlthlthlth','..l..l..l..','..l..l..l..','...........','..........C','A.........R','k........Sh'],
  f:{t:['TROUGH'],l:['STALL'],A:['ANVIL'],R:['RACK','e_speere',3],S:['STALL','e_sattelbock',0,0,0,1,[.20,.26,.42]]},
  deko:[['h_stalllaterne',2,1.75,6.4],['h_stalllaterne',9,1.75,6.4],['e_loeschtrog',.5,0,4.4,.8],['h_wandschwerter',0,0,3.4,.8,1,[.15,.2,.35]],['e_stiefel',8.5,0,6.5]]},
 // Bäcker Bernd: großer Steinofen, Knettrog an der Wand, Auslage mit Broten und Küchlein
 bakery:{beute:'bakery',plan:['Oo....mS','........','T......f','t.NMn..B','.......b','C.......'],
  f:{O:['OVEN','e_steinofen',0,.5],o:['OVEN',0],m:['SACK','e_mehlsaecke'],S:['SHELF','e_regal_brot'],f:['BARREL'],T:['TABLE','e_backtrog',1,0,.5],t:['TABLE',0],N:['COUNTER','h_theke_l'],M:['COUNTER','h_theke_m'],n:['COUNTER','h_theke_r'],B:['BED','h_bett',0,0,.5,1,EI,SAND],b:['BED',0]},
  deko:[['e_schiesser',2.65,0,.03],['e_auf_backwaren',2.55,.98,3.5],['h_auf_brote',3.5,.98,3.5],['h_auf_waage',4.5,.98,3.5,.9],['h_wandlicht',5.5,0,0],['h_wandlicht',0,0,4.5,1,1],['e_schemel',6.3,0,4.2],['h_wandkraeuter',7.98,0,2.5,.9,3]]},
 // Schmiedin Hilda: gemauerte Esse mit Blasebalg, Löschtrog, Kohle, fertige Klingen
 smith:{beute:'smith',boden:'STONEF',plan:['Eek...RA','l.......','..a....g','V.......','v......B','C......b'],
  f:{E:['HEARTH','e_esse',0,.5],e:['HEARTH',0],k:['CRATE','e_kohlekiste'],R:['RACK','e_waffenregal'],A:['ARMOR'],l:['TROUGH','e_loeschtrog'],a:['ANVIL'],g:['GRIND'],V:['BENCH','h_werkbank_r',1],v:['BENCH','h_werkbank_l',1],B:['BED','h_bett',0,0,.5,1,DK,ROST],b:['BED',0]},
  deko:[['h_wandwerkzeug',4.3,0,.02],['e_auf_schmied',.5,.85,3.6,1,1],['h_wandlicht',5.45,0,0],['h_wandschwerter',7.98,0,3.2,.8,3,[.4,.1,.08]],['e_schemel',1.35,0,4.1],['h_wandlicht',0,0,5.2,1,1]]},
 // Wache Otto: Arrestzelle, Hellebarden, Sturmglocke und ein Tisch zum Würfeln
 guard:{beute:'guard',plan:['B.S.H.Zz','b.....zz','........','D.Tt....','.......p','C......A'],
  f:{B:['BED','h_stockbett',0,0,.5,1,[.28,.31,.38]],b:['BED',0],S:['RACK','e_speere'],H:['HEARTH','h_kamin'],Z:['STALL','e_zelle',0,.5,.5],z:['STALL',0],D:['DESK','h_pult',1],T:['TABLE','h_tisch_l'],t:['TABLE','h_tisch_r'],p:['DUMMY'],A:['ARMOR']},
  deko:[['e_auf_wache',3,.6,3.5],['e_schemel',2.5,0,2.75],['e_schemel',3.5,0,4.25],['e_schemel',4.25,0,3.4],['e_schemel',1.3,0,3.5],['e_sturmglocke',5.45,0,0],['h_wandlicht',1.5,0,0],['h_wandlicht',0,0,2.5,1,1],['h_wandschwerter',7.98,0,3.3,.8,3,[.15,.2,.35]]]},
 // Abenteurergilde: runde Lagetafel, Theke mit Auftragsbuch, Ausrüstung zum Mitnehmen. Oma Hedwig strickt am Kamin
 h1:{beute:'home',plan:['R..Qq..H','........','..Gg...h','B.gg.NnD','b......d','C.......'],
  f:{R:['SHELF','e_regal_reise'],Q:['PEW','e_bank',0,.5,-.1],q:['PEW',0],H:['HEARTH','e_kamin_ziegel'],G:['TABLE','e_gildentafel',0,.5,.5],g:['TABLE',0],h:['DIVAN','e_ohrensessel',3],N:['COUNTER','e_gildentheke',0,.5],n:['COUNTER',0],B:['BED','h_bett',0,0,.5,1,DK,ROST],b:['BED',0],D:['BED','h_bett',0,0,.5,1,EI,LILA],d:['BED',0]},
  deko:[['e_trophaee',1.95,0,0,.95],['e_schemel',1.45,0,2.4],['e_schemel',4.35,0,2.3],['e_schemel',2.4,0,4.4],['h_fell',6.1,0,1.9,1,1,[.40,.28,.17]],['h_wandlicht',6.5,0,0],['h_wandlicht',0,0,2.3,1,1],['m_banner',7.98,.1,3.3,.9,3,[.42,.09,.08],[.6,.46,.18]],['e_stiefel',1.35,0,5.3]]},
 // Händlerin Greta: Stoffballen, Geschirr, gepackte Reiseware und ein Tisch zum Abwiegen
 h2:{beute:'home',plan:['SK....HB','.......b','w.......','..Tt....','.......s','C......f'],
  f:{S:['SHELF','e_regal_stoff'],K:['SHELF','e_regal_ton'],H:['HEARTH','e_kachelofen'],B:['BED','h_bett',0,0,.5,1,EI,[.44,.27,.13]],b:['BED',0],w:['CRATE','e_warenstapel',1],T:['TABLE','h_tisch_l'],t:['TABLE','h_tisch_r'],s:['SACK'],f:['BARREL']},
  deko:[['e_auf_handel',2.55,.6,3.5],['h_auf_kerze',3.6,.6,3.5],['m_chair',2.6,0,2.9,.86,0,EI,ROST],['m_chair',3.5,0,4.15,.86,2,EI,ROST],['m_rug',3.1,0,3.5,1.4,0,[.36,.16,.10],SAND],['m_mirror',2.9,.1,.03,.85,0,GOLDH,GOLDH],['h_wandlicht',5.45,0,0],['m_tapestry',0,-.1,4.2,.75,1,[.40,.22,.10],SAND],['h_wandlicht',8,0,3.2,1,3]]},
 // Schreiner Holger: Hobelbank voller Späne, Sägebock, Bretterlager und eine halb fertige Wiege
 h7:{beute:'home',plan:['L..H...B','.......b','W......E','..Uu..s.','........','C......f'],
  f:{L:['STALL','e_holzlager'],H:['HEARTH','h_kamin'],B:['BED','h_bett',0,0,.5,1,[.52,.36,.20],MOOS],b:['BED',0],W:['STALL','e_wiege',1],U:['BENCH','e_hobelbank',0,.5],u:['BENCH',0],s:['STALL','e_saegebock',1],E:['TABLE','h_tisch_e'],f:['BARREL']},
  deko:[['h_wandwerkzeug',1.9,0,.02],['h_auf_essen',7.5,.6,2.5],['m_chair',6.85,0,2.5,.86,1,[.52,.36,.20],MOOS],['m_chair',7.5,0,3.3,.86,2,[.52,.36,.20],MOOS],['h_brettstapel',.55,0,4.2,.9,1],['h_wandlicht',5.4,0,0],['h_wandwerkzeug',0,0,3.6,.9,1],['e_binsenmatte',5.5,0,1.3,1.3,1]]},
 // Haus des Alchemisten: Turmofen, mannshohe Destille, Mineralien und Kreidetafel
 h8:{beute:'healer',plan:['MA....DB','.......b','T.......','t..P...g','.......s','C.......'],
  f:{M:['SHELF','e_regal_mineral'],A:['CAULDRON','e_athanor'],D:['CAULDRON','e_destille_gross'],B:['BED','h_bett',0,0,.5,1,DK,[.16,.24,.20]],b:['BED',0],T:['TABLE','e_brautisch',1,0,.5],t:['TABLE',0],P:['DESK','h_pult'],g:['COUNTER','e_armillar'],s:['SACK','e_korb_rollen',3]},
  deko:[['e_sterntafel',2.85,0,0,.9],['h_auf_traenke',.5,.6,2.5,1,1],['e_auf_destille',.5,.6,3.45,.9,1],['e_schemel',1.4,0,3.1],['m_chair',3.5,0,2.72,.86,0,DK,MOOS],['m_rugs',5.5,0,3.2,1.6,0,[.16,.26,.22],[.55,.48,.28]],['e_buecherstapel',2.4,0,3.5],['e_papierknaeuel',4.4,0,4.3,.9],['h_wandkraeuter',5.45,0,.02,.9],['h_wandlicht',0,0,4.6,1,1],['h_wandlicht',8,0,2.5,1,3]]},
 // Gärtnerin Linde und Witwe Berta: eine Hälfte voller Pflanzen, die andere mit Schaukelstuhl und dem Bild von Bertas Mann
 h9:{beute:'home',plan:['FG....HB','.......b','T......s','t..E...g','.......D','C.Z....d'],
  f:{F:['STALL','e_blumentreppe'],G:['STALL','e_gartengeraet'],H:['HEARTH','e_kamin_lehm'],B:['BED','h_bett',0,0,.5,1,DK,[.26,.22,.28]],b:['BED',0],T:['BENCH','e_pflanztisch',1,0,.5],t:['BENCH',0],s:['DIVAN','e_schaukelstuhl',3],g:['COUNTER','e_gedenktisch',3],E:['TABLE','h_tisch_e'],Z:['STALL','e_zitronenbaum'],D:['BED','h_bett',0,0,.5,1,EI,[.34,.40,.20]],d:['BED',0]},
  deko:[['h_auf_kerze',3.5,.6,3.5],['m_chair',3.5,0,2.72,.86,0,EI,MOOS],['m_chair',3.5,0,4.25,.86,2,EI,MOOS],['e_teppich_rund',5.6,0,1.9,1.5,0,[.34,.28,.40],SAND],['h_wandkraeuter',2.9,0,.02,.9],['h_wandlicht',5.45,0,0],['h_wandlicht',0,0,4.4,1,1],['e_korb_kraut',1.3,0,1.5,.8]]},
 // Familie von Mia: Ehebett, Spinnrad und Mias Ecke mit Steckenpferd, Holzburg und eigenen Bildern
 h6:{beute:'home',plan:['Dd....HS','dd......','.......K','Z.Tt...B','u......b','C.......'],
  f:{D:['BED','h_dbett',0,.5,.5,1,EI,[.30,.34,.40]],d:['BED',0],H:['HEARTH','e_kamin_ziegel'],S:['SHELF','h_regal_waren'],K:['CRATE','e_steckenpferd',3],B:['BED','h_bett',0,0,.42,.84,[.55,.40,.24],[.46,.18,.24]],b:['BED',0],T:['TABLE','h_tisch_l'],t:['TABLE','h_tisch_r'],Z:['WHEEL','h_spinnrad',1],u:['STALL','e_spielburg']},
  deko:[['h_auf_teller',2.5,.6,3.5],['h_auf_essen',3.5,.6,3.5],['m_chair',2.5,0,2.72,.86,0,EI,BLAU],['m_chair',3.5,0,2.72,.86,0,EI,BLAU],['e_schemel',3.5,0,4.25,.8],['e_kinderbilder',7.98,-.15,4.0,1,3],['e_teppich_rund',5.8,0,3.9,1.6,0,[.46,.18,.24],[.60,.50,.34]],['m_painting_2',2.9,.15,.03,.8,0,DK,DK],['h_wandlicht',5.45,0,0],['h_wandlicht',0,0,3.0,1,1]]},
 // Leer stehendes Haus: Möbel unter Laken, Spinnweben, zurückgelassene Sachen
 h5:{beute:'home',plan:['U......R','........','..Vv...B','s......b','........','C.......'],
  f:{U:['CRATE','e_umzugskram'],R:['SHELF','e_umzugsregal'],V:['TABLE','e_verhuellt_tisch',0,.5],v:['TABLE',0],s:['DIVAN','e_verhuellt_sessel',1],B:['BED','h_bett',0,0,.5,1,[.40,.34,.27],[.52,.47,.38]],b:['BED',0]},
  deko:[['e_spinnweben',7.97,-.02,.03],['e_spinnweben',.03,-.02,4.2,1,1],['m_painting_0',2.4,.1,.03,.85,0,DK,DK],['h_wandlicht',5.6,0,0]]},
 // Bruder Anselm: Schreibpult mit bemalter Handschrift, Gebetsbank, schlichte Pritsche
 h10:{beute:'home',plan:['B..Dd.SH','b.......','........','P..E...K','........','C......f'],
  f:{B:['BED','e_pritsche',0,0,.5,1,[.34,.27,.18]],b:['BED',0],D:['DESK','e_skriptorium',0,.5],d:['DESK',0],S:['SHELF','h_regal_buch'],H:['HEARTH','e_kamin_lehm'],P:['PEW','e_betbank',1],E:['TABLE','h_tisch_e'],K:['COUNTER','e_kerzenbaum'],f:['BARREL']},
  deko:[['e_schemel',3.95,0,1.35],['h_auf_essen',3.5,.6,3.5],['e_schemel',3.5,0,2.75],['e_schemel',3.5,0,4.25],['e_buecherstapel',5.45,0,.6],['e_binsenmatte',1.75,0,3.5,1.1,1],['h_wandlicht',1.8,0,0],['h_wandkraeuter',7.98,0,4.5,.9,3],['h_wandlicht',0,0,2.3,1,1]]},
 // Gartenkünstlerin Flora: halb behauene Statue, Staffelei, Kletterrose und ein Garten im Kleinen
 h11:{beute:'home',plan:['R.....HB','.......b','E.......','...Tt...','......M.','C......k'],
  f:{R:['STALL','e_rosenstock'],H:['HEARTH','e_kamin_lehm'],B:['BED','h_bett',0,0,.5,1,EI,[.48,.30,.28]],b:['BED',0],E:['STALL','e_staffelei',1],T:['TABLE','h_tisch_l'],t:['TABLE','h_tisch_r'],M:['STALL','e_statue'],k:['SACK','e_korb_kraut']},
  deko:[['e_auf_garten',3.95,.6,3.5,1.05],['m_chair',3.5,0,2.72,.86,0,EI,[.48,.30,.28]],['e_schemel',1.45,0,2.5],['m_painting_3',2.4,.15,.03,.85,0,GOLDH,GOLDH],['e_flickenteppich',5.5,0,2.0,1.25,1,[.36,.42,.26],[.56,.34,.30]],['h_wandlicht',5.45,0,0],['h_wandkraeuter',0,0,3.7,1,1],['m_painting_1',7.98,.15,3.3,.85,3,DK,DK]]},
 // Baumeister Baldur: Fachwerkhaus als Modell, Bauplan an der Wand, Messlatten und Ziegel
 h12:{beute:'home',plan:['Z....H.SB','........b','P........','...Mm....','........f','C........'],
  f:{Z:['STALL','e_messzeug'],H:['HEARTH','e_kachelofen'],S:['SHELF','h_regal_zeug'],B:['BED','h_bett',0,0,.5,1,DK,[.30,.27,.20]],b:['BED',0],P:['DESK','e_zeichenpult',1],M:['TABLE','e_hausmodell',0,.5],m:['TABLE',0],f:['BARREL']},
  deko:[['e_bauplan',2.9,0,0,1.05],['e_schemel',1.5,0,2.5],['e_schemel',3.4,0,2.7],['e_papierknaeuel',1.5,0,4.0,.9],['h_brettstapel',8.4,0,3.1,.9,3],['e_flickenteppich',6.4,0,2.3,1.3,1,[.26,.30,.34],[.50,.38,.22]],['h_wandlicht',6.5,0,0],['h_wandlicht',0,0,3.9,1,1]]},
 // Croupier Kasimir: Spieltischchen, Weinregal, Gehrock und Hut
 cas2:{beute:'home',plan:['B..W.H.G','b.......','........','..K....s','........','C.......'],
  f:{B:['BED','h_bett',0,0,.5,1,DK,[.13,.14,.22]],b:['BED',0],W:['SHELF','e_regal_wein'],H:['HEARTH','e_kamin_ziegel'],G:['STALL','e_garderobe'],K:['TABLE','e_kartenspiel'],s:['DIVAN','h_sessel',3,0,0,1,[.34,.07,.09],[.5,.4,.2]]},
  deko:[['m_chair',2.5,0,2.7,.86,0,DK,[.34,.07,.09]],['m_chair',2.5,0,4.3,.86,2,DK,[.34,.07,.09]],['m_rug',2.6,0,3.5,1.3,0,[.30,.06,.08],[.55,.43,.2]],['m_mirror',1.9,.1,.03,.85,0,GOLDH,GOLDH],['h_wandlicht',4.5,0,0],['m_painting_1',7.98,.15,3.5,.85,3,GOLDH,GOLDH],['h_wandlicht',0,0,2.9,1,1]]},
 // Croupière Bella: Himmelbett, Frisiertisch, rotes Abendkleid
 cas3:{beute:'home',plan:['B..M..HK','b.......','........','..E....P','........','C......f'],
  f:{B:['BED','h_himmel',0,0,.5,1,GOLDH,[.42,.14,.20]],b:['BED',0],M:['DESK','e_schminktisch'],H:['HEARTH','e_kachelofen'],K:['STALL','e_kleiderpuppe'],E:['TABLE','h_tisch_e'],P:['DIVAN','e_polstertruhe',3],f:['CRATE']},
  deko:[['e_schemel',3.5,0,1.25],['h_auf_kerze',2.5,.6,3.5],['m_chair',2.5,0,2.72,.86,0,[.5,.38,.25],[.42,.14,.20]],['m_chair',2.5,0,4.28,.86,2,[.5,.38,.25],[.42,.14,.20]],['m_rugs',5.2,0,2.6,1.7,0,[.46,.20,.24],[.64,.52,.36]],['m_tapestry',5.1,-.1,.03,.7,0,[.42,.14,.20],GOLDH],['m_painting_3',0,.15,3.3,.85,1,GOLDH,GOLDH],['h_wandlicht',1.8,0,0],['h_wandlicht',8,0,2.5,1,3]]},
 // Hof Jorg: Kochstelle, Vorräte, Kornkasten mit Huhn, Butterfass
 farm:{beute:'home',plan:['FV.....B','.......b','k.......','..Tt....','.......m','C......h'],
  f:{F:['HEARTH','e_kochstelle'],V:['SHELF','e_regal_vorrat'],B:['BED','h_bett',0,0,.5,1,EI,[.42,.36,.18]],b:['BED',0],k:['CRATE','e_kornkiste',1],T:['TABLE','h_tisch_l'],t:['TABLE','h_tisch_r'],m:['BARREL','e_butterfass',3],h:['HAY']},
  deko:[['e_schinken',3.3,0,0],['e_auf_brotzeit',2.9,.6,3.5],['e_bank',3,0,4.2],['e_schemel',2.5,0,2.75],['m_chair',3.5,0,2.72,.86,0,EI,MOOS],['e_flickenteppich',5.6,0,2.8,1.5,1,[.44,.22,.16],[.30,.36,.24]],['h_wandlicht',5.4,0,0],['h_wandlicht',0,0,3.9,1,1],['e_stiefel',5.6,0,5.3],['h_wandkraeuter',7.98,0,3.3,1,3]]},
 // Kaserne: drei Stockbetten, langer Tisch, Helmregal, Hellebarden und Trommel
 cbarr:{beute:'guard',boden:'STONEF',wand:'SWALL',plan:['B.D.E.H.RS','b.d.e.....','..........','TUUt....p.','..........','C........m','A........A'],
  f:{B:['BED','h_stockbett',0,0,.5,1,[.22,.27,.38]],D:['BED','h_stockbett',0,0,.5,1,[.36,.24,.16]],E:['BED','h_stockbett',0,0,.5,1,[.28,.31,.22]],b:['BED',0],d:['BED',0],e:['BED',0],H:['HEARTH','h_kamin'],R:['RACK','e_speere'],S:['SHELF','e_regal_helm'],A:['ARMOR'],T:['TABLE','h_tisch_l'],U:['TABLE','h_tisch_m'],t:['TABLE','h_tisch_r'],p:['DUMMY'],m:['STALL','e_trommel']},
  deko:[['e_auf_wache',.9,.6,3.5],['h_auf_plan',2.3,.6,3.5],['h_auf_zinn',3.4,.6,3.5],['e_bank',.7,0,4.25],['e_bank',2.6,0,4.25],['e_schemel',1.5,0,2.75],['e_schemel',3.1,0,2.75],['m_banner',7.5,0,.03,1,0,[.13,.19,.36],[.6,.46,.18]],['h_wandschwerter',0,0,2.6,.8,1,[.15,.2,.35]],['h_wandlicht',3.5,0,0],['h_wandlicht',5.5,0,0],['h_wandlicht',10,0,4.2,1,3],['e_stiefel',5.4,0,1.5]]}
}};
window.AKE=(welt,id)=>{const e=HAUS[welt]&&HAUS[welt][id];if(!e)return null;if(!e.feld){e.boden=e.boden||'WOOD';e.wand=e.wand||'IWALL';e.feld=(x,y)=>{const z=e.plan[y];return z&&e.f[z[x]]||null;};}return e;};
})();
