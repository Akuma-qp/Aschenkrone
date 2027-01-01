// Aschenkrone – eigene Gesprächstexte für jede Figur (läuft ohne Internet)
// Aufbau der Texte:
//   @id      Figur (bei doppelten ids: id@ort)
//   ? Frage  Satz, den der Spieler wählen kann, darunter mit "=" die möglichen Antworten
//   n        Neuigkeiten       w  Arbeit, Laden, Reich oder Wache
//   k        Antwort auf Freundlichkeit      f  dasselbe, wenn man befreundet ist
//   r        Antwort auf Frechheit
//   [a-b]    nach dem Buchstaben: Zeile gilt nur, wenn P.main zwischen a und b liegt
// BASIS gilt überall (Namen werden je Reich angepasst), SAHARIM und MORHAVEN ersetzen einzelne Figuren ganz.
(()=>{
const BASIS=`
@mara
? Was hast du gespürt, als du mich gefunden hast?
= Kälte. Und darunter etwas, das nicht aufgeben wollte. Mehr sage ich dazu nicht.
= Du hattest kein Wasser in der Lunge, obwohl du aus dem Fluss kamst. Ich habe lange darüber nachgedacht.
? Welches Kraut hilft gegen Wunden?
= Heilkraut, frisch gepflückt. Im Kessel wird ein Heiltrank daraus, roh schmeckt es nur scheußlich.
= Schafgarbe für die Haut, Heilkraut für alles darunter. Und Schlaf, aber das hört ja keiner von euch.
n Die Kinder husten wieder. Ich koche seit Tagen Thymian.
n Am Fluss blüht das Heilkraut. Wenn du vorbeikommst, nimm welches mit.
k Setz dich einen Moment. Du siehst aus, als hättest du seit Tagen nicht gesessen.
k Das tut gut zu hören. Meine Knie sind alt, aber mein Herz freut sich noch.
f Ich habe schon Tee aufgesetzt. Irgendwie wusste ich, dass du kommst.
r Ich habe dir Suppe eingeflößt, als du nicht mal schlucken konntest. Überleg dir deinen Ton.
r Hm. Das war die Müdigkeit, nehme ich an. Ich will es jedenfalls glauben.
@aldric
? Wie lebt es sich mit so viel Verantwortung?
= Man schläft wenig und lässt es niemanden merken. Das gehört zum Amt.
= Mein Vater sagte, eine Krone wiege nichts. Er hat gelogen.
? Was für ein Mensch ist Elara?
=[0-7] Sie hat mit neun Jahren mein Schlachtross gestohlen und ist bis zum Fluss geritten. Der Drache weiß nicht, wen er da hat.
=[0-7] Eigensinnig. Klug. Mein einziges Kind. Bring sie heim.
=[8-29] Kaum zurück, sitzt sie schon wieder im Rat und widerspricht mir. Ich habe nie etwas lieber gehört.
= Sie widerspricht mir vor dem ganzen Hof. Meistens hat sie recht.
n[0-7] Jeden Morgen frage ich die Turmwache nach dem Norden. Jeden Morgen ist es dieselbe Antwort.
n[8-29] Der Burghof ist wieder laut. Ich hatte vergessen, wie sehr mir das gefehlt hat.
n Die Bauern bitten um Aufschub bei der Steuer. Sie bekommen ihn.
w Die Mauern halten, die Speicher sind halb voll. Ich habe schon mit weniger gestanden.
w Ein Reich lebt von denen, die morgens aufstehen und den Ofen anheizen. Ich sorge nur dafür, dass sie es können.
k Freundliche Worte sind selten in diesem Saal. Ich nehme sie an.
f Du darfst ohne Anmeldung eintreten. Sag das nicht meinem Haushofmeister.
r Männer haben für weniger drei Tage im Turm gesessen. Sprich weiter, wenn du dich gefasst hast.
r Ich höre den Schmerz aus dir reden und will es dabei belassen. Einmal.
@elara
? Wie hast du es im Drachenhort ausgehalten?
= Ich habe gezählt. Atemzüge, Goldmünzen, Schuppen. Der Drache schläft unruhig, falls du dich fragst.
= Ich habe mit einem Kerzenhalter am Gitter gefeilt. Drei Wochen noch, dann wäre ich allein gegangen.
? Was willst du jetzt tun?
= Baden. Essen. Und dann lernen, wie man ein Schwert richtig hält.
= Meinem Vater erklären, dass ich nie wieder hinter einer Mauer sitze.
n Von hier oben sieht man das halbe Land. Schön, wenn man nicht gefangen ist.
k Du bist der erste Mensch seit Langem, der fragt, statt mich zu bestaunen.
f Dir würde ich mein bestes Pferd leihen. Und das verleihe ich nie.
r Ich habe einem Drachen widersprochen. Meinst du, da schreckst du mich?
@gunnar
? Woher hast du die Narben?
= Links ein Welpe, rechts ein Weib in Frosthafen. Rate, was mehr wehtat.
= Vom Zuhören. Mein Bruder rief 'Lauf', und ich blieb stehen.
? Erzähl mir von deinem Bruder.
= Er hieß Leif. Er lachte bei jedem Wetter. Mehr brauchst du nicht zu wissen.
= Er war der bessere Jäger. Das ist ja das Bittere daran.
n[0-6] Nachts sieht man Feuerschein im Nordosten. Er wird satt und faul. Gut so.
n[7-29] Der Himmel ist leer. Ich schaue trotzdem jeden Abend hoch.
n Der Met ist diese Woche dünner geworden. Das ist die schlimmste Nachricht, die ich habe.
k Hmpf. Setz dich. Aber red nicht so viel.
k Bist in Ordnung. Sag's nicht weiter.
f In Valhalla halte ich dir einen Platz frei. Oder du mir.
r Junge Welpen knurren auch. Dann werden sie älter oder nicht.
r Sag das noch mal, wenn mein Krug leer ist.
@hilda
? Welche Waffe soll ich nehmen?
= Kommt drauf an, wie nah du ran willst. Speer hält Abstand, Armbrust geht durch Rüstung, Langbogen trifft, bevor der andere dich sieht.
= Die, die du auch nach zehn Schlägen noch heben kannst. Alles andere ist Angeberei.
? Was hast du gegen Wölfe?
= Letzten Winter elf Schafe. ELF! Die hatten alle Namen!
= Frag nicht. Sonst rede ich bis morgen früh, und die Esse geht aus.
n Eisen ist wieder teurer geworden. Ich schmelze schon alte Hufeisen ein.
n Einer hat gestern sein Schwert als Bratspieß benutzt und wollte es umtauschen. Umtauschen!
w Hämmern von früh bis spät! Wer sein Leben an einer Klinge hängen hat, kauft keine schlechte.
w Laut und heiß, so wie es sein soll. Ich nehme nur Ausrüstung an, also komm mir nicht mit Rüben.
k Ha! Komm her, ich geb dir die Hand. Vorsicht, die ist rußig.
f Für dich lege ich die guten Rohlinge zurück. Die anderen kriegen den Rest.
r Ich schlage den ganzen Tag auf Dinge ein, die härter sind als du. Denk drüber nach.
r WAS? Der Hammer war so laut, ich hab bestimmt 'danke' verstanden. Oder?
@bernd
? Kennst du einen guten Witz?
= Was macht ein Brot, das zu spät kommt? Es krümelt sich rein! ... Den hab ich von meinem Vater.
= Treffen sich zwei Brötchen. Sagt das eine: Dich hab ich zum Fressen gern! Na? Na gut.
? Wie bekomme ich eine gute Weizenernte?
= Säe nah am Wasser. Trocken wird da nichts, das hab ich mit eigenem Geld gelernt.
= Wasser in der Nähe, Geduld im Herzen. Und halt die Krähen fern, die lachen dich aus.
n Der Müller sagt, das Mehl wird knapp. Der Müller sagt das aber jedes Jahr.
n Jemand klaut meine Brezeln von der Fensterbank. Ich verdächtige eine Achtjährige.
w Der Teig geht, die Geschäfte auch! Verstehst du? Gehen? Ach, egal.
w Seit vier Uhr auf den Beinen. Bring mir Weizen, dann back ich dir was Feines.
k Oh! Jetzt werde ich rot wie ein Ofen. Hier, riech mal, frisches Brot!
f Mein liebster Gast! Die Kruste vom ersten Laib gehört immer dir.
r Na, na. Hungrig, was? Ich werde auch grantig, wenn ich hungrig bin.
r Das war so trocken wie mein Brot von letzter Woche.
@otto
? Wie war das mit dem Goblin, den du fast gefangen hast?
= So groß war der! Na gut, so groß. Ich hatte ihn schon am Ohr, da hat er gebissen.
= Er ist in den Busch, ich hinterher, und dann war da ein Bach. Den Rest erzähle ich nur mit Bier.
? Hast du nie Angst am Tor?
= Angst? Ich? Das ist nur der Wind, der meine Rüstung klappern lässt.
= Doch. Aber ich stehe trotzdem hier. Das zählt, sagt meine Mutter.
n Letzte Nacht hat etwas am Tor gekratzt. Es war eine Katze. Glaube ich.
n Man hat Goblins am Waldrand gesehen. Drei Stück! Oder einen, der dreimal gelaufen ist.
w Kein Ärger. Und wenn doch, dann rufe ich ganz laut. Das kann ich gut.
w Nur ein Betrunkener, der das Tor umarmt hat. Ich habe ihn heimgebracht.
k Danke. Die meisten laufen hier einfach vorbei.
f Wenn du da bist, stehe ich gleich gerader. Merkst du es?
r Das ... das melde ich! Vielleicht. Wenn es dir recht ist.
r Ich habe einen Helm auf, ich habe nichts gehört.
@greta
? Woher kommst du eigentlich?
= Geboren auf einem Wagen, irgendwo zwischen zwei Zollhäusern. Wir haben beide nicht bezahlt.
= Von überall, wo man mich noch reinlässt. Die Liste ist kürzer geworden.
? Hast du einen Rat fürs Handeln?
= Nie zuerst eine Zahl nennen. Siehst du, jetzt hast du schon etwas umsonst bekommen.
= Verkauf Beute dort, wo man sie braucht. Und schau traurig, wenn du unterschreibst.
n In der Wüste zahlen sie für einen Krug Wasser, was hier ein Schwein kostet.
n Auf der Straße hört man, die Räuber haben neue Stiefel. Alle dieselben. Merkwürdig, oder?
w Könnte schlechter sein, aber sag das nicht zu laut, sonst fragt der Steuereintreiber.
w Tränke gehen gut. Immer ein schlechtes Zeichen für die Leute, ein gutes für mich.
k Schmeicheln macht nichts billiger. Aber mach ruhig weiter.
f Für dich feilsche ich nur halb so hart. Das ist fast ein Heiratsantrag.
r Schlechte Laune führe ich nicht im Sortiment. Du offenbar schon.
r Für den Satz schlage ich in Gedanken zehn Gold auf.
@konrad
? Was erzählt man sich am Hof?
= Der Koch und die Wäscherin reden nicht mehr miteinander. Seitdem ist die Suppe versalzen und mein Hemd auch.
= Der Schreiber trägt neuerdings Parfüm. Wir haben eine Wette laufen, für wen.
? Warum bist du Wache geworden?
= Mein Vater war einer. Ich dachte, es gäbe mehr Schwertkampf und weniger Herumstehen.
= Wegen des Helms. Ehrlich. Mit vierzehn fand ich den Helm großartig.
n Der Haushofmeister hat gestern Kerzen gezählt. Zweimal. Irgendwer bekommt Ärger.
n Heute Früh ein Bote, ganz staubig. Niemand sagt mir, was drinstand. NIEMAND.
w Ich habe heute siebenundvierzig Tauben gezählt. Das ist die Lage.
w Ein Streit um einen Handkarren. Höhepunkt der Woche.
k Bleib noch ein bisschen! Sonst rede ich wieder mit der Hellebarde.
f Na endlich! Ich habe seit gestern drei Gerüchte für dich aufgehoben.
r Oh, das erzähle ich nachher weiter. Mit Ausschmückungen.
r Weißt du, ich steh hier acht Stunden. Das war trotzdem der Tiefpunkt.
@lukas
? Singst du mir etwas vor?
= ♪ Es ritt ein Held bei Mondenschein, der Gaul war groß, der Mut war ... ♪ Klein passt. Ich arbeite daran.
= ♪ Zehn Riesen schlug er vor dem Mahl, und elf danach, je nach Zahl! ♪ Es müssen ja nicht genau elf gewesen sein.
? Kommt in deinem Lied auch die Wahrheit vor?
= In der dritten Strophe. Da holen sich alle etwas zu trinken.
= Wahrheit reimt sich so schlecht. Heldenmut dagegen auf fast alles.
n In der Taverne haben sie gestern mitgesungen! Einer sogar den richtigen Text.
n Ein Barde aus dem Norden behauptet, er könne lauter als ich. Lauter! Als wäre das eine Kunst.
k Ach, sag das noch mal, aber mit Blick zum Publikum.
f Du bekommst eine eigene Strophe. Was sage ich, einen ganzen Liederabend!
r Kritik! Von jemandem, der mit dem Schwert den Takt schlägt!
r Das kommt ins nächste Lied. Als komische Figur.
@anselm
? Was steht in deinen Schriften über Valhalla?
= Dass die Halle fünfhundertvierzig Tore hat. Und dass keines davon von innen verriegelt ist. Das fand ich immer tröstlich.
= Die Walküren wählen die Gefallenen, heißt es. Vom Zurückschicken steht dort nichts. Vielleicht muss ich eine Seite ergänzen.
? Gibt es Einhörner wirklich?
= Bruder Theobald hat eines gesehen und danach nie wieder geflucht. Für mich ist das Beweis genug.
= Am Rand der Wiesen, sehr selten. Geh leise und lass das Schwert stecken.
n Eine Maus hat das Kapitel über Greife angefressen. Nun wissen wir über Greife noch weniger.
n Es kommen mehr Leute zum Beten als früher. Ich freue mich und sorge mich zugleich.
k Friede auch dir. Du trägst schwer, das sieht man, und bist doch freundlich.
f Ich habe heute früh eine Kerze für dich angezündet. Sie brennt noch.
r Ich habe Zeit und Geduld. Beides reicht länger als dein Zorn.
r Möge der Tag dir noch etwas Besseres auf die Zunge legen.
@mia
? Wie wird man denn Ritterin?
= Man braucht ein Schwert, ein Pferd und einen Schlachtruf. Den Schlachtruf hab ich schon! UAAAH!
= Ich übe jeden Tag mit dem Besen. Der Besen hat schon verloren!
? Hast du schon mal ein Einhorn gesehen?
= Fast! Es war dann eine Ziege. Aber eine sehr weiße!
= Nein, aber ich hab immer eine Karotte in der Tasche. Falls eins kommt.
n Bäcker Bernd hat gesagt, ich klau Brezeln. Stimmt gar nicht! Nur eine. Oder vier.
n Oma Hedwig ist eingeschlafen, mitten im Satz. Ich weiß jetzt nicht, ob der Drache gewonnen hat!
w Belagerung! Du bist zu spät, die Burg ist schon kaputt.
w Ich bin ein Ritter und der Baum da ist der Drache. Er ist sehr still, aber gefährlich.
k Willst du mein Knappe sein? Ritterinnen brauchen einen Knappen!
f Du bist mein allerbester Freund! Nach dem Besen.
r Das sag ich Mama! Und dem Besen!
r Echte Ritter reden aber nicht so. Steht in den Regeln.
@jorg
? Was macht die Ernte?
= Zu nass, zu trocken, zu viele Wölfe. Such dir was aus.
= Wächst nur, wo Wasser in der Nähe ist. Hab ich dreimal erklärt, aber auf mich hört ja keiner.
? Ärgert dich eigentlich alles?
= Nein. Regen im Mai ist in Ordnung.
= Meine Frau hat das auch immer gefragt. Hat dann gelacht. War eine gute Frau.
n Die Steuer steigt, das Dach leckt, und die Kuh schaut mich komisch an.
n Der Nachbar hat meinen Spaten zurückgebracht. Nach zwei Jahren. Mit Stiel, immerhin.
k Hrm. Hast du Hunger? Es ist noch Eintopf da. Schau nicht so.
f Dich hab ich ganz gern hier. Erzähl das bloß nicht herum.
r Endlich mal einer, der so redet wie mein Rücken sich anfühlt.
r Pah. Ich schimpfe hier, verstanden?
@hedwig
? Erzähl mir vom Drachenangriff vor sechzig Jahren.
= Der Himmel war rot wie Pflaumenmus. Mein Vater warf uns alle in den Brunnen. Kalt war das! Aber hier bin ich.
= Alle rannten, nur der Pfarrer nicht. Der hat das Schwein gerettet. Davon haben wir den Winter überlebt.
? Was ist das Geheimnis deines Alters?
= Einen Alten? Nein, der ist schon lange tot, Kindchen. Schnarchte wie ein Bär.
= Jeden Tag ein Apfel und nie mit dem Nachbarn streiten. Na gut, der Apfel stimmt.
n Die Schwalben fliegen tief. Oder ich sitze höher, das kann auch sein.
n Der Lukas hat gesungen. Schön laut! Endlich versteht man mal was.
k Bist du ein liebes Kind. Zu dünn, aber lieb. Hast du auch Socken an?
f Dich hab ich ins Herz geschlossen, gleich neben die Katze.
r Rüben? Ja, Rüben hab ich noch. Was schaust du denn so böse?
r Schlecht hören hat seine Vorteile, mein Kind. Aber die Augen sind noch gut.
@ragna
? Wie wird man Jarl?
= Man steht noch, wenn die anderen liegen. Danach fängt die Arbeit an.
= Mein Bruder wollte es auch. Jetzt fischt er. Glücklicher ist er, der Hund.
n Die Draugr stehen wieder am Eis. Sie frieren nicht, das ist das Ungerechte an ihnen.
n Ein Langschiff ist überfällig. Wir zünden jede Nacht das Feuer am Kai an.
w Der Winter klopft an und wir klopfen zurück. So steht es.
w Hier oben zählt, wer hackt, wer rudert, wer kämpft. Frosthafen hat von allen genug. Knapp.
k Skål. Ein offenes Wort wärmt besser als Pelz.
f An meiner Tafel sitzt du rechts. Links zieht es.
r Ha! Mut hast du. Verstand kommt vielleicht nach.
r Sag das draußen auf dem Eis noch mal, wenn deine Lippen dann noch gehen.
@sven
? Hast du wirklich Frostriesen gesehen?
= Einen! Ich hielt ihn für einen Berg und habe mein Pferd an seinem Zeh angebunden.
= Aus der Ferne. Aus der sehr weiten Ferne. Ich bin dick, nicht dumm.
n Die Pinguine haben einen neuen Anführer. Doch, doch, man erkennt es am Gang!
n Pelze sind gefragt wie nie. Sogar die Schafe schauen neidisch.
w Prächtig! Je kälter der Wind, desto wärmer mein Beutel!
w Große Heiltränke gehen weg wie warmes Brot. Warmes Brot hätte ich auch gern.
k Komm an meinen Bauch, Freund, der hält den Wind ab!
f Dir erzähle ich die Riesengeschichte noch mal. Diesmal mit zwei Riesen!
r Ho! Dir ist wohl die Nase abgefroren und die Manieren gleich mit.
@ylva
? Wovon handelt dein neues Lied?
= Von einem Wolf, der die Sonne jagt und nicht weiß, was er täte, wenn er sie hätte.
= Von dir vielleicht. Der Schluss fehlt noch, den musst du liefern.
? Glaubst du an das Schicksal?
= Die Nornen spinnen den Faden. Aber wohin du läufst, während er an dir hängt, das bleibt deine Sache.
= An manchen Tagen. An den anderen trinke ich Met.
n Die Nordlichter waren gestern grün. Meine Großmutter hätte die Kinder ins Haus gerufen.
n Ein Rabe saß drei Tage auf meinem Dach. Am vierten waren es zwei.
k Deine Stimme hat einen warmen Ton. Ich merke ihn mir.
f Wenn ich deinen Namen singe, werden sogar die Hunde still.
r Auch der Sturm brüllt. Danach ist er vergessen.
@brann
? Wen flickst du hier zusammen?
= Jungs, die dachten, Lava sei bestimmt nicht so heiß. Und Mädchen, die es besser wussten und sie rausgezogen haben.
= Alle, die noch atmen. Bei den anderen halte ich nur die Hand.
? Was ist hier draußen am gefährlichsten?
= Die Welpen. Alle schauen nach dem großen Drachen, und dann beißt der kleine.
= Der Phönix. Wenn der Himmel heller wird und es nicht Morgen ist, lauf.
n Die Lavaschleime kriechen näher an den Zaun. Wir haben schon zwei Pfosten ersetzt.
n Der Rekrutin Ilse musste ich die Augenbrauen neu malen. Frag sie nicht danach.
w Verbände knapp, Tränke knapp, Geduld aus. Aber wir halten die Glutwacht.
k Freundlich und unverletzt. So einen Besuch habe ich selten.
f Komm ganz zurück, hörst du? In einem Stück. Das ist ein Befehl.
r Ich nähe auch Leute, die ich nicht leiden kann. Nur mit weniger Betäubung.
@aldwin
? Hörst du das Moor wirklich reden?
= Es redet nicht. Es atmet. Reden wäre mir lieber.
= Nachts sagt es Namen. Letzte Woche war meiner dabei.
n Zwei Laternen am Nordsteg sind erloschen. Es war windstill.
n Die Irrlichter standen gestern in einer Reihe. In einer geraden Reihe.
w Moorbruck steht auf Pfählen, und ich zähle sie jede Nacht. Noch stimmt die Zahl.
w Wir verlieren weniger Leute als letztes Jahr. Leise freuen, bitte.
k Du meinst es ehrlich. Das hört man, wenn man so lange lauscht wie ich.
f Seit du ab und zu kommst, schlafe ich. Eine Stunde. Manchmal zwei.
r Leiser. Wenn es deine Wut hört, will es mehr davon.
@wendla
? Was murmelst du da?
= Krötenbein und Mondenlicht, wer hier fragt, der weiß es nicht. Hihi.
= Einen Spruch gegen Neugier. Wirkt bei dir wohl nicht.
? Bringst du mir einen Moorspruch bei?
= Moor, Moor, lass mich gehn, hab dein tiefes Loch gesehn. Dreimal sagen. Und trotzdem auf den Weg achten.
= Der beste geht so: Bleib auf dem Steg, du Dummkopf. Hat noch jedem geholfen, der ihn befolgt hat.
n Die Unken rufen im falschen Takt. Das gibt Regen oder Besuch.
n Mein Kessel ist übergekocht. Jetzt wachsen Blumen aus der Bank.
k Hihi. Schmeichelst einer alten Kröte. Behalt das bei.
f Dir spucke ich dreimal über die Schulter. Das ist ein Geschenk!
r Pass auf, sonst quakst du morgen. War nur Spaß. Meistens ist es nur Spaß.
@liv
? Was macht einen guten Jäger aus?
= Warten können. Die meisten schießen, weil ihnen langweilig ist.
= Er kommt heim. Der Rest ist Prahlerei, geh damit zu Finn.
? Wo bekomme ich eine Axt?
= Bei mir. Aber du schlägst nur, was du brauchst, und du setzt nach. Sonst hole ich sie mir wieder.
= Hier in Waldheim. Und sieh vorher nach, ob ein Nest im Baum ist.
n Die Spinnen haben einen Hirsch ins Netz geholt. Einen ausgewachsenen.
n Seit gestern schweigen die Eichelhäher. Jemand ist im Wald, der nicht hingehört.
w Die Palisade steht, die Spinnen rücken vor. Wir auch.
w Der Wald gibt, wenn man fragt. Schwierig sind die, die nicht fragen.
k Sieh an, Manieren. Der Wald macht wohl doch bessere Leute.
f Deine Schritte erkenne ich inzwischen. Du trittst links zu fest auf.
r Du bist laut, und das in jeder Hinsicht.
r Ich habe Keiler getroffen, die freundlicher grunzen.
@finn
? Sind deine Bögen wirklich so gut?
= Gut? Ich habe von hier einen Apfel vom Ast geschossen. In Moorbruck!
= Frag die Hirsche. Ach nein, geht ja nicht mehr.
? Worauf kommt es bei einem Bogen an?
= Eibe aus dem Schatten, zwei Jahre getrocknet. Wer sagt, eins reicht, verkauft dir Brennholz.
= Auf die Sehne. Und auf den, der ihn gebaut hat. Also auf mich.
n Liv hat gestern einen Schuss von mir gelobt! Sie sagte: 'Nicht schlecht.' Wörtlich!
n Ein Zentaur wollte einen Bogen kaufen. Glaube ich. Er hat jedenfalls geschossen und nicht getroffen.
k Du hast Geschmack! Das habe ich gleich an deiner Haltung gesehen.
f Den nächsten Bogen baue ich mit deinem Namen im Griff.
r Neid. Kenne ich. Kommt von zu kurzen Bögen.
@samira
? Wie überlebt eine Stadt mitten in der Wüste?
= Wie eine Dattelpalme: die Füße im Wasser, den Kopf im Feuer und niemals klagen.
= Mit Brunnen, Schatten und einer Fürstin, die selten schläft.
? Was bedeutet dir das Grab deiner Ahnen?
= Es ist eine offene Tür, die niemand mehr schließen kann. Jede Nacht spüre ich den Zug.
= Meine Ahnen schliefen dort tausend Jahre. Jetzt wandern sie, und ich schäme mich für jeden, der ihnen begegnet.
n Eine Karawane kam ohne Kamele an. Die Männer lachten, bis man ihnen Wasser gab.
n Der Wind hat eine Mauer freigelegt, die in keinem unserer Bücher steht.
w Sandfeste glänzt am Tag und friert in der Nacht. Wie ein gutes Schwert.
w Solange der Basar streitet, ist die Stadt gesund.
k Deine Worte sind Schatten am Mittag. Bleib darin eine Weile bei mir stehen.
f Für dich ist an meinem Brunnen immer der erste Becher.
r Der Skorpion hebt auch den Schwanz, bevor man ihn zertritt.
@hakim
? Was macht dein Wasser so besonders?
= Es ist nass, mein Freund! In der Wüste ist das eine Seltenheit!
= Aus dem dritten Brunnen links, bei Vollmond geschöpft. Von meinem Vetter. Meistens ist er wach dabei.
? Was hältst du von Leyla?
= Leyla? Ihr Zimt ist Sägemehl! Köstliches Sägemehl, aber sag ihr das nicht!
= Wir streiten seit zwanzig Jahren. Wenn sie krank ist, langweile ich mich zu Tode.
n Man sagt, die Mumien stehlen Töpfe! Ich sage: Endlich Kundschaft für Tarik!
n Ein Kamel hat meinen Teppich gefressen. Den teuren! Das Kamel ist jetzt auch teuer.
k Ah, Honig auf meine Ohren! Setz dich, trink, kauf, in dieser Reihenfolge!
f Für dich mache ich einen Preis, da weint meine Frau. Vor Wut, aber sie weint!
r Bei meinem Barte! So redet man mit Kamelen, und die spucken dann!
@durin
? Wie war es früher in der Binge?
= Laut. Hundert Hämmer, und mein Vater hörte heraus, welcher schief schlug. Meistens meiner.
= Warm. Ihr da oben wisst gar nicht, wie kalt der Himmel ist.
? Bist du wirklich der Letzte deines Clans?
= Der Letzte, der noch schmiedet. Was da unten herumläuft, trägt nur noch unsere Gesichter.
= Ja. Darum gebe ich mir bei jedem Schlag Mühe. Es schaut ja sonst keiner mehr zu.
n Der Berg hat heute Nacht gebrummt. Er träumt schlecht, seit die Golems drin hausen.
n Ein Händler wollte mir Menschenstahl verkaufen. Ich habe ihn höflich ausgelacht.
w Ein Clan aus einem Zwerg. Der Rat tagt schnell und streitet trotzdem.
w Die Esse brennt. Solange sie brennt, gibt es uns noch.
k Hrmpf. Für einen Langbein ganz ordentlich.
f Ich habe deinen Namen in den Amboss geritzt. Unten, wo ihn keiner sieht.
r Mein Bart ist älter als deine ganze Familie. Benimm dich vor ihm.
@berta
? Wie war dein Mann?
= Still. Er hat mir jeden Morgen den Stuhl an die Sonne gestellt. Jetzt stelle ich ihn selbst hin.
= Er konnte nicht tanzen und hat es trotzdem jedes Erntefest versucht. Meine armen Füße.
? Wie kommst du zurecht?
= Man steht auf, macht Feuer, füttert die Hühner. Irgendwann ist Abend, und man hat es geschafft.
= Besser als letztes Jahr. Die Nachbarn klopfen, das hilft.
n Meine Hühner legen wieder. Kleine Eier, aber sie legen.
n Jemand hat mir Holz vor die Tür gelegt und will nicht sagen, wer es war. Jorg wurde ganz rot.
k Ach. Danke. Das hat heute noch niemand gefragt.
f Du hast mich zum Lachen gebracht letztens. Ich dachte, das hätte ich verlernt.
r Ich habe Schlimmeres überstanden als ein hässliches Wort.
@eirik
? Warum heißt dein Schaf Odin?
= Fehlt ein Auge.
= Frag nicht, hab ich gesagt. Es ist klüger als ich, das ist alles.
n Frostriese auf dem Rübenfeld. Schon wieder. Hat sich nicht entschuldigt.
n Die Gerste steht. Noch.
k Hm. Danke.
f Du kannst dich zu mir setzen. Reden musst du nicht.
r Das Schaf mag dich jetzt nicht mehr.
@sigrun
? Wie feilscht man mit dir?
= Laut und kurz. Wer jammert, zahlt mehr.
= Leg die Münze hin und schau mir in die Augen. Dann sehen wir, wer blinzelt.
n Die Fischer bringen mehr Netze zum Flicken als Fische. Kein gutes Zeichen.
n Einer wollte mit einem Walzahn zahlen. Ich hab ihm zwei Fische rausgegeben.
w Die Münzen klingen, also lebe ich noch. Zeig, was du im Beutel hast.
w Gut genug, dass ich mir morgens aussuche, wen ich anbrülle.
k Nett von dir. Der Preis bleibt.
f Bei dir wiege ich mit dem Daumen neben der Waage. Merk dir das.
r Frechheit kostet extra. Ich schreibe es an.
@olaf
? Was lebt da unter dem Eis?
= Eine Schlange, lang wie die Hauptstraße! Sie hat mir zugeblinzelt. Mit dem zweiten Augenlid!
= Ich hatte sie an der Angel. Drei Stunden! Dann wollte sie nach Hause, und ich auch.
n Mein Eisloch war heute früh größer als gestern Abend. Viel größer.
n Drei Heringe. Und einer davon hat gelacht.
k Endlich jemand mit Zeit! Rück näher, das Eis trägt. Meistens.
f Dir zeige ich mein geheimes Loch. Also, das im Eis.
r Du verscheuchst die Schlange. Na ja, vielleicht besser für dich.
@freya
? Wohin würdest du segeln?
= Dorthin, wo man die Wäsche draußen trocknet, ohne dass sie bricht.
= In den Süden, wo die Bäume angeblich Früchte tragen, die nach Sonne schmecken. Hast du mal eine gegessen?
n Ich webe heimlich ein Segel. Sag Eirik nicht, wofür die Wolle ist.
n Der Hafen war heute eisfrei. Eine ganze Stunde lang hab ich geschaut.
k Erzähl mir von unterwegs! Alles! Auch das Langweilige!
f Wenn ich fahre, ist am Ruder ein Platz für dich.
r Schade. Leute, die so weit herumkommen, sollten freundlicher sein.
@knut
? Wie viele Bäume schaffst du am Tag?
= Zehn nüchtern, zwölf mit Met. Fünfzehn, wenn einer sagt, das geht nicht!
= Ich zähle nicht. Ich höre auf, wenn der Bart eingefroren ist!
n Wettsaufen am Freitag! Letztes Mal hat der Stuhl gewonnen.
n Der Bär mit den roten Augen war wieder da. Hat meinen Holzstoß umgeworfen. Meinen schönen Holzstoß!
k HA! Du bist richtig! Komm, einen Krug!
f Bruder! Schwester! Egal! Für dich fälle ich einen Wald!
r Hahaha! Noch einen! Der war gut!
@rurik
? Was gibt es heute zu essen?
= Aschenroggenbrei. Gestern Aschenroggensuppe. Morgen lass ich mir was einfallen: Aschenroggenbrot.
= Eintopf. Frag nicht, was drin ist, dann schmeckt er besser.
n Jemand hat nachts vom Brei genommen. Freiwillig! Das macht mir Sorgen.
n Das Feuer brennt hier von allein. Einziger Vorteil an diesem Ort.
k Setz dich, iss. Wer nett ist, kriegt die Kelle von unten, wo das Fleisch liegt.
f Ich habe ein Ei versteckt. Ein echtes Ei. Für dich.
r Wer meckert, spült. So ist die Regel.
@hanne
? Wie kommt man als Händlerin an so einen Ort?
= Zwei Dinge: Konkurrenz gibt es keine, und niemand fragt nach dem Preis, wenn der Boden brennt.
= Mein Verlobter war hier stationiert. Er ist weg, der Stand ist noch da.
n Ein Soldat wollte Eis kaufen. Ich habe ihm warmes Wasser verkauft und viel Hoffnung.
n Der Nachschubwagen ist angekokelt eingetroffen. Kokelrabatt gibt es trotzdem nicht.
w Pfeile und Tränke raus, Schuppen und Zähne rein. Solange es brennt, brummt es.
k Vorsicht, sonst gebe ich dir noch Rabatt und bereue es bis Winter.
f Du bist mein Lieblingskunde. Die anderen haben nämlich alle Schulden.
r Schätzchen, hier draußen spuckt sogar der Boden Feuer. Du bist höchstens lauwarm.
@dieter
? Was machst du, wenn du heimkommst?
= Schlafen. Dann auf eine Wiese legen. Eine grüne. Und dann noch mal schlafen.
= Meine Tochter war so klein, als ich ging. Sie kann jetzt schreiben. Hier, das ist ihr Brief.
n Die Ablösung verspätet sich. Hab ich mich verzählt? Ich verzähle mich nie.
n Der Berg hat dreimal gegrollt. Bei viermal packen wir.
w Ruhig. Ich sag das ganz leise, damit der Berg es nicht hört.
w Zwei Welpen am Zaun, sind wieder abgezogen. Ein guter Tag.
k Danke. Das nehme ich mit in die Nachtwache.
f Wenn meine Zeit um ist, besuchst du uns. Meine Frau macht Pflaumenkuchen.
r Weißt du, dafür bin ich zu müde.
@ilse
? Wie läuft dein Training?
= Hundert Hiebe jeden Morgen! Na ja, gestern neunundneunzig. Da kam ein Funke geflogen.
= Ich habe eine Vogelscheuche besiegt! Zweimal! Sie heißt jetzt Drache.
n Ich darf nächste Woche mit auf Streife! Wahrscheinlich! Wenn Brann gute Laune hat!
n Dieter sagt, ich soll leiser sein. Aber wie soll ich denn leise begeistert sein?
w Alles unter Kontrolle! Ich habe jeden Felsen zweimal angeschaut!
w Leider kein einziger Drachenwelpe heute. Also zum Glück. Leider zum Glück!
k Wirklich? Das sagst du nicht nur so? Ich merk mir das für schlechte Tage!
f Wenn ich mal groß bin, also befördert, dann werde ich wie du!
r Das ... das härtet ab! Genau! Danke für die Übung!
@gerd
? Was fehlt denn alles im Bestand?
= Drei Schwerter, elf Nägel und ein linker Stiefel. Wer stiehlt EINEN Stiefel?
= Der Löffel vom Feldkoch. Er behauptet, er sei geschmolzen. Ich brauche das schriftlich.
n Ich habe die Liste der Listen fertig. Jetzt fehlt nur noch das Verzeichnis dazu.
n Der linke Stiefel ist aufgetaucht. Jetzt fehlt der rechte.
w Zwei Wachen, vier Speere, null Vorfälle. Alles eingetragen, mit Uhrzeit.
k Eine Freundlichkeit. Moment. Die trage ich ein. So. Erledigt.
f Für dich habe ich eine eigene Spalte angelegt. Das tue ich nicht für jeden.
r Beleidigung, eine. Unterschreib bitte hier.
@hinnerk
? Woran erkenne ich ein Moorloch?
= Sieht aus wie der schönste Platz zum Hinsetzen. Setz dich nicht.
= Helles Moos, kein Vogel weit und breit. Wirf einen Stein. Kommt kein Geräusch, geh woanders lang.
n Schon wieder zwei Rüben weg. Und Fußspuren, aber nur hin, nicht zurück.
n Der Torf ist dieses Jahr gut. Brennt wie Sünde, riecht auch so.
k Jo. Bist ein Ordentlicher. Willst du eine Rübe?
f Dir zeig ich den trockenen Pfad. Den kennt nicht mal der Vogt.
r Dahinten ist das helle Moos. Kannst dich ja mal draufstellen.
@gesa
? Wie frisch ist der Fisch wirklich?
= So frisch, dass er dich gerade beleidigt hat! Hörst du nicht?
= Von heute Morgen! Welcher Morgen, das ist eine Frage unter Freunden!
n Jan hat einen Aal gefangen, der war länger als sein Floß! Sagt Jan. Jan lügt nicht, der redet ja kaum.
n Der Vogt hat gelächelt! Gestern! Oder er hatte was am Zahn.
w Wie geschmiert! Kommt vom Aal!
w Wenn der Wind richtig steht, riechen sie mich bis Eichenhain. Beste Werbung!
k Na, du süßer Hering! Dafür gibt's einen Schwanz extra!
f Dich würd ich nicht mal gegen einen Stör tauschen!
r Oho! Kräftige Brise heute! Kommt die von dir oder vom Bückling?
@jan
? Warum soll man kein Brot ins Wasser werfen?
= Mein Onkel hat es getan. Am nächsten Morgen lag das Brot wieder auf dem Steg. Trocken.
= Weil dann einer fragt, ob es noch mehr gibt.
n Der dritte Kanal ist zu. Baumstamm quer. Ich habe keinen Baum fallen hören.
n Heute keine Frösche. Ich fahr heute nicht.
k Klopf auf Holz, dann bleibt's dabei. Danke dir.
f Auf meinem Floß ist Platz für zwei. Nur nicht pfeifen.
r Sowas sagt man nicht über Wasser. Nimm's zurück, schnell.
@lotte
? Wie geht es Herrn Quak?
= Er hat jetzt eine Frau! Sie heißt auch Herr Quak.
= Er ist beleidigt, weil ich Froschkönig gesagt hab. Er will Kaiser sein.
n Ich hab eine Kröte gefunden, die ist SO dick! Mama hat geschrien!
n Da war ein Licht im Moor, das hat gewunken. Ich hab nicht zurückgewunken. Fast nicht.
w Froschrennen! Der Grüne führt! Der andere Grüne ist eingeschlafen.
w Verstecken mit Herrn Quak. Er gewinnt immer.
k Du darfst ihn mal halten! Aber nicht drücken, sonst macht er Pipi!
f Ich nenn den nächsten Frosch nach dir!
r Herr Quak findet dich doof.
@wiebke
? Ist Torfstechen schwere Arbeit?
= Nö. Nur nass, kalt, dreckig und für den Rücken der Tod. Sonst ganz nett.
= Stell dir vor, du gräbst ein Loch, und das Loch will dich behalten.
n Hab einen Stiefel ausgegraben. War noch wer drin. Hab ihn wieder zugedeckt.
n Nebel. Falls du es noch nicht gesehen hast. Konntest du ja nicht.
k Komm mir nicht so. Nachher muss ich noch lächeln.
f Du kriegst meinen zweitbesten Spaten. Heul jetzt nicht.
r Ha! Endlich redet hier mal einer normal.
@marlene
? Was erzählen dir deine Bienen?
= Heute, dass du nach Pferd riechst. Sie meinen das nicht böse.
= Dass der Sommer kurz wird. Sie irren sich selten, sie haben ja sonst nichts zu tun.
n Der Kürbis hinterm Haus ist schon größer als der Hund. Der Hund hat Angst.
n Ein ganzes Volk ist ausgeflogen und wiedergekommen. Nach Osten wollten sie nicht.
k Siehst du, sie summen gleich ruhiger. Bleib ruhig noch.
f Der Lindenhonig ist für dich zurückgestellt. Ganz hinten, damit Bodo ihn nicht findet.
r Schsch. Nicht so laut, sonst stechen sie. Ich sag ihnen nicht, dass sie es lassen sollen.
@ansgar
? Woran erkennst du ein gutes Fell?
= Gegen den Strich pusten. Siehst du Haut, lass es liegen. Siehst du Wolle, nenn mir deinen Preis.
= Am Geruch. Krankes Fell riecht nach kalter Asche. Das fasse ich nicht an.
n Fuchs steht hoch im Kurs. Die Füchse wissen es wohl, man sieht keinen.
n Ein Händler aus Frosthafen kauft alles auf. Muss ein harter Winter kommen.
w Der Herbst war mager, der Winter wird teuer. Gut, wenn man Felle hat.
w Bring mir Ware ohne Löcher, dann werden wir beide glücklich.
k Ein gutes Wort und trockene Füße, mehr brauch ich nicht. Na ja, und Felle.
f Bei dir schaue ich gar nicht mehr nach Löchern. Nur noch kurz.
r Zieh lieber weiter, bevor ich dir das Fell bewerte.
@bodo
? Woher weißt du, dass ein Baum krank ist?
= Ich klopfe an. Gesunde klingen wie eine Tür, kranke wie ein leeres Fass.
= Der Specht zeigt es mir. Wir arbeiten zusammen, er bekommt die Käfer.
n Eine Eule hat in meinem Handschuh genistet. Jetzt arbeite ich mit einem.
n Die alte Eiche am Bach treibt wieder aus. Hab mich gefreut wie ein Kind.
k Oh. Das ist lieb. Warte, ich trag dir was. Hast du was zum Tragen?
f Ich hab dir einen Hocker gemacht. Er wackelt ein bisschen. Wie ich.
r Tut mir leid, wenn ich im Weg stehe. Ich steh oft im Weg.
@rika
? Warum haben manche Tiere rote Augen?
= Das ist die Asche. Sie macht sie wütend, und sie wissen selbst nicht warum. Mir tun sie leid, sogar beim Schießen.
= Rote Augen heißt verflucht. Ein gesundes Tier läuft weg, wenn du ihm Platz lässt.
? Was lernst du gerade bei Liv?
= Stillsitzen. Seit drei Wochen nur Stillsitzen! Angeblich kommt danach das Schleichen.
= Fährten lesen im Regen. Ich bin einem Dachs gefolgt, der war dann ein Postbote.
n Ich hab einen gesunden Hirsch gesehen! Einen ganz normalen! Darüber freut man sich inzwischen.
n Die Spinnweben hängen jetzt schon am zweiten Bach. Letzten Monat war es der dritte.
k Danke! Liv lobt nur mit den Augenbrauen, da tut ein ganzer Satz gut.
f Wenn du willst, zeig ich dir meinen Hochsitz. Den kennt sonst nur ein Eichhörnchen.
r Weißt du, Dachse sind auch bissig. Aber die haben wenigstens einen Bau, in den sie gehen.
@kraut
? Welche Pilze kann ich essen?
= Alle! Manche nur einmal. Haha. Nein, wirklich, frag vorher.
= Den mit dem braunen Hut. Oder war es der ohne? Iss lieber einen Apfel.
n Ich habe meine Brille gefunden! Sie war ... ach. Ich trage sie ja.
n Am Hang wächst Arnika. Oder am Bach. Jedenfalls irgendwo, und sie ist wunderschön.
k Wie freundlich! Kennen wir uns? Doch, doch. Sicher.
f Dein Gesicht vergesse ich nicht. Deinen Namen schon, aber das Gesicht!
r Was? Ach, das war an mich? Ich war gerade bei der Schafgarbe.
@karim
? Wer hat deine Kanäle gebaut?
= Mein Großvater, mit einem Löffel, sagt die Familie. Es war wohl eine Schaufel, aber der Löffel klingt besser.
= Großvater hat gegraben, Vater hat geflickt, ich räume den Sand raus. Jeden Tag denselben Sand.
n Ein Kanal ist über Nacht zugeweht. Ich habe ihn begrüßt wie einen alten Bekannten.
n Die Palmen tragen früh. Sie haben es eilig, die wissen etwas.
k Nimm eine Dattel. Nein, die große.
f Eine Palme am Rand gehört dir. Ich gieße sie mit.
r In der Hitze redet man wirr. Geh in den Schatten.
@leyla
? Welches Gewürz passt zu mir?
= Pfeffer. Erst merkt man nichts, dann hustet der ganze Raum.
= Kardamom! Teuer, selten und niemand weiß, wie man es richtig anfasst.
n Hakim hat meine Preise abgeschrieben. Mit Schreibfehlern!
n Safran ist über Nacht doppelt so teuer geworden. Gut, das war ich.
w Es duftet, es klingelt, und Hakim ärgert sich. Vollkommen!
w Beute kaufe ich auch. Bestreu sie vorher mit Zimt, dann zahl ich mehr. Vielleicht.
k Süß wie Dattelsirup! Vorsicht, daran bleiben Fliegen kleben.
f Du kriegst von mir die Mischung, die ich nicht verkaufe. Zwei Prisen, mehr nicht!
r Bittermandel! Eindeutig. Steht dir nicht.
@amir
? Was hört man so an den Brunnen?
= Der Bäcker liebt die Töpferin, die Töpferin liebt den Bäcker, und beide fragen MICH, was sie tun sollen.
= Alles! Vor dem Wasserträger redet jeder. Ich bin wie ein Esel mit Ohren.
n Ein Skorpion saß im Eimer. Ich weiß nicht, wer lauter geschrien hat.
n Im Palast brannte bis zum Morgen Licht. Drei Krüge haben sie bestellt! Drei!
k Hier, ein Schluck umsonst. Sag es keinem, sonst wollen alle nett sein.
f Für dich mache ich den Umweg. Zweihundert Stufen, aber für dich!
r Ich trage vier volle Krüge auf dem Rücken. Dein Satz wiegt nichts dagegen.
@nadia
? Was erzählt dieser Teppich?
= Hier geht eine Frau ohne Schatten durch die Wüste. Am Rand findet sie ihn wieder. Den Rand habe ich noch nicht gewebt.
= Rot für den Sandkönig, Blau für alle, die er vergessen hat. Es ist viel Blau.
n Ich habe heute Nacht ein Muster geträumt, das ich nicht kenne. Es hatte dein Haar.
n Mir geht der blaue Faden aus. Der kommt von weit her und die Straßen sind schlecht.
k Das webe ich ein. Ein kleiner goldener Knoten, da, siehst du?
f In meinem größten Teppich reitest du. Etwas zu groß geraten, aber glücklich.
r Ein falscher Faden. Man zieht ihn heraus und macht weiter.
@tarik
? Warum stehlen Mumien Krüge?
= Vielleicht haben sie Durst! Tausend Jahre, stell dir das vor!
= Sie bringen sie nie zurück. Aber einmal lag eine Münze da. Uralt. Seitdem stelle ich die schiefen nach draußen.
n Einer meiner Krüge hat gesummt. Ich habe ihn verkauft, bevor er singen konnte.
n Der Lehm ist röter als sonst. Schön, aber man fragt sich, warum.
k Das freut mich! Oh. Jetzt hab ich ihn schief gedreht. Macht nichts, wird ein Mumienkrug.
f Ich habe einen Becher nach deiner Hand geformt. Aus der Erinnerung. Er hat sechs Finger.
r Autsch. Jetzt ist ein Riss drin. Im Krug auch.
@ruko
? Wie riecht eigentlich ein Mensch?
= Nach Seife, Eisen und Sorgen! Du mehr nach Eisen. Haha! Und Käse, hast du Käse?
= Wie ein nasser Hund, sagt Bolder. Bolder IST ein nasser Hund! Haha!
n Regen kommt, Regen kommt! Oder Besuch. Riecht beides nach Staub!
n Ein Pilz ist über Nacht so groß geworden wie Tiko! Tiko wollte drin wohnen!
k Haha! Hast du das gehört, Rübe? Ein netter Mensch! Die Rübe staunt auch!
f Du riechst jetzt schon ein bisschen nach uns! Das ist ein Lob, ein großes!
r Uh, Gewitter! Schwanz einziehen, Ohren anlegen, geht vorbei!
@mauz
? Kannst du wirklich im Dunkeln sehen?
= Ich sehe, dass du eine Hand am Beutel hast. Kluges Tierchen.
= Besser als du am Tag. Dein Stiefel ist offen. Schnurr. Reingelegt.
n Jemand hat Baldrian bestellt, einen ganzen Sack. Ich verrate nicht, dass ich es war.
n Fremde Stiefel am Waldrand, letzte Nacht. Schwere. Ich habe von oben zugesehen.
w Ich liege, die Kundschaft kommt, das Gold klingelt. Genau richtig.
w Drei Betrüger diese Woche. Zwei hinken, einer zahlt jetzt pünktlich.
k Schnurr. Mach weiter, ein bisschen weiter links.
f Dir lege ich nachts keine Maus vor die Tür. Oder doch, wenn du magst.
r Krallen habe ich auch. Nur sieht man meine erst, wenn es zu spät ist.
@wuffel
? Was verrät dir eine Spur?
= Alles! Wer, wohin, wie eilig, was es zum Frühstück gab. Bei dir: Brot. Zu wenig.
= Die tiefe Seite zeigt, wovor einer Angst hat. Menschen schauen immer hinter sich.
n Häscher am Südbach, vier Mann, einer hinkt. Zwei Tage alt. Ich halte die Nase drauf.
n Tiko wollte mich abhängen. Er ist im Kreis gelaufen. Ich hab so getan, als fände ich ihn nicht.
k Wuff! Äh. Ich meine: danke. Der Schwanz macht das von allein.
f Egal wo du bist, ich finde dich. Das meine ich nett!
r Hab ich was falsch gemacht? Sag's ruhig. Ich sitz dann da drüben.
@nala
? Erzählst du mir von deinem Bruder?
= Miro. Er pfiff beim Gehen. Die Legion hat ihn am Bach geholt. Ich lasse abends die Tür offen.
= Er mochte den blauen Umhang. Er liegt gefaltet da. Ich warte noch.
n Der Umhang für Sirka ist fertig. Sie hat genickt. Bei ihr ist das ein Fest.
n Wolfshaar ist knapp. Die Wölfe werfen es nicht ab, seit sie krank sind.
k Du hast eine ruhige Stimme. Das ist gut für die Wolle.
f Ich webe dir ein Stück Miros Muster in den Saum. Er hätte dich gemocht.
r Ich habe Schlimmeres von Schlimmeren gehört. Geh bitte.
@tiko
? Wie schnell bist du wirklich?
= Soooo schnell! Hast du's gesehen? Nein? Eben! Zu schnell!
= Ich hab einen Hasen überholt! Er stand, aber er wusste nicht, dass wir rennen!
n Bolder findet mich beim Verstecken nie! Ich glaub, seine Nase ist kaputt!
n Ich hab einen Zahn verloren! Guck! Den tausch ich bei Mauz gegen ein Schwert!
w Ich bin Ritter, und der Stock ist ein Schwert, und der andere Stock ist auch ein Schwert!
w Wer am höchsten klettert! Ich bin gerade nur unten, weil ich gewonnen hab!
k Echt? Dann musst du mir beibringen, wie man mit dem Schwert so macht! Und so!
f Wenn ich Ritter bin, machen wir alles zusammen! Auch Zähneputzen!
r Mein Fell sträubt sich jetzt! Siehst du! Das heißt: böse!
@ulf
? Wie bist du gefallen?
= Pfeil im Knie, dann Pfeil im Rest. Aber die Brücke hat gehalten. Darauf bin ich stolz.
= Mit einem Lied auf den Lippen. Dem falschen Text, wie ich später hörte.
? Vermisst du das Leben?
= Den Geruch von Regen auf warmen Steinen. Hier oben gibt es nur Wind.
= Meine Frau hatte kalte Füße. Jede Nacht an meinen Waden. Das vermisse ich.
n Eine Ziege hat Randver vom Felsen gestoßen. Er ist ja schon tot. Wir haben sehr gelacht.
n Heute kam keiner Neues herauf. Das ist eine gute Nachricht für euch unten.
k Freundliche Gesellschaft macht die Ewigkeit kürzer.
f Wenn das Tor aufgeht, sage ich: Wir zwei gehören zusammen.
r Du bist schon einmal gestorben und immer noch ungeduldig.
@brynja
? Wer entscheidet, wer nach Valhalla kommt?
= Wir. Nicht der Lauteste, nicht der Stärkste. Der, der blieb, als er hätte gehen können.
= Wir sehen hin, wenn sonst niemand hinsieht. Gewöhnlich genügt das.
n Vier Fässer Met fehlen. Vier Einherjer singen. Ich sehe da einen Zusammenhang.
n Es wird viel gestorben im Süden. Die Sättel kommen kaum zum Trocknen.
w Der Vorrat ist gezählt, der Met bewacht. Ordnung gilt auch nach dem Tod.
k Gut gesprochen. Die Schultern noch etwas zurück. So.
f Ich dürfte dir das nicht sagen: Man spricht gut von dir in der Halle.
r Ich habe Könige am Kragen vom Feld getragen. Wähle deine Worte.
@randver
? Woraus machst du deine Pfeile?
= Esche, Adlerfeder, Geduld. Von der Geduld habe ich eine Ewigkeit.
= Früher aus dem, was da war. Heute aus dem, was richtig ist.
? Was geschah bei Glutwacht?
= Der letzte Pfeil war verschossen, der Rauch zu dicht. Ich habe gezielt, als hätte ich noch einen. Drei sind weggelaufen.
= Ich schoss gut. Der Drache schoss besser. Es war kein fairer Abend.
n Der Wind kommt heute von unten. Er riecht nach Asche und nach Heu.
n Ich habe einen Adler gebeten, mir eine Feder zu lassen. Er denkt nach.
k Dein Wort fliegt gerade. Das ist selten.
f Einen Pfeil habe ich für dich beiseitegelegt. Den besten in hundert Jahren.
r Daneben. Nächster Versuch.
@eira
? Wie heilt man jemanden, der schon tot ist?
= Man hört zu. Die Wunden der Einherjer sind Erinnerungen, und die eitern, wenn keiner fragt.
= Mit Met und Nadel, wie bei euch. Sie bluten nur Licht statt Blut.
n Ich durfte zum ersten Mal allein reiten. Ich habe jemanden zurückgelassen, weil er noch atmete. Brynja sagt, das war richtig.
n Die Sterne standen gestern falsch. Svanhild tut, als hätte sie es nicht gesehen.
k Oh, das heilt mehr als meine Salben. Ich darf so etwas gar nicht annehmen, oder?
f Ich hoffe, ich hole dich noch lange nicht. Sehr lange nicht.
r Da sitzt etwas tief bei dir. Soll ich nachsehen?
@skeggi
? Was erzählen deine Raben?
= Viel. Das meiste handelt von Aas.
= Dass du links im Beutel Brot hast. Muninn hätte gern etwas davon.
n Krah. Das heißt: Etwas bewegt sich im Westen.
n Ein Rabe kam ohne Nachricht zurück. Das ist auch eine.
k Krah. Sie mögen dich. Ich widerspreche ihnen nie.
f Der kleine Rabe folgt dir. Schau nicht hoch, er ist schüchtern.
r Raben merken sich Gesichter. Jahrelang.
@wilma
? Wie ist das Leben unter der Königin?
= Schsch! Gut ist es. Sehr gut. (Sie schüttelt ganz leicht den Kopf.)
= Man lernt, mit den Augen zu reden. Und die Suppe zu strecken.
n Gestern haben sie einen geholt, zwei Türen weiter. Wir haben alle auf den Boden geschaut.
n Im Kornspeicher ist ein Loch. Ein kleines. Ich weiß natürlich von nichts.
k Du redest mit mir, als wäre ich jemand. Pass auf damit, das fällt hier auf.
f Unter der dritten Diele liegt Brot. Falls du mal schnell verschwinden musst.
r Bitte nicht so laut. Schimpf mit mir, wenn du willst, aber leise.
@rike
? Wo bekommst du deine Ware her?
= Sie ist vom Wagen gefallen. Der Wagen stand. Der Wagen war abgeschlossen.
= Keine Fragen, hatte ich gesagt. Das war schon die zweite.
n Die Wache hat neue Runden. Links herum statt rechts. Hat mich eine Flasche Schnaps gekostet, das zu wissen.
n Handschellen sind im Angebot. Kaum getragen.
w Solange alles verboten ist, geht es mir hervorragend.
w Kurz und bündig: gut. Was willst du und wie schnell bist du weg?
k Nett. Verdächtig nett. Bist du von der Wache?
f Dir verkaufe ich nichts, was ich selbst geklaut habe. Das ist Freundschaft.
r Ich vergesse Gesichter von Berufs wegen. Bei dir mach ich eine Ausnahme.
@jost
? Was war dein bestes Schwert?
= Schlicht, kein Zierrat. Ein Junge zog damit los und kam nach zwanzig Jahren wieder, um Danke zu sagen. Mit dem Schwert.
= Das letzte. Ich habe es nicht abgeliefert. Darum sitze ich hier.
? Kann ich dir helfen?
= Du hast dich hingehockt, um mit mir zu reden. Das machen nicht viele.
= Erzähl mir, wie der Hammer in Eichenhain klingt. Sauber? Mit Nachschlag?
n Sie haben meine alte Werkstatt wieder geöffnet. Der Neue schlägt zu kalt. Man hört es bis hier.
n Eine Wache hat mir ein halbes Brot hingelegt und ist schnell weitergegangen. Es gibt sie also noch.
k Eine Münze macht satt. Ein gutes Wort hält länger.
f Hätte ich noch eine Esse, bekämst du meine beste Klinge. Umsonst, und mit Namen drauf.
r Ich sitze schon unten. Von da fällt man nicht mehr tief.
@oswin
? Wofür wird deine Kohle gebraucht?
= Klingen. Tausende. Ich mische manchmal nasses Holz drunter. Die Klingen werden davon spröde. Das hast du nicht von mir.
= Für Schmieden, die nachts arbeiten. Mehr will ich nicht wissen, und das weiß ich schon zu genau.
n Sie wollen diesen Monat doppelt so viel. Man fragt sich, wohin die marschieren.
n Der Wind drückt den Rauch auf die Stadt. Den Kindern tränen die Augen, mir auch.
k Danke. Ist ja sonst nur der Meiler, der mit mir redet. Er knackt.
f Eines Tages brenne ich ein Feuer nur zum Wärmen. Da sitzt du dann daneben.
r Ich hab Ruß in den Ohren. Red weiter.
@ella
? Wo wachsen deine Blumen?
= Hinter dem kaputten Fass. Pssst. Es sind schon drei!
= Das darf ich nicht sagen. Aber wenn du gelb siehst, war ich das!
n Eine Wache hat meine Blume gesehen und nichts gesagt! Vielleicht mag er Blumen!
n Die Blaue ist aufgegangen! Ganz allein, mitten im Dreck!
w Ich gieße die Steine. Wenn jemand fragt, gieße ich nur Steine!
w Leise-Sein. Mama sagt, darin bin ich die Beste.
k Hier, die ist für dich. Steck sie innen rein, dass keiner schaut.
f Die größte Blume heißt wie du!
r Du klingst wie eine Wache. (Sie geht einen Schritt zurück.)
@wache_frost
? Was tust du gegen die Kälte?
= Stampfen. Fluchen. Wieder stampfen.
= Zwei Paar Socken und kein Selbstmitleid.
n Ein Eisbär stand am Tor. Wir haben uns angesehen und beschlossen, dass er woanders hinwill.
n Zwei Händler haben sich geprügelt, um einen Hering. Der Hering ist beschlagnahmt. War gut.
w Ruhig. Bei der Kälte stiehlt keiner, da müsste man die Handschuhe ausziehen.
w Spuren am Hafen. Zu groß für einen Mann. Ich schaue nach, wenn es hell ist.
k Dank dir. Das wärmt kurz.
f Du bist in Ordnung. Ich schaue bei dir nur noch einmal nach, nicht zweimal.
r Im Kerker ist es noch kälter. Willst du vergleichen?
@wache_moor
? Wie bewacht man eine Stadt im Moor?
= Man zählt abends die Leute und morgens noch mal. Beide Zahlen sollten gleich sein.
= Mit einem Seil um den Bauch. Kein Witz.
n Eine Planke am Oststeg fehlt. Sauber herausgenommen. Von unten.
n Einbruch beim Vogt. Es fehlte nichts, aber es war alles nass.
w Diebe kommen hier selten weit. Nach zwanzig Schritten rufen sie um Hilfe.
w Nichts zu sehen. Bei dem Nebel ist das keine Auskunft, ich weiß.
k Das hört man gern, wenn man seit sechs Stunden in eine graue Wand schaut.
f Dich erkenne ich am Husten. Beruhigend, dass du es bist.
r Vorsicht. Der Kerker hat nasse Füße.
@wache_wald
? Was ist das Schwerste an deinem Dienst?
= Eichhörnchen. Sie werfen. Sie zielen.
= Nachts zu unterscheiden, was knackt und was schleicht.
n Einer hat eine gesunde Eiche gefällt. Liv hat mit ihm gesprochen. Er pflanzt jetzt Eichen. Hundert Stück.
n Spinnfäden an der Palisade. Ich habe sie verbrannt und bin dann noch mal hin, mit mehr Feuer.
w Ein Wilderer, zwei Betrunkene, kein Grund zur Sorge. Die Spinnen zähle ich extra.
k Danke. Bleib auf den Wegen, ich hätte dich gern wieder hier.
f Livs Leute reden gut von dir. Das kommt so oft vor wie Schnee im Juni.
r Der Wald hat viele Bäume. Such dir einen und schrei den an.
@wache_sand
? Wie hältst du das in der Rüstung aus?
= Gar nicht. Ich bin innen gekocht. Man gewöhnt sich an den Geruch.
= Ein feuchtes Tuch unter den Helm. Mein Großvater hat es mir verraten, auf dem Totenbett. Er war sehr alt.
n Taschendieb auf dem Basar. Er hat Hakim bestohlen, und Hakim hat ihn überredet, noch etwas zu kaufen.
n Vom Grab her hört man es nachts klopfen. Wir klopfen nicht zurück.
w Ein ruhiger Tag. Die Hitze macht aus Dieben Schläfer.
w Zwei Streithähne wegen eines Kamels. Das Kamel hat gewonnen.
k Möge dein Schlauch nie leer sein, Fremder.
f Ich halte dir den Platz im Schatten der Mauer frei. Mehr Freundschaft gibt es hier nicht.
r Die Sonne hat dir das Hirn gebraten. Ich will das gelten lassen.
@wache_fell
? Trauen deine Leute den Menschen?
= Einigen. Du bist einer der wenigen, die ich an einer Hand abzählen kann. Ich habe vier Finger.
= Menschen lächeln mit Zähnen. Bei uns heißt das Angriff. Daran muss man sich gewöhnen.
n Kalte Asche im Wind, von Süden. Die Jungen schlafen heute drinnen.
n Ein Häscher lag im Graben. Wir haben ihn ohne Stiefel heimgeschickt.
w Keine fremden Gerüche. Außer deinem.
w Ich stehe hier seit vierzig Wintern. Durchgekommen sind zwei. Beide bereuen es.
k Grrm. Das war ein freundliches Grrm.
f Alter Wolf, neues Rudelmitglied. Komm rein, das Feuer brennt.
r Ich habe noch fast alle Zähne. Zähl nach, wenn du willst.
@wache_schild
? Warum braucht der Schildhorst Wachen?
= Weil manche Tote zurückwollen. Und manche Lebende zu früh herauf.
= Damit niemand die Ziegen stiehlt. Lach nicht. Es wurde versucht.
n Ein Sterblicher kam zu Fuß herauf, wegen einer Wette. Er hat gewonnen. Er weiß nur nicht mehr, was.
n Der Nebel im Osten steht höher als im letzten Jahrhundert.
w Seit neunzig Jahren nichts. Das heißt nicht, dass ich blinzle.
k Angenommen. Weitergehen darfst du trotzdem nur durch das Tor.
f Dein Name steht nicht auf meiner Liste. Ich lese jeden Abend nach und bin froh.
r Ein Sturz von hier dauert elf Atemzüge. Ich erwähne es nur.
@moorhexe
? Bist du wirklich eine Hexe?
= Ich koche Kräuter, rede mit Kröten und habe keine Lust auf Besuch. Nenn es, wie du willst.
= Sag du es mir. Juckt dein linker Fuß? Nein? Dann war ich es noch nicht.
? Wie komme ich heil durch den Sumpf?
= Mit den richtigen Stiefeln. Und geh, wo Schilf steht. Schilf lügt nicht.
= Langsam. Der Sumpf mag Leute, die es eilig haben. Zum Frühstück.
n Ein Irrlicht hat sich in meinen Kessel verflogen. Die Suppe leuchtet, schmeckt aber gut.
n Jemand hat meine Alraune ausgegraben. Man wird ihn hören. Bis zum Vollmond, schätze ich.
k Hö. Das war fast zu nett. Hast du aus dem linken Kessel getrunken?
f Dich würde ich nur in etwas Hübsches verwandeln.
r Kröte oder Unke? Du darfst es dir aussuchen.
@seherin
? Was siehst du, wenn du mich ansiehst?
= Zwei Schatten. Einer gehört dir. Der andere wartet.
= Ein Licht mit einem Riss. Durch den Riss kommt das meiste heraus.
? Wie ist es, blind zu sein?
= Ruhig. Ihr seht so viel, dass ihr nichts mehr bemerkt.
= Ich stoße mir den Zeh wie jeder andere. Die Zukunft warnt nie vor Tischbeinen.
n Es kommen Schritte auf uns zu. Noch sind sie ein Jahr entfernt. Oder eine Stunde. Das verwechsle ich manchmal.
n Der Nebel hat heute gezögert. Das tut er sonst nie.
k Ich wusste, dass du das sagst. Es freut mich trotzdem.
f Bei dir wird der Nebel dünn. Komm oft.
r Auch das habe ich kommen sehen. Ich habe schon gestern darüber geweint, heute macht es nichts.
@holger
? Welches Holz ist das beste?
= Eiche fürs Bett, Birke für Kinder, Kiefer für Schwiegermütter. Kiefer knarrt.
= Das, das noch nach Wald riecht. Hier, schnupper mal. Siehst du.
? Wie baut man ein gutes Bett?
= Ohne Nägel. Und leg dich selbst rein, bevor du es verkaufst. Mir sind schon ganze Nachmittage so passiert.
= Vier Beine, gleich lang. Klingt leicht. Ist es nicht.
n Hab mir auf den Daumen gehauen. Der Daumen ist blau, der Stuhl ist gut.
n Bernds Backtrog ist undicht. Er will einen neuen und bezahlt mit Brot. Mir recht.
k Hm-hm. Setz dich, der Hocker hält. Hab ich selbst gemacht.
f Für dich nehme ich das gute Stück Kirsche, das ich seit Jahren aufhebe.
r Raue Kante. Da müsste man mal mit dem Hobel ran.
@runa
? Was sind diese Sucher?
= Augen des Nebels. Sieht dich einer, wissen es alle. Töte den ersten schnell.
= Groß wie Kühe, fliegen, stechen. Frag lieber, wie man sie loswird: Feuer.
? Warum bleibst du hier draußen?
= Weil hinter mir Leute schlafen.
= Jemand muss der Letzte sein. Ich bin es ungern, aber gründlich.
n Der Nebel ist zwei Schritte näher. Ich habe einen Pfahl gesetzt.
n Das Summen war heute Nacht im Osten. Gestern im Norden. Es sucht.
w Achtzehn Leute, zwei Tore, kein Schlaf. Nebelwacht steht.
w Schlecht genug, um wach zu bleiben. Gut genug, um zu bleiben.
k Angekommen. Danke.
f Wenn du Wache hältst, mache ich beide Augen zu. Das darf sonst keiner.
r Spar den Atem. Du wirst ihn draußen brauchen.
@sirka
? Warum meidet ihr die Städte der Menschen?
= Weil sie stinken. Nach Asche, unter allem Parfüm. Ihr riecht es nicht, und das macht uns Angst.
= Man hat uns dort Tiere genannt. Dann hat man uns gebeten, die Tiere zu vertreiben.
? Was bedeutet Ehre beim Fellvolk?
= Niemand frisst, bevor die Jungen satt sind. Alles andere ist Gerede.
= Ein Wort gilt, auch wenn der Wind dreht. Gerade dann.
n Zwei Junge sind zum ersten Mal allein auf Jagd. Ich tue so, als wäre ich ruhig.
n Die Legion hat Fallen gelegt. Wir haben sie umgelegt. Auf ihren eigenen Weg.
w Roffelheim steht, die Jungen werden laut. Beides ist gut.
w Ein Volk, das man jagt, zählt jeden Abend. Heute fehlte niemand.
k Deine Worte und dein Geruch passen zusammen. Das ist bei Menschen selten.
f Wer dich anfasst, bekommt es mit dem ganzen Hain zu tun.
r Fuchs vergisst nicht. Fuchs lächelt nur.
@svanhild
? Warum hast du mich zurückgeschickt?
= Du hieltest das Schwert noch fest, als die Hand schon kalt war. So legt man keinen zur Ruhe.
= Weil dein Name geschrieben stand, aber der Satz kein Ende hatte.
? Wie ist es in Valhalla?
= Hell. Laut. Jeder Tote wird bei seinem Namen gerufen. Du wirst es hören, wenn es Zeit ist.
= Sie feiern jeden Abend, als wäre er der letzte. Es ist nie der letzte.
n Die Hörner schweigen seit drei Nächten. Auch Schweigen ist ein Zeichen.
n Drei Gefallene aus dem Süden. Sie trugen Dreschflegel statt Schwerter. Ich habe sie als Erste gewählt.
w Der Horst wacht. Eure Burgen dürfen wir nicht betreten, eure Schlachtfelder immer.
w Ruhig wie der Himmel, bevor er sich öffnet.
k Die Lebenden danken uns selten. Wir haben sonst nicht das beste Ansehen bei ihnen.
f Am Tag, an dem ich dich hole, werde ich langsam reiten.
r Ich hielt dich schon in den Armen, als du starbst. Dein Trotz ist mir vertraut.
@odo
? Bist du ehrlich?
= Ja. Das ist das Verdächtigste an mir.
= Ich sage immer, was mit der Ware nicht stimmt. Nur nicht immer sofort.
n Der Nebel hat einen Stiefel ausgespuckt. Mit Goldsporn. Den zweiten suche ich noch.
n Ein Käufer hat mit Münzen bezahlt, die es erst in zehn Jahren gibt. Ich lege sie zurück.
w Nebelbeute rein, Tränke raus. Fragen bleiben draußen, die beschlagen nur die Gläser.
w Am Ende der Welt ist die Miete billig.
k Sowas sagt man mir nur, wenn man Rabatt will. Oder? Oh. Danke.
f Für dich habe ich sogar ein ehrliches Gesicht. Hier, siehst du?
r Kein Rückgaberecht auf Beleidigungen.
@fiete
? Womit angelt man am besten?
= Wurm. Alles andere ist Städterkram.
= Geduld. Der Wurm ist nur für den Fisch, damit der was davon hat.
? Magst du Katzen?
= Drei kommen jeden Abend. Ich hab ihnen keine Namen gegeben. Außer Flosse, Gräte und Hannelore.
= Katzen reden nicht und mögen Fisch. Bessere Nachbarn gibt's nicht.
n Der große Karpfen war wieder da. Hat mich angeschaut. Ich hab genickt.
n Hannelore hat Junge. Unterm Boot. Sag's keinem, sonst kommen Städter gucken.
w Beißen gut. Fische kauf ich auch, aber leise.
w Was soll laufen? Ich sitz hier.
k Hm. Kannst bleiben. Aber sitz still.
f Hab dir einen zweiten Hocker hingestellt. Bild dir nichts ein.
r Jetzt ist er weg. Der ganze Schwarm. Danke auch.
@wirt
? Was ist das beste Gerücht der Woche?
= Der Schreiber hat beim Würfeln seine Hose verloren. Sie hängt da drüben, falls er sie auslöst!
= Einer hat einen Schatz im Brunnen gesehen! War der Mond. Aber getaucht ist er trotzdem!
? Wie viel sollte ich trinken?
= Nach dem dritten bist du witzig, nach dem fünften glaubst nur noch du es!
= So viel, dass du die Treppe noch zählen kannst. Es sind neun. Merk dir das!
n Gunnar hat gestern gelacht! Kurz. Es klang, als wäre ein Stuhl umgefallen.
n Der Lukas singt heute Abend. Ich hab vorsorglich mehr Fässer hochgeholt!
w Volle Bänke, leere Fässer, so mag ich das!
w Bestens! Wer Sorgen hat, trinkt, und wer keine hat, feiert das!
k Ha! Komm, der erste Schluck geht auf mich! Der Rest vom Krug nicht!
f Dein Platz am Kamin ist frei! Ich hab gesagt, da spukt es!
r Hoho! Ich hab schon Schlimmeres vom Boden gewischt!
@wache_burg
? Was ist in den Truhen?
= Nichts, was dich angeht. Und warum fragst du?
= Steuern, Silber und meine schlaflosen Nächte. Hände, wo ich sie sehen kann.
n Ein Kerzenleuchter stand heute zwei Fingerbreit weiter links. Ich finde heraus, warum.
n Der Koch wollte vorbei. Mit einem Schinken. Von innen nach außen! Nicht mit mir.
w Ruhig. Genau dann schaut man genauer hin.
w Du bist heute der Siebte, der fragt. Ich führe Buch.
k Hm. Freundlich sind sie alle, bevor sie fragen, wo der Schlüssel hängt.
f Bei dir schaue ich nur mit einem Auge. Das ist mein höchstes Lob.
r Zur Kenntnis genommen. Name, Uhrzeit, Tonfall.
@linde
? Warum wächst mein Gemüse nicht?
= Hast du die Erde gelockert? Steht Wasser in der Nähe, höchstens drei Felder weit? Und gegossen? Na siehst du, eins davon fehlt immer.
= Ohne Harke keine lockere Erde, ohne Gießkanne kein Kohl. Blumen sind da viel gnädiger.
? Reden deine Blumen zurück?
= Die Rosen schon. Eingebildet sind sie. Das Vergissmeinnicht fragt ständig dasselbe.
= Nur wer vor dem Frühstück kommt, hört sie. Danach machen die Leute zu viel Lärm.
n Die Tulpen streiten mit den Narzissen. Ich habe einen Stein dazwischengelegt.
n Eine Schnecke hat drei Salatköpfe gefressen. Ich habe sie zu Jorg getragen.
w Alles blüht, und die Kasse auch ein bisschen.
w Saat geht gut weg. Die Leute wollen etwas wachsen sehen, das verstehe ich.
k Ach, schau, sogar der Farn richtet sich auf!
f Ich habe eine Sorte nach dir benannt. Sie ist robust und wuchert überall.
r Pst, nicht vor den Setzlingen! Die sind in einem empfindlichen Alter.
@isolde
? Woher stammt die Narbe über dem Auge?
= Ein Auftrag, den ich hätte ablehnen sollen. Lies das Kleingedruckte. Immer.
= Mein Partner hat sich umgedreht, ich nicht schnell genug. Seitdem führe ich lieber Bücher.
? Was rätst du neuen Abenteurern?
= Nimm Tränke mit und lass den Stolz hier. Er wiegt zu viel.
= Kein Kopfgeld ist mehr wert als dein Kopf. Klingt einfach. Wir haben hinten eine Wand mit Namen.
n Einer hat einen Keiler lebend abgeliefert. In meinem Büro. Die Tür ist neu.
n Alle drei Tage hänge ich neue Aufträge aus. Wer am ersten Morgen kommt, bekommt die guten.
w Mehr Aufträge als Leute, die wiederkommen. Bring Felle und Hauer, ich zahle ordentlich.
w Das Brett ist voll. Leere Bretter machen mir größere Sorgen.
k Heb dir das für die Kundschaft auf. Aber danke.
f Für dich lege ich die guten Aufträge zurück. Offiziell natürlich nicht.
r So habe ich mit zwanzig auch geredet. Schau mir ins Gesicht, was es gebracht hat.
@edwin
? Wie zeichnet man eine gute Karte?
= Man geht hin! Zu Fuß! Und misst! Diese jungen Leute zeichnen Berge nach Gefühl!
= Norden nach oben, Tinte fern vom Ellbogen, und niemals einem Fährmann glauben.
? Gibt es Orte, die auf keiner Karte stehen?
= Vierzehn, von denen ich weiß. Das lässt mich nicht schlafen.
= Weiße Flecken! Ein Schandfleck für mein Fach! Geh hin und berichte mir. In Schritten, bitte.
n Jemand hat 'Finsterwald' mit V geschrieben. Ich musste mich setzen.
n Die Katze ist durch die Tinte gelaufen. Wir haben jetzt eine Insel mehr.
k Nicht so nah, die Tinte! Aber ... das war sehr nett. Danke. Zurücktreten.
f Auf meiner neuen Karte trägt ein Hügel deinen Namen. Ein kleiner. Aber exakt vermessen.
r Das war ungenau und unsachlich. Vor allem ungenau!
@matthes
? Wie bekomme ich ein eigenes Pferd?
= Drei Karotten und Zeit. Geh langsam von vorn hin und lass es riechen, dass du kein Wolf bist.
= Nicht fangen. Fragen. Mit Karotte. Einen Sattel bekommst du dann von mir.
? Reden Pferde mit dir?
= Mit den Ohren. Nach vorn heißt ja, nach hinten heißt, ich brauche einen neuen Hut.
= Mehr als meine Frau. Und sie hören auch besser zu.
n Die Stute lahmt nicht mehr. Bin die Nacht bei ihr geblieben. Sie schnarcht.
n Ein Schaf ist ausgebüxt und stand dann vor dem Altar. Anselm hat es gesegnet.
k Brrr, guter Mensch. Entschuldige. Gewohnheit.
f Die Pferde heben den Kopf, wenn du kommst. Ich inzwischen auch.
r Ein Pferd hätte dir jetzt auf den Fuß getreten. Ich überlege noch.
@flora
? Was fehlt unserem Ort noch?
= Ein Brunnen mit Rosen drumherum! Und eine Bank! Und noch ein Brunnen!
= Laternen! Abends ein warmes Licht am Weg, und keiner schimpft mehr. Na gut, Jorg schon.
? Warum magst du Rosen so?
= Sie sind schön, und sie wehren sich. Was will man mehr?
= Meine Mutter hatte eine einzige, in einem alten Topf. Ich habe hundert und suche immer noch nach dem Duft.
n Jemand hat meiner Statue einen Hut aufgesetzt. Steht ihr. Bleibt.
n Die Kletterrose hat den Zaun aufgegessen! Ich bin so stolz!
k Oh, du blühst ja richtig! Steh kurz still, das Licht ist gerade schön!
f Ich pflanze dir was Unverwüstliches vors Haus. So wie du.
r Ohje, Blattläuse auf der Seele. Hilft nur Sonne.
@baldur
? Wie lange hält ein gutes Haus?
= Länger als der, der es bezahlt. Sonst habe ich mich verrechnet, und ich verrechne mich nicht.
= Hundert Jahre, wenn das Dach dicht ist. Zehn, wenn der Besitzer sagt, das mache er selbst.
? Was war dein größter Fehler?
= Eine Tür. Zwei Fingerbreit zu niedrig für den Kunden. Er grüßt mich bis heute mit der Beule.
= Ich habe mal einem Vetter geglaubt, dass er messen kann.
n Der Balken kam zu kurz geliefert. Balken wachsen nicht nach. Das habe ich denen erklärt. Laut.
n Am Handwerkshof steht eine Mauer schief. Um einen Finger. Sieht keiner. Ich schon.
k Hrm. Gut verfugt, der Satz.
f Dein Haus rechne ich dreimal nach. Sonst nur zweimal.
r Schiefes Fundament, das sehe ich sofort.
@fortunato
? Verrätst du mir, wie man gewinnt?
= Man hört auf, solange man lacht! Ein Rat, der mich ruiniert, wenn ihn je einer befolgt.
= Mit Stil, mein Freund! Verlieren übrigens auch!
? Ist hier alles ehrlich?
= So ehrlich, dass es wehtut! Meist den anderen!
= Die Würfel sind rund an den richtigen Stellen und eckig an den ehrlichen!
n Ein Bauer hat gestern groß gewonnen und eine Runde für alle geworfen! Ich habe geweint und getanzt.
n Neue Vorhänge! Samt! Damit das Pech weich fällt!
k Was für ein Auftritt! Die Krone glänzt gleich doppelt!
f Du bist mir mehr wert als ein voller Tisch. Als ein halb voller auf jeden Fall!
r Ein kühner Einsatz! Leider verloren!
@kasimir
? Woran erkennst du einen Bluff?
= An der Atmung.
= Wer nichts hat, schaut die Karten an. Wer etwas hat, schaut mich an.
? Lächelst du nie?
= Das war eben eins.
= Einmal. Vor vier Jahren. Es wurde missverstanden.
n Jemand hielt gestern vier Asse. Es waren fünf im Spiel. Er kommt nicht wieder.
n Nichts Neues. (Er hebt eine Braue.) Fast nichts.
k Vermerkt.
f Mit Ihnen spiele ich gern. Man sieht es mir nicht an.
r Sie halten schlechte Karten. Das ist alles.
@bella
? Wie zählst du so schnell?
= Eins, zwei, siebzehn, fertig! Du hast übrigens elf Knöpfe, einer hängt lose.
= Fünf Geschwister und ein Kuchen. Da lernt man das!
? Wann sollte man aufhören, Karten zu ziehen?
= Bei siebzehn bleibst du stehen, bei elf nimmst du noch eine. Und bei Bauchweh gehst du nach Hause.
= Eine Karte früher, als du denkst! Sagt jeder. Hinterher.
n Drei Mal hintereinander einundzwanzig! Der Mann hat meine Hand geküsst und den Tisch gleich mit!
n Kasimir hat genickt! Mir zu! Das ganze Haus redet davon!
k Du bist ein Ass! Entschuldige, den sage ich jedem. Aber bei dir stimmt er!
f Mit dir am Tisch vergesse ich fast das Zählen. Fast!
r Überkauft! Zweiundzwanzig!
@wenda
? Woher kommt der Minzgeruch?
= Mir ist ein Fass umgekippt, vor zwei Jahren. Es geht nicht mehr raus. Die Katzen folgen mir.
= Minze überdeckt den Rest. Glaub mir, den Rest willst du nicht riechen.
? Ist dir schon mal ein Trank misslungen?
= Einer hat drei Tage blau geniest! Er fand es dann ganz schön.
= Ja. Da war hier mal ein Fenster.
n Ich mische gerade etwas Neues! Es leuchtet! Soll es eigentlich nicht!
n Mara hat meinen Trank probiert und gesagt: 'Brauchbar.' Ich hab mir das aufgeschrieben!
w Viele Anfänger, viele kleine Tränke! Hauptsache, sie kommen wieder. Also, lebendig.
w Gut! Bis auf das Regal, das geraucht hat.
k Das ist süßer als mein Hustensirup! Und der ist fast nur Honig!
f Du kriegst die Flasche mit dem schönen Korken!
r Bäh. Bitterer als mein Manatrank.
@inn_glut
? Wie schläft es sich bei dir?
= Warm. Der Boden heizt. Leg die Stiefel nicht direkt drauf, die Sohlen kleben fest.
= Gut, wenn man das Grollen als Schnarchen nimmt. Ich nenn den Berg Heinz.
n Das Bier kocht wieder im Fass. Wir nennen es jetzt Glühbier.
n Ein ganzer Trupp ist zurück, vollzählig! Heute wird nicht aufgeschrieben, wer wie viel trinkt.
w Soldaten zahlen spät, aber sie hacken Holz. Mir reicht's.
k Komm rein, Schatz, setz dich weg vom Funkenflug.
f Für dich ist das Zimmer ohne Brandloch.
r Hier haben schon Größere geflucht. Und danach geweint. Willst du einen Eintopf?
@inn_moor
? Was trinkt man in Moorbruck?
= Torfschnaps. Der erste brennt, den zweiten merkst du nicht, vom dritten erzählen dir andere.
= Alles, was klar ist. Wenn es klar ist, ist es kein Moorwasser.
n Ein Gast hat nasse Fußspuren zum Bett hinterlassen. Keiner hat ihn hereinkommen sehen.
n Das Haus ist einen Fingerbreit gesunken. Links. Stell den Krug rechts ab.
w Bei Nebel bleiben alle länger. Und hier ist immer Nebel.
k Danke dir. Fensterplatz? Man sieht nichts, aber das sehr ruhig.
f Ich geb dir das Zimmer, in dem es nicht tropft.
r Der Sumpf nimmt jeden. Ich such mir meine Gäste aus.
@inn_wald
? Was kocht ihr hier?
= Wildragout. Und für Bodo Pilzpfanne, er kann den Rehen sonst nicht in die Augen schauen.
= Was Rika schießt und Ole nicht vergiftet.
n Ein Eichhörnchen wohnt in Zimmer zwei. Es zahlt in Nüssen, pünktlicher als mancher Jäger.
n Finn hat gestern wieder erzählt. Der Apfel ist inzwischen eine Kirsche.
w Die Jäger trinken still und viel. Ich habe die besten Gäste der Welt.
k Na, du kommst mir gerade recht. Setz dich, der Topf ist noch heiß.
f Deine Decke riecht nach Lavendel. Die der anderen nicht.
r Draußen ist Wald. Da kann man auch schlafen.
@inn_nebel
? Kommen hier viele Gäste her?
= Viele kommen. Ich zähle lieber die, die abreisen.
= Letzte Woche einer. Er wollte wissen, welches Jahr wir haben.
n Zimmer drei habe ich zugenagelt. Von innen klopft es nur noch dienstags.
n Ein Gast hat aus dem Fenster gewinkt. Wir haben auf der Seite kein Fenster.
w Schleppend. Aber wer da ist, bleibt gern drinnen.
k Eine warme Stimme. Die stell ich mir neben den Ofen.
f Dein Zimmer liegt über der Küche. Da hört man nur Töpfe.
r Der Nebel draußen ist höflicher.
@inn_sand
? Was hilft gegen die Hitze?
= Heißer Tee. Lach nicht, trink. Morgen dankst du mir.
= Schlafen, wenn die Sonne hoch steht. Wer mittags läuft, ist ein Kamel oder von auswärts.
n Eine Karawane bleibt schon die dritte Nacht. Sie warten auf den Führer. Der Führer sitzt an meinem Tresen.
n Sand im Reis, Sand im Bett, Sand im Lautenkasten. Der Wind hat gedreht.
w Reisende haben Durst, und ich habe Fässer. Die Rechnung ist einfach.
k Tritt ein, der Schatten kostet nichts und das Kissen fast nichts!
f Für dich das Dachlager unter den Sternen. Das vermiete ich sonst nur Verliebten.
r Trink erst, dann rede. So herum geht es bei dir wohl besser.
@inn_fell
? Vertragt ihr euch hier alle?
= Katzen oben, Hunde unten, Füchse, wo sie gerade sind. Nur bei Fisch gibt es Krieg.
= Es wird geknurrt, dann gelacht. Bei Menschen ist das, glaube ich, umgekehrt.
n Vollmond in drei Tagen. Ich räume schon mal die guten Krüge weg.
n Ruko hat mit Mauz gewettet. Jetzt trägt Ruko eine Schleife. Eine Woche lang.
w Haare in jedem Bett, Münzen in jeder Pfote. Läuft.
k Ohren hoch, da freut sich einer! Komm, das Feuer ist frisch.
f Du kriegst das Nest am Kamin. Da streiten sich sonst fünf drum.
r Nicht knurren, wenn man keine Zähne hat.
@inn_schild
? Wozu brauchen Tote ein Gasthaus?
= Zum Warten. Warten macht durstig, auch ohne Kehle.
= Für die Geschichten. Schlafen können sie ja nicht, sie tun nur gern so.
n Zwei Einherjer haben sich duelliert. Beide tot. Also wie vorher. Heute trinken sie zusammen.
n Der Met schmeckt nach Höhenluft. Man wird davon ehrlich.
w Meine Gäste bleiben Jahrhunderte. Die Rechnungen sind entsprechend lang.
k Ein warmer Händedruck! Mit Puls! Das hatte ich lange nicht.
f Du hast hier ein Bett auf ewig. Lass dir Zeit damit.
r Mit so einem Mundwerk kommst du in die Halle. Ganz nach hinten.
@smith_glut
? Womit heizt du deine Esse?
= Mit dem Berg. Ich hab ein Loch gegraben. Seitdem schulde ich keinem Köhler was.
= Lava. Stinkt, spart aber Holz.
n Hab eine Klinge in Drachenfeuer gehärtet. War nicht geplant. Der Welpe hat geniest.
n Der Nachschub schickt mir Hufeisen. Wir haben kein einziges Pferd.
w Wer hier kämpft, kämpft mit meinem Stahl. Die Glutwacht hält, solange der hält.
w Keine Handschuhe mehr, kein Schlaf, aber jede Klinge scharf.
k Ordentlich gesprochen. Zeig mal die Schneide. Hm. Pflegst du sogar.
f Deine Waffe mache ich vor meinem Abendbrot. Das heißt was.
r Heiße Luft hab ich hier genug.
@smith_nebel
? Was können deine Runen?
= Sie erinnern den Stahl daran, was er sein wollte. Mehr versteht ihr Langbeine eh nicht.
= Feuer, Frost, was du willst. Aber eine schiefe Rune beißt den Träger, also stör mich nicht beim Ritzen.
n Eine Rune hat heute von allein geglüht. Dann war draußen das Summen.
n Nebel macht Rost. Ich öle dreimal am Tag, sogar die Türklinke.
w Wenig Kundschaft, aber jeder Einzelne braucht dringend was.
k Bei meinem Amboss. Ein höflicher Mensch. Den ritz ich mir in den Kalender.
f Dir verrate ich eine Rune, die nicht im Buch steht. Wenn du mal alt bist.
r Ich hab Steine behauen, die mehr Gefühl hatten.
@smith_schild
? Was macht einen guten Schild aus?
= Dass man ihn vergisst. Wenn du an deinen Schild denkst, ist er zu schwer.
= Linde innen, Stahl außen, und jemand, den man dahinter schützt.
n Ulf hat seinen Schild zum dritten Mal zerlegt. Beim Ziegenhüten. Bei den Ziegen wundert mich nichts.
n Eine Walküre wollte eine Delle behalten. Zur Erinnerung. Ich habe sie poliert.
w Tote schlagen fester zu als Lebende. Ich habe immer zu tun.
k Klingt sauber, ohne Riss. Danke.
f In deinem Schild steckt ein Nagel aus meinem eigenen. Der hält.
r Daran ist schon mancher zerbrochen. An meinem Schild, meine ich.
@pot_wald
? Was ist drin in deinen Tränken?
= Heilkraut, Quellwasser, ein Löffel Marlenes Honig. Und etwas, das ich Ole erst abnehmen musste.
= Wald, sehr viel Wald, stark eingekocht.
n Ole hat mir Kräuter gebracht. Zwei davon habe ich nie gesehen. Er auch nicht, sagt er.
n Der Kessel hat einen Sprung. Seitdem schmeckt alles ein wenig nach Kupfer. Wirkt aber besser!
w Seit die Spinnen näher kommen, will jeder Gegengift.
k So etwas hilft oft besser als ein Trank. Schlecht für mich, aber wahr.
f Nimm den aus dem oberen Regal. Den rühre ich nur bei Neumond.
r Dagegen habe ich Tropfen. Zehn vor dem Reden.
@pot_sand
? Wie lernt man Alchemie?
= Man verbrennt sich die Finger, dann die Augenbrauen, dann nichts mehr. Nach zehn Jahren.
= Mein Meister sagte: Rühre links herum. Er sagte nie, warum. Ich habe rechts probiert. Einmal.
n Skorpiongift ist teuer geworden. Die Skorpione verhandeln neuerdings mit den Scheren.
n Aus Wüstenrosen lässt sich etwas destillieren, das nach Regen riecht. Die Leute weinen davor.
w Hitze, Durst, Stiche. Die Wüste macht Werbung für mich.
k Eine seltene Zutat, Freundlichkeit. Ich verschließe sie gut.
f Das Fläschchen hier hat keinen Preis. Es ist für dich, falls es ernst wird.
r Ätzend. Und ich kenne mich aus.
@wache_s1
? Dürft ihr hier reden?
= Nein.
= Kurz.
n Der Thron wurde poliert.
n Nichts, was ich sagen dürfte.
w Keine Vorkommnisse.
w Ruhe im Saal.
k (Er nickt, kaum sichtbar.)
f Schön, dass du da bist. Weitergehen.
r Hinaus oder leiser.
@wache_s2
? Tut dir nicht der Rücken weh?
= Doch.
= Seit elf Jahren. Rechts mehr als links.
n Edmund hat geniest. Mitten in der Audienz.
n Der Teppich ist neu. Nicht draufstehen.
w Alles, wo es hingehört. Außer dir.
w Ruhig. So soll es sein.
k Danke. (Er schaut sofort wieder geradeaus.)
f Nach Dienst. Im Krug. Ich zahle.
r Der Saal hallt. Das haben jetzt alle gehört.
@bw_magd
? Was gibt es heute noch zu tun?
= Einkaufen, putzen, kochen, und dann wieder von vorn. Aber heute scheint wenigstens die Sonne auf den Hof.
= Frag lieber, was schon erledigt ist. Das geht schneller.
? Kennst du hier alle Leute?
= Die Gesichter alle. Bei den Namen schummle ich manchmal.
= Seit so viele hergezogen sind, nicht mehr. Früher kannte ich sogar jeden Hund.
n Am Markt sind die Eier schon wieder teurer geworden.
n Bei den Nachbarn zieht es durchs Dach. Seit drei Wochen reden sie davon, es zu flicken.
n Greta hat neue Ware bekommen. Die Schlange ging bis zum Brunnen.
w Die Arbeit läuft nicht weg. Leider.
w Wer früh aufsteht, hat am Markt die Auswahl. Wer spät kommt, hat Rüben.
k Das ist lieb von dir. Das hört man selten.
f Schön, dass du vorbeikommst. Bei dir muss ich wenigstens nichts aufwischen.
r Dafür habe ich heute wirklich keine Zeit.
r So redest du nicht mit mir. Und die Stiefel putzt du dir auch ab.
@bw_waesche
? Was erzählt man sich am Brunnen?
= Dass du viel unterwegs bist. Und dass du oft mit zerrissenem Hemd wiederkommst.
= Zu viel, um es zu glauben, und zu wenig, um es zu vergessen.
? Ist das Wasser nicht kalt?
= Im Winter spürst du nach dem dritten Hemd nichts mehr. Das ist fast angenehm.
= Eiskalt. Aber sauber, und das ist die Hauptsache.
n Jemand hat gestern Nacht am Tor gerufen. Die Wache sagt, es war der Wind.
n Am Fluss liegt morgens Nebel, so dick wie Wolle.
w Blut geht mit kaltem Wasser heraus. Falls du es einmal brauchst.
w Rot färbt ab. Weiß färbt nie ab. Es ist ungerecht.
k Ach, du. Jetzt werde ich noch rot wie das Tuch hier.
f Bring dein Hemd ruhig vorbei. Für dich mache ich das nebenher.
r Pass auf, sonst landet dein Umhang im Farbeimer.
@bw_handwerk
? Wie lange lernt man so ein Handwerk?
= Sieben Jahre, bis man es kann. Danach merkt man, was man alles nicht kann.
= Bis die Finger es allein machen. Dann hast du Zeit, dich über das Wetter zu ärgern.
? Woran arbeitest du gerade?
= An drei Sachen zugleich, und alle hätten gestern fertig sein sollen.
= An etwas, das hält. Schnelle Arbeit bekommst du woanders.
n Seit die Stadt wächst, will jeder zuerst drankommen.
n Hilda hat Eisen bekommen, gutes diesmal. Man hört es am Klang.
n Holger sucht noch Leute mit ruhiger Hand.
w Gutes Werkzeug leiht man nicht aus. Auch nicht dir.
w Erst messen, dann schneiden. Ich habe es andersherum gelernt, frag meinen Daumen.
k Danke. Das nehme ich mit nach Hause.
f Wenn bei dir etwas kaputt ist, komm zuerst zu mir.
r Red du nur. Am Ende stehst du doch hier und brauchst etwas.
@bw_bauer
? Wie steht die Ernte?
= Besser als letztes Jahr. Letztes Jahr kamen erst die Schnecken und dann der Hagel.
= Frag mich, wenn sie in der Scheune liegt. Vorher sage ich nichts, das bringt Unglück.
? Hast du keine Angst vor der Mauer draußen?
= Drinnen ist die Erde schlecht und die Miete hoch. Also bin ich lieber vorsichtig als hungrig.
= Wenn die Krähen verstummen, gehe ich hinein. So einfach ist das.
n Am Waldrand waren wieder Spuren. Groß, und keine Hufe.
n Jorg hat sein Feld neu eingezäunt. Die Hasen lachen darüber.
w Gießen am Morgen, hacken am Abend. Dazwischen hoffen.
w Saat braucht Wasser in der Nähe. Alles andere ist Geduld.
k Das tut gut. Hier draußen redet sonst nur der Wind.
f Nimm dir ruhig eine Rübe. Aber nur eine.
r Steh nicht auf meiner Saat herum, wenn du schon so redest.
@bw_haendler
? Wie laufen die Geschäfte?
= Es wird viel geschaut, viel angefasst und wenig gekauft. Ein normaler Tag.
= Seit die neuen Häuser stehen, viel besser. Leute brauchen Dinge. Viele Leute brauchen viele Dinge.
? Kann ich bei dir etwas kaufen?
= Heute ist alles vorbestellt. Greta und Hilda haben immer etwas für Leute wie dich.
= Meine Ware ist nichts für Abenteurer. Geh zu Greta, die hat Tränke und Brot.
n Die Karren aus dem Süden kommen später als sonst. Keiner sagt, warum.
n Am Osttor nehmen sie jetzt zwei Kupfer für jeden Wagen.
w Der erste Kunde am Morgen bekommt den besten Preis. So hat es meine Mutter gemacht.
w Feilschen ist wie Tanzen. Wer zu schnell ist, tritt dem anderen auf die Füße.
k So nette Kundschaft hätte ich gern jeden Tag.
f Für dich lege ich nächstes Mal etwas zurück.
r Schrei nicht so, du vertreibst mir die Kundschaft.
@bw_traeger
? Ist das nicht schwer?
= Nur der Anfang. Und die Treppen. Und das Ende.
= Man gewöhnt sich daran. Mein Rücken sagt etwas anderes.
? Kommst du viel herum?
= Von Tor zu Tor, zwanzigmal am Tag. Die Welt habe ich trotzdem noch nicht gesehen.
= Bis zur Mauer und zurück. Draußen dürfen andere tragen.
n Am Südtor stehen die Karren heute Schlange.
n In der Taverne ist ein neues Fass da. Ich weiß es, weil ich es getragen habe.
w Mit den Knien heben. Das sage ich jedem, und keiner hört zu.
w Bezahlt wird nach Kisten. Also trage ich zwei auf einmal.
k Danke. Meistens rufen sie mir nur hinterher, ich soll schneller gehen.
f Wenn du mal etwas Schweres hast, sag Bescheid. Einmal umsonst.
r Geh mir aus dem Weg, sonst fällt dir das hier auf den Fuß.
@bw_alt
? Wie war es hier früher?
= Kleiner. Leiser. Und die Suppe war dicker.
= Man schlief mit offener Tür. Heute schläft man mit offenem Auge.
? Hast du einen Rat für mich?
= Trockene Strümpfe. Lach nur, du wirst noch an mich denken.
= Hör zu, wenn die Leute leise werden. Dann kommt das Wichtige.
n Meine Knie sagen, das Wetter schlägt um. Die Knie haben immer recht.
n Die jungen Leute bauen immer höher. Irgendwann sieht man den Himmel nicht mehr.
w Gearbeitet habe ich genug. Jetzt schaue ich zu, das kann ich auch gut.
w Ich sitze, ich schaue, ich merke mir alles. Das ist auch ein Beruf.
k Du bist ein gutes Kind. Ja, auch mit Schwert.
f Komm nachher vorbei, es gibt Suppe. Keine Widerrede.
r In meinem Alter muss man sich das nicht mehr anhören.
@bw_kind
? Was spielt ihr da?
= Fangen! Du bist dran, aber du darfst nicht mit dem Schwert.
= Belagerung. Die Tonne da ist die Burg.
? Hast du schon einmal ein Ungeheuer gesehen?
= Ja! Nein. Aber ich habe eins gehört, unterm Bett.
= Eine riesige Ratte! Die war sooo groß. Vielleicht auch nur so.
n Hinter der Bäckerei wohnt eine Katze, die hat Junge bekommen!
n Die Wache hat gesagt, wir sollen nicht auf die Mauer klettern. Also klettern wir jetzt heimlich.
w Wenn ich groß bin, werde ich Ritter. Oder Bäcker. Wegen dem Kuchen.
w Ich muss gar nichts arbeiten! Nur Holz holen. Und Wasser. Und auf meinen Bruder aufpassen.
k Du bist nett! Darf ich deinen Helm mal aufsetzen?
f Das ist mein Freund! Der ist ein echter Ritter, ich hab es euch gesagt!
r Das sag ich meiner Mama!
r Du bist gemein. Ich spiele jetzt woanders.
@bw_edel
? Lebt es sich gut in diesem Viertel?
= Die Aussicht ist reizend. Der Wind vom Gerber weniger.
= Man hört die Musik aus dem Casino bis spät in die Nacht. Man gewöhnt sich. Oder man geht hin.
? Wart Ihr schon einmal außerhalb der Mauer?
= Einmal, mit einer Kutsche. Wir sind umgekehrt, bevor es staubig wurde.
= In jungen Jahren. Heute lasse ich mir lieber davon erzählen.
n Fortunato soll eine Lieferung bekommen haben, über die er nicht spricht.
n Auf der Burg wird wieder gerechnet. Das heißt nie etwas Gutes für unsere Beutel.
w Man arbeitet nicht, man kümmert sich. Das ist anstrengender, als es klingt.
w Papier, Siegel, Unterschrift. Und am Ende fehlt doch das richtige Siegel.
k Wie aufmerksam. Gute Manieren sind selten geworden.
f Ihr seid bei uns jederzeit willkommen. Auch in Stiefeln.
r So spricht man vielleicht im Wald, aber nicht hier.
@bw_gebet
? Hilft das Beten?
= Es hilft beim Zuhören. Und wer zuhört, hilft irgendwann auch.
= Mir ja. Bei den Bohnen hat es bisher nicht geholfen.
? Wer kommt alles in die Kirche?
= Morgens die Alten, abends die Müden. Und bei Gewitter alle.
= Jeder, der eine Bank zum Sitzen braucht. Wir fragen nicht nach.
n Bruder Anselm sucht eine alte Schrift und hat dabei die halbe Kammer umgeräumt.
n Vor der Kirche hat jemand Blumen abgelegt. Niemand weiß, für wen.
w Kerzen, Kräuter, Kranke. In dieser Reihenfolge, jeden Tag.
w Die Stille am Morgen ist mir die liebste Arbeit.
k Friede sei mit dir. Und eine gute Mahlzeit, du siehst dünn aus.
f Für dich brennt hier immer ein Licht.
r Ich vergebe dir. Aber ich merke es mir auch.
@bw_bettler
? Wie bist du auf der Straße gelandet?
= Langsam. Dann ganz schnell.
= Erst war das Schiff weg, dann das Geld, dann die Freunde. Die Freunde waren am schnellsten.
? Was weißt du, was andere nicht wissen?
= Welche Türen nachts offen stehen. Keine Sorge, ich gehe nur zum Schlafen hinein.
= Dass die Reichen kleinere Münzen geben als die Armen.
n Nachts geht einer mit Kapuze durch die Gassen. Redet mit niemandem.
n Bernd legt abends das alte Brot vor die Tür. Aber das weißt du nicht von mir.
w Dasitzen und freundlich schauen. Versuch das einmal zehn Stunden lang.
w Früher habe ich Segel geflickt. Heute flicke ich mich.
k Ein gutes Wort wärmt auch. Eine Münze allerdings noch mehr.
f Wenn ich etwas höre, das dich angeht, erfährst du es zuerst.
r Tritt nur zu. Tiefer als bis zum Boden geht es nicht.
@bw_gaukler
? Kannst du mir einen Trick zeigen?
= Schau auf meine linke Hand. Siehst du? Genau das war der Fehler.
= Ich habe gerade deine Münze verschwinden lassen. Nur ein Scherz. Schau trotzdem nach.
? Kann man davon leben?
= Von Kindern bekommt man Lachen, von Erwachsenen Kupfer. Satt wird man nur von einem.
= Montags nicht. Am Markttag wie ein Fürst.
n Im Casino lassen sie mich nicht mehr hinein. Angeblich habe ich zu flinke Finger.
n Lukas hat ein neues Lied. Es ist dreimal so lang wie das alte.
w Üben, fallen lassen, aufheben. Der Rest ist Lächeln.
k Verbeugung! Und das ganz ohne Hut in der Hand.
f Dir verrate ich irgendwann, wie das mit dem Ei geht.
r Oh, ein Zwischenrufer. Von denen lebe ich.
@bw_nacht
? Was siehst du auf deiner Runde?
= Katzen, Laternen und Leute, die behaupten, sie hätten nur frische Luft gebraucht.
= Die Stadt, wenn sie nicht hinschaut. Da ist sie am schönsten.
? Hast du nachts nie Angst?
= Vor der Dunkelheit nicht. Vor dem, was still darin steht, schon.
= Einmal bin ich vor meinem eigenen Schatten weggelaufen. Er war schneller.
n Vorige Nacht brannte in der Kirche lange Licht.
n Um zwei Uhr ist es am stillsten. Dann hört man sogar den Fluss.
w Acht Viertel, eine Runde, jede Nacht. Der Weg wird mir nie langweilig.
w Tagsüber schlafe ich. Sag das den Kindern in meiner Gasse.
k Danke. Um diese Zeit freut man sich über jedes Wort.
f Wenn du nachts Hilfe brauchst, ruf laut. Ich bin nie weit weg.
r Leiser. Hier schlafen Leute.
@bw_wache
? Was passiert am Tor so alles?
= Karren rein, Karren raus. Und dazwischen Leute, die ihren Schlüssel suchen.
= Meistens nichts. Dafür stehe ich hier.
? Darf ich auf die Mauer?
= Nein. Und bevor du fragst: Auch nicht, wenn du ganz nett bittest.
= Frag den Hauptmann. Der sagt auch nein, aber mit mehr Worten.
n Wölfe sind näher an der Straße als sonst.
n Vorgestern wollte einer mit drei Hühnern im Mantel durchs Tor. Eines hat gegackert.
w Zwölf Stunden stehen. Irgendwann kennst du jeden Stein.
w Wer in der Stadt eine Waffe zieht, bekommt es mit uns zu tun. Das gilt auch für Ritter.
k Danke. Man bekommt hier selten ein freundliches Wort.
f Dich lasse ich auch ohne Frage durch.
r Vorsicht. Im Kerker ist noch ein Platz frei.
@fv_dorf
? Mögt ihr keine Menschen?
= Dich kenne ich nicht. Die letzten drei kamen mit Netzen. Gib uns etwas Zeit.
= Manche von uns schon. Die anderen schauen erst, was deine Hände machen.
? Wie baut ihr so etwas aus Wurzeln?
= Langsam. Mein Großvater hat den Bogen am Tor angefangen zu biegen, ich habe ihn fertig gesehen.
= Der Baum macht die Arbeit. Wir sagen ihm nur, wohin.
n Am Markt reden sie wieder über die Häscher. Leise, wegen der Kinder.
n In der Halle hat gestern lange Licht gebrannt.
w Dach flicken, Moos zupfen, Kinder einfangen. Danach fängt der Tag erst an.
w Wer hier wohnt, packt mit an. Auch die mit den kurzen Beinen.
k Hm. Das war nett. Mein Schweif wackelt, schau nicht hin.
f Du darfst wiederkommen. Das sage ich nicht zu vielen mit runden Ohren.
r Genau deshalb machen wir die Läden zu, wenn ihr kommt.
@fv_wald
? Was hörst du im Wald?
= Alles, was du zertrittst. Fang bei den trockenen Ästen an.
= Heute wenig. Und wenn der Wald still ist, geht man besser nach Hause.
? Gibt es gute Stellen zum Sammeln?
= Ja. Und wenn ich sie dir sage, gibt es keine mehr.
= Dort, wo das Moos nass ist. Mehr musst du selbst herausfinden.
n Drei Stiefelspuren am Westweg, schwere Leute. Keine von uns.
n Die Spinnen kommen näher an die Häuser als früher.
w Man nimmt nie alles. Ein Drittel bleibt stehen, immer.
w Gegen den Wind gehen, langsam atmen. Mehr Geheimnis ist da nicht.
k Gut gesagt. Für einen Menschen sogar sehr gut.
f Geh morgen mit mir mit, wenn du leise sein kannst.
r Du bist laut, auch beim Reden.
@fv_markt
? Nehmt ihr Gold von Menschen?
= Gold riecht überall gleich. Wir nehmen es.
= Lieber Salz. Aber gut, Gold geht auch.
? Was verkauft sich am besten?
= Alles, was man ohne Feuer essen kann. Rauch sieht man weit, das mögen wir nicht.
= Körbe und Räucherfisch. Nur nicht im selben Korb.
n Liv aus Waldheim hat einen Gruß geschickt. Das hat hier manche überrascht.
n Zwei Händler aus Rotfurt sind heute nicht gekommen. Sicher nur das Wasser.
w Morgens früh aufbauen, abends alles wieder forttragen. Nichts bleibt draußen, wegen der Waschbären.
k Du darfst einmal probieren. Einmal!
f Für dich gilt der Preis, den ich meiner Schwester mache.
r Meine Ware ist gerade ausverkauft. Für dich jedenfalls.
@fv_fluss
? Kann man mit dem Kahn fahren?
= Der hier hat ein Loch. Ich arbeite daran, seit dem Frühjahr.
= Bis zur Biegung geht es. Dahinter wird das Wasser schnell.
? Was fängt man hier?
= Forellen, wenn du still bist. Schnupfen, wenn nicht.
= Heute drei. Gestern einen Stiefel. Der Stiefel war größer.
n Weiter oben hat jemand einen Baum ins Wasser fallen lassen. Jetzt staut es sich.
n Nachts hört man Ruder, aber am Morgen sind keine Spuren am Ufer.
w Bretter tauschen, Pfosten prüfen, Netze trocknen. Der Fluss macht alles gern kaputt.
k Danke. Das Wasser sagt so etwas nie.
f Wenn du einmal schnell weg musst, klopf bei mir.
r Vorsicht, das Brett unter dir ist das lose.
@fv_alt
? Warum lebt ihr so versteckt?
= Weil man uns in den Städten an der Leine sehen wollte. Das vergisst man nicht in einem Leben.
= Früher hatten wir Häuser am Waldrand. Die stehen nicht mehr.
? Glaubst du, dass es besser wird?
= Ich glaube nichts mehr, ich schaue zu. Du bist immerhin ohne Netz gekommen.
= Die Jungen fragen das auch. Ihnen sage ich ja.
n Meine Ohren sagen Wind aus Westen. Meine Knie sagen Regen.
n Die Steine summen wieder, seit ein paar Nächten. Das taten sie lange nicht.
w Ich passe auf die Kleinen auf. Oder sie auf mich, das wechselt.
k Mit dir kann man reden. Das hätte ich nicht gedacht.
f Komm näher ans Feuer. Ja, du.
r Ich habe schon freundlichere Dachse getroffen.
@fv_kind
? Ist dein Schweif echt?
= Ja! Nicht ziehen! Na gut, einmal streicheln.
= Und deiner? Wo ist deiner? Ist der abgefallen?
? Was spielst du?
= Verstecken. Ich gewinne immer, ich rieche die anderen.
= Mensch und Häscher. Keiner will der Häscher sein.
n Im hohlen Baum wohnt eine Eule, die schimpft, wenn man klopft!
n Sirka hat gelächelt. Ich habs gesehen, ganz kurz!
w Ich muss Pilze zählen. Ich kann bis zwanzig. Dann fange ich wieder an.
k Du bist gar nicht gruselig! Mama hat gesagt, Menschen sind gruselig.
f Das ist mein Mensch! Den hab ich zuerst gesehen!
r Ich beiß dich gleich! Ein bisschen!
@fv_wache
? Lasst ihr jeden herein?
= Jeden, der allein kommt und die Hände zeigt. Du hast beides gemacht.
= Nein. Aber du riechst nicht nach Ketten.
? Kommen die Häscher oft?
= Zu oft. Sie tragen Leder, das nach Öl stinkt. Das hilft uns.
= Bei Neumond. Sie denken, dann sehen wir sie nicht.
n Letzte Nacht ist etwas Großes am Wall entlanggegangen. Kein Mensch.
w Stehen, lauschen, riechen. Für das Sehen ist die Nachtwache da.
w Der Wall lebt. Wenn jemand daran hackt, spüren wir es im Boden.
k Hm. Danke. Geh weiter, sonst merkt noch jemand, dass ich lächle.
f Du brauchst nicht mehr zu rufen. Ich weiß, wann du kommst.
r Noch so ein Satz, und du schläfst draußen bei den Spinnen.
`;
const SAHARIM=`
@mara
? Was hast du gedacht, als du mich gefunden hast?
= Dass du zu blass für die Wüste bist und zu stur für den Tod.
= Die Geier saßen schon da und haben gewartet. Ich habe sie verjagt und mich auf deinen Platz im Schatten gesetzt.
? Welche Pflanze hilft gegen Durst?
= Keine. Aber Aloe kühlt, und ein Kaktusherz hält dich einen halben Tag am Leben.
= Wasser. Alle wollen immer ein Geheimnis hören. Trink, bevor du Durst hast.
n Die Leute kommen mit rissigen Lippen. Ich gebe ihnen Salbe und meinen eigenen Becher.
n Die Wüstenrose blüht. In einem trockenen Jahr ist das selten.
k Du hast Farbe im Gesicht. Das ist mir lieber als jedes Kompliment.
f Die Götter hätten mir schlechtere Patienten schicken können.
r Du hast im Fieber schon Schlimmeres gesagt. Und es dann vergessen.
@aldric
? Was wünschst du dir für Saharim?
= Dass ein Kind aus einem Brunnen trinkt, ohne vorher hinabzusehen, ob noch etwas da ist.
= Ruhe. Aber wer in der Wüste ruht, wird zugeweht.
? Wie ist dein Verhältnis zu Rashan?
= Er ist mein Bruder. Er würde für mich sterben. An manchen Tagen auch umgekehrt.
= Rashan sieht überall Nägel, weil er sich für einen Hammer hält. Ich brauche ihn trotzdem.
n Der Rat streitet über Rationen. Die Männer mit den größten Zisternen reden am lautesten.
n Eine Karawane bringt Seide und schlechte Nachrichten. Die Seide habe ich weitergeschickt.
w Sandfeste steht seit tausend Jahren. Ich habe nicht vor, die Letzte auf der Liste zu sein.
w Mein Volk ist geduldig. Das sollte niemand mit Schwäche verwechseln, auch ich nicht.
k Schöne Worte. Ich wiege sie, wie ich Gold wiege. Diese scheinen echt.
f Du gehörst zu den drei Menschen, vor denen ich seufzen darf.
r Vor dir stand einer, der sprach ebenso. Er fegt jetzt Sand. Vor der Stadt.
r Gib acht. Meine Geduld ist auch rationiert.
@anselm
? Was lehren die Wassertempel?
= Dass Wasser nichts vergisst. Jeder Tropfen war schon Regen, Träne und Meer.
= Gib zuerst dem anderen den Becher. Der Rest ist nur Gesang.
? Was steht in deinen alten Schriften?
= Von Drachen, Walküren und Königen, die zu viel wollten. Die Könige kommen am häufigsten vor.
= Einhörner, Greife, Zentauren. Und viele Ränder, an die jemand Einkaufslisten geschrieben hat.
n Das Becken im Tempel steht tief. Zum ersten Mal sieht man das Mosaik am Grund. Es ist schön. Leider.
n Mehr Beter als Wasser. Ich teile beides, so gut ich kann.
k Mögest du nie allein aus einer Quelle trinken.
f Ich spreche deinen Namen beim ersten Becher am Morgen.
r Auch trübes Wasser wird klar, wenn man es stehen lässt. Ich warte.
@jorg
? Was macht die Ernte?
= Ernte? Du meinst das braune Zeug da? Das war mal grün.
= Wächst nur dicht am Wasser. Und das Wasser wächst gerade nicht.
? Ärgert dich eigentlich alles?
= Schatten ist in Ordnung. Gegen Schatten sag ich nichts.
= Ich schimpfe, damit ich nicht heule. Hilft auch meinem Esel.
n Skarabäen im Speicher. Rollen mir das Korn davon, in Kugeln! Ordentlicher als mein Knecht!
n Hyänen am Zaun. Lachen die mich aus? Die lachen mich aus.
k Hrm. Nimm eine Feige. Bevor die Käfer sie nehmen.
f Du bist einer der wenigen, bei denen ich aufhöre zu schimpfen. Kurz.
r Stell dich hinten an. Vor dir sind noch Sonne, Steuer und Skarabäen dran.
@samira
? Wie lebt es sich so nah an der Wüste?
= Man fegt. Morgens Sand aus dem Haus, abends Diplomaten.
= Eichenhain ist ein Stück Aldmark mit Sonnenbrand. Wir geben uns Mühe.
? Vertraust du den Leuten aus Saharim?
= Ich vertraue Verträgen. Und dem Mann, der sie nachts bewacht.
= Mit den Händlern komme ich gut aus. Mit den Prinzen weniger.
n Der Brunnen hält. Ich lasse ihn trotzdem zweimal am Tag messen.
n Ein Brief aus der Heimat. Drei Seiten Grüße, eine Zeile Sorgen.
w Klein, aber ordentlich. Zwei Tore, ein Markt, genug Bier. Als Vogt will man nicht mehr.
w Die Grenze ist ruhig. Ich sage das mit Holz unter der Hand.
k Höflichkeit aus der Wüste. Das trage ich ins Amtsbuch ein.
f Für dich steht das Tor auch nach Einbruch der Nacht offen.
r In Eichenhain redet man so mit Eseln, und selbst die beschweren sich.
@hakim
? Was verkaufst du so weit im Süden?
= Hering! In der Wüste! Alle haben gelacht, und jetzt stehen sie Schlange!
= Wasser, Tränke, gute Laune. Das Letzte gibt's gratis dazu, sonst geht es schlecht.
? Hast du Heimweh?
= Nach Regen. Ich habe früher über Regen geschimpft, stell dir vor!
= Nur sonntags. Da hat meine Mutter Kohl gekocht. Furchtbaren Kohl.
n Liesel hat ihr Schild größer gemacht als meins. Morgen kommt der Tischler!
n Ein Kamel ist durch den Markt gelaufen, mit einem Käse auf dem Kopf. Niemand vermisst einen Käse.
k Da geht einem ja das Herz auf! Und beinahe die Kasse!
f Dir würd ich sogar das Rezept vom Hering verraten!
r Na, na! Zu lange in der Sonne gelegen, was?
@karim
? Wie bestellt man hier ein Feld?
= Früh raus, Kanal frei, beten, dass der Sand liegen bleibt. In der Reihenfolge.
= Datteln und Zwiebeln. Weizen hab ich versucht. Der Weizen hat gelacht.
n Eine Düne steht jetzt da, wo gestern mein Zaun war.
n Die Palmen haben den Sturm überlebt. Der Schuppen nicht. Ich nehm den Tausch.
k Dank dir. Nimm eine Handvoll Datteln für unterwegs.
f Wenn du Schatten brauchst, setz dich zu mir unter die alte Palme.
r Die Hitze macht aus allen Streithähne. Ich lass dich mal stehen.
@leyla
? Wie kommt eine Aldmärkerin zu Gewürzen?
= Ich habe einmal Zimt gerochen und meinem Mann gesagt, wir ziehen um. Er niest seitdem.
= Pfeffer kaufen, Pfeffer verkaufen, dazwischen kochen lernen. So einfach war das.
n Hinrich hat wieder Hering zwischen meine Nelken gestellt. Das bekommt er zurück.
n Safran ist kaum zu bekommen. Die Karawanen nehmen weniger Umwege in Kauf.
w Es riecht gut, es läuft gut. Beute nehme ich auch, wenn sie nicht nach Hering riecht.
w Aus Sandfeste kommen die besten Kunden. Und die längsten Verhandlungen.
k Süß, aber nicht klebrig. Genau richtig dosiert.
f Du bekommst das Tütchen ohne Aufschrift. Riech erst zu Hause dran.
r Zu scharf angebraten, der Satz.
@amir
? Was erzählen sich die Leute am Brunnen?
= Dass der Vogt schlecht schläft und sein Hund deshalb auch. Der Hund war's, der es verraten hat.
= Alles, sobald ich den Eimer ablasse. Beim Kurbeln schaut mich keiner an.
n Das Seil muss länger werden. Schon das zweite Mal dieses Jahr.
n Riesenskorpion an der Pferdetränke! Das Pferd hat gewonnen!
k Trink! Der Becher ist sauber. Sauberer als vorhin.
f Für dich hol ich es von ganz unten, da ist es am kältesten.
r Gieß dir das lieber über den Kopf, statt mich anzufahren.
@nadia
? Was webst du gerade?
= Eine Wiese. Mit Kühen. Die Leute hier fragen, was das für Kamele sind.
= Den Winter in Aldmark. Mir ging das Weiß aus, jetzt ist es Frühling.
n Eine Dame aus Sandfeste will einen Teppich ohne Muster. Das ist das Schwerste überhaupt.
n Der Sand reibt die Fäden durch. Ich webe jetzt doppelt.
k Das freut mich. Schau, hier ist noch Platz für eine kleine Figur.
f Die Figur neben der Kuh bist du. Du winkst.
r So. Jetzt hab ich mich verzählt. Danke.
@tarik
? Ist der Lehm hier anders als daheim?
= Röter und sturer. Aber er hält das Wasser kühl, da kann die Heimat nicht mithalten.
= Er trocknet, bevor man 'Henkel' sagen kann.
n Schon wieder ein Krug weg, und Bandagen auf der Schwelle. Zahlen die in Stoff?
n Der Ofen braucht hier halb so viel Holz. Die Sonne hilft mit, ob man will oder nicht.
k Ein gutes Wort, das klingt wie ein heiler Krug. Hör mal: pling.
f Deinen Becher habe ich glasiert. Blau. Das mach ich sonst nur zu Hochzeiten.
r Klingt nach einem Sprung in der Schüssel.
@wache_sand
? Bist du gern in Eichenhain?
= Es gibt Schatten, Suppe und selten Tote. Ja.
= Ich wollte ans Meer. Der Schreiber hat 'viel Sand' gelesen und genickt.
n Sandsturm letzte Nacht. Das Osttor klemmt, wir nennen es jetzt Mauer.
n Zwei Händler schwören, eine Düne sei ihnen gefolgt. Beide waren nüchtern.
w Ein gestohlener Hering. Ich habe drei Zeugen und eine Katze in Verdacht.
w Ruhig. Tags zu heiß, nachts zu kalt, dazwischen mein Dienst.
k Danke. Und füll den Schlauch, bevor du rausgehst.
f Wenn du Wache hast, sagst du Bescheid. Ich bringe die Suppe.
r Vogt Aldhelm mag solche Töne nicht. Ich auch nicht.
@jamal
? Was macht eure Datteln so gut?
= Wir singen ihnen vor. Mein Vater sang falsch, die waren auch falsch.
= Die Quelle. Und dass wir warten, bis sie von selbst loslassen.
? Woher kommt das Wasser der Oase?
= Von tief unten. Meine Großmutter sagte, die Wüste weint dort, wo keiner zusieht.
= Das weiß niemand. Wir fragen nicht, wir sagen Danke.
n Eine Karawane hat hier gerastet und zwei Säcke Datteln gegessen. Und bezahlt! Beides wunderbar.
n Die Quelle war heute früh leiser. Ich habe mich hingesetzt und gewartet. Dann kam sie wieder.
k Setz dich in den Schatten, Gast. Die Datteln stehen schon da.
f Mein Haus ist deins. Meine Datteln auch. Nur der Esel gehört meiner Frau.
r Die Sonne sticht. Komm zurück, wenn sie untergeht.
@nasrin
? Was brauche ich für die Wüste?
= Wasserschlauch. Dann noch einen. Und dann reden wir über das, was du vergessen hast.
= Ein Tuch, zwei Schläuche und die Einsicht, dass Mittag keine Reisezeit ist.
n Eine Karawane wollte Seide gegen Wasser tauschen. Ich habe es ihnen geschenkt. Die Seide habe ich trotzdem genommen.
n Die Karotten sind süß dieses Jahr. Die Kamele wissen es leider auch.
w Jede Karawane geht mit vollen Schläuchen. Darauf achte ich mehr als auf die Kasse.
w Gut. Durst kommt nie aus der Mode.
k Noch eine Karotte obendrauf. Für das Lächeln.
f Dir fülle ich den Schlauch selbst. Dann weiß ich, dass er voll ist.
r Kein Grund, trocken zu werden. Davon haben wir genug.
@yasmin
? Was tue ich bei einem Skorpionstich?
= Ruhig bleiben, tief halten, herkommen. Aussaugen ist Unsinn. Dann habe ich zwei Patienten.
= Ein Umschlag aus Wüstenraute, dann schlafen. Kleine Skorpione sind übrigens schlimmer als große.
? Hast du selbst mal Gift genommen?
= Jeden Morgen einen Tropfen. Seit fünfzehn Jahren. Mich beißt nichts mehr freiwillig.
= Einmal, aus Versehen. Ich habe zwei Tage lang Farben gehört.
n Sami bringt mir ständig Skorpione. Lebende. In der Hosentasche.
n Eine neue Schlange, gelb mit schwarzem Ring. Halt Abstand, ich suche das Kraut noch.
k Ein sanftes Gegengift, so ein Satz.
f Ich habe ein Fläschchen gegen alles gemischt, mit deinem Namen drauf.
r Harmlos. Die lauten Tiere sind selten die giftigen.
@tarek
? Schlägst du die Palmen gern?
= Nur die alten. Ich lege vorher die Hand drauf. Man merkt, ob sie fertig sind.
= Nein. Aber aus der letzten wurde eine Wiege. Das tröstet.
? Wozu taugt Palmholz?
= Brücken, Dächer, Türen. Es biegt sich im Sturm und kommt zurück. Mach das mal nach.
= Für alles außer Feuer. Da jammert es nur und raucht.
n Die Brücke am Südufer braucht zwei neue Bohlen. Geh in der Mitte.
n Ein Sturm hat drei Alte umgelegt. Die Kinder klettern drauf herum. Schönes Ende für einen Baum.
k Zäh und freundlich. Wie gutes Holz.
f Für dich schleife ich die Axt zweimal.
r Biegsam bleiben. Sonst brichst du.
@sami
? Wie heißen die Kamele?
= Schnauf, Spucki und Prinzessin! Prinzessin ist ein Junge, aber er weiß es nicht!
= Das da ist Schnauf. Das andere ist auch Schnauf, weil es immer guckt, wenn ich rufe!
n Spucki hat dem Händler auf den Hut gespuckt! Genau in die Mitte!
n Ich hab sieben Skorpione gefangen! Einer ist weg. Lauf lieber nicht barfuß.
w Karawane! Ich bin der Führer, und die Steine sind Kamele, die sind sehr brav!
w Wer am längsten nicht blinzelt. Gegen Schnauf. Ich verlier immer.
k Du darfst einem Kamel einen Namen geben! Aber nicht Schnauf!
f Ich hab ein Kamel nach dir benannt! Das mit den schönen Wimpern!
r Schnauf spuckt gleich! Der versteht alles!
@faris
? Wie viele Brunnen hat Sandfeste?
= Einundvierzig. Achtunddreißig geben Wasser. Gestern waren es noch neununddreißig, bevor ich nachgesehen habe ... nein. Achtunddreißig.
= Mein Vater kannte sie nach dem Klang. Er klopfte an den Rand und wusste, wie tief. Ich kann es auch, aber ich mag nicht mehr klopfen.
? Warum misstraust du den Schreibern?
= Ihre Zahlen sind trocken und stimmen immer. Wasser stimmt nie ganz.
= Wer nie einen Eimer gezogen hat, sollte keinen Eimer zählen.
n Im Kanal unter dem Basar liegt Sand, wo kein Sand sein dürfte. Ich grabe. Langsam.
n Ein Junge hat mir geholfen, die Kette zu ölen. Er hat gefragt, ob er mein Lehrling sein darf. Ich musste mich setzen.
k Du hast Zeit, mir zuzuhören. Das ist viel, bei meinem Tempo.
f Hier, der Schlüssel zum alten Brunnenhaus. Dort ist es kühl. Den hat sonst niemand.
r Schnelle Worte. Stille Wasser wären mir lieber.
@yusuf
? Geht es dir gut?
= Gut, ja, sehr gut, es ist nur warm, findest du nicht, dass es warm ist?
= Ich schlafe schlecht. Die Zahlen, weißt du. Die vielen Zahlen.
? Wie teilst du das Wasser auf?
= Nach Liste. Es steht alles in der Liste. Die Liste ist gerade ... nicht hier.
= Gerecht! Ganz gerecht! Warum fragst du? Hat jemand gefragt?
n Neuigkeiten? Nein. Nichts. Das Tintenfass ist umgefallen, mehr war nicht.
n Der Brunnenmeister will schon wieder die Bücher sehen. Er kommt so oft. So oft.
k Das ist ... danke. Das habe ich gar nicht verdient.
f Ich wünschte, wir hätten uns früher kennengelernt. Viel früher.
r Ja. Ja, da hast du wohl recht. Verzeih.
@rashan
? Was würdest du anders machen als Samira?
= Weniger reden. Wer Wasser stiehlt, verliert die Hand. Danach stiehlt keiner mehr.
= Mauern höher, Gäste kürzer. Sie nennt das unhöflich, ich nenne es Dienstag.
? Verachtest du alle Fremden?
= Nur die, die etwas wollen. Also bisher alle.
= Ein Fremder hat meinen Vater verraten. Du trägst ähnliche Stiefel.
n Die Garde ist zu langsam. Ich habe sie heute früh dreimal um die Mauer laufen lassen. Ich lief mit.
n Meine Schwester gibt wieder ein Essen für Leute, die uns auslachen, sobald sie satt sind.
k Spar dir das für den Hof. Dort sammelt man so etwas.
f Du fällst nicht um, wenn man dich anfaucht. Das achte ich.
r Endlich einer mit Rückgrat. Schade um die Manieren.
@edric
? Wie schwer bist du verletzt?
= Ein Kratzer. Ein tiefer, langer Kratzer. Bitte schau nicht so.
= Ich stehe noch. In Aldmark nennt man das gesund.
? Wie ist es in Aldmark?
= Grün. Im Moment denke ich fast nur an das Wort. Grün.
= Kühl und nass, mit gutem Käse. Ich habe mich über alles drei beschwert, ich Narr.
n Mein Begleiter ist losgeritten, um Hilfe zu holen. Das war vorgestern.
k Du hast Anstand. Ich werde es daheim erzählen, falls ich heimkomme.
f Sollte ich je Söhne haben, bekommt einer deinen Namen.
r Ich bin zu schwach für ein Duell. Betrachte dich als gefordert, später.
@amina
? Wie findest du dich hier zurecht?
= Sterne, Wind, Kot. In der Reihenfolge.
= Jeder Stein hat eine Schattenseite. Merk sie dir, dann hast du eine Karte.
? Arbeitest du gern allein?
= Ja. Nichts gegen dich.
= Allein stirbt man nur einmal.
n Spuren, sechs Leute, schwer beladen. Heute früh. Nicht unsere.
n Der Boden zittert, wenn du still liegst. Probier es.
k Gut. Jetzt leise.
f Du darfst hinter mir gehen. Das darf sonst keiner.
r Lauter, dann wissen es alle. Auch die mit den Speeren.
@veyra
? Wie ist es in Morhaven?
= Still. Man hört dort jeden Gedanken. Auch die, die man besser für sich behält.
= Der Nebel deckt vieles zu. Ihr habt nur Sand, und der gibt am Ende alles wieder her.
? Kann man dir vertrauen?
= Dieselbe Frage stellte mir ein Prinz. Er war sehr höflich. Bis zuletzt.
= Vertrau meinem Vorteil. Er ist zuverlässiger als ich.
n Man hat mir Datteln aufs Zimmer gestellt. Drei. Ich frage mich, für wen die vierte war.
n In diesem Palast haben die Vorhänge Füße. Schau beim Gehen einmal hin.
k Wie erfrischend. Und was kostet es?
f Dir würde ich die Wahrheit sagen, wenn du die richtige Frage stelltest.
r Bezaubernd. Ich merke mir deinen Namen, nicht den Satz.
`;
const MORHAVEN=`
@mara
? Warum trägst du diese Maske?
= Der Schnabel ist voller Kräuter. Außerdem sieht so niemand, wenn ich gähne.
= Patienten sterben ruhiger, wenn sie mich für den Tod halten. Dann ist die Überraschung weg.
? Wie war das, als du mich vom Galgen geschnitten hast?
= Du bist mir auf den Fuß gefallen. Sechs Raben haben sich beschwert.
= Ein Puls, ganz schwach. Ich dachte, ich hätte mich verzählt. Ich verzähle mich bei Toten nie.
n Zwei Neue heute früh. Einer hatte Fieber, der andere nur Angst. Für die Angst habe ich nichts.
n Die Blutegel sind satt. Das ist in dieser Stadt kein gutes Zeichen.
k Rührend. Zunge raus. Nein, wirklich, die ist belegt.
f Dich möchte ich ungern sezieren. Größeres habe ich noch keinem gesagt.
r Das Seil war recht neu. Man hätte es wiederverwenden können.
@aldric
? Wovor fürchtet sich eine Königin?
= (Sie lächelt.) Man hat mich das einmal gefragt. Einmal.
= Vor der Zeit. Sie ist die Einzige, die sich nicht verbeugt.
? Liebst du dein Volk?
= Es gehorcht, und dafür lebt es. Liebe hat noch keinen Winter überstanden.
= Eine seltsame Frage. Liebt der Hirte die Herde, oder zählt er sie?
n Ein Diener hat heute eine Tasse fallen lassen. Es war sehr still danach.
n Die Raben sitzen auf der Nordseite. Sie warten auf etwas. Ich auch.
w Morhaven ist ruhig. Ruhe ist das Einzige, was ich verlange, und das Letzte, was man mir verweigern sollte.
w Man flüstert unten in der Stadt. Ich höre es gern. Wer flüstert, hat noch Respekt.
k Wie hübsch du das gesagt hast. Bleib noch einen Moment stehen, genau dort.
f Es gibt wenige, deren Tod ich bedauern würde. Du hast es auf die Liste geschafft.
r Leiser, mein Ritter. Man soll dich ja noch eine Weile hören können.
r Das vergesse ich. Heute.
@hilda
? Was ist an Moorerz so besonders?
= Wächst im Torf. Schwarz, zäh, stinkt. Rostet nicht.
= Man muss es selbst stechen. Wer es kauft, kauft Schlacke.
? Welche Waffe hilft gegen Moorleichen?
= Speer. Lang. Willst du die nah haben? Eben.
= Speer für die Nassen, Armbrust für die Gepanzerten. Mehr musst du nicht wissen.
n Garde war da. Hat drei Klingen mitgenommen. Bezahlt hat keiner.
n Hab eine Klinge mit Fehler geschmiedet. Für die Garde. Aus Versehen.
w Heiß und unbezahlt. Du zahlst doch?
w Geht. Moorstahl verkauft sich, Moorstahl hält.
k Hm. Rück ans Feuer.
f Die da hinten im Tuch ist nicht für die Garde. Die ist für dich.
r Amboss ist härter als du. Hammer auch.
@bernd
? Erzählst du mir eine Schauergeschichte?
= Ein Kunde kam bei Nebel, kaufte ein Brot und ging. Am Boden war nur Wasser. Und das Brot lag ... hehe. Es lag wieder im Regal.
= Drei Mal klopfte es nachts an der Backstube. Ich rief: Geschlossen! Und von drinnen sagte jemand: Ich weiß. Hehehe. Ach je.
? Was ist in deinem Torfbrot?
= Roggen, Eicheln, Wollgras und ein bisschen Boden. Der gute Boden! Vom trockenen Hügel!
= Frag nicht nach dem Knirschen. Das gehört so.
n Der Nebel stand heute an der Scheibe. Mit Händen, dachte ich. Hehe. Waren Blätter. Bestimmt.
n Der Weizen auf der Torfinsel kommt durch! Ein ganzes Beet! Ich habe fast laut gelacht.
w Man kauft Brot, solange es noch hell ist. Danach backe ich mit dem Rücken zur Wand.
w Mehl ist knapp. Aber hungrig sind sie alle, sogar die, die nicht mehr atmen. Hehe. Nein, Scherz.
k Oh, du hast mich erschreckt! Freundlich war das? Dann noch mal, bitte.
f Bei dir schließe ich die Tür auf, auch wenn es dunkel ist. Du klopfst nämlich warm.
r Huch. Und ich dachte, das Schlimmste kommt immer von draußen.
@otto
? Warum lernst du nicht schwimmen?
= Dazu müsste ich ins Wasser. Da unten sind aber die, die auch nicht schwimmen konnten.
= Zwanzig Jahre Steg, nie nass geworden. Das ist auch eine Leistung.
? Hat dich wirklich eine Moorleiche gepackt?
= Am linken Knöchel! Kalt wie ein Fisch! Der Stiefel hängt daheim überm Bett.
= Fünf Finger, ich habe sie gezählt! Na gut, vier. Einer hing nur noch so.
n Unter der sechsten Planke gluckst es. Ich steh jetzt auf der siebten.
n Ein Irrlicht hat meinen Namen gewusst. Ich hab so getan, als hieße ich anders.
w Keiner im Wasser, keiner aus dem Wasser. Bester Tag seit Langem.
w Ruhig. Sag so was bloß nicht laut.
k Danke dir. Aber komm vom Rand weg, sonst krieg ich Zustände.
f Wenn du bei mir stehst, schau ich fast nie runter.
r Schrei nicht so, davon werden sie unten wach!
@greta
? Woher stammt deine Ware?
= Aus dem Moor, Liebes. Das Moor hat noch nie eine Quittung verlangt.
= Von Leuten, die sie nicht mehr brauchen. Schau nicht so, sie haben nicht protestiert.
? Kennst du die Schmuggelpfade?
= Schmuggel? Ich gehe nur gern spazieren. Nachts. Mit Kisten.
= Zwei Schritte links vom dritten Pfahl. Aber das hast du geträumt.
n Ein Boot kam ohne Fährmann an. Die Ladung war gut.
n Die Garde sucht einen Ring. Ich hoffe, sie findet einen. Diesen hier nicht.
w Ruhig und einträglich. Wie ein Friedhof, nur mit Wechselgeld.
w Alles hat seinen Preis. Deiner steht noch nicht fest.
k Wie lieb. (Ihr Lächeln erreicht die Augen nicht ganz.) Wirklich.
f Bei dir zähle ich das Gold nur einmal nach.
r Merk dir den Satz. Ich merke ihn mir auch, und mein Gedächtnis kostet extra.
@konrad
? Warum dienst du der Königin?
= Sie hat mich angesehen, als ich zwölf war und Dreck unter den Nägeln hatte. Sonst hat das keiner getan.
= Weil sie recht hat. Und wenn sie unrecht hat, dann erst recht.
? Drückt die Dornenrüstung nicht?
= Die Dornen zeigen auch nach innen. Damit man nicht vergisst, gerade zu stehen.
= Schmerz ist nur Haltung, die man noch nicht gelernt hat.
n Drei Flüsterer in der Schenke. Jetzt flüstern sie anderswo.
n Die Königin ist heute über den Hof gegangen. Sie hat genickt. In meine Richtung!
w Wer nichts zu verbergen hat, geht langsam. Du gehst ziemlich schnell.
w Ordnung herrscht. Wo nicht, da gehe ich hin.
k Lob gehört der Königin. Ich gebe es weiter.
f Du dienst gut. Ich würde neben dir stehen, wenn sie es befiehlt. Vielleicht auch sonst.
r Sprich so über mich, wenn du willst. Sprich nie so über sie.
@lukas
? Spielst du auch etwas Fröhliches?
= Das war das Fröhliche. Darin ertrinkt nur einer.
= Ich kannte mal eins. Die Saite dafür ist gerissen.
? Warum singst du für die Toten?
= Weil sie nie zwischendrin reden. Und weil es still wird im Wasser, wenn ich spiele. Hör hin.
= Mein Lehrer liegt da unten. Er hat immer gesagt, ich halte die Töne zu kurz. Ich halte sie jetzt länger.
n Eine neue Strophe. Die einundvierzigste. Ein Fährmann, zwei Töchter, kein Ufer.
n Meine Laute verstimmt sich bei Nebel. Seit gestern stimmt sie. Das macht mir Angst.
k Das klingt fast nach Dur. Entschuldige, ich bin es nicht gewohnt.
f Für dich würde ich ein Lied schreiben, in dem am Ende alle leben.
r Schöner Reim auf Bitterkeit. Den behalte ich.
@anselm
? Was erzählen dir die Raben?
= Wer gestern noch grüßte und heute nicht mehr. Sie sind sehr genau.
= Kolkrabe Ezechiel sagt, du riechst noch nach dem Seil. Er meint es freundlich.
? Finden die Toten hier Ruhe?
= Früher, ja. Ich legte die Hand auf den Stein und spürte Schlaf. Heute spüre ich Warten.
= Nicht alle. Frag mich das lieber nicht unter freiem Himmel.
n Ein Grabstein war warm heute früh. Es schien keine Sonne.
n Die Raben haben die Kapelle verlassen und sind wiedergekommen. Einer weniger.
k Dein Schatten sitzt ruhiger, wenn du freundlich bist. Ich sehe so etwas, mit dem anderen Auge.
f Wenn deine Zeit kommt, spreche ich selbst die Worte. Und ich spreche sie langsam.
r Ezechiel wollte dir ein Auge auspicken. Ich habe Nein gesagt. Diesmal.
@mia
? Wo wohnst du?
= Unter dem vierten Steg, wo das Fass liegt. Da tropft es nur, wenn es regnet. Und wenn nicht.
= Überall! Ich hab elf Verstecke. Zwölf, aber das zwölfte sag ich nicht.
? Wartest du auf jemanden?
= Mama und Papa. Sie sind in den Nebel, Holz holen. Ich hab die Laterne angelassen.
= Man darf im Nebel nicht rufen. Also winke ich. Vielleicht sehen sie's.
n Der dicke Gardist ist durch die Planke gebrochen! Bis zum Bauch! Ich war's nicht. Bisschen.
n Ich hab einen Löffel gefunden. Der ist jetzt mein Schatz.
w Ratte. Man muss von Steg zu Steg, ohne dass einer guckt. Ich gewinn immer.
w Lauschen. Willst du wissen, was die Garde heute isst?
k Hast du ... hast du das wirklich zu mir gesagt? Oder steht wer hinter mir?
f Wenn die Laterne mal aus ist, darf ich dann zu dir?
r Kenn ich schon, solche. Weg bin ich.
@jorg
? Wie bekommst du hier etwas zum Wachsen?
= Nur auf den trockenen Inseln. Eine Handbreit tiefer, und du erntest Schlamm.
= Mit Fluchen und Asche. Asche hält die Fäule ab, Fluchen die Nachbarn.
? Wie wird man die Egel los?
= Salz. Oder man gewöhnt sich. Der hier heißt Günter.
= Stiefel bis zum Knie und nie stehen bleiben. Bei der Garde hilft übrigens dasselbe.
n Moorfäule im Kohl. Der Kohl ist jetzt blau und schaut mich an.
n Eine Ratte hat meine Falle gestohlen. Nicht den Köder. Die Falle.
k Hrm. Dann komm halt auf die trockene Seite.
f Kannst mein zweites Paar Stiefel haben. Sind fast dicht.
r Stell dich zu den Egeln, da passt du hin.
@hedwig
? Welche Kräuter im Moor heilen?
= Sonnentau für den Husten, Heidekraut für den Schlaf. Wasserschierling auch für den Schlaf, aber für den langen.
= Sumpfporst vertreibt die Läuse und die Schwiegersöhne.
? Weißt du etwas über die alte Moorhexe?
= Leiser, Kind. Sie hat mir einmal das Leben gerettet. Und ein andermal nicht das meines Bruders.
= Man soll nicht Hexe sagen. Man soll 'die Nachbarin' sagen. Dann hört sie weg.
n Der Sonnentau hat sich geschlossen, mitten am Tag. Er schmeckt etwas in der Luft.
n Sie haben mein Wollgras zertreten, die mit den Dornen. Es wächst nach. Die nicht.
k Du hast ein warmes Händchen. Sag das der Heide, die mag dich auch.
f Ich habe dir ein Säckchen genäht. Unters Kissen, nicht in die Suppe!
r Ich weiß, welche Kräuter töten. Ich sag's nur, Kindchen.
@berta
? Für wen ist die Kerze am Fenster?
= Für Albrecht. Er hat schon bei Tag den Weg nicht gefunden, der Gute.
= Für meinen Mann. Neulich stand Wasser auf der Schwelle, in der Form von zwei Füßen. Ich habe zwei Kerzen angezündet.
? Wie lange trägst du schon Schwarz?
= Sieben Jahre. Am Anfang aus Trauer. Jetzt ist es, als hielte er mir den Mantel.
= So lange, dass ich mich in Blau nicht mehr erkennen würde.
n Das Wachs wird teuer. Ich spare am Brot, nicht an der Kerze.
n Der Nebel stand gestern still vor meinem Fenster. Ganz lange. Dann ging er.
k Du hättest Albrecht gefallen. Er mochte Leute, die stehen bleiben.
f Wenn du nachts im Moor bist, schau nach meinem Licht. Es brennt auch für dich.
r Ich habe jahrelang mit dem Wasser gestritten. Du bist mir nicht laut genug.
@holger
? Hast du viel zu tun?
= Immer.
= Mehr als mir lieb ist. Ich habe Kindersärge auf Vorrat gebaut und wieder zerlegt. Es sind jetzt Hocker.
? Warum baust du alles aus Erle?
= Fault nicht im Wasser. Ein Sarg, ein Steg, dasselbe Holz. Die Leute gehen auf ihm und liegen in ihm.
= Unter Wasser wird sie hart wie Stein. Menschen macht das Moor weicher.
n Einer hat seinen Sarg vorbestellt und bringt jetzt jede Woche ein neues Kissen.
n Steg vier braucht einen Pfahl. Der alte hat Bissspuren.
k (Er nickt und sieht kurz weniger müde aus.)
f Deinen baue ich nicht. Ich weigere mich.
r Sechs Fuß. Schmale Schultern. Nur so notiert.
@wirt
? Wieso bist du als Einziger hier fröhlich?
= Einer muss ja! Und wer lacht, den hält das Moor für verrückt und lässt ihn in Ruhe!
= Weil ich das Moorbier zuerst probiere! Jeden Morgen! Gründlich!
? Woher hat die Schenke ihren Namen?
= Der Rabe ist ins Fass gefallen! Das Bier war nie besser. Er hängt ausgestopft überm Tresen, prost!
= Mein Großvater fischte ihn aus dem Wasser. Der Rabe schaute ihn an und sagte: 'Bier.' Ehrenwort!
n Man hört, die Garde sucht wieder wen! Ich hab gesagt, hier sind nur Säufer. Hat gestimmt!
n Der Steg unter Tisch drei ist weg! Vorsicht beim Schunkeln!
w Volles Haus! Bei dem Nebel will keiner heim!
w Prächtig! Die Trauernden trinken, die Erben trinken doppelt!
k HA! Noch so ein Satz, und wir sind schon zwei Fröhliche!
f Dein Krug hängt ganz vorn! Neben dem Raben!
r Hoho! Vorsicht, die Falltür ist gleich hinter dir! Scherz! Sie ist unter dir!
@wache_burg
? Was ist jenseits der Brücke?
= Die Burg. Und Leute, die wünschten, sie hätten mich nach dem Rückweg gefragt.
= Dreihundertzwölf Schritte Stein. Auf den letzten zehn wird jeder leise.
? Wie lange dienst du schon?
= Unter dem König, dann unter ihr. Die Brücke ist dieselbe geblieben.
= Lange genug, um zu wissen, wer wiederkommt. Meine Knie wetten mit.
n Zwei gingen gestern hinüber. Einer kam zurück. Er wollte nicht reden.
n Nebel auf dem Moorsee. Bei Nebel zähle ich die Schritte mit, nicht die Leute.
w Niemand ohne Grund. Hast du einen? Gut. Behalt ihn.
w Ruhig. Ich bin alt geworden, weil ich das nie glaube.
k Selten hier. Danke.
f Wenn du drüben bist und es wird zu still, dreh um. Ich lasse das Tor offen.
r Ich bin müde. Verwechsle das nicht mit langsam.
@linde
? Wie gärtnert man auf einem Steg?
= In Kübeln! Erde ist hier kostbarer als Silber. Ich trage sie in der Schürze her.
= Lockern, gießen, hoffen. Und Wasser haben wir ja, weiß der Himmel.
? Welche Pflanze magst du am liebsten?
= Die Sumpfdotterblume. So gelb! Als hätte jemand eine Lampe vergessen.
= Moorbeeren. Sie sehen traurig aus und schmecken nach Sommer.
n Ein Kübel ist ins Wasser gekippt. Heute früh stand er wieder oben. Ich habe Danke gesagt, ins Wasser.
n Drei neue Blüten! Ich habe sie zugedeckt, es wird kalt.
w Man kauft bei mir Setzlinge gegen die Schwermut. Hilft ein wenig.
w Langsam, wie alles, was hier wächst. Aber es wächst!
k Oh, danke. Ich dachte, dir wäre ein Blatt welk geworden, aber nein.
f Ich habe dir einen Topf hingestellt, an die Seite, wo mittags kurz Licht ist.
r Bitte nicht. Sie lassen sofort die Köpfe hängen, siehst du?
@isolde
? Was bringt am meisten ein?
= Krypten. Danach weiß man, warum.
= Ghule zahlen sich aus, Moorleichen summieren sich. Leute bringen am meisten, aber die häng ich nicht mehr aus.
? Hattest du je Mitleid mit einem Ziel?
= Einmal. Es steht als offene Schuld in den Büchern.
= Mitleid rechne ich nach dem Auftrag ab.
n Neue Steckbriefe. Einer sieht dir ähnlich. Zu lange Nase, sonst gut getroffen.
n Alle drei Tage wechseln die Aufträge. Zwei hängen seit Monaten. Frag nicht, wer sie angenommen hatte.
w Der Nebel liefert, ich zahle. Ein ehrliches Geschäft.
w Mehr Köpfe als Kisten. Mach die Beute das nächste Mal kleiner.
k Zur Kenntnis genommen. Es ändert nichts am Satz.
f Wenn je dein Name auf meinem Brett steht, verlege ich den Nagel.
r Ich kenne den Preis für jedes Mundwerk hier. Deins ist günstig.
@edwin
? Warum zeichnest du jede Woche neu?
= Der Pfad nach Dornhag lag gestern links vom Baum. Heute ist da kein Baum. Heute ist da auch kein Links.
= Weil das Moor meine Karten liest und dann etwas anderes macht. Lach nicht!
? Verirrst du dich selbst manchmal?
= Ich gehe nicht mehr hinaus. Zuletzt bin ich drei Tage um mein eigenes Haus gelaufen.
= Nur auf dem Heimweg. Der ist jedes Mal länger.
n Eine Karte hat sich über Nacht zusammengerollt und will nicht mehr auf. Ich respektiere das.
n Die Tinte schimmelt. Der Schimmel bildet eine recht genaue Küstenlinie.
k Oh! Setz dich, aber nicht auf Norden. Norden trocknet noch.
f Für dich markiere ich die Stellen, die bleiben. Es sind vier. Viel mehr hat niemand.
r Vorsicht, die Karten wellen sich bei Geschrei!
@matthes
? Warum sinken deine Pferde nicht ein?
= Breite Hufe, kluger Kopf. Sie prüfen jeden Schritt. Mach das nach.
= Moorblut. Mein Hengst wurde im Nebel geboren und hat nicht gewiehert.
? Was muss ich tun, um zu reiten?
= Karotten mitbringen. Schnauze halten. Warten, bis es dich will.
= Zähm eins, drei Karotten, ohne Hast. Dann reden wir über einen Sattel.
n Die Rappstute frisst nicht. Sie schaut nach Norden. Ich schau nicht nach Norden.
n Garde wollte vier Pferde. Hab gesagt, die beißen. Dann haben sie gebissen. Brave Tiere.
k Hm. Der Hengst hat nicht ausgeschlagen. Heißt was.
f Du riechst nach Stall. Bleib so.
r Den Eimer da. Der Mist muss raus. Passt zu deiner Laune.
@flora
? Worüber redest du mit den Gräbern?
= Mit dem Müller über das Wetter. Mit seiner Frau nur, wenn der Müller nicht zuhört.
= Heute über dich. Reihe drei findet dich nett.
? Macht dir der Friedhof keine Angst?
= Es ist der einzige trockene Fleck der Stadt! Hier will man doch hin, am Ende sogar für immer.
= Die Lebenden trampeln auf der Heide herum. Die Toten nie.
n In Reihe sieben ist die Erde locker. Ich hatte da gar nicht geharkt.
n Heidekraut blüht auf dem Grab vom alten Zöllner. Er hat sich also doch noch beruhigt.
k Wie lieb! Das erzähle ich nachher herum. Leise, versteht sich.
f Ich habe dir ein schönes Plätzchen ausgesucht. Morgensonne! Hat noch viel Zeit, hoffe ich.
r Pssst! Jetzt hat sich der Pfarrer umgedreht.
@baldur
? Wie baut man eine Stadt ins Wasser?
= Pfahl neben Pfahl. Viertausendachthundertneun. Und der vor der Schenke steht SCHIEF!
= Erle rammen, bis es nicht mehr weitergeht, und dann noch drei Schläge. Die drei Schläge sind die Kunst.
? Versinkt die Stadt?
= Einen Daumen im Jahr. Ich habe das eingeplant! Für zweihundert Jahre! Dann ist es deren Problem!
= Nur der Teil, den mein Vorgänger gebaut hat.
n Jemand hat an Steg sechs genagelt. GENAGELT! Man dübelt!
n Ein Pfahl fehlt. Kein Bruch. Einfach fort. Wer stiehlt einen Pfahl, und womit?
k Gerade heraus, im Lot, gut. So mag ich das.
f Dein Haus bekommt die Pfähle, die ich für meines aufgehoben habe.
r Verdammt noch eins, jetzt muss ich neu messen!
@wenda
? Heiltrank oder Gift, wie unterscheidest du das?
= Am Kunden.
= Rot hilft, grün hilft den Erben. Oder war es andersherum? Schau nicht so, ich mach Spaß.
? Hast du jemals jemanden vergiftet?
= Nie jemanden, der bezahlt hat.
= Mich selbst, dreimal. Das zweite Mal war sogar lecker.
n Die Garde hat eine Vorkosterin gesucht. Sie hat gefragt, ob ich eine empfehlen kann. Ich!
n Mein Bilsenkraut blüht. Nicht dran riechen, außer du willst fliegen.
w Husten im Herbst, Rache im Frühling. Ich habe das ganze Jahr zu tun.
w Gut. Die Toten beschweren sich nicht, die Geheilten zahlen.
k Oh, süß. Davon wird mir fast übel, und ich vertrage viel.
f Aus meinem eigenen Becher darfst du trinken. Das darf sonst niemand. Zu Recht.
r Mutig. Du hast vorhin die Flasche da angefasst, oder?
@wache_s1
? Wonach hältst du Ausschau?
= Kähne ohne Licht. Und Leute, die mir erzählen, sie gingen nur spazieren.
= Schmuggler. Sie sind schneller als ich, aber ich kenne die losen Bretter.
n Eine Kiste trieb am Südsteg. Leer, aber noch warm.
n Das Kind unter den Stegen hat mir eine lange Nase gezeigt. Ich habe nichts gesehen.
w Zwei Kähne letzte Nacht. Einen habe ich. Der andere hat mich fast.
w Still. Entweder schlafen sie oder sie sind besser geworden.
k Gut zu hören. Pass am Eck auf, da fehlt ein Brett.
f Falls du mal schnell ein Boot brauchst: Ich drehe um Mitternacht die Runde andersherum.
r Vorsicht. Die Stege sind schmal und ich bin breit.
@wache_s2
? Was ist das für ein Knochen an deinem Hals?
= Rabe. Bringt Glück. Er hatte keins.
= Wer am Galgenplatz steht, braucht etwas, woran er sich festhält.
n Das Seil war heute früh geknotet. Kein Knoten, den ich kenne.
n Sieben Raben. Sonst sechs.
w Ruhig. Die da oben hängen, stören nicht.
w Nichts. (Er berührt den Knochen.)
k Hm. Gut.
f Hier. Der zweite Knochen. Trag ihn links.
r Nicht hier. Sie hören zu.
@gerwald
? Was ist mit deinen Rüben los?
= Sie wachsen alle vom Wald weg. Alle. Ich würde auch, wenn ich könnte.
= Krumm wie Finger. Schmecken aber. Meistens.
? Was weißt du über das Dornengrab?
= Mein Hund ist hingelaufen. Er kam wieder und bellt seitdem rückwärts.
= Genug, um einen Umweg zu machen. Einen halben Tag, jede Woche.
n Der Zehnt wird abgeholt. Ich habe die krummsten Rüben nach oben gelegt.
n Die Raben sitzen auf der Vogelscheuche. Auf ihrer Schulter, wie alte Freunde.
k Das tut gut. Nimm eine Rübe. Die da schaut fast gerade aus.
f Wenn es dunkel wird, klopf bei uns. Dreimal kurz, dann mach ich auf.
r Hab schon genug Schiefes auf dem Feld.
@margit
? Lohnt sich ein Laden so nah am Wald?
= Fackeln, mein Schatz. Fackeln gehen hier weg wie nichts. Jeder weiß warum, keiner sagt's.
= Wer nach Dornhag kommt, hat sich verlaufen. Und wer sich verlaufen hat, zahlt.
n Einer hat zwanzig Fackeln gekauft und ist zum Dornengrab. Ich habe die nächsten zwanzig schon bestellt.
n Der Zehnteintreiber hat eine Karotte probiert. Jetzt will er elf von hundert.
w Königin nimmt den Zehnten, Mäuse den Zwanzigsten. Vom Rest leben wir.
k Dafür gibt's die Karotte ohne Loch.
f Für dich lege ich Fackeln zurück. Du bist leider der Typ, der sie braucht.
r Reden kostet nichts, das merkt man bei dir.
@bertolt
? Was ist an Schwarzeiche besonders?
= Glüht drei Tage. Und riecht, als würde sie sich an etwas erinnern.
= Macht die beste Kohle und den schlimmsten Husten.
? Hilft Licht gegen das, was da draußen ist?
= Laternen ja, Fackeln manchmal. Im Dornengrab frisst die Dunkelheit das Feuer. Ich hab's gesehen.
= Es hilft dir, nicht wegzulaufen. Das ist schon viel.
n Der Meiler ist ausgegangen. Hundert Jahre Familie, nie passiert.
n Ich baue eine neue Laterne, mit dickerem Glas. Die alte wurde von außen angehaucht.
k Danke. Hab Ruß im Bart und jetzt ein Grinsen dazu.
f Meine erste Laterne hängt noch. Wenn du heimwillst, geh drauf zu.
r Verbrenn dich nicht dran.
@runa@dorn
? Flüstern die Bäume wirklich?
= Ehrlich! Meistens 'nicht'. Ich weiß nur nie, was nicht.
= Nachts. Einer hat meinen Namen gesagt. Den hab ich stehen lassen.
? Wie fällt man eine Schwarzeiche?
= Zwei Äxte, die erste wird stumpf. Dann entschuldigst du dich und nimmst die zweite.
= Von Süden, bei Licht, und niemals die, auf der kein Rabe sitzt.
n Ein Baum lag heute früh quer. Gefällt. Von keinem von uns.
n Meine Axt steckte im Stamm, als ich kam. Ich hatte sie mit heimgenommen.
k Hart außen, was? Aber gutes Holz drunter. Kenn ich.
f Mit dir würde ich auch nachts in den Wald gehen. Ungern. Aber mit dir.
r Da splittert's ja gleich.
@liese
? Wozu sammelst du Rabenfedern?
= Für Flügel! Ich brauch noch neunhundert. Dann fliege ich Mama einkaufen!
= Die schwarzen bringen Glück, die mit Weiß bringen Post. Hat Agnes gesagt!
n Ein Rabe hat mir einen Knopf geschenkt! Einen silbernen! Ich hab ihm eine Rübe gegeben!
n Im Wald hat jemand gesungen. Ich bin NICHT hingegangen. Lob mich!
w Ich bin der Rabenkönig, krah! Du musst dich verbeugen!
w Federn zählen. Dreiundzwanzig, vierundzwanzig, achtzig!
k Dann kriegst du die ganz glänzende! Die ist die beste!
f Du kriegst auch Flügel! Ich mach dir große!
r Krah! Das heißt was Schlimmes! Frag nicht!
@wilma
? Wie lebt es sich an der Grenze?
= Man schläft mit einem Auge offen, und das schaut nach Schwarzwall. Nichts für ungut.
= Eichenhain ist klein, aber hier darf man laut lachen. Drüben, hörte ich, nicht.
n Eine Familie kam nachts über das Moor. Sie haben als Erstes gefragt, ob sie Licht machen dürfen.
n Die Patrouille hat Dornen am Grenzstein gefunden. Frische.
k Du bist aus Schwarzwall und trotzdem nett. Das muss ich erst mal verdauen.
f Komm rein, ich habe Suppe. Und schau, die Vorhänge sind offen. Das geht hier.
r Da ist er ja, der Ton von drüben.
@rike
? Handelst du auch mit Leuten aus Schwarzwall?
= Gold ist Gold. Ich beiß bei eurem nur zweimal drauf.
= Mit allen, die vor Sonnenuntergang wieder weg sind.
n Moorstahl kommt keiner mehr durch. Jemand kauft alles vorher auf.
n Einer wollte mir eine Karte vom Moor verkaufen. Von letzter Woche. Wertlos, sagt er selbst.
w An der Grenze zahlt jeder ein bisschen zu viel. Ich beschwere mich nicht.
w Gut, solange die Straße offen ist. Also frag morgen noch mal.
k So kriegt man mich nicht. Oder doch, ein Stück.
f Für dich mach ich auch nach Sonnenuntergang auf.
r Und dafür kommst du den ganzen Weg durchs Moor?
@jost
? Wie bist du hier gelandet?
= Zu Fuß, durchs Moor, mit nichts als dem Hammer. Den hab ich dann verkauft. Den Hammer, stell dir vor.
= Drüben hatte ich eine Werkstatt. Dann gefiel der Königin eine Klinge und ich ihr nicht.
n Der Schmied hier lässt mich manchmal den Blasebalg treten. Das sind die guten Tage.
n Jemand hat mir Stiefel hingestellt. Fast meine Größe. Ich weine nicht, das ist der Rauch.
k Du redest mit einem alten Mann. Da ist die Münze schon fast egal. Fast.
f Hätte ich noch eine Esse, bekämst du meine beste Klinge.
r So haben sie drüben auch geredet. Daran gewöhnt man sich, das ist ja das Schlimme.
@oswin
? Für wen brennst du deine Kohle?
= Für Aldmarks Schmieden und für kalte Stuben. In der Reihenfolge, in der sie zahlen.
= Früher für die Legion. Heute frage ich vorher.
n Der Wind trägt den Moornebel herüber. Dann glost der Meiler grün. Ich geh dann heim.
n Man will mehr Kohle. An der Grenze heißt das nie etwas Gutes.
k Für einen von drüben gar nicht übel.
f Setz dich an den Meiler. Hier friert dir keiner die Worte ein.
r Ich hab gelernt, bei dem Ton wegzuhören.
@ella
? Welche Blumen pflanzt du?
= Alle, die ich finde! Die gelben kommen von drüben. Die können nichts dafür!
= Gänseblümchen! Um den ganzen Grenzstein! Damit er nicht so böse aussieht!
n Papa sagt, aus Schwarzwall kommen nur schlimme Leute. Bist du schlimm?
n Ein Rabe hat eine Blume gegessen und dann geniest!
w Grenzwache! Halt! Du darfst durch, wenn du ein Tier nachmachst!
w Ich bringe Steinen das Blühen bei. Sie sind noch nicht so gut.
k Dann bist du gar nicht schlimm! Ich sag's Papa!
f Du kriegst einen Kranz! Halt still, der rutscht!
r Papa hatte recht.
@kral
? Was macht ein Kanzler den ganzen Tag?
= Er unterschreibt, was andere nicht gelesen haben. Eine unterschätzte Kunst.
= Ich halte Ihrer Majestät den Rücken frei. Man sieht von dort übrigens sehr viel.
? Was hältst du von der Königin?
= Sie ist unersetzlich. Das sagt man über jeden, bis zur Beerdigung. Ein Scherz, natürlich.
= Ich bewundere sie. Laut und bei jeder Gelegenheit.
n Die Steuern sind da, vollständig. Es ist rührend, was Menschen in den Wänden aufbewahren.
n Es hat jemand nach dir gefragt. Ich sagte, du seist ein Freund. Du schuldest mir also etwas.
k Charmant! Man möchte dir beinahe glauben.
f Wir verstehen uns. Das ist selten und auf Dauer meist gefährlich.
r Wie unverblümt. Der Galgen hat deiner Zunge nicht geschadet, sehe ich.
@agnes
? Warum nennt man dich eine Hexe?
= Weil die Kinder wieder aufstehen. Das hat ihnen Angst gemacht, mehr als das Fieber.
= Ich lebe allein, ich kenne Kräuter, ich habe eine Katze. Anderswo wäre ich nur eine alte Frau.
? Wie heilst du die Kinder?
= Sauberes Wasser, Weidenrinde, und ich bleibe die Nacht über da. Das Letzte hilft am meisten.
= Ich frage sie, wo es wehtut. Du glaubst nicht, wie selten das jemand macht.
n Eine Mutter hat mir nachts Eier hingelegt. Tagsüber wechselt sie die Straßenseite. Ich verstehe sie.
n Der kleine Sohn vom Köhler läuft wieder! Schief, aber er läuft!
k Du redest so freundlich, dass ich zur Tür schaue, ob noch jemand kommt. Verzeih.
f Bei dir zittern mir die Hände nicht. Siehst du? Ganz ruhig.
r Bitte. Ich gehe ja schon. Ich will keinen Ärger.
`;
// ---- Texte einlesen ----
const lese=txt=>{const T={};let c=null,q=null;for(const z of txt.split('\n')){const s=z.trim();if(!s)continue;if(s[0]==='@'){c=T[s.slice(1)]={q:[],n:[],w:[],k:[],f:[],r:[]};q=null;continue;}
 const m=/^([?=nwkfr])(?:\[(\d+)-(\d+)\])? (.+)$/.exec(s);if(!m||!c){console.warn('Dialogzeile nicht lesbar:',s);continue;}
 const e={t:m[4],a:m[2]?+m[2]:-1,b:m[3]?+m[3]:999};if(m[1]==='?')c.q.push(q={t:m[4],a:[]});else if(m[1]==='=')q&&q.a.push(e);else c[m[1]].push(e);}return T;};
const B=lese(BASIS),R=G.WORLD==='saharim'?lese(SAHARIM):G.WORLD==='morhaven'?lese(MORHAVEN):{};
G.TALK={basis:B,reich:R};
const wt=s=>G.wtx?G.wtx(s):s;
// eigene Texte des Reichs bleiben unverändert, in Basistexten werden nur Namen angepasst
// Namen, die in anderen Reichen anders lauten (z. B. Bernd heißt in Saharim Bashir)
const NAMEN={Bernd:'bernd',Hedwig:'hedwig',Jorg:'jorg',Mara:'mara',Lukas:'lukas',Edmund:'wache_s1',Anselm:'anselm'};
const NRX=new RegExp('(?<![A-Za-zÄÖÜäöüß])('+Object.keys(NAMEN).join('|')+')(?=s?(?![A-Za-zÄÖÜäöüß]))','g');
const namen=n=>s=>{if(G.WORLD==='aldmark')return s;s=s.replace(NRX,k=>{const p=G.npcById(NAMEN[k]);return p&&p.short||k;});return n.id==='hilda'&&G.WORLD==='saharim'?s.replace('Wölfe','Hyänen'):s;};
const satz=n=>{const k=n.id+'@'+(n.town||'');if(R[k]||R[n.id]&&!(n.id==='runa'&&n.town==='dorn'))return{d:R[k]||R[n.id],w:s=>s};const d=B[n.id]||n.volk&&B['fv_'+n.volk]||n.bw&&B['bw_'+n.bw];return d?{d,w:namen(n)}:null;};G.talkOf=satz;
// ---- Auswahl: nie zweimal hintereinander derselbe Satz ----
const zuletzt={};
const nimm=(key,L)=>{const m=G.P?G.P.main||0:0;let A=L.filter(e=>typeof e==='string'||(m>=e.a&&m<=e.b));if(!A.length)return null;
 if(A.length>1)A=A.filter(e=>(e.t||e)!==zuletzt[key]);const e=G.pick(A),t=e.t||e;zuletzt[key]=t;return t;};
// ---- Allgemeine Antworten, passend zur Art der Figur ----
const HEIL=new Set(['mara','brann','eira','wenda','wendla','yasmin','agnes','moorhexe','kraut']);
const art=n=>n.child?'kind':HEIL.has(n.id)?'heil':G.isGuard(n)?'wache':/^inn_|^wirt$/.test(n.id)?'wirt':'volk';
const WUND={kind:['Du blutest ja! Tut das weh? Darf ich mal gucken?','Iiih! Geh schnell zur Heilerin!'],
 heil:['Hinsetzen. Sofort. Und trink einen Heiltrank, bevor du mir vom Stuhl fällst.','Damit läufst du herum? Trink etwas Heilendes und ruh dich aus.'],
 wache:['So lasse ich dich ungern weiter. Trink einen Heiltrank.','Du schwankst. Geh zu einer Heilerin, das ist ein guter Rat.'],
 wirt:['Himmel, setz dich! Ein Heiltrank und ein Bett, in der Reihenfolge.','Du tropfst mir den Boden voll. Such eine Heilerin, dann reden wir.'],
 volk:['Du siehst furchtbar aus. Geh zu einer Heilerin, bevor du umkippst!','Setz dich hin und trink einen Heiltrank. So kommst du nicht weit.','Das muss jemand verbinden. Und zwar bald.']};
const NACHT={kind:['Ich kann nicht schlafen. Unterm Bett ist was!','Psst! Ich darf gar nicht mehr draußen sein!'],
 heil:['Krankheiten halten sich nicht an Uhrzeiten.','Manche Kräuter pflückt man nur bei Mond.'],
 wache:['Meinen Dienst. Und du? Nachts ist es draußen gefährlich.','Ich wache, damit die anderen schlafen. Geh nicht zu weit vom Licht weg.'],
 wirt:['Ich schließe erst, wenn der Letzte geht. Meistens bin das ich.','Einer muss ja die Krüge spülen.'],
 volk:['Der Schlaf will heute nicht. Also laufe ich ein Stück.','Dasselbe könnte ich dich fragen. Bleib beim Licht, nachts kommen sie heraus.','Noch schnell etwas erledigen, dann ab ins Bett.']};
const ORT={kind:['Hier heißt es {O}! Papa sagt, da sind Biester mit Stufe {a} bis {b}! Ich darf da nie hin!'],
 wache:['{O}: Biester von Stufe {a} bis {b}. Geh nur, wenn du dem gewachsen bist.'],
 volk:['{O} heißt die Gegend, und Biester von Stufe {a} bis {b} streifen hier umher. Pass auf dich auf.','Nichts für Träumer, die Gegend. {O}, da schleicht herum, was Stufe {a} bis {b} hat.','Man hört nachts einiges. {O}, das heißt Stufe {a} bis {b}. Nimm Tränke mit.']};
const ZIEL={kind:['Oh, ein echter Auftrag! {t} {w}'],wache:['Davon habe ich gehört. {t} {w}'],
 volk:['Ich weiß nur so viel: {t} {w}','Lass mich überlegen. {t} {w}','Wenn du mich fragst: {t} {w}']};
const RICHT=['Norden','Nordosten','Osten','Südosten','Süden','Südwesten','Westen','Nordwesten'];
const weg=to=>{const dx=(to.x-G.P.x)/G.TILE,dy=(to.y-G.P.y)/G.TILE,d=Math.hypot(dx,dy);if(d<6)return 'Das ist gleich hier.';const h=RICHT[Math.round((Math.atan2(dx,-dy)*180/Math.PI+360)%360/45)%8];return `Von hier aus nach ${h}, etwa ${d<100?Math.round(d/5)*5:Math.round(d/50)*50} Meter.`;};
const EREIG=['Hast du schon gehört? {e}.','Alle reden davon. {e}.','Streich dir das im Kalender an. {e}.'];
const PREIS=['Auf dem Markt reden alle davon: {e}.','Wer Handel treibt, sollte es wissen: {e}.'];
const fuell=(s,o)=>s.replace(/\{(\w)\}/g,(_,k)=>o[k]==null?'':o[k]).replace(/\s+/g,' ').trim();
const neu=(n,T,tx)=>{const ev=G.eventList?G.eventList():[],pr=G.priceList?Object.keys(G.priceList()):[],x=Math.random();
 if(ev.length&&x<.3)return fuell(nimm('ereig',EREIG),{e:G.pick(ev)});if(pr.length&&x<.5)return fuell(nimm('preis',PREIS),{e:G.pick(pr)});
 return T&&T.n.length?tx(T.n,'n'):null;};
// ---- Die Antwortmöglichkeiten um eigene Texte ergänzen ----
const fragNr={};
const alt=G.chatOpts;
G.chatOpts=n=>{const o=alt(n);if(!Array.isArray(o)||!n)return o;const S=satz(n),T=S&&S.d,a=art(n),aus=(M)=>M[a]||M.volk;
 const tx=(L,k)=>{const t=nimm(n.id+k,L);return t==null?null:S.w(t);};
 for(const op of o){const fb=op.fb,basis=()=>wt(fb?fb():'');let f=null;
  if(op.topic==='kind')f=()=>T?(G.affOf(n.id)>=30&&T.f.length&&Math.random()<.6?tx(T.f,'f'):tx(T.k,'k')):null;
  else if(op.topic==='rude')f=()=>T?tx(T.r,'r'):null;
  else if(op.topic==='news')f=()=>neu(n,T,tx);
  else if(['realm','trade','guard','child'].includes(op.topic))f=()=>T&&T.w.length?tx(T.w,'w'):null;
  else if(op.topic==='hurt')f=()=>nimm('wund'+a,aus(WUND));
  else if(op.topic==='night')f=()=>nimm('nacht'+a,aus(NACHT));
  else if(op.topic==='place')f=()=>{const r=G.regionOf({x:G.P.x,y:G.P.y});return r&&r.r?fuell(nimm('ort'+a,aus(ORT)),{O:wt(r.n),a:r.r[0],b:r.r[1]}):null;};
  else if(op.topic==='obj')f=()=>{const ob=G.objective();if(ob&&ob.to&&ob.t.startsWith('Sprich mit')&&Math.hypot(ob.to.x-n.x,ob.to.y-n.y)<4)return 'Da bist du bei mir richtig. Frag nur.';return ob&&ob.t?fuell(nimm('ziel'+a,aus(ZIEL)),{t:ob.t.replace(/[.!]$/,'')+'.',w:ob.to?weg(ob.to):''}):null;};
  let fertig=null;op.fb=()=>fertig||(fertig=(f&&f())||basis());}
 if(T&&T.q.length){const i=(fragNr[n.id]||0)%T.q.length,q=T.q[i];
  let w=null,p=o.findIndex(x=>!['quest','obj','side'].includes(x.topic));if(p<0)p=o.length;
  o.splice(p,0,{t:S.w(q.t),tone:'n',topic:'eigen',fb:()=>{if(!w)w=tx(q.a,'q'+i);fragNr[n.id]=i+1;return w;}});}
 return o;};
})();
