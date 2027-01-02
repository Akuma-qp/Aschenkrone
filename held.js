'use strict';
// ---------- Charakter-Editor ----------
// Baut die Oberfläche in #charSel. ui.js ruft AKHeld(api) einmal auf und nutzt open(look, edit), tick(dt) und isOpen().
// Neue Einstellungen: Wert in STD eintragen, in panel() anzeigen, in lookDraw() (r2d.js) an die Renderer weitergeben.
window.AKHeld=function(api){
const {G,el,done,cancel,toast,init3d}=api;
const STD={gender:'m',skin:'#f1c27d',flush:0,hair:'#6b3e1e',grey:0,style:'short',hairL:'mittel',hairP:null,hair2:'#d8b060',eyes:'#3a6ea8',eyes2:null,brows:'normal',browC:null,beard:null,beardC:null,lips:null,lidC:null,marks:[],paintC:'#1f2e8c',falten:0,tatG:null,tatH:null,tatS:null,tatC:'#1d2a33',ear:'none',build:'normal',height:.5,bust:0,tunic:'#3d6fb6',legs:'#4a3a2a',boots:'#422914',belt:'#422914',cut:'pants',cape:'none',inkl:1,
 art:null,ears:null,tail:null,fur:null,fur2:null,ohrs:0,muster:null,schnurr:0,schnurC:null,tnase:null,tnasC:null,zahn:null,pup:0,t_ohrg:.5,t_ohrb:.5,t_ohrn:.5,t_schwl:.5,t_schwb:.5,t_schnl:.5,t_nasg:.5};
// Körperregler: Mitte .5 = Grundfigur. lookDraw reicht sie als km weiter, aussehen3d.js dehnt damit die Knochen
const FORM={oben:[['f_schulter','Schulterbreite','schmal','breit'],['f_nacken','Nacken','schmal','kräftig'],['f_brustk','Brustkorb','schmal','kräftig'],['f_taille','Taille','schmal','breit'],['f_bauch','Bauch','flach','rund'],['f_seite','Hüftspeck','straff','weich'],['f_rumpf','Oberkörperlänge','kurz','lang']],
 arme:[['f_ober','Oberarme','dünn','kräftig'],['f_unter','Unterarme','dünn','kräftig'],['f_hand','Hände','klein','groß'],['f_arml','Armlänge','kurz','lang']],
 po:[['f_po','Po','flach','groß'],['f_poh','Höhe','tief','hoch'],['f_pob','Breite','schmal','breit']],
 beine:[['f_huefte','Hüfte','schmal','breit'],['f_schenkel','Oberschenkel','dünn','kräftig'],['f_wade','Waden','dünn','kräftig'],['f_fuss','Füße','klein','groß'],['f_beinl','Beinlänge','kurz','lang']],
 khals:[['f_kopf','Kopfgröße','klein','groß'],['f_halsl','Halslänge','kurz','lang'],['f_hals','Halsdicke','dünn','kräftig']]};
const BRUST=[['f_brusth','Höhe der Brust','tief','hoch'],['f_brusta','Abstand der Brust','eng','weit']];
const FKEYS=['f_gewicht','f_muskel'].concat(...Object.values(FORM).concat([BRUST]).map(a=>a.map(x=>x[0])));for(const k of FKEYS)STD[k]=.5;
// Gesichtsregler, gleiche Form: lookDraw reicht sie als gf weiter
const GFORM={kopff:[['g_gbreit','Gesichtsbreite','schmal','breit'],['g_glang','Gesichtslänge','kurz','lang'],['g_stirn','Stirn','flach','gewölbt'],['g_schlaefe','Schläfen','schmal','breit']],
 augen:[['g_augg','Größe','klein','groß'],['g_auga','Abstand','eng','weit'],['g_augh','Höhe','tief','hoch'],['g_augn','Neigung','fallend','steigend'],['g_augt','Tiefe','tief liegend','vorstehend']],
 brauen:[['g_brau','Höhe','tief','hoch'],['g_braua','Abstand','eng','weit'],['g_braun','Neigung','fallend','steigend'],['g_brauv','Wulst','flach','kräftig']],
 nase:[['g_nasg','Größe','klein','groß'],['g_nasl','Länge','kurz','lang'],['g_nasb','Breite','schmal','breit'],['g_nasr','Nasenrücken','flach','hoch'],['g_nasw','Nasenwurzel','flach','hoch'],['g_nass','Nasenspitze','gesenkt','gehoben']],
 mund:[['g_mundb','Breite','schmal','breit'],['g_lippen','Lippen','schmal','voll'],['g_oberl','Oberlippe','schmal','voll'],['g_unterl','Unterlippe','schmal','voll'],['g_mundw','Mundwinkel','ernst','lächelnd'],['g_mundh','Höhe','tief','hoch'],['g_mundv','Mund nach vorn','zurück','vor']],
 gform:[['g_wange','Wangen','schmal','voll'],['g_wangenk','Wangenknochen','flach','betont'],['g_kiefer','Kiefer','schmal','breit']],
 kinn:[['g_kinnl','Kinnlänge','kurz','lang'],['g_kinnv','Kinn nach vorn','zurück','vor'],['g_kinnb','Kinnbreite','spitz','breit'],['g_unterk','Unterkinn','straff','weich'],['f_hals','Halsdicke','dünn','kräftig'],['f_halsl','Halslänge','kurz','lang'],['g_kehl','Kehlkopf','flach','betont']],
 ohren:[['g_ohr','Größe','klein','groß'],['g_ohrab','Abstehen','anliegend','abstehend'],['g_ohrs','Spitze','rund','spitz']]};
const GKEYS=[].concat(...Object.values(GFORM).map(a=>a.map(x=>x[0]))).filter(k=>k[0]==='g');for(const k of GKEYS)STD[k]=.5;
// Fertige Gesichter: Name und die Regler, die von der Mitte abweichen (für jeden Körper gleich, wirken aber auf dessen Grundgesicht)
const GFERTIG=[['Ausgewogen',{}],['Sanft',{augg:.7,augn:.45,brauv:.3,nasg:.35,nasb:.35,lippen:.62,mundw:.7,kinnb:.35,kiefer:.35,wange:.65,wangenk:.45}],['Markant',{augg:.42,brau:.35,brauv:.7,nasr:.65,nasg:.55,lippen:.42,kinnl:.65,kinnv:.65,kinnb:.7,kiefer:.8,wange:.3,wangenk:.7}],
 ['Edel',{augg:.55,augn:.7,brau:.65,nasl:.55,nasb:.3,nasr:.65,mundb:.42,kinnl:.6,kinnb:.35,kiefer:.4,wange:.35,wangenk:.8}],['Jung',{augg:.85,auga:.58,brau:.6,brauv:.25,nasg:.25,nasb:.4,nasr:.35,lippen:.6,kinnl:.32,kinnb:.4,kiefer:.4,wange:.85}],['Freundlich',{augg:.6,augn:.38,brau:.6,nasg:.55,nasb:.6,mundb:.7,mundw:.9,wange:.75,kiefer:.55}],
 ['Wild',{augg:.4,augn:.75,brau:.2,brauv:.8,nasb:.65,nasr:.7,mundb:.62,mundw:.25,kinnv:.6,kiefer:.7,wange:.25,wangenk:.7}],['Katzenhaft',{augg:.65,augn:.95,auga:.6,brau:.6,nasg:.35,nasb:.45,lippen:.68,mundb:.42,kinnb:.25,kinnl:.42,kiefer:.35,wangenk:.8}],['Weise',{augg:.42,augn:.35,brauv:.65,nasg:.65,nasl:.7,nasr:.65,lippen:.35,kinnl:.6,wange:.35,wangenk:.6,ohr:.7}],
 ['Kräftig',{augg:.45,brauv:.6,nasg:.65,nasb:.75,mundb:.65,lippen:.6,kinnb:.75,kiefer:.85,wange:.8}],['Zart',{augg:.7,auga:.45,brauv:.3,nasg:.25,nasb:.25,nasl:.42,mundb:.35,lippen:.58,kinnl:.42,kinnb:.25,kinnv:.42,kiefer:.2,wange:.5}],['Kantig',{augg:.45,augh:.42,brau:.4,nasl:.6,nasb:.4,lippen:.38,mundb:.58,kinnb:.85,kinnl:.6,kiefer:.75,wange:.2,wangenk:.75}]];
// ---------- Tiermenschen ----------
// Nur wer in Roffelheim anfängt, ist einer (tier). art = Gattung; Ohren, Schweif und die kleinen Merkmale lassen sich danach einzeln ändern
const ARTEN={fox:['Fuchs',{tnase:'fuchs',pup:1}],cat:['Katze',{schnurr:1,tnase:'katze',pup:1}],dog:['Hund',{}],wolf:['Wolf',{zahn:'zwei'}]},TSTD=['ears','tail','fur','fur2','ohrs','muster','schnurr','schnurC','tnase','tnasC','zahn','pup','t_ohrg','t_ohrb','t_ohrn','t_schwl','t_schwb','t_schnl','t_nasg'];
const gattung=a=>{const r={};for(const k of TSTD)r[k]=STD[k];return Object.assign(r,{art:a,ears:a,tail:a},ARTEN[a][1]);};
const gsatz=o=>{const r={};for(const k of GKEYS)r[k]=o[k.slice(2)]==null?.5:o[k.slice(2)];return r;};
// Vorgaben je Körper. Alles andere steht jedem offen; inkl = Aussehen stammt aus dem Editor, in dem es keine Sperren nach Geschlecht mehr gibt
const EIGEN={m:{style:'short',bust:0,lips:null},f:{style:'long',bust:.35,lips:'#b5615a'}},std=g=>Object.assign({},STD,EIGEN[g==='f'?'f':'m'],{gender:g==='f'?'f':'m'});
const HAIR=['#0e0a08','#1e1410','#3a2414','#4a2a14','#6b3e1e','#8a5226','#a0622a','#c07a3a','#d8b060','#ecd496','#e8e0d0','#9a9a9e','#a02818','#d04a20','#3a3a48','#2a4a8a','#6a2a7a','#2a6a4a'];
const BUNT=['#e05a9a','#f0a8c8','#8a4ad0','#3a8ae0','#30b8b0','#4ab850','#e03028','#f08030'];
const STOFF=['#3d6fb6','#2a4a7a','#a03030','#7a1a2a','#3a7a3a','#2a5a3a','#6a4a8a','#8a6a3a','#5a3a22','#2a2a30','#c8a040','#d8d0c0','#c86a3a','#4a8a8a'];
const LEDER=['#4a3a2a','#422914','#6a4a2a','#8a6a3a','#2a2a30','#17120f','#5a5a5e','#7a1a2a','#2a4a7a','#2a5a3a','#b8a888'];
const O={muster:[[null,'Natürlich'],['aus','Einfarbig'],['spitze','Helle oder dunkle Spitze'],['ringel','Geringelt']],zahn:[[null,'Ohne'],['eins','Einer'],['zwei','Zwei']],tnase:[[null,'Menschlich'],['fuchs','Fuchsnase'],['katze','Katzennase']],tnasC:['#2a1c18','#4a2e26','#8a5048','#c8767a','#e09a98','#5a5458'],tform:Object.entries({fox:'Fuchs',cat:'Katze',dog:'Hund',wolf:'Wolf'}),
 skin:['#fbe3cc','#f6d5b0','#f3cda6','#f1c27d','#e5b088','#dca27c','#d9a066','#c68a58','#c07c50','#b07a4a','#a06a42','#8d5a36','#7a4e2d','#6a4228','#5a3822','#4e3020','#3a2418','#2c1a12'],
 style:[['edgar','Edgar'],['fade','Übergang'],['crop','Kurzer Pony'],['curtain','Mittelscheitel'],['quiff','Tolle'],['slick','Zurückgekämmt'],['undercut','Undercut'],['mullet','Mullet'],['lockmullet','Lockiger Mullet'],['wolf','Wolf Cut'],['wolfwild','Wolf Cut, strubbelig'],['short','Kurz'],['pixie','Kurz gestuft'],['side','Seitenscheitel'],['messy','Zerzaust'],['curly','Locken'],['afro','Afro'],['dreads','Dreadlocks'],['rasta','Rastazöpfe'],['wavy','Wellig'],['bob','Bob'],['bangs','Pony'],['fransen','Fransiger Pony'],['bobpony','Bob mit Pony'],['ponykurz','Kurz mit Pony'],['hime','Hime Cut'],['shoulder','Schulterlang'],['long','Lang offen'],['halfup','Halb hoch'],['tail','Pferdeschwanz'],['highpony','Hoher Zopf'],['braid','Flechtzopf'],['sidebraid','Seitenzopf'],['twin','Zwei Zöpfe'],['crown','Kranzfrisur'],['bun','Dutt'],['spacebuns','Zwei Dutts'],['topknot','Haarknoten'],['mohawk','Irokese'],['anwind','Windzerzaust'],['anschwung','Schwungvoll'],['anigel','Stachelig'],['anzotte','Stufig und wild'],['aneinauge','Ein Auge verdeckt'],['antenne','Freche Strähne'],['anfluegel','Lange Seitensträhnen'],['antiefzopf','Lockerer Zopf'],['anschulter','Zopf über der Schulter'],['anflecht','Flechtzopf mit Pony'],['anzweizopf','Zwei Flechtzöpfe mit Pony'],['anzweischweif','Zwei lockere Zöpfe'],['anseitlocken','Lockenzopf zur Seite'],['anseitdutt','Dutt zur Seite'],['anduttpony','Zwei Dutts mit Strähnen'],['anseite','Lang mit Seitenpony'],['anpuppe','Große Locken mit Pony'],['ankorken','Korkenzieherlocken'],['buzz','Kurzgeschoren'],['bald','Glatze']],
 hairP:[[null,'Ohne'],['fein','Feine Strähnen'],['breit','Breite Strähnen'],['vorn','Vorne'],['spitzen','Spitzen'],['verlauf','Verlauf'],['unter','Unterhaar'],['halb','Halb und halb']],
 hairL:[['kurz','Kurz'],['mittel','Mittel'],['lang','Lang']],
 beard:[[null,'Ohne'],['stubble','Stoppeln'],['mustache','Schnurrbart'],['goatee','Kinnbart'],['anchor','Ankerbart'],['mutton','Koteletten'],['small','Kranzbart'],['short','Kurz'],['full','Vollbart'],['forked','Gabelbart'],['braided','Zopfbart'],['long','Langbart']],
 eyes:['#3a6ea8','#5a9ad8','#4a8a4a','#7aa05a','#6a4020','#8a5a2a','#2a2a2a','#7a9ab0','#a07020','#7a3a8a'],
 brows:[['thin','Schmal'],['normal','Normal'],['thick','Buschig']],
 lid:['#6a4a3a','#3a2a2a','#8a5a6a','#5a4a7a','#3a5a7a','#4a6a4a','#b08a4a'],
 lips:['#c98a80','#b5615a','#d8707a','#b02838','#7a2a3a','#8a5a50'],
 tatG:[[null,'Ohne'],['runen','Stirnrunen'],['mond','Mond'],['krieger','Kriegerstreifen'],['kinnlinien','Kinnlinien'],['augenband','Augenband'],['ranke','Ranke']],tatH:[[null,'Ohne'],['knoten','Flechtband'],['runenband','Runenband'],['rabe','Vogel'],['schlange','Schlange']],tatS:[[null,'Ohne'],['schwingen','Schwingen'],['dornen','Dornen'],['sonne','Sonne'],['sterne','Sternbild']],
 tatC:['#1d2a33','#2a4a7a','#7a1f1f','#1f5a44','#5a2f6a','#7a4a24','#e8e2d4'],
 marks:[['freckles','Sommersprossen'],['scar','Narbe'],['mole','Schönheitsfleck'],['paint','Kriegsbemalung']],
 paint:['#1f2e8c','#a02020','#e8e2d4','#1a1a1c','#2a6a3a','#c8902a'],
 ear:[['none','Keine'],['gold','Gold'],['silver','Silber']],
 build:[['slim','Schlank'],['normal','Normal'],['musc','Muskulös'],['broad','Stämmig'],['fat','Beleibt']],
 cut:[['pants','Hose'],['skirt','Rock']],
 cape:['none','#8a1a1a','#1a3a7a','#2a5a2a','#2a2a2a','#5a3a1e','#6a2a7a','#c8a040']};
const V=(n,o)=>[n,Object.assign(std(o.gender),o)];
const VORL={m:[V('Dorfheld',{}),
  V('Nordmann',{hair:'#d8b060',style:'braid',beard:'braided',skin:'#f6d5b0',eyes:'#5a9ad8',build:'broad',height:.8,tunic:'#2a4a7a',cape:'#5a3a1e',flush:.35}),
  V('Waldläufer',{hair:'#3a2414',style:'shoulder',beard:'stubble',skin:'#e5b088',eyes:'#4a8a4a',build:'slim',height:.65,tunic:'#2a5a3a',cape:'#2a5a2a',legs:'#6a4a2a'}),
  V('Wüstenreiter',{hair:'#0e0a08',style:'curly',beard:'anchor',skin:'#b07a4a',eyes:'#6a4020',tunic:'#d8d0c0',legs:'#b8a888',belt:'#7a1a2a',ear:'gold'}),
  V('Veteran',{hair:'#3a2414',grey:.65,style:'undercut',beard:'full',skin:'#dca27c',eyes:'#7a9ab0',build:'musc',marks:['scar'],tunic:'#7a1a2a',legs:'#2a2a30'}),
  V('Moorgänger',{hair:'#1e1410',style:'long',skin:'#fbe3cc',eyes:'#7a9ab0',build:'slim',height:.7,brows:'thin',tunic:'#2a2a30',legs:'#17120f',boots:'#17120f',cape:'#2a2a2a'}),
  V('Krieger',{style:'mohawk',hair:'#a02818',beard:'goatee',skin:'#8d5a36',eyes:'#8a5a2a',build:'musc',height:.9,marks:['paint'],paintC:'#e8e2d4',tunic:'#5a3a22'}),
  V('Wirt',{style:'bald',beard:'mustache',beardC:'#8a5226',skin:'#f3cda6',flush:.7,build:'fat',height:.4,tunic:'#8a6a3a',belt:'#17120f'})],
 f:[V('Dorfheldin',{gender:'f',style:'tail'}),
  V('Schildmaid',{gender:'f',hair:'#ecd496',style:'sidebraid',skin:'#f6d5b0',eyes:'#5a9ad8',build:'musc',height:.8,marks:['paint'],tunic:'#2a4a7a',cape:'#5a3a1e',flush:.3}),
  V('Jägerin',{gender:'f',hair:'#a0622a',style:'braid',skin:'#f3cda6',eyes:'#4a8a4a',build:'slim',marks:['freckles'],tunic:'#2a5a3a',cape:'#2a5a2a'}),
  V('Wüstentochter',{gender:'f',hair:'#0e0a08',style:'wavy',skin:'#b07a4a',eyes:'#6a4020',lips:'#b02838',tunic:'#c8a040',cut:'skirt',belt:'#7a1a2a',ear:'gold'}),
  V('Heerführerin',{gender:'f',hair:'#3a2414',grey:.5,style:'bun',skin:'#dca27c',eyes:'#7a9ab0',build:'broad',height:.7,marks:['scar'],tunic:'#7a1a2a',legs:'#2a2a30',cape:'#8a1a1a'}),
  V('Moorhexe',{gender:'f',hair:'#1e1410',style:'long',skin:'#fbe3cc',eyes:'#7a3a8a',lips:'#7a2a3a',build:'slim',brows:'thin',marks:['mole'],tunic:'#2a2a30',cut:'skirt',cape:'#2a2a2a'}),
  V('Kämpferin',{gender:'f',hair:'#0e0a08',style:'buzz',skin:'#6a4228',eyes:'#8a5a2a',build:'musc',height:.75,ear:'silver',tunic:'#a03030'}),
  V('Schankmaid',{gender:'f',hair:'#c07a3a',style:'crown',skin:'#f6d5b0',flush:.6,build:'normal',bust:.7,height:.4,tunic:'#8a6a3a',cut:'skirt'})]};
const BER0=[['tie','Gattung',[['gattung','Gattung'],['fell','Fell'],['tohren','Tierohren'],['tschweif','Schweif'],['tgesicht','Merkmale']]],['vor','Vorlagen',[['fertig','Fertige Helden'],['eigene','Gemerkt']]],['koe','Körper',[['figur','Figur'],['oben','Oberkörper'],['po','Po'],['beine','Hüfte und Beine'],['arme','Arme'],['khals','Kopf und Hals']]],['ges','Gesicht',[['fgesicht','Gesichter'],['kopff','Gesichtsform'],['augen','Augen'],['brauen','Brauen'],['nase','Nase'],['mund','Mund'],['gform','Wangen und Kiefer'],['kinn','Kinn und Hals'],['ohren','Ohren']]],
 ['haa','Haare',[['frisur','Frisur'],['bart','Bart'],['farbe','Haarfarbe']]],['hau','Haut',[['ton','Hautton'],['alter','Alter'],['zeichen','Zeichen'],['tatg','Tattoo Gesicht'],['tath','Tattoo Hals'],['tats','Tattoo Schultern']]],['kle','Kleidung',[['stoff','Farben'],['schnitt','Schnitt und Umhang'],['schmuck','Schmuck']]]];
// Welche Werte zu welchem Bereich gehören (für „Bereich würfeln“ und „Zurücksetzen“)
const FELD={koe:['build','height','bust'].concat(FKEYS),ges:['eyes','eyes2','brows','browC','lips','lidC'].concat(GKEYS),haa:['hair','grey','style','hairL','hairP','hair2','beard','beardC'],hau:['skin','flush','marks','paintC','falten','tatG','tatH','tatS','tatC'],kle:['tunic','legs','boots','belt','cut','cape','ear']};
FELD.tie=TSTD;
// Fertige Tiermenschen, je Körper zwei Füchse, Katzen, Hunde und Wölfe
const T=(n,a,o)=>V(n,Object.assign(gattung(a),o));
const VORT={m:[T('Waldfuchs','fox',{hair:'#b85a24',style:'messy',skin:'#f6d5b0',eyes:'#7aa05a',tunic:'#3a5a2a',cape:'#2a5a2a',legs:'#6a4a2a'}),
  T('Silberfuchs','fox',{hair:'#3a3a48',fur2:'#e8e4dc',style:'curtain',skin:'#fbe3cc',eyes:'#a07020',ohrs:1,muster:'spitze',tunic:'#2a2a30',legs:'#17120f'}),
  T('Dachkatze','cat',{hair:'#1e1410',style:'edgar',skin:'#e5b088',eyes:'#4a8a4a',build:'slim',tunic:'#5a3a22'}),
  T('Tigerkater','cat',{hair:'#a0622a',fur2:'#4a2a14',muster:'ringel',style:'wolfwild',skin:'#f3cda6',eyes:'#a07020',tunic:'#8a6a3a'}),
  T('Hofhund','dog',{hair:'#8a5226',style:'short',skin:'#f1c27d',eyes:'#6a4020',build:'musc',tunic:'#3d6fb6'}),
  T('Spürhund','dog',{hair:'#d8b060',style:'crop',skin:'#f6d5b0',eyes:'#8a5a2a',marks:['freckles'],tunic:'#4a8a8a'}),
  T('Grauwolf','wolf',{hair:'#6a6a70',style:'wolf',skin:'#dca27c',eyes:'#a07020',build:'musc',height:.8,muster:'spitze',tunic:'#4a3a2a',cape:'#2a2a2a'}),
  T('Nachtwolf','wolf',{hair:'#1e1a1c',style:'undercut',beard:'stubble',skin:'#8d5a36',eyes:'#5a9ad8',height:.75,t_ohrg:.62,marks:['scar'],tunic:'#7a1a2a'})],
 f:[T('Waldfüchsin','fox',{gender:'f',hair:'#c0602a',style:'halfup',hairL:'lang',skin:'#f6d5b0',eyes:'#4a8a4a',tunic:'#3a5a2a',cape:'#2a5a2a',marks:['freckles']}),
  T('Silberfüchsin','fox',{gender:'f',hair:'#e8e0d0',fur2:'#3a3a48',style:'hime',skin:'#fbe3cc',eyes:'#5a9ad8',ohrs:1,muster:'spitze',tunic:'#2a4a7a'}),
  T('Dachkätzin','cat',{gender:'f',hair:'#1e1410',style:'bobpony',skin:'#e5b088',eyes:'#7aa05a',build:'slim',tunic:'#5a3a22'}),
  T('Tigerkatze','cat',{gender:'f',hair:'#a0622a',fur2:'#4a2a14',muster:'ringel',style:'twin',skin:'#f3cda6',eyes:'#a07020',tunic:'#8a6a3a'}),
  T('Hofhündin','dog',{gender:'f',hair:'#8a5226',style:'tail',skin:'#f1c27d',eyes:'#6a4020',tunic:'#3d6fb6'}),
  T('Spürhündin','dog',{gender:'f',hair:'#d8b060',style:'sidebraid',skin:'#f6d5b0',eyes:'#8a5a2a',marks:['freckles'],tunic:'#4a8a8a'}),
  T('Grauwölfin','wolf',{gender:'f',hair:'#7a7a80',style:'wolf',hairL:'lang',skin:'#dca27c',eyes:'#a07020',build:'musc',height:.7,muster:'spitze',tunic:'#4a3a2a',cape:'#2a2a2a'}),
  T('Nachtwölfin','wolf',{gender:'f',hair:'#1e1a1c',style:'highpony',hairL:'lang',skin:'#8d5a36',eyes:'#5a9ad8',t_ohrg:.62,marks:['scar'],tunic:'#7a1a2a'})]};
const P={tie:'<path d="M6 11L5 3l5 4h4l5-4-1 8c0 6-3 9-6 9s-6-3-6-9zM9.500 12h.01M14.500 12h.01M11 15.500h2M3 15l3.500-.5M21 15l-3.500-.5"/>',vor:'<circle cx="8" cy="8" r="3"/><path d="M3 19c0-4 2-6 5-6s5 2 5 6M16 13.200c3 0 5 1.800 5 5.800"/><circle cx="17" cy="9" r="2.400"/>',koe:'<circle cx="12" cy="4.500" r="2.300"/><path d="M7 9.500h10M12 9v6M12 15l-3 6M12 15l3 6M7 9.500l-1 5M17 9.500l1 5"/>',
 ges:'<path d="M6 9c0-4 2.500-6 6-6s6 2 6 6c0 6-3 11-6 11S6 15 6 9zM9 10h1.500M13.500 10H15M12 11v3M10 16.500h4"/>',haa:'<path d="M7 13c-3-6 0-10 5-10s8 4 5 10M8 12c2-1 3-3 3.500-5 1 2.500 3 4 5 4.500M8 13c0 5 2 8 4 8s4-3 4-8"/>',
 hau:'<path d="M6 9c0-4 2.500-6 6-6s6 2 6 6c0 6-3 11-6 11S6 15 6 9zM14 5l-3 8M12.300 6.500l2 1M11 10l2 1"/>',kle:'<path d="M9 4l-5 3 2 4 2-1v10h8V10l2 1 2-4-5-3c-1 2-5 2-6 0z"/>',
 wur:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8.500 8.500h.01M15.500 8.500h.01M12 12h.01M8.500 15.500h.01M15.500 15.500h.01" stroke-width="2.400"/>',und:'<path d="M8 6L4 10l4 4M4 10h10a5 5 0 010 10h-3"/>',l:'<path d="M15 5l-7 7 7 7"/>',r:'<path d="M9 5l7 7-7 7"/>',sav:'<path d="M6 4h12v16l-6-4-6 4z"/>',x:'<path d="M6 6l12 12M18 6L6 18"/>',plus:'<path d="M12 6v12M6 12h12"/>'};
const ic=(k,s)=>`<svg aria-hidden="true" width="${s||22}" height="${s||22}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round">${P[k]}</svg>`;
const SLOTS='aschenkrone_aussehen';
let fertig3=true,tier=false,BER=BER0,L=null,edit=false,ber='vor',sub={},view='ganz',rot=0,gear=false,unter=true,undo=[],t=0,mode='',tried=false,drag=null,jobs=[],kach=[],qual=1,ema=0,skip=0,root=null,cv=null;
const $=s=>root.querySelector(s);
const mk=(tag,cls,html)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;if(tag==='button')e.type='button';return e;};
const btn=(txt,on,fn,cls)=>{const b=mk('button','hb'+(on?' on':'')+(cls?' '+cls:''));b.textContent=txt;b.setAttribute('aria-pressed',!!on);b.addEventListener('click',fn);return b;};
// Menschenohren und Ohrringe gibt es bei Tiermenschen nicht
const subs=()=>BER.find(b=>b[0]===ber)[2].filter(x=>!tier||x[0]!=='ohren'&&x[0]!=='schmuck');
const cur=()=>{const s=subs();return s.some(x=>x[0]===sub[ber])?sub[ber]:s[0][0];};

// ---------- Aussehen ----------
// Alte Spielstände kennen Größe und Oberweite als Buchstaben und nur ein Merkmal
function norm(a){const o=Object.assign(std(a&&a.gender),a||{});if(o.style==='wild')o.style='messy';
 if(typeof o.height==='string')o.height={s:.15,m:.5,l:.85}[o.height];if(typeof o.bust==='string')o.bust={s:.0,m:.34,l:.7,xl:1}[o.bust];
 if(!(a&&a.marks))o.marks=a&&a.mark&&a.mark!=='none'?[a.mark]:[];delete o.mark;
 if(a&&!a.inkl){o.inkl=1;if(o.gender==='f')o.beard=null;else{o.bust=0;o.lips=null;}}   // vorher standen hier Werte, die für dieses Geschlecht nie zu sehen waren
 if(!O.style.some(s=>s[0]===o.style))o.style=EIGEN[o.gender==='f'?'f':'m'].style;if(o.art&&!ARTEN[o.art])o.art=null;return o;}
// Gemerktes Aussehen passt sich an: Menschen verlieren Ohren und Schweif, Tiermenschen ohne Gattung bekommen die aktuelle
const passend=o=>!tier?(o.art?Object.assign(o,gattung('fox'),{ears:null,tail:null,art:null,schnurr:0,tnase:null,pup:0}):o):o.art?o:Object.assign(o,gattung(L&&L.art||'fox'));
// Körper wechseln: alles Eingestellte bleibt, nur unberührte Vorgaben wechseln mit
function koerper(g){const c={gender:g};for(const k of ['bust','lips'])if(L[k]===EIGEN[L.gender][k])c[k]=EIGEN[g][k];set(c);}
function set(ch,quiet){undo.push(L);if(undo.length>60)undo.shift();L=passend(norm(Object.assign({},L,ch)));if(!quiet)build();}
const pick=a=>{const o=a[Math.floor(Math.random()*a.length)];return Array.isArray(o)?o[0]:o;};
function wurf(b,g){const r=Math.random;
 const mitte=()=>+Math.max(.05,Math.min(.95,.5+(r()+r()-1)*.38)).toFixed(2);
 if(b==='tie'){const a=pick(Object.keys(ARTEN));return{...gattung(a),...Object.fromEntries(TSTD.filter(k=>k.slice(0,2)==='t_').map(k=>[k,mitte()])),fur2:r()<.4?pick(HAIR):null,ohrs:r()<.35?1:0,muster:r()<.5?pick(O.muster):null,zahn:r()<.3?pick(O.zahn):ARTEN[a][1].zahn||null};}
 if(b==='koe')return{...Object.fromEntries(FKEYS.map(k=>[k,mitte()])),build:pick(O.build),height:+r().toFixed(2),bust:g==='f'?+r().toFixed(2):r()<.08?+(r()*.6).toFixed(2):0};
 if(b==='ges')return{...Object.fromEntries(GKEYS.map(k=>[k,mitte()])),eyes:pick(O.eyes),eyes2:r()<.06?pick(O.eyes):null,brows:pick(O.brows),browC:null,lips:g==='f'||r()<.1?pick(O.lips):null};
 if(b==='haa')return{hair:pick(HAIR.slice(0,14)),grey:r()<.2?+r().toFixed(2):0,style:pick(O.style),hairL:pick(O.hairL),hairP:r()<.2?pick(O.hairP):null,hair2:pick(HAIR.concat(BUNT)),beard:r()<(g==='f'?.06:.55)?pick(O.beard):null,beardC:null};
 if(b==='hau')return{skin:pick(O.skin),flush:r()<.4?+(r()*.7).toFixed(2):0,marks:O.marks.filter(()=>r()<.13).map(m=>m[0]),paintC:pick(O.paint),falten:r()<.25?+(r()*.9).toFixed(2):0,tatG:r()<.12?pick(O.tatG.slice(1)):null,tatH:r()<.12?pick(O.tatH.slice(1)):null,tatS:r()<.12?pick(O.tatS.slice(1)):null,tatC:pick(O.tatC)};
 return{tunic:pick(STOFF),legs:pick(LEDER),boots:pick(LEDER.slice(0,6)),belt:pick(LEDER.slice(0,6)),cut:r()<(g==='f'?.4:.12)?'skirt':'pants',cape:r()<.35?pick(O.cape):'none',ear:r()<.3?pick(O.ear):'none'};}
function wuerfeln(b){if(b)return set(wurf(b,L.gender));const o={};for(const k in FELD)if(tier||k!=='tie')Object.assign(o,wurf(k,L.gender));set(o);}
const slots=()=>{try{const a=JSON.parse(localStorage.getItem(SLOTS)||'[]');return[0,1,2].map(i=>a&&a[i]&&typeof a[i]==='object'?a[i]:null);}catch(e){return[null,null,null];}};
function merken(i){const a=slots();if(i==null)i=a.findIndex(s=>!s);if(i<0){ber='vor';sub.vor='eigene';build();toast('Alle drei Plätze sind belegt. Leere zuerst einen.','#ffcc80');return;}
 a[i]=L;try{localStorage.setItem(SLOTS,JSON.stringify(a));toast('Aussehen gemerkt (Platz '+(i+1)+')','#ffd54a');}catch(e){toast('Das Aussehen konnte nicht gemerkt werden.','#ffcc80');}if(ber==='vor')build();}

// ---------- Bausteine ----------
const grp=(titel,...k)=>{const d=mk('div','grp');if(titel){const h=mk('h3');h.textContent=titel;d.append(h);}d.append(...k);return d;};
const wahl=(k,opts)=>{const d=mk('div','row');for(const [v,n] of opts)d.append(btn(n,L[k]===v,()=>set({[k]:v})));return d;};
function farben(k,liste,leer){const d=mk('div','row');let hit=false;
 if(leer){const b=btn(leer,L[k]==null||L[k]==='none',()=>set({[k]:STD[k]==='none'?'none':null}));if(b.classList.contains('on'))hit=true;d.append(b);}
 liste.forEach((c,i)=>{if(c==='none')return;const on=L[k]===c,b=mk('button','sw'+(on?' on':''));hit=hit||on;b.style.background=c;b.setAttribute('aria-label','Farbe '+(i+1));b.setAttribute('aria-pressed',on);b.addEventListener('click',()=>set({[k]:c}));d.append(b);});
 const f=mk('label','sw frei'+(hit?'':' on'),ic('plus',20));f.title='Eigene Farbe';if(!hit)f.style.background=L[k];
 const inp=mk('input');inp.type='color';inp.value=/^#[0-9a-f]{6}$/i.test(L[k]||'')?L[k]:'#888888';inp.setAttribute('aria-label','Eigene Farbe');let first=true;
 inp.addEventListener('input',()=>{if(first){undo.push(L);first=false;}L=Object.assign({},L,{[k]:inp.value});f.style.background=inp.value;});inp.addEventListener('change',()=>{if(!first)build();});f.append(inp);d.append(f);return d;}
let sid=0;
function regler(k,name,lo,hi){const d=mk('div','sld'),id='hs'+(++sid),v=Math.round((L[k]||0)*100);d.innerHTML=`<div><label for="${id}">${name}</label><span>${lo} bis ${hi}</span></div><input id="${id}" type="range" min="0" max="100" value="${v}" style="--v:${v}%">`;
 const i=d.querySelector('input');let first=true;i.addEventListener('input',()=>{if(first){undo.push(L);first=false;knoepfe();}L=Object.assign({},L,{[k]:i.value/100});i.style.setProperty('--v',i.value+'%');});i.addEventListener('change',()=>{first=true;});return d;}
function kachel(name,look,on,v,fn,dreh){const b=mk('button','ht'+(on?' on':'')),c=mk('canvas');c.width=c.height=168;b.append(c,document.createTextNode(name));b.setAttribute('aria-pressed',!!on);b.addEventListener('click',fn);const j=[c,look,v,dreh];jobs.push(j);kach.push(j);return b;}
// Kacheln, die man gerade sieht, kommen zuerst dran
const sichtbar=j=>{const r=j[0].getBoundingClientRect();return r.bottom>0&&r.top<innerHeight&&r.height>0;};
// Die Anime-Frisuren werden erst beim ersten Gebrauch geladen: danach ihre Kacheln neu zeichnen
G.haarNeu=()=>{if(root)jobs.push(...kach.filter(j=>/^an/.test(j[1]&&j[1].style)));};
const kacheln=(k,opts,v0,dreh)=>{const d=mk('div','tiles');for(const [v,n] of opts)d.append(kachel(n,Object.assign({},L,{[k]:v,cape:'none'}),L[k]===v,v0||'kachel',()=>set({[k]:v}),dreh||(k==='style'?.95:.35)));return d;};

const geschlecht=()=>{const d=mk('div','row');for(const [v,n] of [['m','Mann'],['f','Frau']])d.append(btn(n,L.gender===v,()=>koerper(v)));return d;};
// Einzelne Körperteile zeigt nur die neue 3D-Figur
const nah3d=()=>{const M=G.R3D&&G.R3D.MD;return G.R3D.ok&&M&&M.can(Object.assign({},G.lookDraw(L)));};
const hinweis=()=>{const e=mk('p','hinw');e.textContent='Diese Regler siehst du in der 3D-Ansicht mit Grafik Mittel oder Hoch.';return e;};
function panel(p){const s=cur(),A=(...e)=>p.append(...e);
 if(s==='gattung'){const d=mk('div','tiles');for(const a in ARTEN)d.append(kachel(ARTEN[a][0],Object.assign({},L,gattung(a),{fur:L.fur,cape:'none'}),L.art===a,'tier',()=>set({...gattung(a),fur:L.fur}),.35));A(d,grp('Geschlecht',geschlecht()));{const e=mk('p','hinw');e.textContent='Ohren, Schweif und Merkmale kannst du danach einzeln ändern, auch gemischt.';A(e);}}
 else if(s==='fell')A(grp('Fellfarbe',farben('fur',HAIR,'Wie Haare')),grp('Zweite Fellfarbe (Spitzen und Ringe)',farben('fur2',HAIR,'Natürlich')),grp('Ohrspitzen',wahl('ohrs',[[0,'Wie das Fell'],[1,'Zweite Farbe']])),grp('Muster am Schweif',wahl('muster',O.muster)));
 else if(s==='tohren'){A(kacheln('ears',O.tform,'tier'),regler('t_ohrg','Größe','klein','groß'),regler('t_ohrb','Breite','schmal','breit'),regler('t_ohrn','Neigung','aufrecht','zur Seite'));if(!nah3d())A(hinweis());}
 else if(s==='tschweif'){A(kacheln('tail',O.tform,'schweif',2.5),regler('t_schwl','Länge','kurz','lang'),regler('t_schwb','Fülle','schlank','buschig'));if(!nah3d())A(hinweis());}
 else if(s==='tgesicht'){A(grp('Schnurrhaare',wahl('schnurr',[[0,'Ohne'],[1,'Mit']])));if(L.schnurr)A(regler('t_schnl','Länge der Schnurrhaare','kurz','lang'),grp('Farbe der Schnurrhaare',farben('schnurC',['#d8c8a8','#8a7a68','#4a4038','#1e1a18'],'Weiß')));A(grp('Nase',wahl('tnase',O.tnase)));if(L.tnase)A(regler('t_nasg','Größe der Nase','klein','groß'),grp('Farbe der Nase',farben('tnasC',O.tnasC,'Natürlich')));A(grp('Pupillen',wahl('pup',[[0,'Rund'],[1,'Schmal wie bei Katzen']])),grp('Eckzähne',wahl('zahn',O.zahn)));}
 else  if(ber==='vor'&&s==='fertig'){const d=mk('div','tiles');for(const [n,o] of (tier?VORT:VORL)[L.gender])d.append(kachel(n,o,JSON.stringify(norm(o))===JSON.stringify(L),'brust',()=>set(o)));A(grp(null,geschlecht()),d);}
 else if(ber==='vor'){const d=mk('div','tiles');slots().forEach((o,i)=>{const w=mk('div','hslot');if(o){const n=norm(o);w.append(kachel('Platz '+(i+1),n,false,'brust',()=>set(n)),btn('Leeren',false,()=>{const a=slots();a[i]=null;try{localStorage.setItem(SLOTS,JSON.stringify(a));}catch(e){}build();},'plain'));}
   else{const b=mk('button','ht leer',ic('plus',26));b.append('Hier merken');b.addEventListener('click',()=>merken(i));w.append(b);}d.append(w);});A(d);}
 else if(FORM[s]){A(...FORM[s].map(f=>regler(...f)));if(!nah3d())A(hinweis());}
 else if(ber==='koe'){A(grp('Geschlecht',geschlecht()),grp('Statur',wahl('build',O.build)),regler('height','Größe','klein','groß'),regler('f_gewicht','Gewicht','leicht','schwer'),regler('f_muskel','Muskeln','wenig','viel'));A(regler('bust','Oberweite','flach','groß'));if(L.bust>0)A(...BRUST.map(f=>regler(...f)));}
 else if(s==='fgesicht'){const d=mk('div','tiles');for(const [n,o] of GFERTIG){const q=gsatz(o);d.append(kachel(n,Object.assign({},L,q,{cape:'none'}),GKEYS.every(k=>Math.abs((L[k]==null?.5:L[k])-q[k])<.006),'gesicht',()=>set(q)));}A(d);if(!nah3d())A(hinweis());}
 else if(ber==='ges'&&GFORM[s]&&!['augen','brauen','mund'].includes(s))A(...GFORM[s].map(f=>regler(...f)));
 else if(s==='augen'){A(grp('Augenfarbe',farben('eyes',O.eyes)),grp('Linkes Auge',farben('eyes2',O.eyes,'Gleich')),grp('Lidschatten',farben('lidC',O.lid,'Ohne')));}
 else if(s==='brauen')A(grp('Form',wahl('brows',O.brows)),grp('Farbe',farben('browC',HAIR.slice(0,14),'Wie Haare')));
 else if(s==='mund')A(grp('Lippen',farben('lips',O.lips,'Natürlich')));
 else if(s==='frisur'){if(L.style!=='bald')A(grp('Länge',wahl('hairL',O.hairL)));const an=s=>/^an[a-z]{4,}$/.test(s[0]);A(kacheln('style',O.style.filter(s=>!an(s))),grp('Anime-Frisuren',kacheln('style',O.style.filter(an))));}
 else if(s==='bart'){A(kacheln('beard',O.beard));if(L.beard)A(grp('Bartfarbe',farben('beardC',HAIR.slice(0,14),'Wie Haare')));}
 else if(s==='farbe'){A(grp('Haarfarbe',farben('hair',HAIR)),regler('grey','Graue Haare','keine','ganz grau'));
  if(L.style!=='bald'){A(grp('Gefärbte Strähnen',wahl('hairP',O.hairP)));if(L.hairP)A(grp('Farbe der Strähnen',farben('hair2',HAIR.concat(BUNT))));}}
 else if(s==='ton')A(grp('Hautton',farben('skin',O.skin)),regler('flush','Rötung','keine','kräftig'));
 else if(s==='alter'){A(regler('falten','Falten','glatt','tief'));if(!nah3d())A(hinweis());}
 else if(s==='tatg'||s==='tath'||s==='tats'){const k={tatg:'tatG',tath:'tatH',tats:'tatS'}[s];A(kacheln(k,O[k],s==='tatg'?'kachel':'hals'));if(L.tatG||L.tatH||L.tatS)A(grp('Farbe für alle Tattoos',farben('tatC',O.tatC)));if(!nah3d())A(hinweis());}
 else if(s==='zeichen'){const d=mk('div','row');for(const [v,n] of O.marks){const on=L.marks.includes(v);d.append(btn(n,on,()=>set({marks:on?L.marks.filter(m=>m!==v):L.marks.concat(v)})));}A(grp('Alles kombinierbar',d));if(L.marks.includes('paint'))A(grp('Farbe der Bemalung',farben('paintC',O.paint)));}
 else if(s==='stoff')A(grp('Oberteil',farben('tunic',STOFF)),grp('Hose',farben('legs',LEDER)),grp('Stiefel',farben('boots',LEDER)),grp('Gürtel',farben('belt',LEDER)));
 else if(s==='schnitt')A(grp('Schnitt',wahl('cut',O.cut)),grp('Umhang',farben('cape',O.cape,'Ohne')));
 else if(s==='schmuck')A(grp('Ohrringe',wahl('ear',O.ear)));
 if(s==='augen'||s==='brauen'||s==='mund')A(...GFORM[s].map(f=>regler(...f)));
 if(GFORM[s]&&!nah3d())A(hinweis());
 if(edit&&ber==='kle')A(grp('Ansicht',(()=>{const d=mk('div','row');d.append(btn('Ohne Ausrüstung',!gear,()=>{gear=false;build();}),btn('Mit Ausrüstung',gear,()=>{gear=true;unter=false;build();}));return d;})()));
 if(ber!=='vor'){const d=mk('div','row');d.append(btn('Bereich würfeln',false,()=>wuerfeln(ber),'plain'),btn('Zurücksetzen',false,()=>{const o={};const v0=std(L.gender);for(const k of FELD[ber])o[k]=v0[k];if(ber==='tie')Object.assign(o,gattung(L.art));set(o);},'plain'));A(d);}}

// ---------- Aufbau ----------
// Zu manchen Stellen dreht sich die Figur passend (Po von hinten, Ohren von der Seite), danach wieder nach vorn
const DREH={tschweif:2.5,po:2.05,ohren:1.0,kinn:.55,nase:.6,tats:.3};let gedreht=false;
function gehe(b,s){const wechsel=(b==='kle')!==(ber==='kle'),neu=b!==ber||(s&&s!==cur());ber=b;if(s)sub[b]=s;const c=cur();if(neu){if(DREH[c]!=null){rot=DREH[c];gedreht=true;}else if(gedreht){rot=.3;gedreht=false;}}view=c==='tschweif'?'schweif':b==='tie'?(c==='gattung'?'brust':'kopf'):b==='koe'&&c==='po'?'huefte':b==='koe'&&(c==='khals'||c==='oben')?'brust':b==='koe'||b==='kle'||b==='vor'?'ganz':'kopf';if(b!=='kle')gear=false;if(wechsel)unter=b!=='kle';build();if(neu)$('#charOpts').scrollTop=0;}
function knoepfe(){$('.und').disabled=!undo.length;}
function build(){if(!root)return;jobs=[];kach=[];const s=cur(),ss=subs();
 const nav=$('.nav');nav.innerHTML='<h1>Dein Held</h1>';for(const [k,n] of BER){const b=mk('button','hn'+(k===ber?' on':''),ic(k,25));b.append(n);if(k===ber)b.setAttribute('aria-current','true');b.addEventListener('click',()=>gehe(k));nav.append(b);
  if(k===ber&&ss.length>1){const d=mk('div','subs');for(const [sk,sn] of ss){const x=mk('button','hs'+(sk===s?' on':''));x.textContent=sn;x.addEventListener('click',()=>gehe(k,sk));d.append(x);}nav.append(d);}}
 const z=btn('Zurück',false,zurueck,'plain zur');nav.append(z);
 const ch=$('.chips');ch.innerHTML='';if(ss.length>1)for(const [sk,sn] of ss)ch.append(btn(sn,sk===s,()=>gehe(ber,sk)));ch.style.display=ch.childNodes.length?'':'none';{const a=ch.querySelector('.on');if(a)ch.scrollLeft=a.offsetLeft-ch.offsetLeft-(ch.clientWidth-a.offsetWidth)/2;}
 $('.kopf h2').textContent=ss.find(x=>x[0]===s)[1];
 const p=$('#charOpts'),y=p.scrollTop;p.innerHTML='';panel(p);p.scrollTop=y;
 for(const b of root.querySelectorAll('.views [data-v]')){const on=b.dataset.v===view;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);}
 {const an=nah3d();for(const u of root.querySelectorAll('#charUn,.unt')){u.classList.toggle('aus',!an);u.classList.toggle('on',unter&&an);u.setAttribute('aria-pressed',unter);}}$('#charGo').textContent=edit?'Übernehmen':'Abenteuer beginnen';knoepfe();}
// Antippen der Figur öffnet die passenden Regler. Maße wie in den Modellen: Augen bei .82, Kinn .71, Gürtel .18, Füße -.75
function stelle(e){const q=cv.getBoundingClientRect(),k=CAM[view],ld=G.lookDraw(L),M=G.R3D&&G.R3D.MD,ht=ld.ht*.971,hoch=ld.km&&M&&M.hoeher?M.hoeher(ld.km,ld.fem)*ld.ht*.95:0,ganz=view==='ganz',halb=Math.tan(.25)*Math.hypot(3.3/k[1]*(ganz?1+Math.max(0,hoch)*.5:1),k[2]);
 const y0=k[0]*(ganz?1:ld.ht)+hoch*(ganz?.5:1)+(1-2*(e.clientY-q.top)/q.height)*halb,y=y0/ht*1.61/(1.61+hoch/ht)-.79,x=(2*(e.clientX-q.left)/q.width-1)*halb*q.width/q.height/ht,hinten=Math.cos(rot)<-.1;
 if(y>1.08||y<-.95||Math.abs(x)>.62)return null;
 if(y>.665){const s=Math.sin(rot),u=Math.abs(x-.13*s);if(Math.abs(x)>.24)return null;if(y>.905||hinten)return tier&&y>.94?['tie','tohren']:['haa','frisur'];if(ganz)return['ges'];
  if(y>.862)return['ges','kopff'];if(y<.735)return['ges','kinn'];if(Math.abs(x-.078*Math.cos(rot)*(s<0?1:-1)-.045*s)<.028&&y>.765&&y<.84||Math.abs(s)>.9&&Math.abs(x)<.04)return['ges','ohren'];
  if(y>.838)return['ges','brauen'];if(y>.806)return['ges','augen'];if(u<.034&&y>.768)return['ges','nase'];if(u<.045&&y<=.768)return['ges','mund'];return['ges','gform'];}
 const ax=Math.abs(x);if(y>.6&&ax<.12)return['koe','khals'];if(ax>.19&&y>-.05&&Math.abs(Math.cos(rot))>.5)return['koe','arme'];if(y>.2)return['koe','oben'];if(y>-.15&&(hinten||Math.abs(Math.sin(rot))>.8))return tier&&hinten?['tie','tschweif']:['koe','po'];return['koe','beine'];}
const zurueck=()=>{cancel(edit);},fertig=()=>{done(Object.assign({},L),edit);};
function dom(){root=mk('div','held');root.setAttribute('role','dialog');root.setAttribute('aria-label','Charakter-Editor');
 root.innerHTML=`<nav class="nav" aria-label="Bereiche"></nav><div class="stage"><canvas id="charCv" aria-label="Vorschau deiner Figur"></canvas><div class="tools"><button type="button" class="hb hi zur" id="charClose" aria-label="Zurück">${ic('l')}</button><button type="button" class="hb hi und" aria-label="Rückgängig" title="Rückgängig">${ic('und')}</button><button type="button" class="hb hi" id="charRnd" aria-label="Zufall" title="Zufall">${ic('wur')}</button><button type="button" class="hb hi merk" aria-label="Aussehen merken" title="Aussehen merken">${ic('sav')}</button><button type="button" class="hb hi unt" aria-label="Unterwäsche zeigen" title="Unterwäsche zeigen">${ic('kle')}</button></div>
 <div class="views"><button type="button" class="hb hi rund" data-r="-1" aria-label="Nach links drehen">${ic('l')}</button><button type="button" class="hb" data-v="ganz">Ganz</button><button type="button" class="hb" data-v="brust">Oberkörper</button><button type="button" class="hb" data-v="kopf">Gesicht</button><button type="button" class="hb" id="charUn" aria-pressed="false">Unterwäsche</button><button type="button" class="hb hi rund" data-r="1" aria-label="Nach rechts drehen">${ic('r')}</button></div><div class="hint">Tippe auf eine Körperstelle</div></div>
 <div class="pan"><div class="kopf"><h2></h2></div><div class="chips"></div><div id="charOpts"></div><div class="foot"><button type="button" class="hb go" id="charGo"></button></div></div><button type="button" class="hb go kurz">Fertig</button>`;
 el.innerHTML='';el.append(root);cv=$('#charCv');
 $('#charClose').addEventListener('click',zurueck);$('#charGo').addEventListener('click',fertig);$('.kurz').addEventListener('click',fertig);$('#charRnd').addEventListener('click',()=>wuerfeln());$('.merk').addEventListener('click',()=>merken());for(const b of root.querySelectorAll('#charUn,.unt'))b.addEventListener('click',()=>{unter=!unter;gear=false;build();});
 $('.und').addEventListener('click',()=>{if(undo.length){L=undo.pop();build();}});
 for(const b of root.querySelectorAll('[data-v]'))b.addEventListener('click',()=>{view=b.dataset.v;build();});for(const b of root.querySelectorAll('[data-r]'))b.addEventListener('click',()=>{rot+=b.dataset.r*.6;});
 let ab=null;cv.addEventListener('pointerdown',e=>{drag=e.clientX;ab=[e.clientX,e.clientY,performance.now()];try{cv.setPointerCapture(e.pointerId);}catch(_){}e.preventDefault();});cv.addEventListener('pointermove',e=>{if(drag==null)return;rot+=(e.clientX-drag)*.012;$('.hint').classList.add('weg');drag=e.clientX;});cv.addEventListener('pointerup',e=>{if(ab&&Math.hypot(e.clientX-ab[0],e.clientY-ab[1])<8&&performance.now()-ab[2]<500){const z=stelle(e);if(z){$('.hint').classList.add('weg');gehe(...z);}}ab=null;});
 for(const n of ['pointerup','pointercancel'])cv.addEventListener(n,()=>{drag=null;});}
function anordnung(){const w=el.clientWidth,h=el.clientHeight;const m=w<h?'m-hoch':h<540?'m-quer':w>=1000&&matchMedia('(pointer:fine)').matches?'m-pc':'m-pad';if(m!==mode){mode=m;root.className='held '+m;build();}}

// ---------- Bild ----------
// Kamera je Ansicht: Höhe des Blickpunkts, Nähe, Höhe der Kamera darüber
const CAM={ganz:[.8,.82,.25],huefte:[.88,1.55,.1],brust:[1.24,1.65,.12],kopf:[1.5,3.3,.05],gesicht:[1.525,4.7,.04],kachel:[1.5,3.6,.05],hals:[1.45,5.2,.05],tier:[1.56,3.0,.05],schweif:[.66,1.35,.15]};
function zeichne(c,look,v,r,an){const ld=G.lookDraw(look),k=CAM[v],ht=v==='ganz'?1:ld.ht,M=G.R3D&&G.R3D.MD,hoch=ld.km&&M&&M.hoeher?M.hoeher(ld.km,ld.fem)*ld.ht*.95:0,fern=v==='ganz'?1+Math.max(0,hoch)*.5:1;let o;
 if(gear&&c===cv&&G.P){const old=G.P.look;G.P.look=look;try{o=G.playerLook();}finally{G.P.look=old;}}else o=Object.assign({},ld,{body:look.tunic,legs:ld.legsC,cape:unter&&c===cv?null:ld.lcape,lcape:unter&&c===cv?null:ld.lcape,unter:unter&&c===cv?1:0,wkind:'none'},unter&&c===cv?{body:'#262b3a',arm:ld.skin,legs:ld.skin,boots:ld.skin,skirt:false}:null);
 Object.assign(o,{fx:Math.sin(r),fy:Math.cos(r),moving:false,anim:an,swing:0,scale:1,zoom:k[1]/fern,ty:k[0]*ht+hoch*(v==='ganz'?.5:1)-.62,pvCy:k[2]});
 if(G.R3D.ok&&G.R3D.preview&&G.R3D.preview(c,o))return;G.R2D.preview(c,o,v);}
function tick(dt){if(!L)return;t+=dt;anordnung();
 if(!tried&&G.settings.mode==='3d'&&!G.R3D.ok){tried=true;init3d();}
 const w=cv.clientWidth,h=cv.clientHeight;if(!w||!h)return;
 // Auflösung: scharf, aber gedeckelt. Wird das Zeichnen zu langsam, schrittweise gröber.
 const grob=matchMedia('(pointer:coarse)').matches,s=Math.min(Math.max(1.5,devicePixelRatio||1),Math.sqrt((grob?7e5:1.5e6)/(w*h)))*qual,W=Math.round(w*s),H=Math.round(h*s);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H;}
 if(skip-->0&&drag==null){return;}skip=1;
 const a=performance.now();zeichne(cv,L,view,rot,t);const d=performance.now()-a;ema=ema?ema*.9+d*.1:d;if(ema>16&&qual>.55){qual=Math.max(.55,qual*.85);ema=0;}
 {const n=nah3d();if(n&&!fertig3&&kach.length)jobs=kach.slice();fertig3=n;}
 // Kacheln nach und nach zeichnen, damit das Umschalten nicht ruckelt
 const e=performance.now()+8;while(jobs.length&&performance.now()<e){const j=jobs.splice(Math.max(0,jobs.findIndex(sichtbar)),1)[0];zeichne(j[0],j[1],j[2],j[3]||.35,1);}}
return{open(look,ed,tm){edit=!!ed;tier=!!(tm||look&&look.art);BER=tier?BER0:BER0.slice(1);L=null;L=look?passend(norm(look)):tier?norm(VORT.m[0][1]):norm(look);undo=[];rot=.3;gear=false;unter=true;{const M=G.R3D&&G.R3D.MD;if(M&&M.want){M.want('haut_m');M.want('haut_f');}}view='ganz';mode='';sub={};ber=edit?'koe':tier?'tie':'vor';if(tier&&!edit)view='brust';qual=1;ema=0;if(!root)dom();anordnung();build();$('#charOpts').scrollTop=0;},tick,setLook:l=>set(l),get look(){return L;},norm};
};
