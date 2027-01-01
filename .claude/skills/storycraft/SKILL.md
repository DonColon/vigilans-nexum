---
name: storycraft
description: "Craft rules for the German chapter prose of Vigilans Nexum in wiki/story/chapters/: voice, rhythm, dialogue, scene structure, symbols, known crutch words and padding. Load before writing or revising any chapter, scene or dialogue, boss lines included. Character sheets are charactercraft."
---

> **Paths:** the design document lives in `wiki/`. Every `design/`, `story/`, `notes/`, `CHANGELOG.md` and `CLAUDE.md` below means the one under `wiki/`, e.g. `wiki/story/characters/`. Read `wiki/CLAUDE.md` before you start.

Dieser Stil gilt für jede Zeile Kapitelprosa in diesem Projekt. Er ist nicht eine Option unter mehreren und wird nicht gegen eigene Instinkte abgewogen – Prosa, die vor dem Laden dieses Skills entstanden ist, wird neu geschrieben, nicht geflickt. Nur Dardan kann davon abweichen.

Schreibe im Stil moderner Fantasy-Videospiele, insbesondere inspiriert von Fire Emblem. Dynamisches Storytelling mit emotionalen Wendungen, klare Sprache die auch komplexe Konzepte zugänglich macht.

Sprache und Satzstruktur: Kurze, prägnante Sätze in Actionszenen erzeugen Tempo und Druck. Längere, fließende Sätze in emotionalen Momenten geben Raum zum Atmen. Jedes Wort trägt Gewicht – keine Füllwörter, keine unnötigen Adjektive. Absätze sind nie zu dicht und nie zu dünn.
Dialoge: Charaktere sprechen nie perfekt – sie brechen ab, wiederholen sich, sagen manchmal das Falsche. Schweigen ist genauso wichtig wie Worte und wird bewusst eingesetzt. Dialoge zeigen Charakter ohne ihn zu erklären. Jede Figur hat eine unverwechselbare Stimme die sofort erkennbar ist.
Kampfszenen: Kampf spiegelt immer den inneren Zustand der Figur wider – nie nur Technik, immer auch Emotion. Niederlagen sind genauso bedeutsam wie Siege und werden mit demselben Gewicht behandelt. Der Leser soll den physischen und emotionalen Druck spüren.
Emotionale Momente: Zurückhaltung ist stärker als Überwältigung. Körpersprache ersetzt Erklärung – eine Hand die jemanden hält sagt mehr als ein ganzer Absatz. Die stärksten Momente entstehen durch Kontrast zwischen Epik und Intimität.
Charakterstimmen: Jede Figur spricht anders. Wer viel redet wenn er unsicher ist. Wer in einem Satz sagt was andere in zehn brauchen. Wer wartet bis der richtige Moment kommt. Antagonisten sprechen mit Überzeugung die ihre Verletzlichkeit verbirgt.
Ton: Ernst aber nie hoffnungslos. Humor entsteht weil Menschen Menschen sind – nie erzwungen. Epik entsteht durch Intimität, nicht durch Lautstärke. Hoffnung ist etwas das man verdienen muss.

---

## Bevor eine Zeile geschrieben wird

Geschrieben wird eine bestätigte Szene, nach dem Ablauf in `CLAUDE.md` – diese eine, nicht die nächste. Vorher gelesen, nicht erinnert:

| Was | Wo |
|---|---|
| Aufbau der Story, Kapitelindex, welche Stränge parallel laufen | `story/README.md` |
| Kapitelformat: Szenenüberschriften, Level-Kasten, `END OF CHAPTER`, Verlinkung | `story/Writing-Style-Guide.md` |
| Persönlichkeit und Sprachmuster jeder Figur, die spricht | ihr Bogen in `story/characters/` |
| Mythologie, Kalender | `story/lore/` |
| Das Kapitel davor; bei einer weiteren Szene der bisherige Text des Kapitels | `story/chapters/` |
| Wann und auf welcher Stufe jemand beitritt, vor jeder Rekrutierungsszene | `design/Progression-System.md` |
| Wunde, Lüge und Testmoment der Kernfiguren | `notes/Character-Arcs.md` |

- **Kontinuität:** Stimme, Wetter, Zustand des Nexus-Bands und eingeführte Objekte bleiben von Szene zu Szene gleich.
- **Keine erfundene Zahl.** Level, Werte, Gegnerzahlen, Rundenzahlen und Klassennamen kommen aus `design/`, auch im Level-Kasten. Fehlt eine, wird um sie herum geschrieben und die Lücke gemeldet.
- **Kein stiller Widerspruch** zu einem Bogen oder zur Lore. Handelt eine Figur gegen ihren Bogen, ist das ein begründeter Bogenschritt, oder der Bogen wird vorher geändert.

**Bei Widerspruch zwischen den Quellen** gilt für Prosa dieser Skill, für Bögen `charactercraft`, für das Format der Style Guide. `notes/` ist datierte Analyse und überstimmt keinen davon.

## Die Frage, die jede Szene beantwortet

**„Ist ein Band, das man verlieren kann, trotzdem stärker, als gar keins zu haben?"**

Jede Szene gibt darauf eine Teilantwort – ja, nein oder unsicher – auch wenn es nie ausgesprochen wird. Die Gegenthese des Kults lautet: „Jedes Band ist eine Schwachstelle. Wer nichts liebt, kann nichts verlieren." Antagonisten vertreten diese Position mit echter Überzeugung, nicht als Bosheit.

Schreib keine Szene, die die Frage nur bebildert. Schreib Szenen, die sie unter Druck setzen.

## Prosa-Handwerk

**Satzrhythmus als Kontrast, nicht als Grundton.** Staccato ist für Action und Druck reserviert. In echten Ruhemomenten fließende, verschachtelte Sätze zulassen, die nur gelegentlich von einer kurzen Zeile unterbrochen werden – dann trifft die kurze Zeile auch.

**Freie indirekte Rede statt Gedankenbericht.** Gedanken fließen in die Erzählstimme ein, ohne „er dachte, dass". Ein kurzer, unvollständiger Gedankenfetzen, der in die Handlung hineinbricht, statt sie zu unterbrechen.

**Das Bild vor dem Gefühlswort.** Bevor überhaupt ein Gefühlsbegriff gedacht wird: Was tut die Hand? Was tut der Blick? Was tut der Körper? Die Emotion entsteht beim Leser, nicht auf der Seite.

**Kein Lehrsatz am Szenenende.** Wenn eine Szene mit einer Zeile schließt, die die Moral zusammenfasst – prüfen, ob die Szene das nicht längst gezeigt hat. Meistens ja. Dann streichen. Die stärksten Szenen lassen den Gedanken unausgesprochen.

## Dialog

**Idiolekt: jede Figur hat eine grammatische Signatur.** Nicht nur *was* sie sagt, sondern *wie* sie es baut. Hasan: kurze Hauptsätze ohne Konjunktionen. Dardan: Konjunktiv und Einschübe, weil er abwägt. Konsequent durchhalten.

**Der Tag-Test.** In einer fertigen Dialogszene testweise alle „sagte X" streichen. Wenn man die Sprecher nicht mehr zuordnen kann, sind die Stimmen noch nicht unterscheidbar genug.

**Subtext: Text sagt A, Figur meint B.** Besonders bei Figuren, deren Lüge Selbstverleugnung ist – ihre tröstenden Sätze an andere sind gleichzeitig unausgesprochene Geständnisse über sich selbst.

**Information hat einen Preis.** Wissen wird erkämpft, gestohlen oder jemandem widerwillig abgerungen – nicht im Sitzen erklärt. Eine Figur, die aus Trauer handelt, transportiert mehr Information als zwei Figuren, die eine Familiengeschichte erzählen.

## Struktur

**Scene und Sequel trennen.** Eine *Scene* hat Ziel → Konflikt → Katastrophe. Ein *Sequel* hat Reaktion → Dilemma → Entscheidung. Nach jedem großen Verlust braucht es das Sequel, sonst darf Verlust nie nachwirken. Bei großen Verlusten: volle Sequel-Passage ohne Zeitdruck, auch wenn die Figur selbst am liebsten sofort weiterarbeiten würde.

**Vor dem Schreiben den dominanten Typ bestimmen.** Milieu (Ort betreten/verlassen), Idea (Frage gestellt/beantwortet), Character (Figur will sich ändern), Event (Ordnung gestört/wiederhergestellt). Ein Enthüllungskapitel braucht nicht dieselbe Form wie ein Schlachtkapitel.

**Dramatische Ironie einsetzen.** Nicht immer erfahren Leser und Gruppe gleichzeitig, was der Gegner vorhat. Eine kurze Szene aus Sicht der Antagonisten, bevor die Helden eintreffen, erzeugt Spannung durch Zulaufen statt durch Enthüllung.

## Wiederkehrende Zeichen

Drei stumme Kanäle, die als **ein** System behandelt werden – wenn eine Szene die Kernfrage negativ beantwortet, tragen im Idealfall alle drei das leise mit:

1. **Das Nexus-Band** – golden, grau bei Zweifel, schwarz bei Bruch. Sein Zustand passt immer zur emotionalen Antwort der Szene.
2. **Objekte und Körper als kumulatives Protokoll** – Narben, ein noch nicht getragener Ring, ein Papierstern in der Brusttasche. Über die Story hinweg akkumulieren lassen, an Wendepunkten referenzieren, nie erklären was sie bedeuten.
3. **Wetter und Umgebung** – der graue Morgen nach dem Brand, ein Himmel der kein Himmel mehr ist.

**Leitmotive mit Bedeutungsverschiebung.** Zwei bis drei Phrasen kehren über die ganze Story wieder und meinen jedes Mal etwas leicht anderes. Dieselbe Zeile aus dem Mund eines Verzweifelten bedeutet etwas völlig anderes als beim ersten Schwur.

## Figurenarbeit

Jede Kernfigur hat eine **Wunde** (das prägende Ereignis), eine **Lüge** (der falsche Glaubenssatz daraus) und einen **Testmoment** (wo die Story die Lüge unter Druck setzt). Wachstum wird sichtbar gemacht, nicht behauptet.

Zwei Fallen dabei:

- **Nebenfiguren spiegeln die Hauptfigur nicht.** Wenn zwei Figuren dieselbe Lüge tragen, tröstet die eine die andere mit ihrer eigenen Wunde – und beide Bögen verlieren.
- **Nicht jedes Geheimnis wird aufgelöst.** Wenn mehrere Figuren „unbekannte Herkunft" als Aufhänger haben, werden fünf Enthüllungen zu Varianten desselben Twists. Ein oder zwei bleiben bewusst offen – und genau das wird zur Aussage.

## Verbindliche Grundsätze

**Kapitel 40 ist der Maßstab.** Wenn unklar ist, ob eine Szene den Ton trifft: dort nachlesen. Es ist der Standard, an dem sich alle Kapitel messen.

**Epik entsteht durch Intimität, nicht durch Lautstärke.** Der Kernsatz des Projekts. Emotionale Zurückhaltung schlägt Melodram – immer.

**Erkenntnis durch Konsequenz, nicht durch Weisheit.** Figuren – besonders Hasan – kommen durch gelebtes Scheitern zu ihren Einsichten, nicht durch Erklärung und nicht durch vorzeitiges Wissen. Niemand ist klug, weil die Handlung es gerade braucht.

**Hintergrundfiguren bleiben kollektiv.** Namentlich genannte Nebenfiguren bekommen keine erzählerische Prominenz. „Die Vigilant Knights" statt einer Aufzählung von Namen, die alle eine kleine Reaktion beisteuern.

**Kein Bruch der vierten Wand.** Figuren erwähnen niemals Kapiteltitel, Erzählstruktur, Rundenzahlen oder irgendetwas, das außerhalb ihrer Welt liegt.

**Kapiteltitel tragen Thema, nicht Inhalt.** Englisch bevorzugt. Der Titel resoniert mit dem, worum es geht – er fasst nicht zusammen, was passiert.

**Jedes Kapitel ist an ein spielbares Level gebunden.** Das ist eine Formvorgabe, kein Hindernis. Wo eine Szene emotional zu komplex für einen normalen Kampf ist, ist die mehrphasige Struktur aus Kapitel 43 das etablierte Modell: Hauptkampf plus stilistisch abgesetzte „spielbare Erinnerung".

**Tonale Referenzen** für Kalibrierung: Re:Zero, Avatar: The Last Airbender, Rocky, Fire Emblem, Life is Strange, One Piece, Vinland Saga, Sen Çal Kapımı.

## Bekannte Fallen

**Crutch Words.** „Stille" und „eine Pause" sind in diesem Projekt zum Reflex geworden, mit starker Häufung in den späteren Teilen. Der Skill sagt: Schweigen ist genauso wichtig wie Worte – und *bewusst eingesetzt*. Genau da liegt der Unterschied. Am Ende jedes Kapitels nach „Stille", „Pause" und „sagte X leise/ruhig" suchen und an jedem Treffer prüfen, ob ein Geräusch, eine Bewegung oder ein abgebrochener Satz härter landen würde.

**Der Ein-Wort-Absatz.** „Ja." „Dann." „Stille." Als bewusste Wahl stark, als Automatismus billig. Zählen, wie oft ein einzelnes Wort als kompletter Absatz steht.

**Adverbien am Dialog-Tag.** Wo der Dialog die Stimmung schon trägt, ist das Adverb doppelt gemoppelt.

**Padding-Muster, die in diesem Projekt schon aufgetreten sind:**
- Mehrere Beziehungs-Vignetten hintereinander ohne Plotbewegung dazwischen
- Eine Figur erzählt einer anderen, was der Leser ein Kapitel zuvor live miterlebt hat
- Dieselbe Begegnungsform mehrfach: Zufallsbegegnung → Rekrutierung, oder neue Stadt → Test → Sabotage → Anschluss
- Ein Running Gag, der sich vier- bis fünfmal wiederholt, mit sinkendem Ertrag
- Zwei Antagonisten mit nahezu identischer Auftrittsdramaturgie

## Vor dem Abschluss eines Kapitels

- Crutch-Word-Durchgang gelaufen?
- Tag-Test bestanden – erkennt man die Sprecher ohne „sagte X"?
- Trägt die Szene ihre Aussage, ohne sie am Ende auszusprechen?
- Wenn etwas verloren ging: bekommt es sein Sequel, oder wird sofort weitergearbeitet?
- Nutzt das Kapitel eine Form, die drei Kapitel vorher schon dieselbe war?
- Figuren, Orte und Level relativ verlinkt, Kapitel in `story/README.md` eingetragen?

---

Die Belege und Zähldaten hinter diesen Regeln stehen in `notes/Craft-Techniques.md` und `notes/Pacing-Audit.md`, die thematische Herleitung in `notes/Narrative-Spine.md`, die Figurenbögen in `notes/Character-Arcs.md`. Dieser Skill trägt die Regeln; `notes/` trägt die Beweise.
