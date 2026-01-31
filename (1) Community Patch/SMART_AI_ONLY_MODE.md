# Smart AI Only (Balanced, No High-Difficulty Cheats) - Implementation Guide (Modpack)

Goal: add a new game option that gives **major AI civs** stronger decision making (tactical + diplomacy) **without** higher-difficulty economic/starting-unit cheats (keeps Prince baseline), and makes **city-states slightly stronger than Prince**. This is designed to avoid a backfire where Deity-level aggression is paired with only Prince-level production/XP advantage.

All instructions below target the **modpack copy** so you can avoid a rebuild:
`ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/...`

This guide describes what to change and where, with code examples. It does **not** implement the changes.

---

## Thesis (values, what they do, and why)

### Tactical AI (true "smarts")
- `TacticalSimMaxCompletedPositions`
  - Prince: 256
  - Proposed: 2560
  - What it does: caps how many completed tactical positions the simulator can score each turn; higher values let it compare more full-position outcomes in complex fights.
  - Why change: this is the main tactical strength lever; Deity-level depth reduces blunders and improves focus-fire without touching the economy.

- `TacticalSimMaxBranches`
  - Prince: 4
  - Proposed: 5
  - What it does: limits how many branches the simulator expands from a position; higher values explore more alternative sequences.
  - Why change: keeps branching depth aligned with the larger position budget so the search is meaningfully wider, not just deeper.

- `TacticalSimMaxChoicesPerUnit`
  - Prince: 4
  - Proposed: 5
  - What it does: caps how many move/attack choices per unit the simulator considers; higher values broaden unit-level options (flanks, retreats, target swaps).
  - Why change: ensures each unit has enough options to take advantage of the deeper search.

### Diplomacy/competition (moderate, not reckless)
These values are between King and Emperor to add competition without pushing Emperor/Deity war spirals.

- `LandDisputePercent`
  - Prince: 85
  - Proposed: 105
  - What it does: scales how strongly the AI values contested borders and reacts to land pressure; higher means more territorial tension.
  - Why change: modest bump to make expansion pressure and border friction more meaningful without forcing early wars.

- `WonderDisputePercent`
  - Prince: 85
  - Proposed: 105
  - What it does: scales how much the AI contests wonder race competition; higher means more willingness to compete and punish wonder spammers.
  - Why change: keeps wonders contested without turning into Emperor-style obsession.

- `MinorCivDisputePercent`
  - Prince: 85
  - Proposed: 105
  - What it does: scales how hard the AI contests city-state influence; higher means more rivalry over CS alliances.
  - Why change: keeps CS play active without constant bullying.

- `VictoryDisputePercent`
  - Prince: 100
  - Proposed: 120
  - What it does: increases aggressiveness toward civs pursuing the same victory (only if victory competition is enabled).
  - Why change: makes the AI more aware of direct victory races without jumping to Emperor levels.

- `VictoryDisputeMod`
  - Prince: 2
  - Proposed: 2
  - What it does: extra weighting applied to same-victory disputes.
  - Why change: keep the Prince baseline since the percent increase already raises competition.

- `VictoryBlockPercent`
  - Prince: 100
  - Proposed: 120
  - What it does: increases aggressiveness toward civs pursuing different victories (only if victory competition is enabled).
  - Why change: makes the AI more willing to interfere with off-path victories without overcommitting.

- `VictoryBlockMod`
  - Prince: 3
  - Proposed: 3
  - What it does: extra weighting applied to different-victory blocking.
  - Why change: keep baseline to avoid overreach while still raising the percent.

- `WonderBlockPercent`
  - Prince: 100
  - Proposed: 120
  - What it does: scales how aggressively the AI reacts to perceived wonder spamming.
  - Why change: encourages some counterplay to wonder snowballs without Deity-style clampdown.

- `WonderBlockMod`
  - Prince: -1
  - Proposed: 0
  - What it does: shifts the threshold at which another player is considered a wonder spammer (higher = easier to trigger).
  - Why change: small bump to make wonder blocking slightly more likely without going to Emperor extremes.

- `TechBlockPercent`
  - Prince: 100
  - Proposed: 120
  - What it does: scales how hard the AI tries to slow a tech leader (only when Science is default primary pursuit and victory competition is enabled).
  - Why change: adds pressure on runaway tech leads without constant tech-denial wars.

- `TechBlockMod`
  - Prince: 3
  - Proposed: 3
  - What it does: extra weighting applied to tech blocking.
  - Why change: keep baseline to avoid over-aggressive counterplay.

- `PolicyBlockPercent`
  - Prince: 100
  - Proposed: 120
  - What it does: scales how hard the AI tries to slow a culture leader (only when Culture is default primary pursuit and victory competition is enabled).
  - Why change: mirrors the tech block intent for culture without pushing Emperor behavior.

- `PolicyBlockMod`
  - Prince: 2
  - Proposed: 2
  - What it does: extra weighting applied to policy blocking.
  - Why change: keep baseline to prevent overreach.

- `PeaceTreatyDampenerTurns`
  - Prince: 18
  - Proposed: 15
  - What it does: number of turns after a peace treaty where the AI is docile and avoids DoF/DP; lower values allow earlier re-engagement.
  - Why change: slight reduction to allow normal rivalry to resume without constant war churn.

- `AggressionIncrease`
  - Prince: 4
  - Proposed: 6
  - What it does: increases desire to expand and diplomatic aggression toward players the AI dislikes.
  - Why change: small bump to keep pressure on the player without tipping into reckless wars.

- `HumanStrengthPerceptionMod`
  - Prince: 20
  - Proposed: 10
  - What it does: modifier to perceived human strength (higher = AI thinks humans are stronger and is more cautious; lower/negative = underestimates and is more likely to challenge).
  - Why change: underestimates the human slightly to add pressure; this is harder for the player even though the number is lower.

### AI economy/starting-unit baselines (Prince baseline, no high-difficulty cheats)
Interpretation note for inverted knobs: if higher values make the game easier for the human (like HumanStrengthPerceptionMod), stay at or below Prince even if that is numerically lower. For knobs where lower values help the AI (like costs), stay at or above Prince.

- `AIHappinessDefault`
  - Prince: 15
  - Proposed: 15
  - What it does: free global happiness for AI empires; higher values prevent early stagnation.
  - Why change: keep Prince baseline so the AI is not penalized relative to Prince.

- `AIEmpireSizeUnhappinessMod`
  - Prince: -10
  - Proposed: -10
  - What it does: multiplier on unhappiness from number of cities; negative values reduce the penalty.
  - Why change: keep Prince baseline to avoid punishing AI expansion.

- `AIPopulationUnhappinessMod`
  - Prince: -10
  - Proposed: -10
  - What it does: multiplier on unhappiness from population; negative values reduce the penalty.
  - Why change: keep Prince baseline so AI growth is not throttled.

- `AIUnitSupplyBase`
  - Prince: 7
  - Proposed: 7
  - What it does: flat unit supply granted before modifiers.
  - Why change: baseline supply so the AI is not forced into tiny armies.

- `AIUnitSupplyPerCity`
  - Prince: 3
  - Proposed: 3
  - What it does: unit supply added per city.
  - Why change: baseline support for wider empires.

- `AIUnitSupplyPopulationPercent`
  - Prince: 50
  - Proposed: 50
  - What it does: percentage of population converted into unit supply.
  - Why change: baseline so tall AI does not get supply-starved.

- `AIUnitSupplyBonusPercent`
  - Prince: 20
  - Proposed: 25
  - What it does: percent modifier to total unit supply (additive with per-era supply modifiers, which are 0 here).
  - Why change: small sustain bump to support longer wars without giving production cheats.

- `AIImprovementCostPercent`
  - Prince: 50
  - Proposed: 50
  - What it does: percent of normal tile improvement maintenance cost (lower = cheaper for AI).
  - Why change: keep Prince baseline economic relief so the AI can maintain improved tiles.

- `AIBuildingCostPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal building maintenance cost.
  - Why change: keep Prince baseline (no maintenance advantage beyond Prince).

- `AIUnitCostPercent`
  - Prince: 85
  - Proposed: 85
  - What it does: percent of normal unit maintenance cost (lower = cheaper for AI).
  - Why change: keep Prince baseline so AI can support modest armies.

- `AIUnitUpgradePercent`
  - Prince: 50
  - Proposed: 50
  - What it does: percent of normal unit upgrade cost.
  - Why change: keep Prince baseline to allow timely upgrades without high-difficulty discounts.

- `AIGrowthPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal food required for city growth (lower = faster growth).
  - Why change: keep Prince baseline to avoid slowing AI growth.

- `AIResearchPercent`
  - Prince: 85
  - Proposed: 85
  - What it does: percent of normal science required for techs (lower = faster research).
  - Why change: keep Prince baseline to prevent the AI from falling behind in tech.

- `AIPolicyPercent`
  - Prince: 75
  - Proposed: 75
  - What it does: percent of normal culture required for policies (lower = faster culture).
  - Why change: keep Prince baseline so AI does not lag in policy progression.

- `AIProphetPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal faith required for Great Prophets.
  - Why change: keep neutral to avoid religion snowballing without cheats.

- `AICivilianPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal production required for non-combat units.
  - Why change: keep baseline so AI can build workers/settlers at normal pace.

- `AITrainPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal production required for combat units.
  - Why change: keep baseline so AI combat production is not nerfed below Prince.

- `AIConstructPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal production required for buildings.
  - Why change: keep baseline so AI infrastructure is not slowed.

- `AICreatePercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal production required for projects.
  - Why change: keep baseline so AI can contribute to projects normally.

- `AIWorldTrainPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal production for world-class units (unused in most contexts).
  - Why change: keep neutral.

- `AIWorldConstructPercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal production for world wonders/projects.
  - Why change: keep neutral to avoid wonder spamming advantages.

- `AIWorldCreatePercent`
  - Prince: 100
  - Proposed: 100
  - What it does: percent of normal production for world congress projects.
  - Why change: keep neutral to avoid project snowballs.

- Per-era modifiers (all 0)
  - Prince: 0
  - Proposed: 0
  - What it does: scaling modifiers that change costs each era; includes `AIUnitUpgradePerEraModifier`, `AIGrowthPerEraModifier`, `AIResearchPerEraModifier`, `AIPolicyPerEraModifier`, `AICivilianPerEraModifier`, `AITrainPerEraModifier`, `AIConstructPerEraModifier`, `AICreatePerEraModifier`.
  - Why change: keep 0 to avoid high-difficulty snowball curves.

- Starting units (all 0)
  - Prince: 0
  - Proposed: 0
  - What it does: free starting units; includes `AIStartingUnitMultiplier`, `AIStartingWorkerUnits`, `AIStartingDefenseUnits`, `AIStartingExploreUnits`.
  - Why change: no start-unit cheats in this mode.

- Work rate / XP / combat / vision / resistance (all 0)
  - Prince: 0
  - Proposed: 0
  - What it does: extra worker speed and combat experience/vision bonuses; includes `AIWorkRateModifier`, `AIFreeXP`, `AIFreeXPPercent`, `AICombatBonus`, `AIVisionBonus`, `AIResistanceCap`.
  - Why change: keep skill gains tactical-only, not stat bonuses.

### Barbarians (Prince baseline)
- `BonusVSBarbarians`
  - Prince: 40
  - Proposed: 40
  - What it does: human combat bonus vs barbarians.
  - Why change: keep Prince baseline so barb pressure is unchanged.

- `AIBonusVSBarbarians`
  - Prince: 60
  - Proposed: 60
  - What it does: AI combat bonus vs barbarians.
  - Why change: keep Prince baseline so AI is not nerfed by barbarians.

- `BarbarianCampGold`
  - Prince: 25
  - Proposed: 25
  - What it does: gold for clearing a camp (human).
  - Why change: keep baseline.

- `AIBarbarianCampGold`
  - Prince: 25
  - Proposed: 25
  - What it does: gold for clearing a camp (AI).
  - Why change: keep baseline.

- `BarbarianLandTargetRange`
  - Prince: 3
  - Proposed: 3
  - What it does: how far land barbarians will path to a target.
  - Why change: keep baseline.

- `BarbarianSeaTargetRange`
  - Prince: 4
  - Proposed: 4
  - What it does: how far sea barbarians will path to a target.
  - Why change: keep baseline.

### City-States (slightly above Prince)
- `CityStateUnitSupplyBonusPercent`
  - Prince: 20
  - Proposed: 25
  - What it does: percent modifier to city-state unit supply.
  - Why change: small boost so CS can field modest defenses.

- `CityStateWorkRateModifier`
  - Prince: 0
  - Proposed: 10
  - What it does: worker speed modifier for city-states.
  - Why change: mild improvement so CS develop a bit faster.

- `CityStateGrowthPercent`
  - Prince: 80
  - Proposed: 76
  - What it does: percent of normal food required for CS growth (lower = faster growth).
  - Why change: slight growth boost without King-level acceleration.

- `CityStateGrowthPerEraModifier`
  - Prince: 0
  - Proposed: -1
  - What it does: per-era modifier to CS growth cost (negative = faster growth each era).
  - Why change: modest scaling without King-level snowball.

- `CityStateCivilianPercent`
  - Prince: 120
  - Proposed: 110
  - What it does: percent of normal production for CS civilian units (lower = faster).
  - Why change: modest production help so CS can build workers/settlers more reliably.

- `CityStateCivilianPerEraModifier`
  - Prince: 0
  - Proposed: -1
  - What it does: per-era modifier to CS civilian production cost.
  - Why change: slight scaling support without King-level boosts.

- `CityStateTrainPercent`
  - Prince: 120
  - Proposed: 110
  - What it does: percent of normal production for CS combat units.
  - Why change: modest boost to defense without making CS militaristic powerhouses.

- `CityStateTrainPerEraModifier`
  - Prince: 0
  - Proposed: -1
  - What it does: per-era modifier to CS combat unit production cost.
  - Why change: slight scaling support.

- `CityStateConstructPercent`
  - Prince: 120
  - Proposed: 110
  - What it does: percent of normal production for CS buildings.
  - Why change: modest infrastructure boost.

- `CityStateConstructPerEraModifier`
  - Prince: 0
  - Proposed: -1
  - What it does: per-era modifier to CS building production cost.
  - Why change: slight scaling support.

- `CityStateCreatePercent`
  - Prince: 120
  - Proposed: 110
  - What it does: percent of normal production for CS projects.
  - Why change: modest boost without King-level output.

- `CityStateCreatePerEraModifier`
  - Prince: 0
  - Proposed: -1
  - What it does: per-era modifier to CS project production cost.
  - Why change: slight scaling support.

- `CityStateFreeXP`
  - Prince: 0
  - Proposed: 5
  - What it does: free XP for new CS combat units.
  - Why change: small boost so CS units are not trivial to farm.

Other CS fields (unchanged from Prince):
- `CityStateUnitSupplyBase` 7, `CityStateUnitSupplyPerCity` 3, `CityStateUnitSupplyPopulationPercent` 50, `CityStateFreeXPPercent` 0, `StartingCityStateWorkerUnits` 0, `StartingCityStateDefenseUnits` 0.

---
## Files you will touch (modpack copy)

1) **Game option definition**
- `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/CoreNewGameOptions.xml`
- `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/Text/en_US/CoreNewGameOptionText.xml`

2) **New AI-only handicap row (balanced smartness + Prince baseline + CS buffs)**
- `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/Difficulty/CoreDifficultyChanges.xml`

3) **Lua wiring to apply the AI-only handicap when the option is enabled**
- `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Core Files/Overrides/StagingRoom.lua`

Optional UI hiding:
- Also in `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Core Files/Overrides/StagingRoom.lua` to **hide** the AI-only handicap from the difficulty dropdown.

---

## Step 1: Add a new game option

Add a new visible option row (example name: `GAMEOPTION_SMART_AI_ONLY`) so players can toggle it in the setup screen.

**File:** `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/CoreNewGameOptions.xml`

```xml
<Row>
  <Type>GAMEOPTION_SMART_AI_ONLY</Type>
  <Description>TXT_KEY_GAME_OPTION_SMART_AI_ONLY</Description>
  <Help>TXT_KEY_GAME_OPTION_SMART_AI_ONLY_HELP</Help>
</Row>
```

Add localization strings:

**File:** `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/Text/en_US/CoreNewGameOptionText.xml`

```xml
<Row Tag="TXT_KEY_GAME_OPTION_SMART_AI_ONLY">
  <Text>Smart AI Only (No High-Difficulty Cheats)</Text>
</Row>
<Row Tag="TXT_KEY_GAME_OPTION_SMART_AI_ONLY_HELP">
  <Text>Major AI civs get stronger tactical/diplomatic logic with Prince-level economic bonuses (no high-difficulty cheats); city-states are slightly stronger than Prince.</Text>
</Row>
```

---

## Step 2: Create an AI-only handicap with balanced smartness + Prince baseline + CS buffs

**File:** `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/Difficulty/CoreDifficultyChanges.xml`

Add a new `<Row>` (ideally after `HANDICAP_DEITY`), e.g. `HANDICAP_AI_SMART_ONLY`.

### Example row (explicit values)

```xml
<Row>
  <Type>HANDICAP_AI_SMART_ONLY</Type>
  <Description>TXT_KEY_HANDICAP_AI_SMART_ONLY</Description>
  <Help>TXT_KEY_HANDICAP_AI_SMART_ONLY_HELP</Help>
  <PortraitIndex>7</PortraitIndex>
  <IconAtlas>DIFFICULTY_ATLAS</IconAtlas>

  <!-- Player-side values (unused for AI but set to normal/Prince baseline) -->
  <HappinessDefault>9</HappinessDefault>
  <UnitSupplyBase>5</UnitSupplyBase>
  <UnitSupplyPerCity>2</UnitSupplyPerCity>
  <UnitSupplyPopulationPercent>50</UnitSupplyPopulationPercent>
  <ImprovementCostPercent>100</ImprovementCostPercent>
  <BuildingCostPercent>100</BuildingCostPercent>
  <UnitCostPercent>100</UnitCostPercent>
  <ResearchPercent>100</ResearchPercent>
  <PolicyPercent>100</PolicyPercent>

  <!-- AI bonuses: Prince baseline (no value weaker than Prince) -->
  <AIHappinessDefault>15</AIHappinessDefault>
  <AIEmpireSizeUnhappinessMod>-10</AIEmpireSizeUnhappinessMod>
  <AIPopulationUnhappinessMod>-10</AIPopulationUnhappinessMod>
  <AIUnitSupplyBase>7</AIUnitSupplyBase>
  <AIUnitSupplyPerCity>3</AIUnitSupplyPerCity>
  <AIUnitSupplyPopulationPercent>50</AIUnitSupplyPopulationPercent>
  <AIUnitSupplyBonusPercent>25</AIUnitSupplyBonusPercent>
  <AIStartingUnitMultiplier>0</AIStartingUnitMultiplier>
  <AIStartingWorkerUnits>0</AIStartingWorkerUnits>
  <AIStartingDefenseUnits>0</AIStartingDefenseUnits>
  <AIStartingExploreUnits>0</AIStartingExploreUnits>
  <AIWorkRateModifier>0</AIWorkRateModifier>
  <AIImprovementCostPercent>50</AIImprovementCostPercent>
  <AIBuildingCostPercent>100</AIBuildingCostPercent>
  <AIUnitCostPercent>85</AIUnitCostPercent>
  <AIUnitUpgradePercent>50</AIUnitUpgradePercent>
  <AIUnitUpgradePerEraModifier>0</AIUnitUpgradePerEraModifier>
  <AIGrowthPercent>100</AIGrowthPercent>
  <AIGrowthPerEraModifier>0</AIGrowthPerEraModifier>
  <AIResearchPercent>85</AIResearchPercent>
  <AIResearchPerEraModifier>0</AIResearchPerEraModifier>
  <AIPolicyPercent>75</AIPolicyPercent>
  <AIPolicyPerEraModifier>0</AIPolicyPerEraModifier>
  <AIProphetPercent>100</AIProphetPercent>
  <AICivilianPercent>100</AICivilianPercent>
  <AICivilianPerEraModifier>0</AICivilianPerEraModifier>
  <AITrainPercent>100</AITrainPercent>
  <AITrainPerEraModifier>0</AITrainPerEraModifier>
  <AIWorldTrainPercent>100</AIWorldTrainPercent>
  <AIConstructPercent>100</AIConstructPercent>
  <AIConstructPerEraModifier>0</AIConstructPerEraModifier>
  <AIWorldConstructPercent>100</AIWorldConstructPercent>
  <AICreatePercent>100</AICreatePercent>
  <AICreatePerEraModifier>0</AICreatePerEraModifier>
  <AIWorldCreatePercent>100</AIWorldCreatePercent>
  <AIFreeXP>0</AIFreeXP>
  <AIFreeXPPercent>0</AIFreeXPPercent>
  <AICombatBonus>0</AICombatBonus>
  <AIVisionBonus>0</AIVisionBonus>
  <AIResistanceCap>0</AIResistanceCap>

  <!-- City-States: slightly above Prince -->
  <CityStateUnitSupplyBase>7</CityStateUnitSupplyBase>
  <CityStateUnitSupplyPerCity>3</CityStateUnitSupplyPerCity>
  <CityStateUnitSupplyPopulationPercent>50</CityStateUnitSupplyPopulationPercent>
  <CityStateUnitSupplyBonusPercent>25</CityStateUnitSupplyBonusPercent>
  <CityStateWorkRateModifier>10</CityStateWorkRateModifier>
  <CityStateGrowthPercent>76</CityStateGrowthPercent>
  <CityStateGrowthPerEraModifier>-1</CityStateGrowthPerEraModifier>
  <CityStateCivilianPercent>110</CityStateCivilianPercent>
  <CityStateCivilianPerEraModifier>-1</CityStateCivilianPerEraModifier>
  <CityStateTrainPercent>110</CityStateTrainPercent>
  <CityStateTrainPerEraModifier>-1</CityStateTrainPerEraModifier>
  <CityStateConstructPercent>110</CityStateConstructPercent>
  <CityStateConstructPerEraModifier>-1</CityStateConstructPerEraModifier>
  <CityStateCreatePercent>110</CityStateCreatePercent>
  <CityStateCreatePerEraModifier>-1</CityStateCreatePerEraModifier>
  <CityStateFreeXP>5</CityStateFreeXP>
  <CityStateFreeXPPercent>0</CityStateFreeXPPercent>

  <!-- Barbarians (Prince baseline) -->
  <BonusVSBarbarians>40</BonusVSBarbarians>
  <AIBonusVSBarbarians>60</AIBonusVSBarbarians>
  <BarbarianCampGold>25</BarbarianCampGold>
  <AIBarbarianCampGold>25</AIBarbarianCampGold>
  <BarbarianLandTargetRange>3</BarbarianLandTargetRange>
  <BarbarianSeaTargetRange>4</BarbarianSeaTargetRange>

  <!-- AI behavior: balanced smartness -->
  <TacticalSimMaxCompletedPositions>2560</TacticalSimMaxCompletedPositions>
  <TacticalSimMaxBranches>5</TacticalSimMaxBranches>
  <TacticalSimMaxChoicesPerUnit>5</TacticalSimMaxChoicesPerUnit>
  <LandDisputePercent>105</LandDisputePercent>
  <WonderDisputePercent>105</WonderDisputePercent>
  <MinorCivDisputePercent>105</MinorCivDisputePercent>
  <VictoryDisputePercent>120</VictoryDisputePercent>
  <VictoryDisputeMod>2</VictoryDisputeMod>
  <VictoryBlockPercent>120</VictoryBlockPercent>
  <VictoryBlockMod>3</VictoryBlockMod>
  <WonderBlockPercent>120</WonderBlockPercent>
  <WonderBlockMod>0</WonderBlockMod>
  <TechBlockPercent>120</TechBlockPercent>
  <TechBlockMod>3</TechBlockMod>
  <PolicyBlockPercent>120</PolicyBlockPercent>
  <PolicyBlockMod>2</PolicyBlockMod>
  <PeaceTreatyDampenerTurns>15</PeaceTreatyDampenerTurns>
  <AggressionIncrease>6</AggressionIncrease>
  <HumanStrengthPerceptionMod>10</HumanStrengthPerceptionMod>
</Row>
```

---

## Step 3: Wire the option in Lua (apply AI-only handicap)

You must apply the new handicap to **AI major civs** and **city-states** when the option is enabled.

**File:** `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Core Files/Overrides/StagingRoom.lua`

### 3.1 Helper function

```lua
local function ApplySmartAIHandicap()
  if PreGame.GetGameOption("GAMEOPTION_SMART_AI_ONLY") ~= 1 then
    return
  end

  local smartHandicap = GameInfo.HandicapInfos("Type = 'HANDICAP_AI_SMART_ONLY'")()
  if not smartHandicap then
    return
  end

  local maxMajor = GameDefines.MAX_MAJOR_CIVS
  local maxPlayers = GameDefines.MAX_CIV_PLAYERS
  if not maxPlayers then
    maxPlayers = maxMajor + GameDefines.MAX_MINOR_CIVS
  end

  -- Apply to major AI slots only
  for i = 0, maxMajor - 1 do
    if PreGame.GetSlotStatus(i) == SlotStatus.SS_COMPUTER then
      PreGame.SetHandicap(i, smartHandicap.ID)
    end
  end

  -- Apply to minor civs (city-states)
  for i = maxMajor, maxPlayers - 1 do
    PreGame.SetHandicap(i, smartHandicap.ID)
  end
end
```

### 3.2 Call it at the right times

Call `ApplySmartAIHandicap()` any time slots or options change. Common places:

- After game options change (inside `UpdateOptions()`).
- After slot type changes (when someone toggles AI/human/open).
- After manual handicap selection (if any).

Minimal, low-risk placement:

```lua
function UpdateOptions()
  -- existing code ...
  ApplySmartAIHandicap()
  -- existing code ...
end
```

---

## Step 4 (optional): Hide the AI-only handicap from the dropdown

**File:** `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Core Files/Overrides/StagingRoom.lua`

In `PopulateHandicapPulldown`:

```lua
for info in GameInfo.HandicapInfos() do
  if info.Type ~= "HANDICAP_AI_DEFAULT"
     and info.Type ~= "HANDICAP_AI_SMART_ONLY" then
    -- build entry
  end
end
```

---

## Step 5: Add optional text keys for the AI-only handicap

**File:** `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/Text/en_US/CoreNewUIText.xml`

```xml
<Row Tag="TXT_KEY_HANDICAP_AI_SMART_ONLY">
  <Text>AI Smart-Only (Balanced)</Text>
</Row>
<Row Tag="TXT_KEY_HANDICAP_AI_SMART_ONLY_HELP">
  <Text>AI-only handicap with stronger tactics/diplomacy and Prince-level economic bonuses (no high-difficulty cheats); city-states slightly stronger than Prince.</Text>
</Row>
```

---

## What this achieves

- Major AI civs use stronger tactical simulation.
- AI diplomacy/competition is elevated but not reckless.
- AI economic/starting-unit bonuses are kept at Prince baseline (no high-difficulty cheats).
- City-states are modestly stronger than Prince without becoming Deity-tier.

---

## Practical caveats

1) **New game only.** Handicap values are fixed at game start.
2) **Modpack-only.** All edits must be made in `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)` to avoid rebuilds.
3) **No DLL edits.** This is SQL/XML/Lua only.

---

## Quick checklist

- [ ] Add `GAMEOPTION_SMART_AI_ONLY` in `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/CoreNewGameOptions.xml`
- [ ] Add text keys in `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/Text/en_US/CoreNewGameOptionText.xml`
- [ ] Add `HANDICAP_AI_SMART_ONLY` in `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Database Changes/Difficulty/CoreDifficultyChanges.xml`
- [ ] Wire `ApplySmartAIHandicap()` in `ZMP_MODSPACK/Mods/(1) Community Patch (v 148)/Core Files/Overrides/StagingRoom.lua`
- [ ] (Optional) Hide AI-only handicap in dropdown
