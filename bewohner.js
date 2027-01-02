// Aschenkrone – Bewohner von Eichenhain und das Fellvolk von Roffelheim, die in den Kulissenhäusern wohnen (nur Aldmark)
// Jede Figur hat ein Haus, einen Beruf und einen festen Tag. Nachts und bei Pausen ist sie im Haus: Dann ist sie unsichtbar (n.drin) und wird nicht gezeichnet.
// Jeder Platz im Tagesplan gehört genau einer Figur, darum steht nie jemand in jemand anderem. Weit weg vom Helden wird nur der Platz gesetzt, gelaufen wird in der Nähe.
// Die Sätze zum Beruf (Unterhalten) stehen in dialoge.js unter @bw_<Beruf>, der eigene Satz steht hier.
(()=>{'use strict';
if(G.WORLD!=='aldmark')return;
const T=G.TILE,X=G.VCX,Y=G.VCY,h2=(a,b,c)=>{let n=(a*374761393+b*668265263+c*69069)|0;n=Math.imul(n^n>>>13,1274126177);return((n^n>>>16)>>>0)/4294967296;};
// Orte: Mitte, Halbachsen (Felder), erlaubter Boden (leer = Straße und Wiese)
const ORTE={markt1:[-13,-3],markt2:[7,-5],markt3:[-14,11],markt4:[8,13],brunnen:[-2,3,8,5],kirche:[16,23],burgtor:[0,-46,6,3],suedtor:[0,85,6,5],suedplatz:[0,59,7,5],westtor:[-93,3],osttor:[92,3],taverne:[-38,-5],ofen:[-33,21],schmiede:[-59,-24],stall:[62,50],reich:[68,-20],reich2:[84,1],nord:[45,-47],nordwest:[-55,-52],west:[-60,-3],arm:[-58,40],arm2:[-58,64],hof:[-14,42],sued:[27,70],suedost:[52,49],kasino:[38,0],
 feld1:[-84,11,5,3,[9]],kraut:[-92,11,4,3,[25,9]],feld2:[-67,10,4,3,[9]],beet1:[34,16,3,2,[57]],beet2:[-61,30,3,2,[57]],muehle:[-78,39,5,3]};
// Tagespläne: Stunde, Ort, was sie tut (A und B stehen bei der Figur). rede = steht mit anderen zusammen, bummel = geht umher, spiel = läuft umher, acker und werk = arbeitet
const PLAN={
 magd:'6.6 heim steh|7.6 markt3 bummel|10 drin|11 A steh|13 drin|14.2 gasse bummel|16.4 markt4 bummel|18.5 B rede|20.4 drin',
 waesche:'7 heim steh|8 brunnen rede|10.6 A bummel|12.6 drin|14 brunnen steh|16 gasse bummel|18 B rede|20 drin',
 handwerk:'6.9 A werk|12 B rede|13.1 A werk|17.5 heim steh|18.6 B rede|21.4 drin',
 bauer:'6.3 A acker|11.6 heim rede|13 A acker|16.8 markt3 bummel|18.8 B rede|21 drin',
 haendler:'7.4 A steh|12.4 drin|13.4 A steh|17.9 B rede|20.6 drin',
 traeger:'6.8 A bummel|11.8 B rede|13 A bummel|17 markt2 rede|19 B rede|21.8 drin',
 alt:'8.8 heim steh|10.8 B rede|12.8 drin|14.8 A rede|17 heim steh|18.9 drin',
 kind:'8.4 heim spiel|10 A spiel|12.4 drin|13.9 B spiel|17.8 heim spiel|19.3 drin',
 edel:'9.4 B bummel|12 drin|14.4 A rede|16.8 kirche rede|18.4 B bummel|20.8 drin',
 gebet:'6.4 kirche rede|8.5 A bummel|11.8 drin|13 B rede|16 kirche rede|19.4 drin',
 bettler:'8 A steh|14 B steh|18.4 taverne steh|21.9 drin',
 gaukler:'9.8 A spielt|12.6 drin|14.4 B spielt|18.6 taverne spielt|22 drin',
 tagwache:'5.8 A posten|18 drin',nachtwache:'17.8 A posten|6 drin',
 nachtgang:'15 heim steh|17 drin|20.2 brunnen bummel|21.2 kasino bummel|22.2 suedost bummel|23.2 suedplatz bummel|0.4 hof bummel|1.4 arm bummel|2.4 west bummel|3.4 nordwest bummel|4.6 drin'};
const H={b:'#c9a25a',n:'#5a3a22',d:'#2a1c14',r:'#9a4a22',g:'#a8a49c',w:'#dedad2',k:'#7a5a34'},HAUT=['#f1c27d','#e8b88a','#f0d0b0','#e0b088','#d9a066','#f5d0b0'];
// id, Name, Rufname, w/m/k(ind w)/j(unge), Beruf, Haus in der Nähe von, A, B, Kleidung, Haar, Besonderes, Wer das ist, eigener Satz
const LEUTE=[
 // Handwerkerviertel im Westen und Nordwesten
 ['bw_veit','Zimmermann Veit','Veit','m','handwerk',[-50,-36],'schmiede','taverne','#6a5238','n','b','Zimmermann, der gerade drei Dachstühle gleichzeitig baut','Drei Dachstühle in einer Woche. Frag mich nicht, wie mein Rücken aussieht.'],
 ['bw_ursel','Weberin Ursel','Ursel','w','magd',[-50,-36],'west','west','#7a4a5a','n','','Weberin und Veits Frau','Veit bringt Späne nach Hause, ich Fusseln. Bei uns fegt keiner zweimal.'],
 ['bw_till','Till','Till','j','kind',[-50,-36],'west','schmiede','#5a6a3a','b','','der jüngste Sohn von Veit und Ursel','Ich kann schon einen Nagel gerade einschlagen! Fast.'],
 ['bw_ruprecht','Küfer Ruprecht','Ruprecht','m','handwerk',[-70,-10],'west','taverne','#5a4a36','r','b','Küfer, macht die Fässer für die Taverne','Jedes Fass in der Taverne ist von mir. Den Durst dazu bringen die Leute selbst mit.'],
 ['bw_alma','Alma','Alma','w','waesche',[-70,-10],'west','brunnen','#4a5f7a','d','','Ruprechts Schwester, wäscht für das halbe Viertel','Wer am Brunnen steht, erfährt alles zuerst. Auch das, was nicht stimmt.'],
 ['bw_hinrich','Gerber Hinrich','Hinrich','m','handwerk',[-61,-12],'schmiede','west','#5f4326','d','','Gerber, den man angeblich schon von Weitem riecht','Ja, ich weiß, wie ich rieche. Deine Stiefel haben auch mal so gerochen.'],
 ['bw_gisela','Seilerin Gisela','Gisela','w','magd',[-77,-29],'nordwest','west','#8a5a34','r','','Seilerin, dreht die Seile für Brunnen und Burg','Das Seil am Brunnen ist von mir. Es hält seit neun Jahren.'],
 ['bw_wolfram','Steinmetz Wolfram','Wolfram','m','handwerk',[-78,-40],'nordwest','taverne','#6f6a60','g','b','Steinmetz, bessert die große Mauer aus','Siehst du den helleren Stein in der Mauer? Mein erster. Schief, aber er sitzt.'],
 ['bw_emmerich','Schmiedelehrling Emmerich','Emmerich','m','handwerk',[-67,-29],'schmiede','brunnen','#4a4036','b','','Lehrling, der einmal eine eigene Schmiede haben will','Hilda sagt, ich darf den Hammer bald selbst führen. Das sagt sie seit dem Sommer.'],
 ['bw_trude','Kerzenzieherin Trude','Trude','w','haendler',[-60,-45],'markt1','nordwest','#a0762f','g','','Kerzenzieherin mit einem Stand am Markt','Eine gute Kerze brennt eine ganze Nacht. Eine schlechte brennt dir das Haus ab.'],
 ['bw_kunz','Fuhrmann Kunz','Kunz','m','traeger',[-94,-11],'westtor','taverne','#59503c','k','h','Fuhrmann, der die Waren vom Westtor zum Markt bringt','Kopfsteinpflaster sieht schön aus. Frag mal meine Achsen.'],
 ['bw_agathe','Alte Agathe','Agathe','w','alt',[-87,-9],'west','brunnen','#5a5260','w','','älteste Bewohnerin im Westen, erinnert sich an alles','Als ich klein war, stand hier eine Weide und sonst nichts. Drei Kühe und mein Bruder.'],
 ['bw_jobst','Dachdecker Jobst','Jobst','m','handwerk',[-45,-50],'nordwest','west','#7d3f2a','n','','Dachdecker, der sich vor nichts fürchtet außer vor Gänsen','Vom Kirchdach siehst du bis zum Fluss. Und keine einzige Gans.'],
 ['bw_sanna','Sanna','Sanna','k','kind',[-51,-48],'nordwest','west','#9a5a6a','r','','Jobsts Tochter, sammelt glatte Steine','Ich habe siebzehn Steine. Der hier glitzert, wenn man ihn ableckt.'],
 // Nordviertel an der Burg
 ['bw_notburga','Köchin Notburga','Notburga','w','magd',[-37,-61],'burgtor','nordwest','#8a8272','n','','Köchin in der Burgküche','Vierzig Mäuler in der Burg, und jeder hat eine Meinung zur Suppe.'],
 ['bw_ortwin','Stallknecht Ortwin','Ortwin','m','traeger',[-44,-61],'burgtor','taverne','#5d4a30','k','h','Stallknecht der Burg, redet lieber mit Pferden','Pferde hören zu. Das unterscheidet sie vom Hofmeister.'],
 ['bw_frida','Dienstmagd Frida','Frida','w','waesche',[-42,-71],'burgtor','brunnen','#4e6a5a','b','','Dienstmagd, die gern früher Feierabend hätte','Treppen. In dieser Burg gibt es nur Treppen.'],
 ['bw_eckehard','Schreiber Eckehard','Eckehard','m','edel',[-34,-82],'burgtor','kirche','#3a3f55','g','','Schreiber, führt die Bücher der Burg','Achthundertzwölf Scheffel Korn. Es müssten achthundertdreizehn sein. Ich schlafe schlecht.'],
 ['bw_leni','Leni','Leni','k','kind',[-42,-71],'nordwest','burgtor','#6a7a9a','b','','Fridas kleine Schwester, zählt die Wachen am Tor','Die Wache am Tor darf nicht lachen. Ich habe es schon viermal geschafft!'],
 // Reiches Viertel im Osten und Nordosten
 ['bw_leopold','Tuchhändler Leopold','Leopold','m','edel',[54,-42],'markt2','reich','#5a2f55','d','bc','Tuchhändler, dem das hohe Haus im Nordosten gehört','Samt, mein Freund. Fass ihn ruhig an. Nein, mit sauberen Händen.'],
 ['bw_adelheid','Dame Adelheid','Adelheid','w','edel',[54,-42],'reich','nord','#7a2f45','b','c','Leopolds Frau, kennt jeden Namen in der Stadt','Ein neues Gesicht? Dann setze ich dich gleich auf meine Liste.'],
 ['bw_severin','Goldschmied Severin','Severin','m','haendler',[63,-42],'reich','kasino','#4a3a5f','g','','Goldschmied, prüft jede Münze zweimal','Beiß nie auf eine Münze. Zeig sie mir, deine Zähne werden es dir danken.'],
 ['bw_ottilie','Ottilie','Ottilie','w','edel',[69,-44],'nord','reich','#3f6a7a','r','','junge Witwe mit scharfem Verstand und drei Katzen','Drei Katzen und kein Mann. Glaub mir, es ist sehr ruhig geworden.'],
 ['bw_kasper','Laufbursche Kasper','Kasper','j','kind',[63,-54],'reich','markt2','#7a5a2a','n','','Laufbursche, trägt Briefe durch die Stadt','Vom Osttor bis zur Taverne in zweihundertelf Schritten. Rennschritten!'],
 ['bw_irmgard','Schneiderin Irmgard','Irmgard','w','haendler',[43,-43],'markt2','nord','#5f3f6a','g','','Schneiderin, sieht jedem sofort die Kleidergröße an','Dein Ärmel ist zu kurz. Entschuldige, ich sehe so etwas immer zuerst.'],
 ['bw_balduin','Weinhändler Balduin','Balduin','m','haendler',[34,-44],'kasino','kasino','#6a2a33','d','b','Weinhändler, beliefert Burg und Casino','Der rote ist für Feste, der weiße für Fisch und der saure für Verwandte.'],
 ['bw_mechthild','Magd Mechthild','Mechthild','w','magd',[34,-57],'nord','kasino','#6b6250','k','','Magd bei der Tuchhändlerfamilie','Drüben haben sie vier Sorten Seife. Vier! Und keine riecht nach Seife.'],
 ['bw_gero','Hausdiener Gero','Gero','m','traeger',[50,-54],'reich','kasino','#3c4650','n','','Hausdiener, trägt fremde Einkäufe nach Hause','Ich trage alles, was andere kaufen. Meistens sind es Hüte.'],
 ['bw_philippa','Philippa','Philippa','k','kind',[50,-54],'nord','reich','#8a4f8a','d','','Tochter aus gutem Haus, wäre lieber Räuberin','Mama sagt, eine Dame rennt nicht. Darum renne ich nur, wenn sie wegschaut.'],
 ['bw_richard','Apotheker Richard','Richard','m','edel',[86,-11],'reich2','kasino','#3f5a48','w','b','Apotheker im Ruhestand','Zu meiner Zeit half gegen Husten eine Zwiebel im Strumpf. Heute sagen sie, es sei Unsinn. Es hilft aber.'],
 ['bw_kreszenz','Hutmacherin Kreszenz','Kreszenz','w','haendler',[70,-31],'reich2','reich','#2f6a62','r','','Hutmacherin mit ausgefallenem Geschmack','Du trägst deinen Kopf ja ganz nackt spazieren. Ein Jammer.'],
 // Markt und Mitte
 ['bw_apollonia','Obsthändlerin Apollonia','Apollonia','w','haendler',[-17,-20],'markt1','brunnen','#9a4632','n','','Obsthändlerin mit der lautesten Stimme am Markt','Äpfel! Birnen! Entschuldige, ich kann gar nicht mehr leise reden.'],
 ['bw_sixtus','Fischhändler Sixtus','Sixtus','m','haendler',[-11,-22],'markt1','taverne','#44606a','g','b','Fischhändler, steht vor Sonnenaufgang am Fluss','Frischer als meiner ist nur der, der noch schwimmt.'],
 ['bw_walburga','Eierfrau Walburga','Walburga','w','haendler',[7,-21],'markt2','brunnen','#8f7a4a','w','','Eierfrau, kennt jedes Huhn beim Namen','Das hier ist von Berta. Das Huhn, nicht die Nachbarin.'],
 ['bw_quirin','Topfhändler Quirin','Quirin','m','haendler',[20,-9],'markt4','kasino','#7a5136','k','h','Topfhändler, flickt Kessel und Pfannen','Ein Loch im Topf ist kein Loch in der Welt. Bring ihn her, ich flicke ihn.'],
 ['bw_dorothea','Gewürzhändlerin Dorothea','Dorothea','w','haendler',[16,-11],'markt3','kasino','#a8632a','d','','Gewürzhändlerin, war schon in Saharim','In Saharim streuen sie Pfeffer auf Melonen. Lach nicht, es schmeckt.'],
 ['bw_fips','Gaukler Fips','Fips','m','gaukler',[-28,-14],'brunnen','markt4','#7a2f6a','r','h','Gaukler, lebt von Kunststücken und Kupfermünzen','Ich jongliere mit fünf Bällen. Mit sechs jongliert der Boden mit.'],
 ['bw_hannes','Lastträger Hannes','Hannes','m','traeger',[-17,-35],'markt1','brunnen','#5a5440','n','','Lastträger auf dem Markt','Säcke, Kisten, Fässer. Einmal ein ganzes Schwein. Es war dagegen.'],
 ['bw_roswitha','Roswitha','Roswitha','w','waesche',[-9,-36],'markt2','brunnen','#54708a','b','','Hannes’ Frau, holt Wasser für drei Häuser','Zwölf Eimer am Tag. Wenn du Arme wie meine willst, fang morgen an.'],
 ['bw_benno','Benno','Benno','j','kind',[-9,-36],'brunnen','markt1','#6a6a3a','n','','Sohn von Hannes und Roswitha','Ich habe eine Münze im Brunnen gesehen. Ganz unten. Ich brauche nur einen langen Arm.'],
 ['bw_alwine','Alwine','Alwine','w','alt',[-43,-37],'ofen','brunnen','#6a4a55','w','','alte Frau, die jeden Morgen beim Bäcker wartet','Bei Bernd stehe ich immer als Erste an. Der Platz gehört mir seit elf Jahren.'],
 ['bw_ambros','Alter Ambros','Ambros','m','alt',[-28,-37],'markt3','taverne','#5a5a4a','w','bh','alter Soldat, der die Geschichte vom Fluss gern erzählt','Ich habe unter Aldrics Vater gedient. Der war lauter, aber er zahlte pünktlich.'],
 ['bw_tilda','Tilda','Tilda','k','kind',[-46,13],'ofen','markt3','#b0713a','b','','bekommt beim Bäcker manchmal einen Rest Teig','Wenn man beim Bäcker traurig guckt, gibt es manchmal eine Kruste. Schau, so!'],
 // Kirchenviertel
 ['bw_klara','Schwester Klara','Klara','w','gebet',[42,34],'kirche','suedost','#4a4650','k','H','Ordensschwester, pflegt die Kranken der Stadt','Ich zünde heute eine Kerze für dich an. Schaden kann es nicht.'],
 ['bw_pankraz','Küster Pankraz','Pankraz','m','gebet',[53,31],'kirche','kirche','#54432f','g','','Küster, läutet die Glocke der Kirche','Die Glocke wiegt mehr als ein Ochse. Und sie ist genauso stur.'],
 ['bw_notker','Bruder Notker','Notker','m','gebet',[59,29],'beet1','kirche','#6b4a2a','n','H','Mönch, kümmert sich um die Kräuterbeete','Salbei wächst, wenn man ihn in Ruhe lässt. Das könnte man auch über Menschen sagen.'],
 // Armenviertel im Südwesten und Felder
 ['bw_steffen','Bauer Steffen','Steffen','m','bauer',[-89,30],'feld1','westtor','#6a5a34','k','h','Bauer, bestellt das große Feld am Westtor','Regen wäre gut. Aber nicht zu viel. Und nicht am Markttag.'],
 ['bw_barbel','Bäuerin Barbel','Barbel','w','bauer',[-89,30],'kraut','arm','#7a6a3f','b','h','Steffens Frau, zieht den besten Kohl der Stadt','Mein Kohl ist so groß wie dein Kopf. Nimm es als Lob.'],
 ['bw_michel','Knecht Michel','Michel','m','bauer',[-73,43],'feld2','arm','#5c4c34','n','','Knecht, spart auf einen eigenen Acker','Noch vier Jahre, dann kaufe ich mir einen Acker. Einen kleinen. Mit einem Baum.'],
 ['bw_resi','Magd Resi','Resi','w','bauer',[-56,33],'beet2','arm','#6f5a52','r','','Magd, versorgt die Beete im Südwesten','Unkraut hat noch nie jemand gesät. Und trotzdem ist es jeden Morgen da.'],
 ['bw_goetz','Müllergeselle Götz','Götz','m','traeger',[-65,66],'muehle','arm','#8f887a','w','h','Müllergeselle, immer voller Mehl','Das ist kein graues Haar, das ist Mehl. Meistens.'],
 ['bw_wenzel','Bettler Wenzel','Wenzel','m','bettler',[-69,54],'markt3','kirche','#4a4238','g','bH','Bettler, der früher zur See fuhr','Ich war einmal Steuermann. Dann kam ein Sturm, und dann kam ich hierher.'],
 ['bw_ida','Flickerin Ida','Ida','w','waesche',[-63,55],'arm2','arm','#665a4a','d','','flickt Kleider für Leute mit wenig Geld','Diese Hose hat mehr Flicken als Hose. Sie hält trotzdem.'],
 ['bw_lorenz','Tagelöhner Lorenz','Lorenz','m','traeger',[-52,57],'arm','taverne','#574c3e','n','b','Tagelöhner, nimmt jede Arbeit an','Heute Säcke, morgen Steine, übermorgen mal sehen. So bleibt es spannend.'],
 ['bw_pina','Pina','Pina','k','kind',[-52,57],'arm','arm2','#7a6050','d','','Lorenz’ Tochter, die schnellste Läuferin im Viertel','Fang mich! Zu spät.'],
 ['bw_hein','Hein','Hein','j','kind',[-52,69],'arm2','arm','#4f5f4a','r','','Pinas bester Freund, hat immer Hunger','Hast du was zu essen? Nur so. Für später.'],
 ['bw_gundel','Großmutter Gundel','Gundel','w','alt',[-38,72],'arm2','suedplatz','#584a58','w','H','kocht für alle Kinder im Viertel','Bei mir isst jeder mit. Man muss nur den eigenen Löffel mitbringen.'],
 ['bw_lutz','Besenbinder Lutz','Lutz','m','handwerk',[-44,72],'arm2','suedplatz','#6a5a40','g','h','Besenbinder am Südwall','Ein guter Besen überlebt drei Haushalte. Meine Frau sagt, ich übertreibe.'],
 // Südviertel
 ['bw_florian','Wirtssohn Florian','Florian','m','traeger',[-16,61],'suedplatz','taverne','#5a6a4f','b','','hilft Reisenden am Südtor mit dem Gepäck','Neu in der Stadt? Tavernenbetten sind weich, aber leg deinen Beutel unters Kissen.'],
 ['bw_hedda','Hebamme Hedda','Hedda','w','magd',[7,62],'sued','suedplatz','#6a3f4a','g','','Hebamme, hat die halbe Stadt auf die Welt geholt','Den Wächter Otto habe ich auf die Welt geholt. Er hat damals schon gejammert.'],
 ['bw_albrecht','Schuster Albrecht','Albrecht','m','handwerk',[24,63],'sued','suedplatz','#5f4a3a','n','b','Schuster, urteilt über Menschen nach ihren Sohlen','Zeig mir deine Sohlen, und ich sage dir, wo du herkommst. Aha. Schlamm.'],
 ['bw_susanne','Susanne','Susanne','w','waesche',[24,63],'sued','suedplatz','#7a5f8a','k','','Albrechts Frau, singt beim Waschen','Beim Waschen singe ich. Die Wäsche beschwert sich nicht, der Nachbar schon.'],
 ['bw_jakob','Jakob','Jakob','j','kind',[32,61],'suedplatz','sued','#4a6a8a','b','','will Wächter am Südtor werden','Halt! Wer da? … Gut, du darfst durch.'],
 ['bw_marlen','Marlen','Marlen','k','kind',[13,63],'sued','suedplatz','#a05a4a','n','','spielt am liebsten Drache','Ich bin der Drache und du bist die Burg. Du musst nur stehen bleiben.'],
 ['bw_theobald','Kesselflicker Theobald','Theobald','m','handwerk',[56,54],'suedost','suedost','#6a4f3f','r','','Kesselflicker, der beim Arbeiten pfeift','Hör mal, wie der klingt. So klingt ein gesunder Kessel.'],
 ['bw_annegret','Annegret','Annegret','w','magd',[62,53],'stall','suedost','#4f6a6f','b','','versorgt die Pferde der Reisenden','Die braune Stute beißt. Aber nur Leute, die sie Pferdchen nennen.'],
 ['bw_martha','Alte Martha','Martha','w','alt',[37,71],'sued','suedplatz','#4f4a55','w','','sitzt nie still, obwohl alle es ihr raten','Setz dich hin, sagen sie. Hinsetzen kann ich mich noch lange genug.'],
 ['bw_gottlieb','Gottlieb','Gottlieb','m','alt',[32,73],'suedplatz','sued','#5a4f3a','w','b','ehemaliger Nachtwächter mit gutem Gehör','Dreißig Jahre Nachtwache. Ich höre eine Maus husten.'],
 // Wachen (Tag und Nacht im Wechsel) und der Nachtwächter
 ['bw_wdietmar','Torwache Dietmar','Dietmar','m','tagwache',[-91,-29],'westtor','westtor','#4a5a7a','n','W','Wache am Westtor, tagsüber','Das Westtor ist meins. Alles, was rollt, kommt hier durch.'],
 ['bw_wbrun','Torwache Brun','Brun','m','nachtwache',[-91,-29],'westtor','westtor','#4a5a7a','d','W','Wache am Westtor, nachts','Nachts ist das Tor still. Das ist der Teil, den ich nicht mag.'],
 ['bw_walrun','Torwache Alrun','Alrun','w','tagwache',[89,13],'osttor','osttor','#4a5a7a','r','W','Wache am Osttor, tagsüber','Drei Karren heute, zwei Ziegen und ein Mann, der seinen Hut suchte.'],
 ['bw_wfalk','Torwache Falk','Falk','m','nachtwache',[89,13],'osttor','osttor','#4a5a7a','b','W','Wache am Osttor, nachts','Wer nach Mitternacht klopft, hat besser eine gute Geschichte.'],
 ['bw_wsiegmar','Burgwache Siegmar','Siegmar','m','tagwache',[-34,-49],'burgtor','burgtor','#3a4a6a','g','W','erfahrene Wache vor der Burg','Der Fürst ist zu sprechen. Aber wisch dir die Stiefel ab.'],
 ['bw_hanno','Nachtwächter Hanno','Hanno','m','nachtgang',[-22,59],'brunnen','brunnen','#33363f','g','bH','Nachtwächter, dreht jede Nacht seine Runde durch alle Viertel','Hört, ihr Leute! Ach so, nur du. Alles ruhig in der Stadt.']];
// ---- Das Fellvolk in Roffelheim und den zwei Vordörfern. Plätze relativ zur Ortsmitte ----
const FELL={tor:[-30,-50,5,3],west:[-99,36,5,4],markt1:[-27,-5,6,4],markt2:[-12,5,6,4],markt3:[-31,9,5,3],markt4:[-9,-9,5,4],brunnen:[-19,-1,7,4],halle:[62,-58,7,4],bruecke:[62,-42,5,3],klamm:[88,18,5,4],klamm2:[62,2,7,4],bau:[-70,3,5,5],bau2:[-72,-33,8,5],pilz:[-22,60,8,5],pilz2:[3,40,8,5],schenke:[-48,-4,6,3],ufer:[40,-46,8,4],feld:[-52,99,7,3,[25]],beet:[11,75,4,5,[25]],beet2:[32,45,5,3,[25]]};
const ROTF={platz:[-7,1,6,5],furt:[1,1,5,4],ufer:[10,2,5,5],feld:[-31,8,3,2,[25]]},WURZ={platz:[-5,4,5,4],hof:[10,2,7,5],feld:[27,20,4,2,[25]],rand:[-14,0,5,4]};
Object.assign(PLAN,{
 jaeger:'5.8 A steh|8 gasse bummel|11.5 B rede|13.4 A bummel|18.2 B rede|21.5 drin',
 sammler:'6.8 A bummel|10.6 heim steh|12 drin|13.2 B bummel|17.4 A rede|20.2 drin',
 flussmann:'6 A werk|9.4 B steh|12 A rede|13.2 B steh|17 A werk|19 heim steh|20.8 drin'});
// Arten: f Fuchs, k Katze, h Hund, w Wolf. Fell, Felder sonst wie bei LEUTE, Haarfeld = Fellfarbe
const ARTEN={f:'fox',k:'cat',h:'dog',w:'wolf'},F={r:'#c8692a',o:'#d9883a',g:'#8a8a90',s:'#4a444a',b:'#8a6a4a',c:'#d9b27a',w:'#d8d2c6',d:'#5a3a26'};
// Frisuren des Fellvolks: Form, Länge, Farbe der Spitzen. Die Tierohren müssen oben frei bleiben
const FRISUR={rask:'anwind,mittel,#d8d8dc',ysra:'highpony,lang,#8a8690',horn:'undercut',luma:'anpuppe,lang',brom:'quiff',sefa:'anduttpony,mittel,#f4e6cf',torv:'anschulter,mittel',mirl:'anflecht,lang',alrik:'short',ressa:'anseite,lang,#7c7680',kelm:'aneinauge,mittel,#c8c8ce',isk:'anzweischweif,lang,#f4e6cf',hauk:'anzotte,mittel',velka:'spacebuns,mittel,#f6e2bc',finja:'anzweizopf,lang,#f4e6cf',osk:'curly',wenna:'bun,mittel',pell:'bob',arn:'wolfwild,lang',oma:'bun,mittel',piet:'anfluegel,mittel,#f6e2bc',kip:'messy,,#f4e6cf',mo:'bobpony',rulf:'anwind,kurz,#d8d8dc',tess:'bangs',jorun:'braid,lang',edda:'wavy,,#f4e6cf',grau:'anschwung,mittel',faehr:'slick',reka:'ponykurz,mittel,#c8c8ce',ansa:'crown,mittel,#f4e6cf',dolf:'side',nis:'fransen,,#f6e2bc',gund:'halfup',holm:'messy,,#c8c8ce',tilse:'anseite,lang,#8a8690',ruk:'slick',lin:'anzweischweif,mittel,#f4e6cf'};
const VOLK=[
 ['fv_rask','Torwächter Rask','Rask','m','tagwache',[-26,-46],'tor','tor','#4a3a2a','g','w','Wolfsmann, bewacht tagsüber das Wurzeltor','Ich rieche dich seit der Biegung. Du hast Brot dabei.'],
 ['fv_ysra','Torwächterin Ysra','Ysra','w','nachtwache',[-37,-48],'tor','tor','#3a3a34','s','w','Wolfsfrau, bewacht nachts das Wurzeltor','Nachts brauche ich keine Fackel. Du schon.'],
 ['fv_horn','Wache Hornfell','Hornfell','m','tagwache',[-97,26],'west','west','#4a3a2a','b','h','Hundemann, steht tagsüber am Dachstor','Das Tor ist offen. Meine Nase auch. Geh ruhig durch.'],
 ['fv_luma','Korbflechterin Luma','Luma','w','haendler',[-23,-39],'markt1','brunnen','#6a5a34','c','k','Katzenfrau, flicht Körbe aus jungen Wurzeln','Der Korb hält dich aus, wenn du hineinsteigst. Bitte nicht ausprobieren.'],
 ['fv_brom','Räucherer Brom','Brom','m','haendler',[-45,-39],'markt2','schenke','#5a3a2a','d','h','Hundemann, räuchert Fisch über Buchenspänen','Zwei Tage Rauch, kein Salz. Mehr verrate ich keinem mit so kleiner Nase.'],
 ['fv_sefa','Honighändlerin Sefa','Sefa','w','haendler',[-26,-22],'markt3','brunnen','#8a6a2a','o','f','Fuchsfrau, holt Honig aus hohlen Ästen','Die Bienen und ich haben eine Abmachung. Meistens halten sie sich daran.'],
 ['fv_torv','Pilzhändler Torv','Torv','m','haendler',[-9,-20],'markt4','schenke','#4f4a3a','g','w','Wolfsmann, verkauft Pilze und kennt jeden beim Namen','Die roten sind schön. Die braunen sind lecker. Verwechsle das nicht.'],
 ['fv_mirl','Mirl','Mirl','w','waesche',[-41,-28],'brunnen','bau','#4a6a5a','w','k','Katzenfrau, holt Wasser und hasst es, nass zu werden','Ja, eine Katze am Brunnen. Den Witz kenne ich schon.'],
 ['fv_alrik','Schnitzer Alrik','Alrik','m','handwerk',[22,7],'pilz2','schenke','#6a4a2e','b','h','Hundemann, schnitzt Pfosten und Türen','Totes Holz wird eine Tür. Lebendes Holz wird ein Haus. So machen wir das.'],
 ['fv_ressa','Gerberin Ressa','Ressa','w','handwerk',[42,11],'klamm2','klamm','#5a4030','s','w','Wolfsfrau, gerbt Leder in der Wolfsklamm','Deine Stiefel wurden in Eile gemacht. Das sehe ich an der Naht.'],
 ['fv_kelm','Jäger Kelm','Kelm','m','jaeger',[56,10],'klamm','halle','#3f4a2e','g','w','Wolfsmann, jagt allein und redet wenig','Du trittst laut auf. Der ganze Wald weiß, dass du da bist.'],
 ['fv_isk','Jägerin Isk','Isk','w','jaeger',[64,9],'klamm2','schenke','#4a5230','r','f','Fuchsfrau, beste Fährtenleserin im Ort','Drei Rehe, ein Dachs und ein Mensch mit schiefem Absatz. Das warst du.'],
 ['fv_hauk','Jäger Hauk','Hauk','m','jaeger',[53,-53],'bruecke','halle','#4a3e2c','d','h','Hundemann, läuft jeden Morgen die Grenze ab','Jeden Morgen einmal außen herum. Die Häscher sollen wissen, dass wir zählen.'],
 ['fv_velka','Kräutersammlerin Velka','Velka','w','sammler',[-22,15],'pilz2','ufer','#5a6a3a','o','k','Katzenfrau, sammelt Rinde und Moos für Nala','Moos auf die Wunde, Rinde in den Tee. Andersherum wird es unangenehm.'],
 ['fv_finja','Beerensucherin Finja','Finja','w','sammler',[-19,51],'pilz','markt3','#7a3a4a','r','f','Fuchsfrau mit ewig blauen Fingern','Ich habe einen ganzen Eimer gesammelt. Angekommen ist ein halber.'],
 ['fv_osk','Feldhüter Osk','Osk','m','bauer',[-54,80],'feld','pilz','#5c4c34','b','h','Hundemann, hütet das große Feld im Süden','Die Häscher haben alles zertrampelt. Jetzt säen wir wieder. So oft es sein muss.'],
 ['fv_wenna','Feldhüterin Wenna','Wenna','w','bauer',[-45,80],'feld','pilz','#7a6a3f','c','h','Hundefrau, Osks Schwester','Osk gräbt die Löcher, ich säe. Er gräbt auch, wenn keine nötig sind.'],
 ['fv_pell','Gärtnerin Pell','Pell','w','bauer',[11,61],'beet','pilz2','#4f6a4a','g','k','Katzenfrau, zieht Rüben am Pilzgrund','Die Rüben wachsen besser, wenn keiner zuschaut. Ich drehe mich also um.'],
 ['fv_arn','Alter Arn','Arn','m','alt',[-49,1],'bau','brunnen','#5a5a4a','w','w','ältester Wolf im Ort, war einmal in Eichenhain','Ich war einmal bei euch in der Stadt. Sie haben die Fensterläden geschlossen.'],
 ['fv_oma','Großmutter Ilve','Ilve','w','alt',[-61,26],'bau','markt3','#584a58','w','f','alte Fuchsfrau, erzählt den Jungen Geschichten','Setz dich. Nicht dahin, da sitzt mein Schweif.'],
 ['fv_piet','Trommler Piet','Piet','m','gaukler',[2,-2],'markt2','markt4','#7a4a2a','o','f','Fuchsmann, trommelt auf allem, was hohl ist','Der hohle Ast da hinten klingt am besten. Dein Helm kommt gleich danach.'],
 ['fv_kip','Kip','Kip','j','kind',[-64,2],'bau','markt1','#6a5a34','r','f','Tikos bester Freund','Tiko will Ritter werden. Ich werde Drache, dann hat er was zu tun!'],
 ['fv_mo','Mo','Mo','k','kind',[-83,-7],'bau2','bau','#8a5a6a','w','k','Katzenmädchen, klettert auf jedes Dach','Ich war schon auf jedem Dach hier. Nur auf der Burg nicht. Noch nicht.'],
 ['fv_rulf','Rulf','Rulf','j','kind',[50,-9],'klamm2','klamm','#4a5a4a','g','w','Wolfsjunge, übt das Heulen','Auuu! War das gut? Sag ehrlich. Nein, lieber nicht.'],
 ['fv_tess','Tess','Tess','k','kind',[-1,52],'pilz','pilz2','#7a6a4a','b','h','Hundemädchen, gräbt überall','Ich suche einen Schatz. Bisher habe ich elf Löcher.'],
 ['fv_jorun','Trägerin Jorun','Jorun','w','traeger',[39,3],'bruecke','markt1','#5d4a30','d','h','Hundefrau, trägt Holz und Wasser zur Halle','Sirka sagt, sie braucht keine Hilfe. Das Holz vor ihrer Tür ist aber von mir.'],
 ['fv_edda','Edda','Edda','w','magd',[-70,-19],'bau2','schenke','#6b4a3a','r','f','Fuchsfrau mit vier Kindern und gutem Gehör','Ich höre, wenn im dritten Haus jemand einen Keks nimmt. Frag meine Kinder.'],
 ['fv_grau','Steinsammler Grauel','Grauel','m','sammler',[13,-37],'markt4','ufer','#5a5850','g','k','Katzenmann, kennt jeden Runenstein im Wald','Die Steine summen leise. Ihr Menschen hört das nicht, oder?']];
const VOLK_R=[
 ['fv_faehr','Fährmann Otmar','Otmar','m','flussmann',[-16,-12],'furt','ufer','#3f5a6a','b','h','Hundemann, kümmert sich um Steg und Kähne in Rotfurt','Das Wasser steht heute niedrig. Wer klug ist, nimmt trotzdem die Brücke.'],
 ['fv_reka','Fischerin Reka','Reka','w','flussmann',[7,7],'ufer','furt','#44606a','g','k','Katzenfrau, fischt mit bloßen Händen','Netze sind für Leute ohne Geduld. Schau. Nein, leiser schauen.'],
 ['fv_ansa','Wirtin Ansa','Ansa','w','magd',[19,9],'platz','furt','#7a4a3a','r','f','Fuchsfrau, kocht für alle, die über die Furt kommen','Wer nass ankommt, bekommt zuerst Suppe und dann Fragen.'],
 ['fv_dolf','Dolf','Dolf','m','bauer',[-34,-9],'feld','platz','#6a5a34','d','h','Hundemann, bestellt das Feld am Fluss','Der Fluss gibt gute Erde. Und alle paar Jahre holt er sie sich zurück.'],
 ['fv_nis','Nis','Nis','j','kind',[-13,7],'platz','furt','#4f5f4a','o','f','Fuchsjunge, baut Boote aus Rinde','Mein Boot ist bis zur Biegung gekommen! Dann hat es ein Frosch genommen.']];
const VOLK_W=[
 ['fv_gund','Wurzelpflegerin Gundis','Gundis','w','sammler',[-2,-23],'rand','hof','#5a6a3a','c','h','Hundefrau, schneidet und biegt die Wurzeln, aus denen gebaut wird','Man biegt jeden Tag ein kleines Stück. In zehn Jahren ist es ein Torbogen.'],
 ['fv_holm','Holzfäller Holm','Holm','m','handwerk',[21,-15],'hof','platz','#6a4a2e','g','w','Wolfsmann, fällt nur Bäume, die schon tot sind','Ich klopfe erst an. Klingt es hohl, darf ich.'],
 ['fv_tilse','Tilse','Tilse','w','bauer',[13,-21],'feld','platz','#6f5a52','s','k','Katzenfrau, versorgt den Garten am Waldrand','Bis zum Häscherlager ist es nicht weit. Nachts macht hier keiner Licht.'],
 ['fv_ruk','Alter Ruk','Ruk','m','alt',[-25,5],'platz','rand','#5a5a4a','w','f','alter Fuchsmann, bewacht den Weg nach Westen','Früher kamen Händler auf diesem Weg. Heute zähle ich die Krähen.'],
 ['fv_lin','Lin','Lin','k','kind',[2,22],'platz','hof','#7a5a7a','r','f','Fuchsmädchen, sammelt Federn','Die lange ist von einer Eule. Glaube ich. Es war dunkel.']];
// ---- Wegenetz ----
// Je Ort einmal vom Platz aus über alle freien Felder: Jedes Feld kennt den nächsten Schritt zum Platz. Lange Wege setzen sich daraus zusammen, ohne neu zu suchen
const walk=G.walkTile,netzNeu=(X,Y,MX,MY,WR,ORTE,weg)=>({X,Y,MX,MY,WR,WB:WR*2+1,ORTE,weg,netz:null,netzT:-99,reden:{}});
const STADTN=netzNeu(X,Y,X-2,Y+4,125,ORTE,7);
function netzBau(N){const {WB,WR,MX,MY}=N,v=new Int32Array(WB*WB).fill(-1),Q=new Int32Array(WB*WB),i0=WR*WB+WR;let a=0,e=1;Q[0]=i0;v[i0]=i0;while(a<e){const k=Q[a++],x=k%WB,y=k/WB|0;for(let d=0;d<4;d++){const u=x+(d===0?1:d===1?-1:0),w=y+(d===2?1:d===3?-1:0);if(u<0||w<0||u>=WB||w>=WB)continue;const m=w*WB+u;if(v[m]>=0||!walk(u-WR+MX,w-WR+MY))continue;v[m]=k;Q[e++]=m;}}N.netz=v;}
const nr1=(N,x,y)=>Math.abs(x-N.MX)>N.WR||Math.abs(y-N.MY)>N.WR?-1:(y-N.MY+N.WR)*N.WB+x-N.MX+N.WR,erreicht=(N,x,y)=>{const k=nr1(N,x,y);return k>=0&&N.netz[k]>=0;};
function weit(N,a,b,c,d){const {WB,WR,MX,MY,netz}=N,s=nr1(N,a,b),z=nr1(N,c,d);if(s<0||z<0||netz[s]<0||netz[z]<0)return null;const auf=new Map(),A=[],B=[];for(let k=s,i=0;;i++){auf.set(k,i);A.push(k);if(netz[k]===k)break;k=netz[k];}let k=z;while(!auf.has(k)){B.push(k);k=netz[k];}
 return A.slice(1,auf.get(k)+1).concat(B.reverse()).map(k=>[k%WB-WR+MX,(k/WB|0)-WR+MY]);}
netzBau(STADTN);
// ---- Plätze suchen ----
const vergeben=new Set(),tuer=new Set(),k2=(x,y)=>y*4000+x;for(const b of G.BUILD)if(b.door)for(let d=0;d<2;d++)tuer.add(k2(b.door.tx,b.y+b.h+d));for(const n of G.NPCS)tuer.add(k2(Math.floor(n.hx/T),Math.floor(n.hy/T)));
const felder=(N,o,x0,y0)=>{const [cx,cy,rx=6,ry=4,arten]=o,l=[];for(let y=-ry;y<=ry;y++)for(let x=-rx;x<=rx;x++){const a=x0+cx+x,b=y0+cy+y;if((x/(rx+.5))**2+(y/(ry+.5))**2>1||!erreicht(N,a,b)||tuer.has(k2(a,b))||arten&&!arten.includes(G.tileAt(a,b)))continue;l.push([a,b]);}return l;};
// Ein freier Platz an einem Ort. Wer redet, stellt sich zu jemandem, der dort auch redet
function platz(N,n,ort,act,nr){const {X,Y,ORTE,reden}=N,o=ort==='heim'?[n.haus.door.tx,n.haus.y+n.haus.h+1,4,1]:ort==='gasse'?[n.haus.door.tx,n.haus.y+n.haus.h+2,14,5]:ORTE[ort]||ORTE.platz||ORTE.schenke,heim=ort==='heim'||ort==='gasse';
 let L=felder(N,o,heim?0:X,heim?0:Y).filter(q=>!vergeben.has(k2(q[0],q[1])));if(ort==='gasse'){const S=L.filter(q=>G.tileAt(q[0],q[1])===N.weg);if(S.length>4)L=S;}if(!L.length)return null;
 let best=null,bw=1e9;const R=act==='rede'?reden[ort]||(reden[ort]=[]):null;
 for(const q of L){let w=h2(q[0]*7+nr,q[1]*13+n.nr,n.nr*31+nr);if(R&&R.length){let d=1e9;for(const r of R){const e=Math.hypot(q[0]-r[0],q[1]-r[1]);if(e<d)d=e;}w=d<1.1?w*.3+.9:d<2.3?w*.3:1+d;}else if(act==='posten')w=Math.hypot(q[0]-X-o[0],q[1]-Y-o[1]);if(w<bw){bw=w;best=q;}}
 vergeben.add(k2(best[0],best[1]));if(R)R.push(best);return best;}
const HAEUSER=G.BUILD.filter(b=>b.kulisse&&!b.haus&&!b.brand&&b.kind!=='stall'&&b.door),NEU=[];
const ziehenEin=(N,LEUTE,nr0,ort,volk)=>LEUTE.forEach((e,i0)=>{const nr=nr0+i0,{X,Y}=N;const [id,name,short,g,beruf,wo,A,B,body,haar,mehr,wer,satz]=e,kind=g==='k'||g==='j',w=g==='w'||g==='k',wache=/wache/.test(beruf);
 let haus=null,bd=1e9;for(const b of HAEUSER){const d=Math.hypot(b.x-X-wo[0],b.y-Y-wo[1]);if(d<bd){bd=d;haus=b;}}
 const c=volk?F[haar]:H[haar],n={id,name,short,haus,nr,bw:wache?'wache':beruf==='nachtgang'?'nacht':beruf,hidden:1,abs:1,drin:1,child:kind?1:0,tx:haus.door.tx,ty:haus.y+haus.h,guard:wache?1:undefined,
  netz:N,look:{body,skin:HAUT[nr*5%HAUT.length],hair:c,dress:w&&!wache?1:0,fem:w?1:0,beard:mehr.includes('b')?c:null,hat:mehr.includes('h')?['#a08a52','#6a4a2e','#4f5340','#7a6238'][nr%4]:null,hood:mehr.includes('H')?body:null,cape:mehr.includes('c')?'#3a2434':null,helm:mehr.includes('W')?'#9aa0a6':null},
  persona:wer+(volk?'. Gehört zum Fellvolk und lebt in ':'. Lebt in ')+ort+'.',greet:[satz]};
 if(volk){const a=ARTEN[mehr],l=n.look;n.folk=1;l.ears=l.tail=a;l.fur=l.hair=F[haar];l.skin=a==='wolf'||a==='dog'?'#e0b890':'#f0d0b0';l.beard=l.hat=l.hood=l.cape=l.helm=null;G.fellHaar(l,FRISUR[id.slice(3)]);n.volk=wache?'wache':kind?'kind':beruf==='alt'?'alt':beruf==='haendler'?'markt':beruf==='flussmann'?'fluss':beruf==='jaeger'||beruf==='sammler'?'wald':'dorf';}
 if(kind&&!w)n.look.fem=0;n.vis=()=>!n.drin&&(nr%3>0||wache||G.settings.quality!=='low'); /* bei niedriger Grafik ein Drittel weniger */ n.x=n.hx=(n.tx+.5)*T;n.y=n.hy=(n.ty+.5)*T;n.fx=0;n.fy=1;n.wt=n.vx=n.vy=n.anim=0;n._house=haus;
 // Tagesplan mit eigener kleiner Verspätung, damit nicht alle zugleich losgehen
 const s=wache?0:(h2(nr,3,77)-.5)*.8;n.plan=PLAN[beruf].split('|').map((p,i)=>{const [h,o,act]=p.split(' '),t=((+h+s-6)*30+1440)%720;if(o==='drin')return{t,drin:1};
  const ort=o==='A'?A:o==='B'?B:o,st=[];for(let j=act==='bummel'?3:act==='spiel'||act==='acker'?4:1;j>0;j--){const q=platz(N,n,ort,act,i*9+j);if(q)st.push(q);}return st.length?{t,ort,act,st}:{t,drin:1};}).sort((a,b)=>a.t-b.t);
 NEU.push(n);G.NPCS.push(n);});
ziehenEin(STADTN,LEUTE,0,'Eichenhain',0);
if(G.WO){let nr=LEUTE.length;for(const [id,L,O,R] of [['fell',VOLK,FELL,122],['rotf',VOLK_R,ROTF,52],['wurz',VOLK_W,WURZ,52]]){const t=G.TOWNS.find(t=>t.id===id);let m=null;const p=O.platz||O.brunnen;
 for(let r=0;r<9&&!m;r++)for(let a=0;a<16&&!m;a++){const x=t.x+p[0]+Math.round(Math.cos(a*.3927)*r),y=t.y+p[1]+Math.round(Math.sin(a*.3927)*r);if(walk(x,y)&&G.waldArt(x,y)===2)m=[x,y];}if(!m)continue;
 const N=netzNeu(t.x,t.y,m[0],m[1],R,O,2);netzBau(N);ziehenEin(N,L,nr,t.name,1);nr+=L.length;}}
G.BEWOHNER=NEU;
// Nach Laden, neuem Spiel und Schlafen gleich dort stehen, wo sie um diese Zeit sein sollen
G.bwSetzen=()=>{for(const n of NEU){n._n0=null;n._e=null;if(G.P)G.routine(n,0,1e9);}};
for(const k of ['load','newGame']){const a=G[k];G[k]=function(...x){const r=a.apply(this,x);if(k==='newGame'||r)G.bwSetzen();return r;};}
G.stadtWeg=(a,b,c,d)=>weit(STADTN,a,b,c,d);
// ---- Tageslauf ----
const jetzt=(n,t)=>{let e=n.plan[n.plan.length-1];for(const p of n.plan){if(p.t<=t)e=p;else break;}return e;};
const {npcPath,stepPath}=G.ablauf;let wegBild=-1;
const hin=(n,q)=>{n.x=(q[0]+.5)*T;n.y=(q[1]+.5)*T;n.path=[];n.moving=false;};
function los(n,q){const a=Math.floor(n.x/T),b=Math.floor(n.y/T),nah=Math.max(Math.abs(a-q[0]),Math.abs(b-q[1]))<=50;let p=nah?npcPath(n,q[0],q[1]):null;
 if(!p){const N=n.netz;p=weit(N,a,b,q[0],q[1]);if((!p||p.some(f=>!walk(f[0],f[1])))&&G.time-N.netzT>20){N.netzT=G.time;netzBau(N);p=weit(N,a,b,q[0],q[1]);}} // etwas wurde gebaut oder gefällt: Netz neu
 n.path=p||[];return !!p;}
function ruhig(n,dt,e,dn){n.moving=false;const a=e.act;
 if(a==='acker'||a==='werk'||a==='spielt'){n.act=a==='acker'?'hoe':a==='werk'?'hammer':'play';n.actT=(n.actT||0)+dt;if(a==='acker'&&dn>=110){n.fx=0;n.fy=1;}
  if(n.actT>(a==='werk'?.9:a==='acker'?1.1:1.4)){n.actT=0;if(dn<300){if(a==='acker')for(let i=0;i<4;i++)G.parts.push({x:n.x+n.fx*14,y:n.y+n.fy*14+6,z:4,vx:Math.random()*80-40,vy:Math.random()*50-40,life:.4,c:'#6a4a2a'});else if(a==='spielt')G.parts.push({x:n.x,y:n.y-6,z:30,vx:Math.random()*40-20,vy:-40,life:.9,c:'#ffe9a0'});}}}
 else{n.act=null;if(a==='posten'&&dn>=110){n.fx=0;n.fy=1;}
  if(a==='rede'&&dn>=110){n._gt=(n._gt||0)-dt;if(n._gt<=0){n._gt=2.5+h2(n.nr,wegBild&255,5)*3;let g=null,gd=T*3;for(const o of G.nah('NPCS'))if(o!==n&&!o.moving&&!o.loc&&G.npcVisible(o)){const d=Math.hypot(o.x-n.x,o.y-n.y);if(d<gd){gd=d;g=o;}}if(g){n.fx=(g.x-n.x)/(gd||1);n.fy=(g.y-n.y)/(gd||1);}}}}}
const alt=G.routine;
G.routine=(n,dt,dn)=>{if(!n.bw)return alt(n,dt,dn);wegBild++;const e=jetzt(n,G.dayInfo().t),tuerF=[n.tx,n.ty];
 if(n._e!==e){n._e=e;n._i=0;n._da=0;n._bt=0;n.act=null;n.path=[];if(!e.drin&&n.drin){n.drin=0;hin(n,tuerF);}}
 const q=e.drin?tuerF:e.st[n._i%e.st.length];
 if(dn>=T*40&&(dn>1e8||G.room||Math.hypot((q[0]+.5)*T-G.P.x,(q[1]+.5)*T-G.P.y)>=T*44||n._n0==null)){n._n0=1;n.path=[];n.moving=false;n.act=null;n.drin=e.drin?1:0;hin(n,q);n._da=1;return true;} // weit weg: gleich an den Platz, aber wer in die Nähe des Helden will, kommt zu Fuß
 if(n.drin&&e.drin)return true;n.drin=0;
 if(G.ui&&G.ui.dlgNpc===n){n.moving=false;return true;}
 if(dn<70&&!n._da){if((n._hoe=(n._hoe||0)+dt)<2.5){n.moving=false;return true;}}else if(dn>=70)n._hoe=0; // bleibt höflich stehen, geht dann weiter
 if(!n._da){if(n.path&&n.path.length){stepPath(n,dt);return true;}
  const d=Math.hypot((q[0]+.5)*T-n.x,(q[1]+.5)*T-n.y);if(d<6){n._da=1;n._bt=0;if(e.drin)n.drin=1;return true;}
  if((n._wz=(n._wz||0)-dt)>0){n.moving=false;return true;}n._wz=.6;
  if(!los(n,q)&&dn>T*22)hin(n,q);return true;}
 // am Platz: arbeiten, stehen, reden oder nach einer Weile ein Stück weiter
 const daneben=Math.hypot((q[0]+.5)*T-n.x,(q[1]+.5)*T-n.y);if(n.path&&n.path.length){stepPath(n,dt);return true;}if(daneben>T*2.5&&dn>=70){n._da=0;return true;}
 ruhig(n,dt,e,dn);if(e.st&&e.st.length>1&&dn>=70){n._bt+=dt;if(n._bt>(e.act==='spiel'?2.5:e.act==='acker'?22:11)+h2(n.nr,n._i,9)*(e.act==='spiel'?3:9)){n._i++;n._da=0;n._bt=0;n.act=null;}}return true;};
// ---- Grüße im Vorbeigehen und Gemurmel ----
const GRUSSF={kind:['Ein Mensch!','Darf ich deinen Helm anfassen?','Du riechst nach Stadt!'],wache:['Ich habe dich gerochen.','Die Nase vergisst nichts.'],markt:['Frisch aus dem Wald!','Menschengeld geht auch.'],alt:['Hm. Ein Mensch.','Früher kam keiner von euch.']},GRUSSV=['Ein Mensch. Na gut.','Waldgruß.','Tritt leise auf.','Du bist nicht von hier, oder?'];
const REDENF=['Riechst du das auch?','Da war wieder eine Fährte.','Der Mensch guckt her.','Leise, der Wald hört mit.','Mein Schweif friert.','Sirka weiß Bescheid.','Es wird Regen geben.','Die Jungen schlafen endlich.'];
const GRUSS={kind:['Hallo!','Ein Ritter!','Fang mich!'],wache:['Alles ruhig hier.','Bürger.','Weitergehen, bitte.'],edel:['Seid gegrüßt.','Welch ein Tag.'],bettler:['Eine Münze, edler Herr?','Habt Erbarmen.'],haendler:['Frische Ware!','Schau ruhig, kostet nichts!','Beste Preise heute!'],acker:['Schwere Erde heute.'],werk:['Vorsicht, Späne!','Viel zu tun heute.']};
const REDEN=['Hast du das gehört?','Nein, wirklich?','Das glaubt mir keiner.','Teurer als letzte Woche!','Und dann sagt sie …','Morgen vielleicht.','Ach was!','Genau mein Reden.','Der schon wieder.','So ein Wetter.','Grüß deine Mutter.','Das wird schon.'];
let gz=0,rz=4;const sag=(n,t,c)=>G.floats.push({x:n.x,y:n.y-46,t:G.tierTx?G.tierTx(t):t,c,life:1.7});
const altU=G.update;G.update=function(dt){altU(dt);const P=G.P;if(!P||P.dead||G.room||P.bounty>0||G.ui&&G.ui.dlgNpc)return;gz-=dt;rz-=dt;if(gz>0&&rz>0)return;const t=G.dayInfo().t;
 if(gz<=0){gz=.5;for(const n of G.nah('NPCS')){if(!n.bw||n.drin||n._gr>G.time)continue;if(Math.abs(n.x-P.x)>90||Math.abs(n.y-P.y)>90)continue;const e=n._e||{},L=n.volk?GRUSSF[n.volk]&&h2(n.nr,G.time|0,3)<.7?GRUSSF[n.volk]:GRUSSV:GRUSS[n.bw]&&h2(n.nr,G.time|0,3)<.6?GRUSS[n.bw]:n._da&&GRUSS[e.act]||[t<120?'Guten Morgen!':t<360?'Guten Tag!':t<500?'Guten Abend!':'So spät noch wach?','Grüß dich!'];sag(n,L[Math.floor(h2(n.nr,G.time|0,8)*L.length)],'#f0e2c0');n._gr=G.time+90;gz=5;break;}}
 if(rz<=0){rz=1;const L=G.nah('NPCS').filter(n=>n.bw&&!n.drin&&n._da&&n._e&&n._e.act==='rede'&&Math.hypot(n.x-P.x,n.y-P.y)<T*9);if(L.length>1){const n=G.pick(L);sag(n,G.pick(n.volk?REDENF:REDEN),'#d8d2c4');rz=4+Math.random()*4;}}};
})();
