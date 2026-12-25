'use strict';
// ---------- Name des Helden ----------
// Der Name steht als P.name im Spielstand und ist freiwillig. Ohne Namen klingt alles wie früher.
// P.nk merkt sich je Figur, ob sie den Namen kennt: 1 = hat dich schon getroffen, 2 = hat ihn schon benutzt oder gehört.
// Beim ersten Treffen bist du also noch fremd, ab dem zweiten kennt man dich.
// {N} steht in allen Texten hier für den Namen. Der Name wird nie gebeugt und nie mit einer Anrede verbunden,
// die ein Geschlecht voraussetzt.
(()=>{
const G=window.G,MAX=16;
const putzen=s=>String(s==null?'':s).normalize('NFC').replace(/[^\p{L}\p{M}\p{N} .'’_-]/gu,'').replace(/\s+/g,' ').replace(/^[ .'’_-]+/,'').slice(0,MAX).trim();
const name=()=>G.P&&typeof G.P.name==='string'?putzen(G.P.name):'';
const mit=s=>s.replace(/\{N\}/g,()=>name());
const pick=a=>a[Math.floor(Math.random()*a.length)];
const streu=s=>{let h=0;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return h;};
const nk=()=>G.P.nk||(G.P.nk={});
const kennt=n=>!!name()&&!!n&&(nk()[n.id]>0||G.affOf(n.id)>=30);

// Stellen in vorhandenen Texten, an denen der Name besser passt als der alte Wortlaut
const STELLEN=[
 ['„Dein Werk ist unvollendet“','„{N}, dein Werk ist unvollendet“'],
 ['Ein Fremder aus dem Sand ist zu einem Sohn Saharims geworden.','{N}, einst fremd im Sand, gehört nun zu Saharim.'],
 ['Ganz Eldmar wird deinen Namen kennen.','Ganz Eldmar wird den Namen {N} kennen.'],
 ['Im Armenviertel spricht man deinen Namen mit Dankbarkeit.','Im Armenviertel spricht man den Namen {N} mit Dankbarkeit.'],
 ['flüstern deinen Namen …','flüstern deinen Namen: {N} …'],
 ['Die Raben singen deinen Namen.','Die Raben singen deinen Namen. „{N}“, immer wieder „{N}“.'],
 ['„Meine Klinge gehört Saharim, Fürstin.“','„Ich bin {N}. Meine Klinge gehört Saharim, Fürstin.“'],
 ['„Ich bin hier, um zu helfen. Mehr nicht.“','„Ich heiße {N} und bin hier, um zu helfen. Mehr nicht.“'],
 ['Edda sagt, die Walküren hätten dich verschmäht.','Edda nennt dich {N} und sagt, die Walküren hätten dich verschmäht.'],
 ['Wenn ich deinen Namen singe','Wenn ich „{N}“ singe'],
 ['Ich habe deinen Namen in den Amboss geritzt.','Ich habe „{N}“ in den Amboss geritzt.'],
 ['trägt ein Hügel deinen Namen.','trägt ein Hügel den Namen {N}.'],
 ['Ich spreche deinen Namen beim ersten Becher am Morgen.','„Auf {N}!“ Das sage ich beim ersten Becher am Morgen.'],
 ['Sollte ich je Söhne haben, bekommt einer deinen Namen.','Sollte ich je Kinder haben, heißt eines davon {N}.'],
 ['Wenn je dein Name auf meinem Brett steht','Wenn je „{N}“ auf meinem Brett steht']];
const stellen=t=>{if(typeof t!=='string'||!name())return t;for(const [a,b] of STELLEN)if(t.includes(a))t=t.split(a).join(mit(b));return t;};

// Aus „Danke, Fremder.“ wird „Danke, Akuma.“ – „Ritter“ und „Held“ bleiben in der Hälfte der Texte stehen
const ANREDE=/(^|[.!?…*“] |, |Und )(Fremder|mein Freund|Freund|Ritter|Held|Krieger)(?=\s?[.,!?…:]|\s–)/g;
function anreden(t){let da=t.includes(name());return t.replace(ANREDE,(g,vor,wort)=>{
 if(/Ritter|Held|Krieger/.test(wort)&&streu(t)%2)return g;
 if(!da){da=true;return vor+name();}
 return wort==='Fremder'&&vor===', '?'':g;});}
const GRUSS=/^(Skål|Moin|Hallo|Willkommen|Sei gegrüßt|Seid gegrüßt|Grüß dich|Grüß Gott|Salam|Friede sei mit dir|Guten Tag|Guten Morgen|Guten Abend|Na)([.!?])/;
function begruessen(n,t){if(/^[*„(\[]/.test(t)||/^\S+ dreht sich weg/.test(t))return t;if(GRUSS.test(t))return t.replace(GRUSS,(g,a,b)=>a+', '+name()+b);
 if(/^(Ah|Oh|Ach|Ha|Hm|Na|Psst|Zzz|Hmpf|He|Hey)\b/.test(t))return t;
 return (G.affOf(n.id)<=-15?'Ach, '+name()+'. ':/^[^.?…]*!/.test(t)?name()+'! ':[name()+'. ','Ah, '+name()+'. ','Sieh an, '+name()+'. '][streu(t)%3])+t;}

// ---- Gespräch: einmal je Besuch wird entschieden, ob die Figur mit dem Namen beginnt ----
let besuch=null;
const neu=n=>({n,kennt:kennt(n),erst:name()&&nk()[n.id]===1,at:performance.now(),raw:null,out:null,seit:9});
G.nameBeginn=n=>{besuch=neu(n);};
// Vom Dialog ins „Unterhalten“ ist es derselbe Besuch. Die Bekanntschaft wird erst danach gemerkt.
G.nameEnde=n=>{if(n&&G.P&&!nk()[n.id])nk()[n.id]=1;if(besuch)besuch.at=performance.now();};
function sicher(n){if(!besuch||besuch.n!==n)besuch=neu(n);return besuch;}
G.nameText=(n,t)=>{if(typeof t!=='string'||!name())return t;t=stellen(t);if(!n)return t;const b=sicher(n);if(!b.kennt||/Ein Fremder|[Ww]er bist du/.test(t))return t;   // wer nach dir fragt, kennt dich noch nicht
 if(t===b.raw)return b.out;const o=anreden(t);if(b.raw!=null)return o;b.raw=t;
 b.out=!o.includes(name())&&(b.erst||Math.random()<.35)?begruessen(n,o):o;if(b.out.includes(name()))nk()[n.id]=2;return b.out;};
G.nameStellen=stellen;
G.heldName=name;

// ---- Unterhaltungen ----
const HEIL=new Set(['mara','brann','eira','wenda','wendla','yasmin','agnes','moorhexe','kraut']);
const art=n=>n.child?'kind':HEIL.has(n.id)?'heil':G.isGuard(n)?'wache':/^inn_|^wirt$/.test(n.id)?'wirt':'volk';
const aus=(M,n)=>mit(pick(M[art(n)]||M.volk));
const GERN={kind:['{N}! {N}! Du bist wieder da!','{N}, guck mal, ich hab einen Käfer gefunden!'],
 heil:['{N}, lass dich ansehen. Gut, noch alles dran.','Schön, dich gesund zu sehen, {N}.'],
 wache:['{N}. Gut, dich in der Nähe zu wissen.','Für dich steht das Tor immer offen, {N}.'],
 wirt:['{N}! Dein Platz am Feuer ist noch warm.','Da kommt ja {N}! Setz dich, ich hole einen Krug.'],
 volk:['{N}! Schön, dich zu sehen.','Da bist du ja, {N}. Ich habe schon nach dir Ausschau gehalten.','Für dich habe ich immer Zeit, {N}.']};
const KENNT={kind:['Ich weiß, wie du heißt! {N}!'],heil:['{N}, richtig? Setz dich, wenn du magst.'],
 wache:['{N}, nicht wahr? Alles ruhig hier.'],wirt:['{N}! Hunger oder Durst?'],
 volk:['{N}, richtig? Was führt dich her?','Sieh an, {N}. Was gibt es?']};
const SAUER=['Ach, {N}. Was willst du?','{N} schon wieder.'];
{const alt=G.chatGreet;G.chatGreet=n=>{const g=alt(n),a=G.affOf(n.id);if(a<=-35||!kennt(n)||!sicher(n).kennt||Math.random()<.45)return g;
 nk()[n.id]=2;return a<=-15?mit(pick(SAUER)):aus(a>=30?GERN:KENNT,n);};}

// Antworten mit Namen, die ab und zu statt der gewohnten Sätze fallen
const ANTW={
 kind:{kind:['Du bist nett, {N}. Netter als mein Bruder.'],heil:['Pass auf dich auf, {N}. Das meine ich ernst.'],wache:['Das hört man im Dienst selten. Danke, {N}.'],
  wirt:['{N}, bei solchen Worten geht der nächste Krug auf mich. Fast.'],volk:['Danke, {N}. Das hat mir heute gefehlt.','Von dir höre ich das gern, {N}.']},
 rude:{kind:['Das sag ich meiner Mama, {N}!'],heil:['{N}, ich habe schon Schlimmeres verbunden als deine Laune.'],wache:['Vorsicht, {N}. Ich merke mir so etwas.'],
  wirt:['Nicht in diesem Ton, {N}. Nicht an meinem Tresen.'],volk:['{N}! Von dir hätte ich mehr erwartet.','Schade, {N}. Man spricht sonst besser von dir.']},
 hurt:{kind:['{N}, du blutest ja!'],heil:['Hinsetzen, {N}. Sofort. Und trink einen Heiltrank.'],wache:['So lasse ich dich ungern weiter, {N}. Trink einen Heiltrank.'],
  wirt:['Himmel, {N}! Erst ein Heiltrank, dann ein Bett.'],volk:['{N}, du siehst furchtbar aus. Geh zu einer Heilerin!']},
 night:{kind:['Psst, {N}! Ich darf gar nicht mehr draußen sein!'],heil:['Krankheiten halten sich nicht an Uhrzeiten, {N}.'],wache:['Meinen Dienst, {N}. Bleib beim Licht.'],
  wirt:['Einer muss ja die Krüge spülen, {N}.'],volk:['Dasselbe könnte ich dich fragen, {N}. Bleib beim Licht.']}};
const VOR={kind:['{N}? Das kann ich mir merken! Ich kann schon ganz viele Namen!','{N}! So nenne ich jetzt meinen Frosch.'],
 heil:['{N}. Gut. Dann weiß ich, was ich rufen muss, wenn du mir umkippst.','{N} also. Ich merke mir zu jedem Namen die Narben.'],
 wache:['{N}. Ist notiert. Mach keinen Ärger, dann bleibt es bei der einen Zeile.','{N}, gut. Einen Namen zu kennen ist besser als nur ein Gesicht.'],
 wirt:['{N}! Willkommen. Ab heute muss ich nicht mehr „He, du da“ rufen.','{N}, schöner Name. Der passt gut auf einen Deckel.'],
 volk:['{N}. Den Namen merke ich mir.','Freut mich, {N}. Endlich ein Name zum Gesicht.','{N} also. Mich kennst du ja jetzt auch.']};
// Eigene Antworten wichtiger Figuren. Dieselbe id ist in jedem Reich eine andere Person, deshalb getrennt
const EIGEN={aldmark:{mara:'{N}. Im Fieber hast du viele Namen gerufen, aber diesen nicht. Schön, dass du ihn wiederhast.',
  aldric:'{N}. Ich werde ihn meinem Schreiber nennen. Wer für Eichenhain kämpft, soll nicht namenlos kämpfen.',
  elara:'{N}. Im Hort habe ich mir ausgemalt, wie wohl heißt, wer da kommt. Keiner meiner Einfälle war so gut.',
  gunnar:'{N}. Hm. Kurz genug, um ihn im Kampf zu brüllen. Das reicht mir.',
  hilda:'{N}! Den schlage ich dir in die Klinge, wenn du mal eine hast, die es wert ist!',
  bernd:'{N}! Darauf backe ich was. Ich weiß nur noch nicht, was sich darauf reimt.',
  otto:'{N}. Ich bin Otto. Ich habe fast mal einen Goblin gefangen, {N}. Fast!',
  greta:'{N}. Ein Name ist das Einzige, was du mir je umsonst geben wirst, oder?'},
 saharim:{mara:'{N}. Ich habe dich im Fieber mit anderen Namen gerufen, und du hast auf keinen gehört. Jetzt weiß ich, warum.',
  aldric:'{N}. Namen sind in diesem Palast schnell vergessen. Sorge dafür, dass deiner es nicht wird.',
  rashan:'{N}. Sollte ich mir das merken? Wir werden sehen.',
  hilda:'{N}! Gut. Wer bei mir kauft, den kenne ich beim Namen.',greta:'{N}, wie schön! Namen kosten nichts. Alles andere hier schon.'},
 morhaven:{mara:'{N}. Am Galgen hing nur ein Schild mit „Unbekannt“. Ich habe es aufgehoben, falls du es willst.',
  aldric:'*Morwenna spricht den Namen langsam aus, als koste sie ihn.* {N}. Ich vergesse keinen Namen. Das ist kein Trost.',
  hilda:'{N}. Hm. Gut.',konrad:'{N}. Steht auf keiner Liste. Noch nicht.',kral:'{N}. Wie reizend. Ich lasse es in die Akten aufnehmen.'}}[G.WORLD]||{};
const FRISCH={volk:['Übrigens, ich heiße {N}.','Ich bin {N}. Mit wem habe ich die Ehre?'],kind:['Ich bin {N}. Und du?'],wache:['Mein Name ist {N}.']};
{const alt=G.chatOpts;G.chatOpts=n=>{const o=alt(n);if(!Array.isArray(o)||!n||!name())return o;const b=sicher(n);
 for(const op of o){const A=ANTW[op.topic],fb=op.fb;let f=null;op.fb=()=>{if(f!=null)return f;f=fb?fb():'';b.seit++;
  if(b.kennt&&A&&b.seit>2&&Math.random()<.4){f=aus(A,n);b.seit=0;}else{const t=b.kennt?anreden(stellen(f)):stellen(f);if(t!==f&&b.kennt)b.seit=0;f=t;}return f;};}
 if(!b.kennt&&nk()[n.id]!==2)o.unshift({t:aus(FRISCH,n),tone:'f',topic:'name',fb:()=>{nk()[n.id]=2;b.kennt=true;b.seit=0;if(b.raw==null)b.raw='';return EIGEN[n.id]&&!n.town?mit(EIGEN[n.id]):aus(VOR,n);}});
 return o;};}

// ---- Eingabe ----
const VORSCHLAG={aldmark:['Arin','Bryn','Eike','Rowan','Tjorven','Yorin','Bente','Merlin','Skyler','Ellis','Jorun','Lenn'],
 saharim:['Nour','Amal','Rayan','Sefa','Iman','Safir','Zaya','Kamari','Sahar','Azra','Reza','Tamir'],
 morhaven:['Raven','Vesper','Nyx','Ash','Morrow','Sorrel','Corvin','Thyra','Dusk','Hollis','Rune','Silva']}[G.WORLD]||['Arin'];
const svg=p=>`<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`;
const STIFT=svg('<path d="M4 20l1-4L16 5l3 3L8 19l-4 1zM14 7l3 3"/>'),WURF=svg('<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8.500 8.500h.01M15.500 8.500h.01M12 12h.01M8.500 15.500h.01M15.500 15.500h.01" stroke-width="2.400"/>');
let entwurf='',schild=null,gefragt=false;
const malen=()=>{if(!schild)return;schild.classList.toggle('leer',!entwurf);schild.querySelector('b').textContent=entwurf||'Namen geben';schild.setAttribute('aria-label',entwurf?'Name: '+entwurf+'. Ändern':'Namen geben');};
// fertig(name) kommt bei „Übernehmen“ und bei „Ohne Namen“, bei Abbruch (Escape, daneben tippen) passiert nichts
function fragen(fertig,start){const ov=document.createElement('div');ov.className='nfen';ov.setAttribute('role','dialog');ov.setAttribute('aria-modal','true');ov.setAttribute('aria-label','Name');
 ov.innerHTML=`<form autocomplete="off"><label for="nEin">Wie heißt du?</label><p>So nennen dich die Leute in Eldmar, sobald sie dich kennen. Du kannst den Namen später ändern.</p><div class="nz"><input id="nEin" type="text" maxlength="${MAX}" autocapitalize="words" autocorrect="off" spellcheck="false" enterkeyhint="done" placeholder="Dein Name"><button type="button" class="w" aria-label="Namen vorschlagen" title="Namen vorschlagen">${WURF}</button></div><div class="nz"><button type="button" class="o">Ohne Namen</button><button type="submit" class="go">${start?'Los geht’s':'Übernehmen'}</button></div></form>`;
 const i=ov.querySelector('input'),zu=()=>ov.remove(),ok=v=>{entwurf=v;malen();zu();fertig&&fertig(v);};i.value=entwurf;
 ov.querySelector('form').addEventListener('submit',e=>{e.preventDefault();const v=putzen(i.value);if(!v&&i.value.trim()){i.value='';i.placeholder='Bitte Buchstaben benutzen';return;}ok(v);});
 ov.querySelector('.o').addEventListener('click',()=>ok(''));
 ov.querySelector('.w').addEventListener('click',()=>{const L=VORSCHLAG.filter(x=>x!==i.value);i.value=pick(L);});
 ov.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Escape')zu();});ov.addEventListener('keyup',e=>e.stopPropagation());
 ov.addEventListener('pointerdown',e=>{if(e.target===ov)zu();});
 document.body.append(ov);i.focus();i.select();}
window.AKName={putzen,fragen,STELLEN,
 // Beim Öffnen des Editors: Schild unter die Figur hängen
 oeffnen(el,edit){entwurf=edit?name():'';gefragt=false;const st=el.querySelector('.stage');if(!st)return;
  if(!schild||!st.contains(schild)){schild=document.createElement('button');schild.type='button';schild.className='hname';schild.innerHTML='<b></b>'+STIFT;schild.addEventListener('click',()=>{gefragt=true;fragen();});st.append(schild);}malen();},
 // Neues Spiel ohne Namen: einmal nachfragen, dann weiter
 vorStart(weiter){if(entwurf||gefragt)return weiter();gefragt=true;fragen(weiter,true);},
 // Ins Spiel übernehmen. Wer den Namen erst später vergibt, ist bei allen schon Getroffenen bekannt
 setzen(){const P=G.P,alt=name();if(entwurf)P.name=entwurf;else delete P.name;if(entwurf&&!alt)for(const id in P.met||{})if(!nk()[id])nk()[id]=1;besuch=null;}};
})();
