# Cutscenes

How the story is told between and around the battles: scenes played by the units on the map, with dialogue, a few lines of narration and music. This document holds the rules; it has no values of its own and no catalog entries. What is said in a scene comes from the chapter.

> **Related files:** [Chapter 01](../../story/chapters/Part-01-Path-Of-Liberation/Chapter-01-Every-End.md) · [Level 01](../levels/Level-01-Every-End.md) · [Chain Attack](Chain-Attack.md) · [Saving](Saving.md) · [Sound Effects](../Sound-Effects.md)

---

## Overview

A cutscene is a scripted scene on a map. The figures walk, turn, speak and react while the camera follows, and the player only moves the text on. Scenes stand before a battle, after it, or take a battle over when its goal is reached.

The purpose in one sentence: **the player knows who is fighting and why before giving the first order, and sees what the victory has cost.**

---

## Prerequisites

| Condition | Rule |
| --------- | ---- |
| Place | Every scene plays on a map: the one of the battle it belongs to, or one of its own |
| Text | The chapter leads. A scene shows what the chapter tells and adds no events, people or knowledge |
| Control | No unit can be commanded during a scene |

---

## Cost

| What | Value |
| ---- | ----- |
| Resource, action | None |
| Further cost | The player's time. Every scene can be skipped |
| Visible before use | The way to skip is shown on screen during the scene |

---

## Core Rules

### 1 – Where scenes stand

| Scene | When |
| ----- | ---- |
| Opening | Before the first turn of a battle, and after the chapter card where there is one |
| Closing | After the victory, before the next battle or the end of the chapter |
| Defeat | Where a defeat is part of the story, instead of the defeat banner; then the battle starts over (Ch 01, fight 1) |
| Takeover | In the moment the goal is reached, without a victory banner. The battle does not continue (Ch 01, fight 3) |

Scenes may follow each other without a battle between them, also on different maps.

The **chapter card** with number and title stands only at the start of a chapter, never between its battles.

### 2 – Dialogue before narration

1. **What is said is dialogue.** It appears in the text box with the speaker's picture, head to chest, and the first name over the words. A page has at most three lines, and the scene plays on the map.
2. **What can be seen is shown.** Walking, turning, falling and fire are played by the figures and the map, not described.
3. **Narration only supports.** A short line without a speaker stands where the picture is not enough: a thought, a jump in time, something that cannot be drawn. It never repeats what is on screen.

### 3 – What a scene can do

Figures enter, leave, walk, turn, speak, are struck, fall and get up. The camera moves to a place or follows a figure. The screen fades out and in. The ground trembles, and the light of the scene changes its colour. Two figures can trade places in a light that lies on them alone, and a figure can tremble with fear, grief or rage. Music and sounds begin and end. Steps run one after another or at the same time.

**Nothing jumps.** Where a battle and a scene meet, a curtain falls and rises again, because the figures rarely stand where the battle left them. That holds for an opening that ends in the starting formation as well (decided by Dardan, 2027-01-02). Within a scene a change of place is a fade with people walking into it and out of it.

A scene changes nothing in the run: no HP, no items, no levels. A battle always begins with its own starting formation, and **the opening before it ends in that formation**: everybody walks to their start tile, with the weapon they will fight with. Otherwise the figures jump, and the player cannot tell why they stand there.

### 4 – What the figures wear

- **A named character wears the clothes of their character sheet in every cutscene**, whatever class they have. The sheet's *Appearance* describes them.
- **As a Citizen they wear the same clothes in battle too.** From the first promotion on, the battle shows the body of the class and the cutscene still shows the person.
- **Everybody without a sheet** – the older children, traders, soldiers – looks the same in scenes and in battle.

### 5 – Music

- **There is one general battle song**, `battle-map`. Every battle uses it unless it is given one of its own.
- **The scene before a battle has its own song.** When the battle begins, the battle song takes over.
- **The scene after fight 2 of Ch 01 has two.** `market-brawl` accompanies the flight of the older children and the adults, `burning-bellum` begins with the explosions and belongs to the destruction of Bellum as a whole: it runs on without a break into the scene before fight 3. The fall of the blond boy and the oath between the two songs are silent.

- **The scene after fight 3 is silent until the knight comes.** `battle-map` breaks off when Ivan falls, and the sacrifice has only sounds, the exchange its own ([Sound Effects](../Sound-Effects.md), `nexus/exchange`). `burning-bellum` sets in with the knight, at its loudest passage, and fades out when he sends the children to their friend.
- **From the moment Leona goes to Dardan until the oath plays `after-the-storm`**: a piano and few strings, with the tune of the title screen over darker chords first and as it is known in the middle. The chapter ends with the theme of the game.

| Ch 01 | Scene before it | Battle | Scene after it |
| ----- | --------------- | ------ | -------------- |
| Fight 1, the duel | `friendly-duel` | `battle-map` | `friendly-duel` again, after a victory and after a defeat |
| Fight 2, the older children | `market-brawl` | `battle-map` | `market-brawl`, then `burning-bellum` |
| Fight 3, the red soldier | `burning-bellum`, from the first explosions on | `battle-map` | `burning-bellum`, then `after-the-storm` |

### 6 – Moving on and skipping

*Confirm* completes the line and then moves on. Skipping is done by holding the cancel button for a moment, so that no single press loses a scene. It ends the whole scene and leads straight to what follows it. A skipped scene and a watched one leave the run in the same state.

### 7 – Saving

The [chapter save](Saving.md#1--the-chapter-save) is written before the opening scene. Whoever quits during a scene sees it again from its start. A battle that starts over after a defeat does **not** repeat its opening scene. A scene cannot be suspended.

---

## Acquisition / Access

**Universal.** Scenes belong to the chapter and play by themselves.

---

## Strategic Depth

None, on purpose: a scene asks for no decision. It may show what a decision will hang on, such as who the enemy's leader is or where the soldier blocks the gate. Whatever a player needs for the battle must also be visible in the battle, because the scene may have been skipped.

---

## Design Pillars

*Proposed, pending Dardan's review (2027-01-01).*

| Pillar | Question | Answer |
| ------ | -------- | ------ |
| **Bonds** | Does it strengthen the connections between units? | **Yes.** The units the player moves are the people who speak, on the same map |
| **Depth** | Easy to learn, hard to master? | **No, and it should not.** There is nothing to master |
| **Weight** | Do the decisions have long-term consequences? | **Indirectly.** Scenes show what a battle has cost |
| **Integration** | Does the mechanic tell a story? | **Yes.** That is its only task |
| **Fairness** | Is the challenge respectful of the player's time? | **Yes.** Every scene can be skipped, and a lost battle does not repeat its opening |

**Anti-pillar check:** nothing is earned by watching and nothing is lost by skipping.

---

## Introduction

**First chapter:** Ch 01, before fight 1.

**How it is introduced:** The game begins with one: the market square, and Dardan and Hasan facing each other.

**What the player must already know:** Nothing.

---

## Interaction with Other Mechanics

| Mechanic | Interaction |
| -------- | ----------- |
| **[Chain Attack](Chain-Attack.md)** | The chain attack on the red soldier is followed by a takeover |
| **[The Nexus](Nexus.md)** | Dardan changing places with Leona in Ch 01 is part of the scene only. The light lies on the two of them, two threads that cross, and never on the whole screen; there is no name, no symbol and no explanation ([Level 01](../levels/Level-01-Every-End.md#die-zwischensequenz-nach-dem-kettenangriff)) |
| **[Saving](Saving.md)** | See *Core Rules → 7* |

---

## Open Decisions

1. **`friendly-duel` and the last battle of the game.** It was meant for the show fight of Dardan and Hasan as well (2026-12-31). Conservative: it plays in the scene before that fight, as in Ch 01. The alternative gives that one battle the song for itself.
2. **Skipping asks no question.** Conservative: the scene ends at once. The alternative asks first.

**Decided by Dardan and therefore not listed** (2027-01-01): the chapter card stands only at the start of a chapter; scenes play on the map for now; the text box shows the face of the speaker, cut from the figure as in the unit window (2027-01-02); narration only supports; named characters wear the clothes of their sheets as Citizens and in every cutscene; `battle-map` is the general battle song, `friendly-duel` and `market-brawl` belong to the scenes before fights 1 and 2, `market-brawl` also to the adults after fight 2, and the destruction of Bellum has a song of its own (2027-01-02); the sacrifice after fight 3 is silent, the knight brings `burning-bellum` at its loudest, and the chapter ends with a quiet song on the tune of the title (2027-01-02); the children of Ch 01 wear the clothes of their sheets with heads without beards.

---

**Version:** 1.0
**Created:** 2027-01-01
**Last updated:** 2027-01-02
**Cross-references:** [Saving](Saving.md) · [Chain Attack](Chain-Attack.md) · [Level 01](../levels/Level-01-Every-End.md) · [Design Pillars](../Design-Pillars.md)
