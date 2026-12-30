C='warrior paladin berserker ranger assassin rogue necromancer warlock mage sorcerer druid shaman priest death_knight bard monk runemaster alchemist summoner spellblade'.split()
# Preferred | additional; omitted classes prohibited. Explicitly fictional schools, not real ethnicity.
M={
'humans':'warrior paladin ranger rogue mage priest bard | berserker assassin necromancer warlock sorcerer druid shaman death_knight monk runemaster alchemist summoner spellblade',
'high_elves':'mage sorcerer spellblade runemaster priest summoner | paladin ranger rogue bard monk alchemist druid warrior',
'dark_elves':'assassin rogue warlock necromancer spellblade | warrior ranger mage sorcerer death_knight bard alchemist summoner monk',
'wood_elves':'ranger druid shaman bard | warrior rogue assassin mage sorcerer priest monk alchemist summoner spellblade',
'dwarves':'warrior paladin runemaster berserker alchemist | ranger rogue priest monk shaman sorcerer spellblade bard',
'orcs':'warrior berserker shaman ranger | druid monk warlock mage sorcerer death_knight rogue alchemist paladin',
'goblins':'rogue alchemist assassin ranger | warrior berserker warlock mage sorcerer shaman bard runemaster summoner',
'trolls':'berserker warrior druid shaman | ranger monk priest warlock necromancer sorcerer paladin alchemist',
'undead':'necromancer death_knight warlock assassin | warrior ranger rogue mage sorcerer runemaster alchemist bard spellblade summoner',
'dragonkin':'sorcerer warrior spellblade paladin | berserker ranger mage shaman priest monk runemaster warlock summoner',
'lizardfolk':'ranger warrior shaman monk | berserker rogue assassin druid priest alchemist sorcerer runemaster summoner',
'fae':'mage druid bard summoner sorcerer | ranger rogue assassin priest shaman alchemist spellblade monk',
'infernals':'warlock berserker sorcerer death_knight | warrior assassin rogue mage necromancer bard runemaster alchemist summoner spellblade',
'celestials':'priest paladin spellblade monk | warrior ranger mage sorcerer druid shaman bard runemaster summoner alchemist',
'elementals':'sorcerer shaman runemaster summoner | warrior berserker mage druid spellblade monk ranger',
'constructs':'warrior runemaster spellblade paladin | mage ranger monk berserker sorcerer alchemist summoner death_knight',
}
M={k:[a.split() for a in v.split('|')] for k,v in M.items()}
if __name__=='__main__':
 import json;print(json.dumps({k:sum(v,[]) for k,v in M.items()}))
