# Xilon Alpha 10.1 — AEGIS-REDUNDANT

Simulator numeric experimental cu 72 de celule, control proporțional-integral al răcirii și câmp magnetic variabil. Profilul Mach este impus, de la 36 la 10. Modelul nu a fost validat experimental.

## Rulare și teste

Din directorul proiectului, cu g++ C++17 și Python 3, rulează în Bash

```bash
python3 test_xilon.py -v
out=$(mktemp -d)
g++ -std=c++17 -O2 -x c++ 'C++ code' -o "$out/xilon"
echo "$out"
mkdir "$out/normal" "$out/defect"
(cd "$out/normal" && ../xilon)
(cd "$out/defect" && ../xilon --stuck-valve)
```

Fiecare rulare rescrie xilon_final_report.csv în directorul curent. Opțiunea --stuck-valve blochează de la început valva celulei [0][0]. Modul de siguranță depinde de temperatura de la începutul pasului. Dezactivarea lui nu înseamnă că valva s-a reparat.

## Interpretare

Fișierul conține 10 001 actualizări, etichetate de la 0 la 100 s inclusiv. Time indică începutul pasului de 0,01 s. Temperaturile în K și rezerva Fuel în kg sunt raportate după actualizare. Tesla este comanda pentru pasul următor. Safety_Mode indică intervenția la defect în pasul curent.

Vezi [rezultatele](Rezultate%20Simulari) și [licența](LICENSE). Cele opt teste verifică proprietăți software. Pentru validare fizică lipsesc măsurători independente comparabile și incertitudinile lor.

## Descărcări și rapoarte

- [Pachetul auditat cu surse, teste și rezultate](Xilon-audit.zip)
- [Date CSV și grafice HTML pentru ambele scenarii](rezultate/) — descarcă fișierele HTML și deschide-le local.
- [Episoadele de activare a modului de siguranță](rezultate/episoade.csv)
- [Documentație în engleză](Readme%20En)

### Istoric

[Rapoartele PDF în română](arhiva/Xilon-RO.pdf) și [engleză](arhiva/Xilon-EN.pdf) descriu versiunea inițială 8f68e65, înaintea corecțiilor. [Pachetul inițial](arhiva/Xilon.zip) include scripturile de analiză și generare a rapoartelor. [Versiunea intermediară](arhiva/Xilon-corectat.zip) precedă auditul tranzițiilor.
