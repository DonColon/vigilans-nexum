---
name: 'statcraft'
description: "Binding rules for the gameplay half of a Vigilans Nexum character sheet — joining level and tier, base stats, growth rates, max stats, abilities, combat arts, weapon proficiencies and the validation of the canon class path. Load before filling or revising any stat block in story/characters/, before inventing a class, ability or combat art for a unit, and before answering questions about how strong a unit is. Covers the derivation order, the budget and cap discipline, the reachability check, element-locked magic proficiencies, and the known drift in existing sheets. The narrative half belongs to `charactercraft`."
---

> **Paths:** the design document lives in `wiki/`. Every `design/`, `story/`, `notes/`, `CHANGELOG.md` and `CLAUDE.md` below means the one under `wiki/`, e.g. `wiki/story/characters/`. Read `wiki/CLAUDE.md` before you start.

Dieser Skill trägt die **Gameplay-Hälfte** eines Charakterbogens. Persönliche Daten, Aussehen, Persönlichkeit und Story-Rolle gehören zu `charactercraft`.

Eine Einheit ist eine Behauptung über das Spiel: Sie ist irgendwo stark, irgendwo schwach, und der Spieler entscheidet, ob sie ins Team kommt. Ein Bogen mit ausgewogenen Zahlen in allen neun Spalten beschreibt keine Einheit, sondern eine leere Stelle im Roster.

---

## Drei Sorten Einheit

Nicht jede Einheit bekommt dieselben Zahlen. Vor jeder Ableitung steht die Frage, welche Sorte vorliegt:

| Sorte | Wo | Was abgeleitet wird |
|---|---|---|
| **Spielbare Einheit** | eigener Bogen | Die volle Ableitung unten: Base Stats, Growth Rates, Max Stats, Erreichbarkeitsprobe |
| **Benannte Nicht-Spielbare** – Bosse, Story-NPCs | eigener Bogen | *Stats by Appearance*: eine Zeile je Auftritt mit Kapitel, Level und den neun Werten. **Keine Wachstumsraten, keine Maximalwerte, keine Erreichbarkeitsprobe** – diese Einheit levelt nicht |
| **Generischer Gegner** – Soldat, Bogenschütze | **kein Bogen** | Nur die Statwerte dieses einen Kampfes, im Level-Dokument. Siehe `levelcraft` |

Ein Boss tritt auf, kämpft, fällt. Eine Wachstumskurve für ihn zu bauen heißt, eine Frage zu beantworten, die das Spiel nie stellt. Taucht er in mehreren Kapiteln auf, bekommt er pro Auftritt eine Zeile – er wird stärker, weil die Story es sagt, nicht weil er Level-Ups gesammelt hat.

**Werte für benannte Einheiten stehen ausschließlich auf ihrem Bogen.** Das Level-Dokument verlinkt sie und trägt nur, was kampfabhängig ist: Ausrüstung in diesem Gefecht, KI-Muster, Position, Dialoge. Dieselbe Zahl an zwei Orten ist derselbe Fehler wie überall sonst.

Die Schritte 1 bis 6 unten gelten für spielbare Einheiten. Für benannte Nicht-Spielbare gelten Schritt 2 (Klassenprüfung) und 7 bis 8; ihre Werte pro Auftritt richten sich nach dem Feindlevelband des Parts aus `Progression-System.md` und dem Boss-Faktor aus dem Balancing-Guide.

---

## Das Grundgesetz

**Systemübergreifende Regelzahlen leben in `design/Balancing-Guide.md`** – Formeln, Budgets, Caps, Klassen-Tier-Modifikatoren, Level-Bänder. **Die Werte einer einzelnen Mechanik** (Klassen-Wachstumsmodifikatoren und Aptitude in `Growth-Modifiers.md`, Affinity, Biorhythm …) stehen im Abschnitt `## Balancing` ihrer Datei in `design/mechanics/`. Nichts davon wird in einen Charakterbogen, in diesen Skill oder in `notes/` kopiert. Verlinkt wird, nicht dupliziert.

Der Charakterbogen ist die **einzige** Stelle, an der die *eigenen* Zahlen einer Einheit stehen: ihre Basiswerte, ihre Wachstumsraten, ihre Maximalwerte, ihre Fähigkeiten. Diese Zahlen sind abgeleitet, nicht gewürfelt – jede muss sich aus dem Balancing-Guide und dem Progression-System begründen lassen.

Vor jedem Zahlenblock gelesen:

| Was | Wo |
|---|---|
| Basiswert-Rahmen, Wachstums-Budget, Caps, Klassen-Tier-Modifikatoren | `design/Balancing-Guide.md` |
| Beitrittslevel und Tier nach Part, Meilenstein-Statwerte, Promotion-Gates | `design/Progression-System.md` |
| Existierende Klassen, ihre Waffentypen und Verzweigungen | `design/catalog/Unit-Classes.md` |
| Existierende Fähigkeiten, Kampfkünste, Zauber, Waffen | `design/catalog/` |
| Was die Mechanik hinter einer Fähigkeit tut | `design/mechanics/` |
| Wofür das Ganze gebaut wird | `design/Design-Pillars.md` |

---

## Die Ableitung, in dieser Reihenfolge

Reihenfolge ist nicht Geschmack. Wer bei den Basiswerten anfängt, muss dreimal zurück.

**1 – Beitrittslevel und Tier.** Aus der Rekrutierungstabelle in `Progression-System.md`. Der Part bestimmt das Level, das Level bestimmt das Klassen-Tier. Eine Figur, die in Part 06 beitritt, startet nicht als Base-Klasse.

**2 – Canon Class Path.** Dieser Pfad wird **nicht hier gesetzt, sondern geprüft.** Er sagt, was die Figur in der Story wird – eine Entscheidung von Dardan, festgehalten von Lorekeeper. Dem Spieler wird er nie genannt: bei den Vigilant Knights, die als Citizen starten, ist die Klassenwahl wirklich seine.

Die Prüfung gegen `catalog/Unit-Classes.md`: Jeder Klassenname muss dort existieren, und jede Klasse muss aus ihrer Vorgängerin tatsächlich hervorgehen können. Es gibt keine Unique-Klassen: Ein Lord Title (Aetherblade, Ashborn, …) ist der Name einer Master-Klasse, wenn Dardan oder Hasan sie halten, und der Lord Kit kommt obendrauf – auf jedem anderen Bogen endet der Pfad mit dem Namen der Master-Klasse. Hält der Pfad nicht, wird er gemeldet – nicht stillschweigend umgeschrieben, denn dann zeigt ein Kapitel eine Figur in einer Klasse, die es nicht geben kann.

Für spätere Zugänge ist der **erste** Eintrag dagegen mechanisch hart: sie treten in einer Klasse bei, die feststeht. Offen ist bei ihnen nur, was nach der Verzweigung kommt.

Braucht die Figur eine Klasse, die es nicht gibt, wird sie **zuerst im Katalog angelegt** – ein Klassenname, der nur auf einem Charakterbogen steht, existiert nicht.

**3 – Archetyp.** Ein Satz, der sagt, wofür der Spieler diese Einheit einsetzt und wogegen sie verliert. Physischer Angreifer, Magier, Tank, Speedster, ausgewogen – oder eine begründete Mischung. Dieser Satz steuert Schritt 4 und 5; ohne ihn werden beide beliebig.

**4 – Basiswerte.** Ausgangspunkt ist die Meilenstein-Tabelle in `Progression-System.md` beim Beitrittslevel, also das, was eine mitgewachsene Einheit dort hätte. Darauf die Archetyp-Spreizung: was der Archetyp verspricht, geht nach oben, das Gegenstück nach unten, die Summe bleibt in der Nähe des Durchschnitts. Die Klassen-Tier-Modifikatoren aus dem Balancing-Guide kommen obendrauf – sie sind Teil der Klasse, nicht der Person.

**Spätzugänge brauchen hohe Basiswerte.** Ihnen bleiben deutlich weniger Level-Ups als den Vigilant Knights. Ein Part-07-Rekrut, der auf Wachstum gebaut ist, kommt nie an. Das Gefälle ist beabsichtigt: Startkapital gegen Zinseszins.

**5 – Wachstumsraten.** Das Budget über die acht Kampfwerte steht im Balancing-Guide, gestaffelt nach Rolle (ausgewogen / min-maxed / Lord). **MP wird separat budgetiert** und zählt nicht gegen dieses Budget – hohe MP macht eine Einheit nicht schwächer, sie macht sie zum Ressourcenverbraucher.

Innerhalb des Budgets gilt: Profil vor Gleichverteilung. Zwei bis drei Werte deutlich über dem Mittel, zwei bis drei deutlich darunter. Eine Einheit ohne Schwäche ist eine Einheit ohne Entscheidung, und Entscheidungen sind der Punkt (Design Pillar 3).

**6 – Maximalwerte.** Bezugspunkt ist der **Level-Cap** aus dem Balancing-Guide, nicht Stufe 45 – 45 ist das Promotions-Gate. Kein Wert überschreitet den absoluten Cap seiner Spalte.

Und dann die **Erreichbarkeitsprobe**, die in diesem Projekt am häufigsten übersprungen wird:

```
erwarteter Wert = Basiswert
                + Wachstumsrate × (Level-Cap − Beitrittslevel)
                + Summe der Klassen-Tier-Modifikatoren auf dem Pfad
```

Der eingetragene Maximalwert ist der kleinere Wert aus *erwartet* und *Cap*. Steht dort etwas Höheres, ist es eine Zahl, die keine Einheit je erreichen kann – der Bogen verspricht dem Spieler dann etwas, das das System nicht liefert.

**7 – Fähigkeiten und Kampfkünste.** Jeder Eintrag stammt aus `design/catalog/` oder wird dort angelegt. Pro Zeile: Klasse, Stufe, Name, Effekt – und bei Kampfkünsten die Kosten (Haltbarkeit oder MP).

**Zauber bekommen keinen eigenen Abschnitt.** Ein Magier lernt nichts, was der Bogen festhalten müsste: Sein Element steht in den Waffenrängen, die Tomes stehen in `catalog/Magic-Tomes.md`. Ein Zauber ist eine Waffe, kein Charaktermerkmal. Der Effekt ist in einem Satz und in Spielbegriffen formuliert, so dass er implementierbar ist; „stärkt Verbündete" ist kein Effekt.

**Genau eine persönliche Fähigkeit pro Einheit.** Sie ist die mechanische Übersetzung dessen, was `charactercraft` über die Figur sagt – Design Pillar 4, Story und Gameplay sind dasselbe. Sie darf keine Klassenfähigkeit duplizieren und ist an eine Bedingung geknüpft, die der Spieler herstellen kann: eine Position, ein Zustand, ein Verzicht. Eine Passive, die immer gilt, ist ein Statbonus mit Namen.

**8 – Waffenfertigkeiten.** Nur Waffentypen, die es gibt (`catalog/Weapons.md`, `catalog/Magic-Tomes.md`, Spalte *Weapon Types* in `Unit-Classes.md`). Ränge F–S; F hält nur ein Citizen, S öffnet erst in der Master-Klasse, und ein Nebentyp (jeder Typ nach dem ersten in *Weapon Types*) deckelt eine Stufe unter dem Haupttyp – Regel im Progression-System, Caps im Balancing-Guide. Die Typen müssen zu den Klassen des Pfads passen – eine Klasse, die keine Bögen führt, gibt keinem Bogenrang einen Ort. Eine Schwäche wird ausdrücklich benannt.

**Magie ist elementgebunden.** Ein Magier führt nicht „Magie", sondern sein Element: Pyro, Aero, Electro, Hydro, Cryo, Geo, Dendro, Lux oder Umbra. Die Klasse bestimmt welches – ein Pyro Sage führt Pyro-Tomes und sonst nichts. Erst auf höheren Stufen kommen weitere hinzu: Elementalist führt zwei Natura-Elemente, Arcanist drei. Die Spalte *Weapon Types* in `Unit-Classes.md` ist dafür die Autorität.

Diese Zusatzelemente sind eine **Verzweigung wie eine Klassengabelung** und genauso unumkehrbar. Pyro+Cryo spielt anders als Pyro+Aero; jede Kombination, die ein Bogen empfiehlt, braucht eine Situation, in der sie die richtige Antwort ist.

---

## Kontrollen über den Bogen hinaus

**Die Parallelstränge müssen sich entsprechen.** Part 05 und Part 06 rekrutieren gleich viele Einheiten in derselben Level-Bandbreite. Eine neue Einheit in einem Strang stellt die Frage, ob der andere ein Gegenstück hat – deckungsgleich in der Stärke, nicht in der Rolle.

**Rollenüberschneidung prüfen.** Bevor eine Einheit gebaut wird: Wer im Roster macht bereits dasselbe? Bei über 30 Einheiten und begrenzten Deployment-Slots konkurriert jede neue mit einer bestehenden. Der Unterschied muss taktisch sein, nicht nur biographisch.

**Keine Falle im Klassenbaum.** Beförderungen sind permanent. Jede Verzweigung, die dieser Bogen empfiehlt, muss eine Situation haben, in der sie die richtige Antwort ist. Ein Pfad, der bei jedem Fork die schwächere Option nimmt, ist kein Vorschlag, sondern eine Sackgasse.

**Keine Zahlen in die Kapitelprosa.** Werte, Stufen, Rundenzahlen und Klassennamen erscheinen im Bogen und im Level-Dokument, nie im Mund einer Figur.

---

## Bekannte Fallen

Die meisten spielbaren Bögen haben **leere** Werte-Tabellen. Das ist der offene Rückstand des Projekts, nicht der Normalzustand. Wird einer gefüllt, gilt die Ableitung oben vollständig – nicht „schnell plausible Zahlen eintragen". Und ein gefüllter Bogen ist kein Vorbild, nur weil er gefüllt ist: die wenigen bestehenden entstanden vor diesem Skill.

**Erfundene Klassen.** Der häufigste und teuerste Fehler. Ein Klassenname, der plausibel klingt, ist damit nicht im Katalog – *Warlord*, *Dark Mage*, *Hexenmutter* sind alle schon so entstanden. Jede Klasse im Pfad in `Unit-Classes.md` nachschlagen, keine ausgenommen. Und einen Lord Title trägt nur, wer Dardan oder Hasan ist – jeder andere Bogen nennt die Master-Klasse beim Namen.

**Erfundene Waffentypen.** Dieselbe Falle eine Ebene tiefer. Der Waffentyp steht in `catalog/Weapons.md`, `catalog/Magic-Tomes.md` oder in der Spalte *Weapon Types* von `Unit-Classes.md` – oder er existiert nicht. „Magie" und „Dark Tome" sind beides keine Typen; die Typen sind die neun Elemente.

**Caps überschritten.** Maximalwerte werden geschätzt statt gerechnet. Die Erreichbarkeitsprobe oben ist genau dagegen da.

**Falscher Bezugslevel.** Stufe 45 ist das Promotions-Gate, nicht das Ende. Der Level-Cap steht im Balancing-Guide und liegt höher. Wo ein Bogen „Max Level 45" sagt, ist das eine Altlast aus der Zeit vor dem aktuellen Level-Band.

**Budget unterschritten ohne Ausgleich.** Ein niedriges Wachstum lässt sich nicht mit hohen Basiswerten begründen – die wirken zu Beginn, das Budget wirkt über 20 bis 50 Level-Ups. Wer unter dem Budget bleibt, begründet das über einen Cap-Vorteil oder eine starke Passive, nicht über den Startwert.

**Sprachmischung in den Tabellenköpfen.** Der Werteblock ist Gameplay und damit **Englisch** – *Cost*, *Effect*, *Rank*, nicht „Kosten", „Effekt", „Rang". Ältere Bögen wechseln innerhalb derselben Datei; beim Anfassen wird auf Englisch vereinheitlicht.

Welche Bögen heute konkret betroffen sind, steht in `notes/Character-Sheet-Drift.md` – dort mit Datei, Befund und Schwere. Diese Liste hier nennt die Fallen; jene Datei nennt die Fundstellen.

---

## Nach dem Ausfüllen

- Rekrutierungstabelle in `design/Progression-System.md` um die Einheit ergänzen (Beitrittslevel, Tier)
- Neue Klasse, Fähigkeit, Kampfkunst, Zauber oder Waffe → Eintrag im passenden `design/catalog/`-Dokument, sonst existiert sie nicht
- Persönliche Fähigkeit → Zeile in `catalog/Abilities.md`, Abschnitt *Personal Abilities*
- Trägt die Rekrutierung ein Level → `design/levels/` gegenprüfen
- `CHANGELOG.md` unter `[Unreleased]`: die Entscheidung, nicht die Datei – Archetyp und Nische, bei Änderungen an bestehenden Werten das Warum

## Vor dem Abschluss

- Beitrittslevel und Tier aus dem Progression-System, nicht geschätzt?
- Jede Klasse im Pfad existiert im Katalog und geht aus ihrer Vorgängerin hervor?
- Lord Title nur bei Dardan oder Hasan, sonst die Master-Klasse beim Namen?
- Basiswerte aus dem Meilenstein beim Beitrittslevel abgeleitet, Klassenmodifikator eingerechnet?
- Wachstumssumme im Budget, MP separat, Profil statt Gleichverteilung?
- Erreichbarkeitsprobe gerechnet – kein Maximalwert über Cap oder über dem, was erreichbar ist?
- Jede Fähigkeit, Kampfkunst und Waffenart im Katalog vorhanden?
- Genau eine persönliche Fähigkeit, an eine herstellbare Bedingung geknüpft?
- Eine benannte Schwäche – und eine Rolle, die keine bestehende Einheit schon besser ausfüllt?
- Bei Part 05/06: hat der andere Strang ein gleichwertiges Gegenstück?

---

Systemarbeit gehört zu Rulewright. Die Story-Hälfte desselben Bogens trägt `charactercraft` und wird **zuerst** geschrieben – die persönliche Fähigkeit übersetzt, was dort über die Figur steht, und kann ohne sie nicht abgeleitet werden.

Dieser Skill trägt die Regeln, `design/` trägt die Zahlen, `notes/Character-Sheet-Drift.md` trägt den aktuellen Stand des Bestands.
