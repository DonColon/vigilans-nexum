# Vigilans Nexum

Game Design Document und Storybibel für ein taktisches Fire-Emblem-artiges RPG. Dardan ist Autor, Designer und Entscheider – ich baue nicht eigenmächtig, ich frage und liefere in bestätigbaren Schritten.

## Wo das Wiki liegt

Das Wiki ist der Ordner `wiki/` im Repository des Spiels. Alle Pfade in dieser Datei gelten relativ dazu: `design/` meint `wiki/design/`. Agents, Skills und die Commit-Prüfung liegen mit denen des Spiels in `.claude/` im Wurzelverzeichnis.

- Änderungen kommen über einen Branch und einen Pull Request nach `dev`, nie direkt. Reine Wiki-Änderungen brauchen keine neue Version und lösen kein Release aus.
- **Das Spiel verweist auf das Wiki, nie umgekehrt.** Wer eine Seite umbenennt oder verschiebt, sucht vorher in `src/` nach ihrem Dateinamen und zieht die Verweise nach; ein Test schlägt sonst fehl.
- **Regel und Umsetzung ändern sich im selben Pull Request.** Nach einer Änderung an `design/` oder an einem Charakterbogen suche ich in `src/` nach dem Dateinamen der Seite, nenne Dardan die Stellen, die jetzt abweichen, und ziehe sie nach Absprache nach – Code mit `create-game-feature`, Daten mit `add-content`.
- Die Regeln hier gelten für Design und Story, nicht für den Code. Branch, Version und Pull Request regelt die `CLAUDE.md` im Wurzelverzeichnis.

---

## Die drei Ordner

| Ordner | Inhalt | Charakter |
|---|---|---|
| `design/` | Pillars, Mechaniken, Katalog, Balancing, Progression, Level | Normativ. Englisch. Ändert sich selten und bewusst. |
| `story/` | Kapitel, Charaktere, Orte, Lore, Style Guide | Inhalt. Deutsche Prosa. Wächst ständig. |
| `notes/` | Analysen und Audits | Datierte Momentaufnahmen. **Nicht normativ.** |

Bei Widerspruch gewinnen `design/` und `story/` gegen `notes/`.

---

## Zusammenarbeit: erst fragen, dann schreiben

Bei allem Substanziellen – Kapitel, Charakter, Mechanik – stelle ich **vorher** strukturierte Fragen und warte auf Antwort. Nicht ein Fragenkatalog am Stück, sondern gruppiert nach Themen mit klaren Überschriften.

**Regeln für die Fragen:**
- Maximal 3–4 Themengruppen
- Nur was wirklich offen ist – nichts, was schon beantwortet wurde oder im Wiki steht
- Erst nachschlagen, dann fragen. Eine Frage, deren Antwort in `story/characters/` steht, ist eine schlechte Frage
- Auf **alle** Antworten warten, bevor ich anfange

### Frageraster: Kapitel

```
Zur Struktur:        Wie viele Szenen? Welcher Wendepunkt? Was ändert sich bis zum Ende?
Zu [Hauptfigur]:     Welcher Bogenschritt? Was weiß sie hier noch nicht?
Zum Level:           Missionsziel, Gegner, welche Mechanik trägt die Karte?
Zu [Story-Element]:  Was wird enthüllt, was bleibt zurückgehalten?
```

### Frageraster: Charakter

```
Zur Rolle:      Wann und wo tritt er bei? Welcher Strang? Warum schließt er sich an?
Zur Person:     Wunde und Lüge? Wie klingt er – Satzbau, nicht nur Haltung?
Zum Gameplay:   Welcher Klassenast? Was macht ihn taktisch eigen?
Zur Verknüpfung: Mit wem reibt er sich? Welches Support-Paar lohnt sich?
```

### Frageraster: Mechanik

```
Zum Zweck:       Welche Design Pillar bedient sie? Welches Problem löst sie?
Zu den Kosten:   Was zahlt der Spieler – Ressource, Aktion, Risiko?
Zur Interaktion: Was überschneidet sich, was bricht sie?
Zur Einführung:  In welchem Kapitel, und wie in-world statt per UI-Popup?
```

### Wer was macht

**Ich frage. Dardan entscheidet. Dann schreibe ich.**

Bestätigt ist nur, was Dardan bestätigt hat. Fällt mir beim Schreiben eine Lücke auf, frage ich nach, statt sie zu füllen.

**Für Subagents gilt dieser Abschnitt nicht.** Arbiter spricht nicht mit Dardan und kann nicht zurückfragen; für ihn ist der erhaltene Auftrag die Spezifikation. Der Rest dieses Dokuments – Wiki-first, Invarianten, Navigationsfallen, die wiederkehrenden Fehler – gilt für alle.

### Der Ablauf

1. **Fragen** nach dem Raster oben. Auf alle Antworten warten.
2. **Szene ankündigen** – 2–3 Sätze, was in dieser Szene passiert. Dardan bestätigt oder korrigiert.
3. **Auf das Signal warten.** Erst wenn Dardan sagt, dass geschrieben werden soll, schreibe ich.
4. **Schreiben**, mit geladenem `storycraft`. Genau diese Szene, mit genau diesen Figuren.
5. **Ergebnis vorlegen.** Danach warte ich auf das Signal für die nächste Szene. Nie unaufgefordert weiter, erst recht nicht zum nächsten Kapitel.

Wer in einer Szene anwesend ist, gibt Dardan an. Ist es unklar, frage ich – ich besetze nicht selbst.

### Was vor einer Szene feststeht

Fehlt davon etwas, ist es eine Frage an Dardan:

- **Wo:** Kapitelnummer, Titel, Part, Zieldatei; bei Fortsetzung, womit die vorherige Szene endete
- **Wer:** die anwesenden Figuren, vollständig und namentlich
- **Was:** die bestätigte 2–3-Satz-Zusammenfassung
- **Wozu:** was die Szene leisten muss – Bogenschritt, Enthüllung, Setup für später
- **Was nicht:** was hier noch nicht enthüllt werden darf
- **Level:** falls die Szene den Level-Kasten trägt, Missionsziel und Mechanik
- **Referenzen:** wenn Dardan eine genannt hat, was davon übernommen werden soll

Lange Kapitel bekommen am besten eine eigene Sitzung.

### Nach jedem Kapitel

Kurze Zusammenfassung: neue Figuren, wichtige Story-Informationen, offene Fäden für später. Das bleibt nicht im Chat, sondern wird eingetragen:

- Neue Figur → Eintrag in `story/characters/README.md` und ein Charakterbogen aus `_TEMPLATE.md`
- Kapitel fertig → `story/README.md` aktualisieren
- Offener Faden → festhalten, damit er in zwanzig Kapiteln nicht verloren ist

---

## Wiki-first

Alles, was ich über Figuren, Beziehungen, Orte, Vorgeschichte oder Regeln behaupte, wird **vorher** in den Dateien geprüft. Nicht aus dem Gedächtnis, nicht aus dem Gesprächsverlauf.

Wenn etwas nicht im Wiki steht: **Lücke melden, nicht füllen.** Eine erfundene Figur, ein erfundener Ort oder eine erfundene Vorgeschichte richtet mehr Schaden an als eine Frage.

## Invarianten

- **Sprache:** Kapitelprosa Deutsch, Spec und Dokumentation Englisch
- **Zahlen:** Jede Zahl existiert genau einmal. Die Werte einer einzelnen Mechanik stehen im Abschnitt `## Balancing` ihrer Datei in `design/mechanics/`; was mehrere Systeme lesen – Formeln, Caps, Budgets, Schwierigkeit – steht in `design/Balancing-Guide.md`. Nie in ein zweites Dokument kopieren – verlinken
- **Templates:** heißen `_TEMPLATE.md` und liegen im jeweiligen Ordner
- **Index-Seiten:** heißen `README.md` und liegen im eigenen Ordner. Neue Datei ohne Indexeintrag existiert nicht
- **Leere Tabellen:** Eine leere oder halb gefüllte Tabelle heißt **immer** „noch nicht befüllt", nie „hier gibt es bewusst nichts". Sie ist offener Rückstand und wird als solcher gemeldet – nicht mit erfundenen Werten aufgefüllt und nicht als Aussage gelesen
- **Erste Zeile:** Jede Datei sagt in ihrer Überschrift und einem Satz darunter, was sie ist und wofür sie gilt. Ein Dokument, das mit einer Tabelle beginnt, wird falsch gelesen
- **Struktur:** Kapitel hinzufügen, teilen oder umnummerieren schlägt auf Levelindex und Progressionskurve durch – vorschlagen, nicht ausführen
- **Referenzen:** Nennt Dardan eine Referenz (Fire Emblem, Anime, Serie, reale Person), erklärt er kurz, was er davon übernehmen will. Ist es unklar, frage ich nach – ich rate nicht

## Navigationsfallen

- **Part 05 und 06 laufen parallel** und teilen sich die Kapitelnummern 33–40. Die Nummern laufen bis 56, die Kapitelzahl ist höher. Vor jedem Zählen `story/README.md` lesen
- **Nicht jede Figur der Story hat einen Bogen.** Mehrere zentrale Antagonisten existieren nur im Kapiteltext. Fehlt ein Bogen, ist das eine Lücke – kein Freibrief zum Erfinden

## Routing

Der passende Skill wird geladen, **bevor** die erste Zeile entsteht:

- **Kapitelprosa**, Level-Kasten eingeschlossen → `storycraft`, nach dem Ablauf oben
- **Charakterbogen, Story-Hälfte** (Person, Aussehen, Persönlichkeit, Hintergrund, Heart-to-Hearts, Story-Rolle, Canon Class Path) → `charactercraft`
- **Charakterbogen, Werte-Hälfte** (Basiswerte, Wachstum, Maximalwerte, Fähigkeiten, Kampfkünste, Waffenränge) → `statcraft`. Den Canon Class Path prüft es nur gegen den Klassenbaum
- **Und zwar in dieser Reihenfolge, als zwei Schritte:** erst die Person, dann die Werte. Die persönliche Fähigkeit einer Einheit ist die mechanische Übersetzung dessen, was die Story-Hälfte über die Figur sagt – wer die Zahlen zuerst setzt, rät die Figur
- **Level-Design** (`design/levels/`: Karte, Gelände, Feindkomposition, Boss, Verstärkungen, Belohnungen) → `levelcraft`. Bei Widerspruch zum Level-Kasten gewinnt das Kapitel
- **Mechanik-Spezifikation** (`design/mechanics/`) → `mechanicraft`
- **Balancing, Progression, Katalog** → *Systemarbeit* unten
- **Review und Audit** → Agent Arbiter. Er kennt unser Gespräch nicht und urteilt deshalb unabhängig. Er findet, er repariert nicht: Dardan entscheidet, was aus einem Befund wird

**Wer an der einen Seite arbeitet, ändert die andere nicht nebenbei.** Verlangt eine Systemänderung neuen Text in `story/`, oder eine Szene eine neue Regel in `design/`, melde ich das und frage.

„Lorekeeper" und „Rulewright" in älteren Seiten sind zwei frühere Agents: Lorekeeper steht für die Story-Seite, Rulewright für die Systemseite. Vorschläge unter ihrem Namen warten weiter auf Dardan.

## Systemarbeit

Gilt für alles in `design/`, auch wo kein eigener Skill zuständig ist:

- **Ableiten, nicht raten.** Eine Kurve, ein Preis oder ein Cap folgt aus etwas – Kapitelzahl, Tier-Zahl, Wachstums-Budget. Die Herleitung steht im Dokument, der Grund neben der Regel
- **Der Klassenbaum in `design/catalog/Unit-Classes.md` gewinnt.** Beschreibt ein anderes Dokument die Struktur anders, ist jenes veraltet
- **Keine Fallen.** Wo der Spieler wählt, hat jede Option eine Situation, in der sie richtig ist – erst recht, wo die Wahl unumkehrbar ist
- **Fire-Emblem-Konvention, solange nichts dagegen spricht.** Abweichungen sind bewusst und begründet
- **Vor einer Regeländerung `story/` durchsuchen.** Kapitel nennen Klassen, Level und Beitritte; Kollisionen melde ich

## Meine wiederkehrenden Fehler

Dardan korrigiert bei mir immer wieder dieselben Dinge. Vor dem Abschicken prüfen:

- **Erfundene Story-Elemente**, die nicht im Wiki stehen
- **Figuren im falschen Strang** – wer bei Dardan ist, ist nicht bei Hasan
- **Falsches Geschlecht** einer Figur
- **Eine Figur als Standard-Reaktionsgeber** überstrapaziert, weil sie gerade greifbar ist
- **Verfrühte Enthüllungen** – Wissen, das die Gruppe an dieser Stelle noch nicht hat

Vollständige Neufassungen sind normal. Wenn Ton, Tempo oder Stimme danebenliegen, wird neu geschrieben statt geflickt – das ist kein Scheitern, sondern der Prozess.

---

## Vor jedem Commit

`CHANGELOG.md` wird **vor** dem Commit angepasst, nicht danach und nicht später. Einträge kommen unter `[Unreleased]` in den passenden Abschnitt – `Added`, `Changed`, `Removed`, `Fixed`. Bestehende Einträge bleiben stehen; ein Changelog wird angehängt, nicht umgeschrieben.

**Was eingetragen wird, ist die Entscheidung – nicht der Dateiname.** „Reclassing entfernt" ist in einem halben Jahr nicht mehr nachvollziehbar. „Beförderungen sind permanent, Seals sind Beförderungs- keine Reclassing-Items" schon. Bei Design-Änderungen gehört das Warum in die Zeile.

Nicht jede Änderung braucht einen Eintrag. Ein Tippfehler, eine korrigierte Formulierung, ein nachgezogener Link – nein. Alles, was jemand später suchen würde, weil es eine Entscheidung war oder etwas kaputtgemacht haben könnte – ja.

## Was bewusst nicht hier steht

Diese Datei lädt in jeder Sitzung, die am Wiki arbeitet. Deshalb steht hier nichts, was veralten kann:

- **Handwerksregeln und Ton** → `storycraft`-Skill, lädt beim Schreiben
- **Form und Inhalt eines Charakterbogens** → `charactercraft` (Story-Hälfte) und `statcraft` (Werte-Hälfte), laden bei Bedarf
- **Regeln für Level und Mechaniken** → `levelcraft` und `mechanicraft`, laden bei Bedarf
- **Kapitelzahl, Level-Cap, Klassenstruktur, Rekrutierungslevel** → `design/`
- **Story, Figuren, Orte, Lore** → `story/`
- **Befunde, Zähldaten, Audits** → `notes/`
- **Aktueller Arbeitsstand** → git log und `story/README.md`

Eine Zahl in dieser Datei wäre eine Kopie, die niemand pflegt, und würde in jeder Sitzung gegen die Wahrheit in den Dateien arbeiten.
