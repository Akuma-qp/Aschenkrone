#!/data/data/com.termux/files/usr/bin/bash
# Handy-Check: durchsucht das Handy nach Ballast. LOESCHT NICHTS, liest nur.
# Ergebnis: Download/handy_bericht.txt

SD="${SD:-/storage/emulated/0}"
OUT="$SD/Download/handy_bericht.txt"

if [ ! -r "$SD/Download" ]; then
  echo "Kein Zugriff auf den Speicher."
  echo "Bitte zuerst ausfuehren:  termux-setup-storage   (und erlauben)"
  exit 1
fi

h() { awk '{ s=$1; u="B"; if(s>=1024){s/=1024;u="KB"} if(s>=1024){s/=1024;u="MB"} if(s>=1024){s/=1024;u="GB"} printf "%7.1f %s", s, u }' <<< "$1"; }
sec() { echo; echo "==================== $1 ===================="; }

echo "Suche laeuft, das kann ein paar Minuten dauern ..."
{
echo "HANDY-BERICHT  $(date '+%d.%m.%Y %H:%M')"
echo "Geraet: $(getprop ro.product.manufacturer 2>/dev/null) $(getprop ro.product.model 2>/dev/null), Android $(getprop ro.build.version.release 2>/dev/null)"

sec "SPEICHER"
df -h /data "$SD" 2>/dev/null

sec "INSTALLIERTE APPS (selbst installiert, nach APK-Groesse)"
LIST=$(pm list packages -3 -f 2>/dev/null)
[ -z "$LIST" ] && LIST=$(cmd package list packages -3 -f 2>/dev/null)
if [ -z "$LIST" ]; then
  echo "(App-Liste nicht lesbar - bitte Screenshot von Einstellungen > Apps schicken)"
else
  echo "$LIST" | sed 's/^package://' | while IFS= read -r line; do
    apk="${line%=*}"; pkg="${line##*=}"
    dir=$(dirname "$apk")
    size=$(du -sb "$dir" 2>/dev/null | cut -f1)
    [ -z "$size" ] && size=$(stat -c %s "$apk" 2>/dev/null)
    echo "${size:-0} $pkg"
  done | sort -rn | while read -r s p; do echo "$(h "$s")  $p"; done
  echo "Anzahl: $(echo "$LIST" | wc -l)"
fi

sec "VORINSTALLIERTE APPS (System/Hersteller, nur Namen)"
pm list packages -s 2>/dev/null | sed 's/^package://' | sort | grep -viE '^(android|com\.android\.(systemui|phone|settings|providers)|com\.google\.android\.(gms|gsf))' | head -n 400

sec "ORDNERGROESSEN (Hauptspeicher)"
du -sb "$SD"/* "$SD"/.[!.]* 2>/dev/null | sort -rn | head -n 30 | while IFS=$'\t' read -r s p; do echo "$(h "$s")  ${p#$SD/}"; done

sec "ORDNERGROESSEN (Android/media, z.B. WhatsApp)"
for d in "$SD"/Android/media/*/ "$SD"/Android/media/com.whatsapp/WhatsApp/Media/*/ "$SD"/WhatsApp/Media/*/; do
  [ -d "$d" ] && du -sb "$d" 2>/dev/null
done | sort -rn | head -n 40 | while IFS=$'\t' read -r s p; do echo "$(h "$s")  ${p#$SD/}"; done

sec "GROESSTE DATEIEN (ueber 50 MB)"
find "$SD" -type f -size +50M -printf '%s\t%TY-%Tm-%Td\t%P\n' 2>/dev/null | sort -rn | head -n 50 | while IFS=$'\t' read -r s d p; do echo "$(h "$s")  $d  $p"; done

sec "DOWNLOAD-ORDNER"
echo "Dateien: $(find "$SD/Download" -type f 2>/dev/null | wc -l), Groesse: $(h "$(du -sb "$SD/Download" 2>/dev/null | cut -f1)")"
echo "-- aelter als 6 Monate (groesste 40):"
find "$SD/Download" -type f -mtime +180 -printf '%s\t%TY-%Tm-%Td\t%P\n' 2>/dev/null | sort -rn | head -n 40 | while IFS=$'\t' read -r s d p; do echo "$(h "$s")  $d  $p"; done

sec "APK-DATEIEN (Installationsdateien, koennen fast immer weg)"
find "$SD" -type f -iname '*.apk' -printf '%s\t%P\n' 2>/dev/null | sort -rn | while IFS=$'\t' read -r s p; do echo "$(h "$s")  $p"; done

sec "SCREENSHOTS & BILDSCHIRMAUFNAHMEN"
for d in "$SD/DCIM/Screenshots" "$SD/Pictures/Screenshots" "$SD/DCIM/Screen recordings" "$SD/Movies/Screen recordings"; do
  [ -d "$d" ] && echo "$(find "$d" -type f | wc -l) Dateien, $(h "$(du -sb "$d" | cut -f1)")  ${d#$SD/}"
done

sec "VORSCHAUBILDER-CACHE (.thumbnails, kann weg)"
find "$SD" -type d -name '.thumbnails' 2>/dev/null | while read -r d; do echo "$(h "$(du -sb "$d" | cut -f1)")  ${d#$SD/}"; done

sec "DOPPELTE DATEIEN (ueber 1 MB, gleicher Inhalt)"
find "$SD/DCIM" "$SD/Pictures" "$SD/Download" "$SD/Movies" "$SD/Music" "$SD/Documents" \
     "$SD/Android/media/com.whatsapp" "$SD/WhatsApp" -type f -size +1M -printf '%s\t%p\n' 2>/dev/null \
  | sort -n | awk -F'\t' '{c[$1]++; l[$1]=l[$1] $2 "\n"} END {for (s in c) if (c[s]>1) printf "%s", l[s]}' \
  | while IFS= read -r f; do [ -n "$f" ] && printf '%s\t%s\t%s\n' "$(md5sum "$f" | cut -c1-32)" "$(stat -c %s "$f")" "$f"; done \
  | sort | awk -F'\t' '{ if ($1==prev) { if (!shown) { print "--- " $2 " Bytes:"; print "  " pf; shown=1 } print "  " $3; waste+=$2 } else shown=0; prev=$1; pf=$3 } END { printf "Verschwendet durch Duplikate: %.1f MB\n", waste/1048576 }' \
  | sed "s#$SD/##"

sec "LEERE ORDNER (Anzahl)"
find "$SD" -type d -empty -not -path '*/Android/data/*' 2>/dev/null | wc -l

echo; echo "ENDE DES BERICHTS"
} > "$OUT" 2>&1

echo "Fertig! Bericht gespeichert unter: Download/handy_bericht.txt"
echo "Schick die Datei an Claude."
