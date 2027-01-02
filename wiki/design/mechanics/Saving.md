# Saving

How a run is kept: the save written between battles, the suspended battle written in the middle of one, and what is left when the player quits without either. This document holds the rules; its one value is in its own [Balancing](#balancing) section. It has no catalog entries.

> **Related files:** [Combat Fundamentals](Combat-Fundamentals.md) · [Chain Attack](Chain-Attack.md) · [Balancing Guide → Difficulty Mode Scaling](../Balancing-Guide.md#-difficulty-mode-scaling) · [Design Pillars](../Design-Pillars.md)

---

## Overview

There are two kinds of save, as in Fire Emblem. The **chapter save** holds the run between two battles: within a chapter it is written by itself, at the end of a chapter the player writes it. The **suspended battle** is written by the player during a battle: it holds the battle exactly as it stands, returns to the title screen, and is **used up when it is resumed**.

The purpose in one sentence: **the player can stop at any time without losing a battle, and cannot use stopping to take a decision back.**

|              | Chapter save | Suspended battle |
| ------------ | ------------ | ---------------- |
| Written | By itself between the battles of a chapter, by the player at its end | By the player, with *Suspend* |
| Holds | The run at the start of the battle | The battle as it stands |
| Continues | At the start of that battle | At the same moment of the same turn |
| Can be loaded | As often as wanted | Once |

---

## Prerequisites

| Condition | Rule |
| --------- | ---- |
| Phase | *Suspend* is offered on the Player Phase, while no unit is being moved, and in the preparations before a battle |
| Enemy Phase, a fight in progress | Not possible. The player waits until the map is theirs again |
| Running game | A run belongs to one save slot, chosen when it begins. Everything is written to that slot, until the player saves to another at the end of a chapter |

---

## Cost

| What | Value |
| ---- | ----- |
| Resource | None |
| Action | None. No unit spends its turn |
| Further cost | **The game is left.** There is no way to save a battle and play on from there, so a suspended battle is never a second chance held in reserve |
| Visible before use | The game asks before it saves and says that it returns to the main menu |

---

## Core Rules

### 1 – The chapter save

The run is written by itself when a new game begins and whenever a won battle leads to the next one of the same chapter. It holds the chapter, the army with its levels and packs, the units that have fallen for good, the convoy, the playtime and the state of the dice.

In a chapter with several battles, **each battle has its own chapter save**. Whoever wins the first fight of Ch 01 and quits in the second starts again at the second.

A lost battle starts over from the same save.

**At the end of every chapter the save screen comes up** (decided by Dardan, 2027-01-02), after the last scene and before the next chapter's card. It shows all slots and stands on the run's own.

- Choosing a slot writes the run there. From then on the run belongs to that slot; the old one keeps what it held.
- Backing out goes on without saving. The slot then still holds the last battle of the chapter, until the next chapter save is written.
- After saving, the card of the next chapter follows (decided by Dardan, 2027-01-02). As long as that chapter cannot be played yet, its card says that the story is to be continued and leads to the main menu, and so does *Continue*. Once the game has the chapter, the same save goes on there.

### 2 – Suspending a battle

1. The player chooses *Suspend* and confirms.
2. The battle is written into the run's slot, beside the chapter save, which stays as it is.
3. The game returns to the title screen. If the battle cannot be written, it is not left.

The suspended battle holds everything a decision can hang on: every unit with its place, HP, pack and whether it has acted, the fallen, the turn, the convoy, opened doors and chests, visited houses, conversations already held, and the shield of a Special enemy.

Suspended during the preparations, it holds the army as arranged so far, and continues in the preparations.

### 3 – Resuming

*Continue* on a slot with a suspended battle goes straight back into it, with no chapter card and no phase banner. **At that moment the suspended battle is struck from the slot.** From then on the slot holds only the chapter save again.

| What the player does | Where *Continue* leads |
| -------------------- | ---------------------- |
| Suspends the battle | Into the battle, where it was left |
| Resumes it and suspends again | Into the battle, where it was left the second time |
| Resumes it and quits without suspending | To the start of the battle |
| Quits a battle without ever suspending | To the start of the battle |

### 4 – The dice are saved too

Both saves hold the state of the dice. A resumed battle rolls what it would have rolled without the break: the same attack, made in the same order, has the same result. Suspending before a risky attack therefore changes nothing about it.

### 5 – Slots

Each slot holds one run: its chapter save and at most one suspended battle. A new game may be begun in an occupied slot and replaces the run in it, suspended battle included. **The game asks before it writes over another run** (decided by Dardan, 2027-01-02), for a new game and at the end of a chapter, because that run is gone for good. Saving to the run's own slot asks nothing.

---

## Acquisition / Access

**Universal.** Both saves are there from the first battle, in every chapter. Nothing unlocks them.

---

## Strategic Depth

Saving is meant to add **no** tactical option, and that is its design:

- **Stopping is free.** A long battle can be split over several evenings, and the player never has to finish a turn in a hurry.
- **A mistake stays.** The only way back is the start of the battle, which costs everything played since. Whether a fallen unit is worth that is the player's decision, and a real one.
- **Planning beats retrying.** Because the dice are saved, a bad roll cannot be tried again by loading.

---

## Design Pillars

*Proposed, pending Dardan's review (2026-12-31).*

| Pillar | Question | Answer |
| ------ | -------- | ------ |
| **Bonds** | Does it strengthen the connections between units? | **Indirectly.** A fallen unit cannot be fetched back by loading a moment earlier, which is what gives its loss meaning |
| **Depth** | Easy to learn, hard to master? | **No, and it should not.** Saving is a service, not a system to be mastered |
| **Weight** | Do the decisions have long-term consequences? | **Yes.** It protects the weight of every other decision: no single move can be undone, only the whole battle |
| **Integration** | Does the mechanic tell a story? | **No.** It stands outside the world |
| **Fairness** | Is the challenge respectful of the player's time? | **Yes.** The player can stop on any of their turns and loses nothing by it |

**Anti-pillar check:** **No grinding:** nothing is earned by saving. **No power without a price:** it gives no power. **Nothing that works only with over-trained units:** it does not read units at all. **Nothing generic:** it is Fire Emblem's convention, kept on purpose.

**Is there a combination that trivialises a fight?** Repeated loading would be the candidate. Rules 3 and 4 close it: the suspended battle can be loaded once, and the dice do not change.

---

## Introduction

**First chapter:** Ch 01, fight 1.

**How it is introduced:** It is not taught. *Suspend* stands in the map menu beside *Options*, and the question after it says what it does.

**What the player must already know:** Nothing.

---

## Balancing

| Parameter | Value | Status |
| --------- | ----- | ------ |
| Save slots | 3 | As built, not yet decided |

The number of slots tunes only how many runs can be kept side by side. That a suspended battle can be loaded **once** is a rule, not a tuning value.

---

## Interaction with Other Mechanics

| Mechanic | Interaction |
| -------- | ----------- |
| Permadeath *(not yet documented)* | A unit that fell in a suspended battle is still fallen when it is resumed. It is lost for good only once the battle is won |
| Divine Pulse *(undecided)* | Would be the opposite tool: a turn taken back inside the battle, counted and paid for. If it comes, the uses left have to be saved with the battle |
| **[Combat Fundamentals](Combat-Fundamentals.md)** | Every roll comes from the saved dice |
| **[Chain Attack](Chain-Attack.md)** | The shield bar of a Special enemy is saved as it stands |
| Every mechanic with a state in battle | A cooldown, a count or a mark that lasts longer than one action belongs to the suspended battle. A mechanic that adds one is not finished until it survives a break |

---

## UI & Display

- **Map menu:** *Suspend* (German: *Speichern*), above *End Turn*.
- **Preparations menu:** the last row.
- **The question:** "Save and return to the main menu?" with *Save and Quit* and *Keep Playing*.
- **Save screen at the end of a chapter:** the slot list under the heading *Save Game*, with a line that says what confirming and backing out do.
- **Before another run is written over:** "Overwrite slot 2?" with *Overwrite* and *Cancel*, standing on *Cancel*.
- **Slot list:** a slot with a suspended battle says so and names its turn. Every slot shows chapter, playtime, date and a picture of the map, for a won battle as it stood at the victory.

---

## Open Decisions

1. **Does the game say that a suspended battle can be loaded once?** Conservative, as written: no, as the question names only the return to the main menu. The alternative adds a line to it, which would serve *No Hidden Information* better.
2. **Battle saves on easier modes.** Conservative, as written: the same rules in every mode. Radiant Dawn allows saves in battle that can be loaded again on its lower difficulties. This belongs to the Difficulty Modes page, once it is written.
3. **The number of save slots** (*Balancing*).
4. **The saved dice** (*Core Rules → 4*). Conservative, as written: loading rerolls nothing. The alternative draws new dice on resuming, which would make suspending before a risky attack worthwhile.

**Decided by Dardan and therefore not listed:** saving in a battle works as in Fire Emblem – it returns to the main menu, and the save is discarded when it is resumed (2026-12-31).

---

**Version:** 1.0
**Created:** 2026-12-31
**Last updated:** 2027-01-02
**Cross-references:** [Combat Fundamentals](Combat-Fundamentals.md) · [Chain Attack](Chain-Attack.md) · [Balancing Guide](../Balancing-Guide.md) · [Design Pillars](../Design-Pillars.md)
