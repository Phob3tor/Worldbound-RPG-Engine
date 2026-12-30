"""Offline authoring source for Modern Horror's declarative game content.

The shipping module reads JSON only. Run from repository root to regenerate its
character catalog after editing these curated definitions (no runtime execution).
"""
import copy
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "modules/modern-horror/content"
UD = ROOT / "modules/underworld-dynasty/content"
OUT.mkdir(parents=True, exist_ok=True)
def write(name, data, path=OUT):
    (path / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
def old(name):
    path=(UD.parent / "names" if name=="names" else UD)/(name+".json")
    return json.loads(path.read_text())

DAMAGE = ["physical","ballistic","silver","fire","toxic","blood","holy","unholy","spectral","psychic"]
write("damage_types", DAMAGE)
write("damage_types", ["melee","ballistic","fire","explosive","chemical","technology","psychological"], UD)
write("combat_rules", {"basic_type":"physical","basic_name":"Manifest Force", "disarm_types":["ballistic","silver"],"revive_cap":1,"enforce_ability_classes":True,"effect_aware_ai":True,"attrition":{"start":14,"damage_per_round":.035,"damage_cap":.65,"recovery_per_round":.04,"recovery_cap":.70}})
# Shared engine damage/status math is unchanged for the original module.
write("balancing", old("balancing"))
rarity=old("rarity")
for row,name,color in zip(rarity,["Unawakened","Marked","Veiled","Ascendant","Exalted","Eldritch"],["#a5a8b0","#7ac8a7","#75b7ef","#be8af1","#e8c28e","#e980a7"]):
    row.update(name=name,color=color)
write("rarity",rarity)

# Three primary attribute affinities and one mastery role per class.
C=[
 ("executioner","Executioner","Deliberate finishing strikes; a formidable single-target attacker.",["strength","dexterity","perception"],["physical","silver","precision","finisher"],["Damage dealer","damage","attack"],"a broken obsidian blade above a silver halo"),
 ("guardian","Guardian","Front-line defense, counterstrikes and the protection of vulnerable allies.",["vitality","endurance","willpower"],["guard","barrier","physical"],["Frontline defender","taken","defense"],"a weathered shield with a watchful eye"),
 ("occultist","Occultist","Unseen forces, psychic wards and control of the field.",["intelligence","willpower","perception"],["psychic","unholy","control","curse"],["Disruptor","effects","initiative"],"an open occult tome surrounded by violet flame"),
 ("exorcist","Exorcist","Dispels sinister powers and banishes hostile spirits with radiant energy.",["intelligence","willpower","dexterity"],["holy","spectral","cleanse","control"],["Purifier","effects","defense"],"a glowing silver bell and circular seal"),
 ("reaper","Reaper","Swift, critical attacks and supernatural finishing blows.",["agility","dexterity","perception"],["spectral","physical","precision","finisher"],["Finisher","kills","initiative"],"a crescent scythe cutting through moonlight"),
 ("bloodmancer","Bloodmancer","Harnesses blood energy to sustain themselves and turn wounds into strength.",["intelligence","vitality","willpower"],["blood","heal","curse"],["Siphoner","damage","hp"],"a crimson chalice suspended above a teardrop"),
 ("hexbinder","Hexbinder","Curses, toxic sigils, and conditions that expose an enemy's weaknesses.",["intelligence","perception","charisma"],["curse","toxic","psychic","control"],["Disruptor","effects","initiative"],"a black knot of thorns wrapped around a violet glyph"),
 ("warden","Warden","Powerful wards, shields, and coordinated defense against supernatural assaults.",["vitality","intelligence","endurance"],["barrier","guard","holy","support"],["Wardkeeper","taken","defense"],"a silver key sealed within a luminous ward"),
 ("revenant","Revenant","Relentless physical pressure, regenerative endurance and survival after setbacks.",["strength","vitality","endurance"],["physical","toxic","blood","guard"],["Survivor","taken","hp"],"a cracked stone heart wrapped in dark roots"),
 ("nightstalker","Nightstalker","Evasive ambusher using misdirection and swift, precise attacks.",["agility","dexterity","perception"],["physical","ballistic","shadow","precision"],["Ambusher","crits","attack"],"a midnight moth before a silver crescent"),
 ("channeler","Channeler","Support through restoration, shared energy and rare resurrection.",["willpower","intelligence","charisma"],["heal","holy","spectral","support"],["Restorer","healing","hp"],"a radiant lantern held by two ethereal hands"),
 ("harbinger","Harbinger","Mass destruction, dread and disruptive displays of power.",["intelligence","charisma","willpower"],["fire","unholy","psychic","area"],["Catastrophe","damage","attack"],"an eclipsed sun with falling scarlet embers"),
]
classes=[dict(id=id,name=name,description=desc,preferred=pref,tags=tags,mastery=mastery,icon="target",icon_prompt=f"{symbol}, centered emblem for the {name} RPG class") for id,name,desc,pref,tags,mastery,symbol in C]
write("classes",classes)
mastery={r[0]:r[5] for r in C}
write("mastery",mastery)
cls_ids=[c["id"] for c in classes]

# Species traits are weighted and restricted to a faction's permitted forms.
# A subset of modern human names occurs alongside occult/historic pools.
def opts(*args):
    return [{"value":x if isinstance(x,str) else x[0],"weight":1 if isinstance(x,str) else x[1]} for x in args]
def sub(id,name,w,forms,traits,appearance=None,resist=None):
    return dict(id=id,name=name,weight=w,forms=opts(*forms),traits=traits,appearance=appearance or {},resistances=resist or {})
def species(name,sp,pool,forbidden,types,resists,stres,appearance=None,age_max=100):
    return dict(name=name,species=sp,name_pool=pool,allowed_classes=[i for i in cls_ids if i not in forbidden],
                subtypes=types,resistances=resists,status_resistances=stres,appearance=appearance or {},actual_age_max=age_max)
species_defs={
 "hunters":species("Hunters","human","human",["bloodmancer","revenant"],[
     sub("vigilant","Vigilant",5,["human"],"An attentive investigator who has learned to recognize the signs of breaches in the Veil."),
     sub("sealkeeper","Sealkeeper",3,["human"],"An independent guardian of ancient protective seals.",{"occult_marks":opts("faint ash sigils on knuckles","personal protective charm")}),
     sub("wanderer","Wayfarer",2,["human"],"A traveler who protects ordinary people and investigates cursed places.")],
     {"psychic":.035},{"fear":.15,"stunned":.08},{"clothes":opts("weathered coat and durable layered clothes","plain wool jacket with occult charms","long protective overcoat")}),
 "vampires":species("Vampires","vampire","ancient",["exorcist"],[
     sub("courtborn","Courtborn",5,["elegant humanoid","near-human with exposed fangs"],"An ancient or newly inducted member of the nocturnal courts.",{"fangs":opts("subtle sharp fangs","delicate visible fangs")}),
     sub("feral","Feral",2,["monstrous humanoid","predatory nocturnal form"],"A vampire with pronounced nocturnal traits.",{"body_build":opts("sinewy athletic","tall and wiry"),"eye_color":opts("ember-red","pale gold"),"fangs":opts("prominent elongated fangs")}),
     sub("dayveil","Dayveil",3,["near-human"],"A vampire who passes among ordinary society.",{"fangs":opts("concealed fangs"),"skin":opts("natural skin","pale human skin")})],
     {"holy":-.10,"fire":-.06,"blood":.11,"psychic":.04,"physical":.05},{"bleeding":.13},{"skin":opts("cool pale complexion","natural complexion with cool undertone","warm russet complexion"),"eye_color":opts("deep ruby irises","hazel","grey","dark brown"),"fangs":opts("small fangs"),"clothes":opts("elegant midnight coat","dark high-collared evening attire","refined modern streetwear"),"supernatural_traits":opts("unearthly poise and unnatural stillness","nocturnal aura")},600),
 "undead":species("Undead","undead","ancient",["bloodmancer","channeler"],[
     sub("zombie","Zombie",3,["reanimated humanoid"],"A returned mortal whose memories and body are imperfectly restored.",{"skin":opts("ashen desaturated skin","clay-like pallor"),"face":opts("weathered features with faint cracks","expressionless rounded face"),"eye_color":opts("clouded grey","dim white")},{"toxic":.04}),
     sub("ghoul","Ghoul",3,["gaunt humanoid","grave-adapted creature"],"A creature adapted to the quiet depths beneath cemeteries.",{"body_build":opts("gaunt","sinewy compact"),"fangs":opts("uneven pointed teeth"),"skin":opts("earth-grey skin","ashen brown skin")}),
     sub("returner","Returner",2,["restored humanlike form"],"An articulate soul returned to its body through a mysterious rite.",{"skin":opts("cool natural complexion","faint alabaster complexion")}),
     sub("remembered","Remembered",2,["intelligent undead humanoid"],"A lucid revenant holding onto a long-forgotten identity.",{"occult_marks":opts("subtle burial glyphs","faint pale script")})],
     {"toxic":.17,"blood":.06,"holy":-.085,"fire":-.075,"physical":.085},{"bleeding":.55,"poisoned":.25},{"clothes":opts("aged wool coat","dusty layered clothing","old-fashioned mourning clothes"),"supernatural_traits":opts("cold, motionless breath","quiet grave-bound aura"),"hair_texture":opts("thin","straight","wavy")},400),
 "werewolves":species("Werewolves","werewolf","human",["exorcist"],[
     sub("moonbound","Moonbound",5,["human disguise","hybrid lupine form","fully transformed wolf-like humanoid"],"A restless shifter whose path follows the moon cycle."),
     sub("silverfang","Silverfang",3,["hybrid lupine form","fully transformed wolf-like humanoid"],"A formidable pack wanderer with marked lupine instincts."),
     sub("duskkin","Duskkin",2,["human disguise","hybrid lupine form"],"A shifter more comfortable with subtle human guise.")],
     {"silver":-.22,"physical":.025,"toxic":.025,"psychic":-.05},{"fear":.10},{"clothes":opts("heavy travel jacket and natural fiber layers","tattered long coat","rough dark wool clothes"),"supernatural_traits":opts("alert predatory senses","lunar aura and canine instincts"),"body_build":opts("powerful athletic","broad-shouldered","lean muscular")}),
 "demons":species("Demons","demon","infernal",["exorcist","channeler"],[
     sub("cinderborn","Cinderborn",4,["horned humanoid","ember-lit otherworldly manifestation"],"An exile from the ember realm.",{"horns":opts("smoke-black curved horns","small angular horns"),"skin":opts("warm copper skin","coal-dark skin with ember highlights"),"eye_color":opts("amber flame","sunset gold")},{"fire":.04}),
     sub("contractor","Contractor",3,["humanlike guise","horned humanoid"],"A calculating traveler who studies the unseen laws of promises.",{"horns":opts("hidden horns","small swept-back horns"),"occult_marks":opts("ink-like vow sigils")}),
     sub("abyssal","Abyssal",3,["shadow-bound humanoid","otherworldly horned manifestation"],"A being drawn from a place beyond ordinary light.",{"horns":opts("spiraling obsidian horns"),"spectral_presence":opts("curling black vapor"),"skin":opts("violet-grey skin","obsidian-dark skin")})],
     {"holy":-.22,"unholy":.09,"fire":.09},{"fear":.20},{"clothes":opts("ornate charred mantle","elegant black layered robes","dark contemporary ceremonial attire"),"supernatural_traits":opts("shadowed aura of alien geometry","faint heat shimmer and unnatural voice"),"occult_marks":opts("abstract infernal sigils","faint circular glyphs")},600),
 "angels":species("Angels","angel","celestial",["bloodmancer"],[
     sub("radiant","Radiant",5,["winged celestial humanoid","concealed celestial form"],"A messenger of cold luminous order.",{"wings":opts("broad luminous white wings","silver feathered wings"),"eye_color":opts("pale gold","silvery blue")}),
     sub("fallen","Fallen",3,["winged fallen celestial","weathered humanlike guise"],"An angel who abandoned a celestial decree for a personal conviction.",{"wings":opts("weathered ash-grey feathered wings","dark opalescent wings"),"occult_marks":opts("broken luminous sigil")}),
     sub("watcher","Watcher",2,["humanlike guise","luminous celestial manifestation"],"A quiet observer of the trials between the realms.",{"wings":opts("concealed luminous wings","partially visible translucent wings")})],
     {"unholy":-.22,"holy":.10,"psychic":.05},{"cursed":.20},{"skin":opts("warm human complexion with luminous undertone","pale luminous complexion","deep bronze complexion"),"clothes":opts("modern ivory coat with silver trim","subdued grey formal robes","charcoal coat with luminous embroidery"),"supernatural_traits":opts("luminous halo-like outline","quiet celestial resonance")},600),
 "killers":species("Killers","human","human",["bloodmancer","revenant"],[
     sub("masked","Masked",4,["human in mysterious mask"],"A fictional masked antagonist of the hidden world.",{"accessory":opts("blank porcelain mask","weathered stage mask","half-face fabric mask")}),
     sub("phantom","Phantom",3,["unassuming human"],"A mysterious fictional figure with an unnerving reputation.",{"clothes":opts("plain wool coat","dark anonymous city clothes")}),
     sub("obsessed","Obsessed",3,["human"],"A conflicted individual drawn into the Veil by a private obsession.",{"occult_marks":opts("none","faded symbolic tattoo")})],
     {"psychic":.04},{"fear":.13},{"clothes":opts("drab long coat","weathered dark streetwear","formal charcoal attire"),"supernatural_traits":opts("none","uncanny presence")}),
 "spirits":species("Spirits","spirit","ancient",["bloodmancer"],[
     sub("poltergeist","Poltergeist",3,["semi-materialized humanoid","floating silhouette"],"A turbulent spirit that distorts nearby space.",{"spectral_presence":opts("swirling translucent bands","fragmented floating silhouette")}),
     sub("restless","Restless Soul",2,["translucent humanlike form"],"A soul searching for a lost memory.",{"spectral_presence":opts("gentle pale haze")}),
     sub("shadow","Shadow",2,["dark spectral silhouette"],"A spirit encountered in lightless spaces.",{"spectral_presence":opts("black vapor with faint glimmering eyes"),"skin":opts("shadow-like outline")}),
     sub("apparition","Apparition",2,["semi-materialized humanlike form"],"A recurring vision anchored to a forgotten place.",{"spectral_presence":opts("flickering translucent outline")}),
     sub("cursed","Cursed Spirit",1,["spectral humanoid","luminous silhouette"],"A spirit tethered by an ancient broken promise.",{"occult_marks":opts("faint binding glyphs"),"spectral_presence":opts("violet spectral ribbons")})],
     {"physical":.11,"ballistic":.065,"holy":-.17,"spectral":-.08},{"bleeding":.35,"poisoned":.25},{"skin":opts("translucent pale blue","transparent smoky grey","faintly luminous human complexion"),"eye_color":opts("dim silver glow","pale lavender","opaque white"),"clothes":opts("faded translucent period coat","floating spectral robes","semi-materialized modern clothes"),"supernatural_traits":opts("spectral aura","partial immateriality"),"spectral_presence":opts("luminous ectoplasmic haze","ghostly translucent silhouette")},500),
}
# The selected form controls form-specific traits, with no executable logic.
species_defs["werewolves"]["form_overrides"]={
 "human disguise":{"fangs":opts("none"),"skin":opts("natural human complexion","warm brown complexion","cool pale complexion"),"supernatural_traits":opts("alert predatory senses and hidden lunar affinity")},
 "hybrid lupine form":{"fangs":opts("prominent canine fangs"),"eye_color":opts("luminous amber","bright grey"),"face":opts("human-wolf hybrid face with pronounced muzzle"),"skin":opts("human complexion with patches of grey fur","russet fur")},
 "fully transformed wolf-like humanoid":{"fangs":opts("prominent canine fangs"),"eye_color":opts("amber glow","silver glow"),"face":opts("fully lupine head and long muzzle"),"skin":opts("thick charcoal fur","silver-grey fur","umber fur"),"facial_hair":opts("none"),"hairstyle":opts("natural lupine mane")},
}
species_defs["angels"]["form_overrides"]={
 "concealed celestial form":{"wings":opts("concealed wings")},
 "weathered humanlike guise":{"wings":opts("concealed wings")},
 "humanlike guise":{"wings":opts("concealed wings")},
}
species_defs["demons"]["form_overrides"]={"humanlike guise":{"horns":opts("concealed horns"),"skin":opts("natural human complexion","cool pale complexion"),"spectral_presence":opts("none")}}
write("species",species_defs)
app=old("appearance")
app["origin"]=opts("Vesperbridge","Ashbell Quarter","Old Saint Orison","Blackwater Quays","Fallow Heights","Hollow Square","Moonwell Ward","Harrow Grove","Briarbank","Northgate Necropolis","Saint Edda's Crossing","Duskrail District","Cinder Gate","Sable Court","Ivory Reach","The Pale Beyond")
app["clothes"]=opts("weathered grey coat","dark modern clothes","long charcoal overcoat","simple city jacket","ornate wool robe","dark formal attire")
app["accessory"]=opts("silver pendant","plain ring","aged locket","abstract amulet","worn satchel","antique brooch","none")
app["personality"]=opts("guarded","quietly compassionate","defiant","introverted and observant","enigmatic","calculating","fiercely loyal","idealistic","sardonic","melancholy","curious","pragmatic","resolute","restless","conflicted","stoic")
app["moral_alignment"]=opts("altruistic","principled","pragmatic neutral","morally ambivalent","self-interested","antagonistic")
app["motivation"]=opts("uncover the truth about a forgotten night","protect a fragile sanctuary","resolve a past promise","reclaim a lost memory","survive without sacrificing freedom","unravel the mystery of a cursed relic","restore the balance between realms","escape an ancient obligation","protect a chosen family","pursue personal redemption","preserve hidden traditions")
for trait in ["occult_marks","horns","wings","fangs","spectral_presence","supernatural_traits"]:
    app[trait]=opts("none")
write("appearance",app)

names=old("names")
names["alias"]=["Ashen","Moonveil","Silver Bell","The Quiet","Nightingale","Vesper","Dusk","Hollow","Gravewind","Ivory","Rain","Cinder","Nocturne","The Lost","Veilkeeper","Lumen","Rook","Nightglass","Pale Echo","Wren","Thorn","Black Iris","The Remembered","Sable","Solstice","Lantern","Stillwater","Omen","Shroud","Briar","Candle","Raven","Skylark","Tempest","Serein","Penance","Winter","Morrow","Aurora","Marrow","Midnight","Quietus","Mercy","Halo","Aster","Nyx","Glimmer","Eidolon","Fable","Willow"]
# Names are still selected from large local lists; special pools are optional and
# deliberately mixed with ordinary names in the generator.
pools={
 "ancient":{"first_female":["Aelia","Livia","Octavia","Eudora","Hypatia","Isolde","Melisande","Ariadne","Zenobia","Ianthe","Thalia","Selene","Aveline","Rhiannon","Callista","Sophronia","Theodora","Cassia","Vasilisa","Amara","Elspeth","Rowena","Althea","Ysabel","Morgana","Seraphine","Lenora","Ottilie","Nerissa","Petronella"],
            "first_male":["Ambrose","Lucian","Valerian","Caspian","Alaric","Dorian","Aurelian","Constantine","Lysander","Leander","Evander","Atticus","Magnus","Gideon","Cornelius","Severin","Isidore","Bastian","Percival","Thaddeus","Roderick","Edric","Laurentius","Cassian","Baldric","Hadrian","Athanasius","Rufus","Marcellus","Theophilus"],
            "last":["Ashborne","Blackwood","Vesperis","Nightshade","De Lune","Silvermere","Hawthorne","Ravenhurst","Valemont","Duskward","Mournwell","Wycliffe","Cinderford","Wintermere","Harrowcroft","Thornvale","Oldwick","Gravesend","Hallowmere","Northorn","Drakewell","Vale","Moonbrook","Saint Orison","Frostgrave","Redwater","Marrow","Holloway","Greyvane","Darkmoor"]},
 "infernal":{"first_female":["Vezra","Nythera","Azrienne","Malvessa","Seryth","Zalira","Nerezza","Kavira","Veyss","Dravelle","Xyra","Mavethra","Shaleen","Zerava","Oryss","Velka","Asherin","Lazira","Varnis","Nyssara"],
             "first_male":["Kharon","Azrak","Veyron","Narith","Xareth","Malver","Dravik","Zeryn","Vorath","Khaelis","Othrak","Varzun","Marrek","Theryx","Zael","Belovar","Naxir","Sareth","Avar","Cairn"],
             "last":["Ashmantle","Cinderwake","Black Vow","Shadowveil","Iron Omen","Emberfall","Cinderborn","Duskforge","Shroudspire","Sable Crown","Violet Rift","Heatless","Burnished","Graven Word","Nightforge","Dreadmere","Abyssward","Silver Scorch","Fallow Flame","Hollow Star"]},
 "celestial":{"first_female":["Aurelia","Seren","Celestia","Eliora","Lumina","Asteria","Cassiel","Almira","Vespera","Ilyra","Liora","Noelia","Aelene","Mireya","Nivella","Seraphina","Elyssia","Thessara","Rhea","Adelina"],
              "first_male":["Aureon","Caelum","Luciel","Elyon","Sorell","Asterion","Azriel","Cyril","Aelias","Mikael","Oriel","Serenor","Lumen","Elyan","Cassiel","Alarion","Quillan","Seriel","Thalion","Arion"],
              "last":["Lightmere","Ivory Reach","Silver Dawn","Pale Wing","Morningstar Vale","Hallowlight","Clearwater","Moonrise","Doveheart","Silverwake","Dawnward","Starfall","Quiet Light","Suncairn","Lunaris","Brightwell","Aether Vale","Ivory Bell","Aurora Gate","Starglass"]},
}
for x in pools.values():x["first"]=list(dict.fromkeys(x["first_female"]+x["first_male"]))
names["pools"]=pools
write("names",names,OUT.parent/"names")

# Preserve all core engine status IDs where legacy contracts rely on them.
# DOT damage types activate individual resistance modifiers only in this module.
st=old("status_effects")
for x in st:
    if x["id"] in {"bleeding","burning","poisoned"}:
        x["damage_type"]={"bleeding":"blood","burning":"fire","poisoned":"toxic"}[x["id"]]
    if x["id"]=="suppressed":x["name"]="Dread Pressure"
    if x["id"]=="intimidated":x["name"]="Unnerved"
    if x["id"]=="inspired":x["name"]="Supernatural Resolve"
def status(id,name,kind,mods=None,**kw):
    return dict(id=id,name=name,kind=kind,mods=mods or {},dot=0,hot=0,stack=1,**kw)
st += [
 status("fear","Fear","negative",{"accuracy":-.12,"ap":-1}),
 status("cursed","Cursed","negative",{"attack":-.13,"damage_taken":.12}),
 status("haunted","Haunted","negative",{"status_resistance":-.14,"evasion":-.07}),
 status("possessed","Possessed","negative",{},stun=True),
 status("silver_burn","Silver Burn","negative",{"resistance":-.08}),
 status("bloodbound","Bloodbound","negative",{"healing":-.24}),
 status("grave_rot","Grave Rot","negative",{"defense":-.18,"initiative":-.09}),
 status("lunar_rage","Lunar Rage","positive",{"attack":.19,"crit":.1,"defense":-.06}),
 status("blessed","Blessed","positive",{"status_resistance":.14,"healing":.10}),
 status("ethereal","Ethereal","positive",{"evasion":.16,"damage_taken":-.09}),
 status("dread_aura","Dread Aura","positive",{"status_accuracy":.15,"crit":.06}),
 status("veilwalk","Veilwalk","positive",{},invulnerability=True),
 status("sanctified","Sanctified","positive",{"resistance":.13,"status_resistance":.10}),
 status("blood_frenzy","Blood Frenzy","positive",{"attack":.17,"healing":.08}),
 status("mirror_ward","Mirror Ward","positive",{"damage_taken":-.13},reflect=.12),
]
for x in st:
    parts=[f"{k.replace('_',' ')} {v:+.0%}" if k!="ap" else f"action points {v:+d}" for k,v in x["mods"].items()]
    if x["dot"]:parts.append(f"{x['dot']:.1%} maximum HP as {x.get('damage_type','ongoing')} damage at start of each turn")
    if x["hot"]:parts.append(f"restores {x['hot']:.1%} maximum HP at start of each turn")
    for flag,txt in {"stun":"next turn denied; shared guard prevents consecutive control","silence":"only basic action and wait are allowed","disarm":"ballistic and silver damage skills disabled","immunity":"immune to negative statuses","shield":"shield marker","counter":"chance to counterattack","invulnerability":"temporarily immune to all damage"}.items():
        if x.get(flag):parts.append(txt)
    if x.get("reflect"):parts.append(f"reflects {x['reflect']:.0%} direct HP damage, bounded")
    if x.get("stack",1)>1:parts.append(f"maximum {x['stack']} stacks")
    x["description"]=f"{x['name']}: "+("; ".join(parts) or "special condition")
    x["icon_prompt"]=f"{x['name']} condition, an abstract occult sigil conveying {x['description']}, centered icon"
write("status_effects",st)

# Abilities use a compact authoring API. Every row below is individually authored;
# there are no numbered copies or renames of Underworld's ability catalog.
# D=damage, S=condition, H=heal, B=barrier; operation names map to the bounded
# engine interpreter. Multi-hit skills list more than one damage operation.
def D(power,typ,**kw): return dict(op="damage",power=power,type=typ,**kw)
def S(id,dur,ch=1,**kw): return dict(op="status",status=id,duration=dur,chance=ch,**kw)
def H(power,**kw): return dict(op="heal",power=power,**kw)
def B(power,**kw): return dict(op="shield",power=power,**kw)
def op(kind,power,**kw): return dict(op=kind,power=power,**kw)
def P(stat,power): return op("passive_mod",power,stat=stat)
def T(typ,power): return op("passive_type",power,type=typ)
AB=[]
def add(cls,name,category,target,rank,ap,cd,anim,fx,flavor,*,level=1,crit=True,acc=.94,weight=1,factions=None):
    id="mh_"+re.sub("[^a-z0-9]+","_",name.lower()).strip("_")
    assert id not in {x["id"] for x in AB}, id
    def desc(e):
        op=e["op"]
        to=" (self)" if e.get("to")=="self" else ""
        if op=="damage":
            base=f"{e['type'].title()} damage ×{e['power']:g}"
            extras=[]
            for key,lab in [("pierce","defense bypass"),("crit_bonus","extra critical chance"),("execute","bonus against foes below 30% HP"),("hurt_bonus","bonus based on own missing HP"),("lifesteal","damage restored as HP")]:
                if key in e:extras.append(f"{e[key]:.0%} {lab}")
            if "status_bonus" in e:extras.append(f"+{e['status_bonus']['power']:.0%} if target is {e['status_bonus']['status'].replace('_',' ')}")
            return base+(" ("+", ".join(extras)+")" if extras else "")+to
        if op=="status":return f"{e['status'].replace('_',' ').title()} for {e['duration']} turns ({e.get('chance',1):.0%} base chance)"+to
        if op in ("heal","shield","revive","survive","round_heal","opening_shield"):
            words={"heal":"restore","shield":"shield","revive":"revive with","survive":"survive one lethal hit at","round_heal":"each turn restore","opening_shield":"start with shield of"}
            return f"{words[op].capitalize()} {e['power']:.0%} max HP"+to
        if op=="passive_mod":return f"{e['power']:+.0%} {e['stat'].replace('_',' ')}"
        if op=="passive_type":return f"+{e['power']:.0%} {e['type']} damage"
        if op in ("counter","passive_reflect","team_attack"):return f"{e['power']:.0%} "+{"counter":"counter chance","passive_reflect":"damage reflection","team_attack":"team attack bonus"}[op]
        return f"{op.replace('_',' ').title()} ×{e['power']:g}"+to
    tags=(classes[cls_ids.index(cls)]["tags"] if cls else ["focus"])
    # Balance tuning from live combat runs, preserving individually authored
    # effects. Damage-focused classes need proportional compensation for their
    # narrower targets; support classes retain a meaningful but smaller edge.
    for e in fx:
        if e["op"]=="damage":
            scale={"reaper":1.15,"nightstalker":1.12,"occultist":1.12,"exorcist":1.035,"hexbinder":1.08,"harbinger":1.12}.get(cls,1.)
            e["power"]=round(e["power"]*scale,3)
        if cls=="guardian" and e["op"] in ("shield","opening_shield"):
            e["power"]=round(e["power"]*.90,3)
        if cls=="warden" and e["op"] in ("shield","opening_shield"):
            e["power"]=round(e["power"]*.78,3)
        if cls=="bloodmancer" and "lifesteal" in e:
            e["lifesteal"]=round(e["lifesteal"]*.84,3)
        if cls=="channeler" and e["op"]=="heal":
            e["power"]=round(e["power"]*.94,3)
        if e["op"]=="status" and e["duration"]==1 and (target=="self" or e.get("to")=="self"):
            e["duration"]=2
    row=dict(id=id,name=name,description=flavor+" "+"; ".join(desc(e) for e in fx)+".",
             category=category,target=target,rank=rank,level=level,ap=ap,cooldown=cd,max_level=5,
             accuracy=acc,critical=crit,effects=fx,tags=tags,classes=[cls] if cls else [],
             weight=weight,icon=category,animation=anim,
             icon_prompt=f"{name}: {flavor} Single stylized {anim} magical motif, no words, individually distinctive centered RPG ability icon")
    compatible=[fid for fid,species in species_defs.items() if not cls or cls in species["allowed_classes"]]
    # A few signature abilities truly belong to an origin, while other powers
    # remain learnable by many characters of the appropriate class.
    special={
        "Lunar Frenzy":["werewolves"],
        "Angelic Intervention":["angels","hunters","spirits"],
        "Soul Harvest":["spirits","demons","undead","vampires","werewolves"],
        "Hellfire Dominion":["demons","angels","vampires","killers","hunters"],
        "Veil's Closed Gate":["spirits","angels","demons","hunters","vampires","undead"],
    }.get(name)
    row["factions"]=[f for f in compatible if not (factions or special) or f in (factions or special)]
    assert row["factions"]
    AB.append(row)
def rows(cls,data):
    for row in data:add(cls,*row)
def passive(name,rank,anim,fx,flavor):return (name,"passive","self",rank,0,0,anim,fx,flavor)
rows("executioner",[
 ("Silver Judgment","direct","enemy",1,1,1,"silver",[D(1.02,"silver",pierce=.18)],"An edge of moon-bright light strikes true."),
 ("Severing Brand","direct","enemy",1,1,1,"physical",[D(.87,"physical"),S("bleeding",2,.60)],"A sharp sigil tears an enemy's supernatural defense."),
 passive("Relentless Intent",1,"physical",[P("attack",.055)],"A singular purpose sharpens every strike."),
 ("Iron Verdict","direct","enemy",2,2,2,"physical",[D(1.28,"physical",execute=.36)],"Force gathers against a faltering enemy."),
 ("Radiant Clause","debuff","enemy",2,2,2,"holy",[D(1.03,"holy"),S("exposed",2,.78)],"A bright sentence is etched into the enemy's aura."),
 ("Ash Cleaver","area","all_enemies",3,3,3,"fire",[D(.72,"fire"),S("burning",2,.36)],"A wide arc scatters embers across the field."),
 passive("Unerring Sentence",3,"silver",[P("accuracy",.055),T("silver",.09)],"The condemned cannot hide from the silver sigil."),
 ("Twofold Fate","direct","enemy",3,2,2,"spectral",[D(.68,"physical"),D(.66,"spectral")],"Twin manifestations recoil into a single target."),
 ("Final Seal","control","enemy",4,3,3,"psychic",[D(1.22,"psychic"),S("silenced",1,.78)],"A closing seal steals a hostile incantation."),
 ("Last Threshold","direct","enemy",4,3,3,"silver",[D(1.52,"silver",execute=.42)],"A precise silver burst marks the final threshold."),
 passive("Sentence of Iron",4,"barrier",[P("defense",.09),P("crit",.04)],"A hardened will tempers aggression with endurance."),
 ("Ruin the Marked","direct","enemy",5,3,3,"unholy",[D(1.45,"unholy",status_bonus={"status":"cursed","power":.35})],"The cursed mark becomes the focus of a crushing verdict."),
 ("Nocturnal Conviction","buff","self",5,2,3,"shadow",[S("increased_attack",2),S("focused",2),B(.13)],"The hunter's purpose becomes a dark protective aura."),
 ("Chalice's End","direct","enemy",6,4,4,"blood",[D(1.85,"blood",execute=.4,lifesteal=.15)],"The ending of a vow sends a red surge back to its caster."),
 ("The Last Door","area","all_enemies",6,4,4,"spectral",[D(.87,"spectral"),S("haunted",2,.75)],"A spectral door opens across the enemy line."),
 passive("Final Arbiter",6,"holy",[P("crit_damage",.12),T("holy",.11)],"The final judgment leaves a lasting radiance."),
])
rows("guardian",[
 ("Stone Oath","direct","enemy",1,1,1,"physical",[D(.90,"physical"),B(.055,to="self")],"A stone ward returns force to the attacker."),
 ("Warding Blow","direct","enemy",1,1,1,"silver",[D(.89,"silver"),S("weakened",1,.52)],"A ringing ward blunts the next hostile strike."),
 passive("Steadfast Vigil",1,"barrier",[P("defense",.09)],"The guardian plants their will like a pillar."),
 ("Iron Halo","buff","self",2,2,2,"barrier",[B(.24),S("counterattack",2)],"A rotating ward forms around the sentinel."),
 ("Refuge Rite","support","ally",2,2,2,"holy",[B(.22),S("protected",2)],"A brief refuge surrounds a vulnerable ally."),
 ("Echo of Stone","area","all_enemies",3,3,3,"physical",[D(.60,"physical"),S("slowed",2,.75)],"Heavy ward pulses slow movement through the Veil."),
 passive("Guarded Heart",3,"barrier",[op("opening_shield",.14),P("hp",.055)],"A binding vow prepares a shield before battle."),
 ("Lantern Ward","support","all_allies",3,3,3,"holy",[B(.115),S("increased_defense",1)],"Shared light creates a thin communal shield."),
 ("Mirror Bastion","buff","self",4,2,3,"silver",[B(.22),S("mirror_ward",2)],"A reflective seal returns a sliver of hostile energy."),
 ("Rebuke the Shade","control","enemy",4,3,3,"holy",[D(1.22,"holy"),S("fear",2,.68)],"A call of defiance unnerves the darkness."),
 passive("Obsidian Rampart",4,"shadow",[P("resistance",.07),op("counter",.13)],"Steeled resolve reinforces resistance and riposte."),
 ("Sentinel's Claim","support","ally",5,3,3,"barrier",[B(.27),op("cleanse",1),S("blessed",2)],"The sentinel renews a companion's ward."),
 ("Threshold Mortar","direct","enemy",5,3,3,"physical",[D(1.37,"physical",hurt_bonus=.43),S("slowed",2,.48)],"Pain hardens the guardian's defiant pulse."),
 ("Citadel of Dawn","support","all_allies",6,4,4,"holy",[B(.17),S("sanctified",2)],"A dome of silver dawn protects the living."),
 ("Vow Beyond Death","buff","self",6,4,4,"barrier",[H(.20),S("veilwalk",1),B(.15)],"For a heartbeat the sentinel crosses outside the Veil."),
 passive("Eternal Sentinel",6,"barrier",[op("survive",.16),op("passive_reflect",.10)],"The guardian's vow endures a fatal blow once."),
])
rows("occultist",[
 ("Whispered Tether","debuff","enemy",1,1,1,"psychic",[D(1.0,"psychic"),S("haunted",2,.75)],"Invisible threads unsettle a single mind."),
 ("Eclipse Spark","direct","enemy",1,1,1,"unholy",[D(1.08,"unholy")],"A tiny eclipse projects sudden force."),
 passive("Forbidden Insight",1,"curse",[P("status_accuracy",.065),P("attack",.045)],"Knowledge of the Veil makes curses more precise."),
 ("Binding Word","control","enemy",2,2,3,"curse",[D(.98,"psychic"),S("silenced",2,.77)],"An interrupted syllable traps an incantation."),
 ("Pale Divination","buff","all_allies",2,2,3,"spectral",[S("focused",2),op("ap",1)],"A shared glimpse of possible futures grants clarity."),
 ("Witching Hour","area","all_enemies",3,3,3,"fear",[D(.72,"psychic"),S("fear",2,.76)],"A wrong hour disorients the battlefield."),
 passive("Ink of the Beyond",3,"unholy",[T("unholy",.10),T("psychic",.085),P("status_resistance",.05)],"Unseen ink seals mind and shadow."),
 ("Astral Snare","control","enemy",3,3,3,"spectral",[D(1.15,"spectral"),S("possessed",1,.73)],"An astral tether briefly interrupts an enemy's volition."),
 ("Liminal Geometry","direct","random_enemies",4,3,3,"psychic",[D(.95,"psychic",pierce=.22),S("exposed",2,.58)],"Angular signs slice through two uncertain paths."),
 ("Disputed Reality","debuff","all_enemies",4,3,3,"curse",[D(.50,"psychic"),op("dispel",1),S("cursed",2,.6)],"The occultist disputes the battlefield's protective illusions."),
 passive("Arcane Mnemonic",4,"psychic",[P("initiative",.065),P("status_accuracy",.045),P("attack",.035)],"Remembered symbols speed precise invocations."),
 ("Cruel Correspondence","direct","enemy",5,3,3,"psychic",[D(1.5,"psychic",status_bonus={"status":"haunted","power":.32})],"An echo amplifies the power of an existing haunting."),
 ("Void Script","control","random_enemies",5,4,4,"unholy",[D(1.12,"unholy"),op("drain_ap",1),S("silenced",1,.5)],"Two fragments of scripture steal hostile energy."),
 ("Riddle of Nine Doors","area","all_enemies",6,4,4,"spectral",[D(.76,"spectral"),S("exposed",2,.65),S("fear",1,.55)],"Nine false doors turn the field against its occupants."),
 ("Contract of Silence","control","enemy",6,4,4,"curse",[D(1.70,"psychic"),S("possessed",1,.80),op("drain_ap",2)],"A final binding interrupts a hostile manifestation."),
 passive("Architect of Paradox",6,"psychic",[P("status_accuracy",.09),op("team_attack",.025)],"Allied manifestations converge around the occultist's geometry."),
])
rows("exorcist",[
 ("Pale Bell","direct","enemy",1,1,1,"holy",[D(.95,"holy"),S("haunted",1,.42)],"A luminous bell resonates beyond visible space."),
 ("Salt of Dawn","direct","enemy",1,1,1,"silver",[D(.92,"silver"),op("dispel",1)],"A protective silver grain scatters a hostile aura."),
 passive("Unclouded Mind",1,"holy",[P("status_resistance",.09)],"A disciplined mind resists unsettling whispers."),
 ("Broken Hex","support","ally",2,2,2,"holy",[op("cleanse",2),H(.12)],"Light washes away two lingering conditions."),
 ("Quiet Benediction","direct","enemy",2,2,2,"holy",[D(1.22,"holy",pierce=.27)],"A precise benediction pierces hidden defenses."),
 ("Exorcist's Seal","debuff","all_enemies",3,3,3,"holy",[D(.60,"holy"),op("dispel",1)],"A bright seal expands across enemy manifestations."),
 passive("Silver Hymn",3,"silver",[T("holy",.12),P("accuracy",.04)],"A familiar melody reinforces radiant precision."),
 ("Luminous Respite","support","random_allies",3,3,3,"healing",[H(.14),S("blessed",2)],"Two allies receive momentary peace."),
 ("Sunder the Fetters","control","enemy",4,3,3,"spectral",[D(1.3,"spectral"),S("silenced",1,.82),op("dispel",1)],"Spectral force breaks the enemy's binding charms."),
 ("Sanctuary Bell","support","all_allies",4,3,4,"holy",[op("cleanse",1),B(.10),S("sanctified",1)],"A sanctuary of bells cleanses the gathering."),
 passive("Keeper of the Rite",4,"holy",[P("resistance",.06),P("status_accuracy",.06)],"Practice strengthens both resistance and ritual accuracy."),
 ("Unmask the Hollow","direct","enemy",5,3,3,"holy",[D(1.54,"holy",status_bonus={"status":"haunted","power":.32})],"A haunting betrays the location of its hidden source."),
 ("Restoring Psalm","support","ally",5,3,3,"healing",[H(.24),op("cleanse",3)],"A solemn psalm loosens stubborn curses."),
 ("Final Absolution","area","all_enemies",6,4,4,"holy",[D(.84,"holy"),op("dispel",2),S("weakened",1,.60)],"A brilliant wave drives out corrupting energies."),
 ("Last Rites Renewed","support","ally",6,4,5,"revive",[op("revive",.24),H(.12),op("cleanse",2)],"A rare rite recalls a fallen companion once."),
 passive("Incense and Iron",6,"holy",[T("holy",.11),P("status_resistance",.10),op("opening_shield",.07)],"Incense and silver steel form an enduring sanctuary."),
])
rows("reaper",[
 ("Crescent Sweep","direct","enemy",1,1,1,"spectral",[D(.98,"spectral",crit_bonus=.05)],"A thin crescent slips through dark air."),
 ("Dimming Edge","direct","enemy",1,1,1,"physical",[D(.93,"physical",execute=.23)],"A fading ember marks a vulnerable foe."),
 passive("Pale Precision",1,"spectral",[P("crit",.06)],"The reaper sees a fleeting opening in every encounter."),
 ("Harvest Step","direct","enemy",2,2,2,"shadow",[D(1.19,"spectral"),S("increased_evasion",1,to="self")],"A brief displacement follows the strike."),
 ("Sever the Glow","direct","enemy",2,2,2,"psychic",[D(1.1,"psychic",crit_bonus=.15),S("weakened",1,.47)],"An enemy's flickering aura becomes a point of focus."),
 ("Falling Crescent","area","random_enemies",3,3,3,"spectral",[D(1.02,"spectral",crit_bonus=.12)],"Two spectral arcs cross the field."),
 passive("Soul Collector",3,"spectral",[op("kill_ap",1),T("spectral",.09)],"An ending releases a spark of renewed power."),
 ("Faltering Veil","direct","enemy",3,2,2,"silver",[D(1.25,"silver",execute=.45)],"A fragment of the Veil follows the enemy's weakness."),
 ("Tithe of Twilight","direct","enemy",4,3,3,"blood",[D(1.44,"blood",lifesteal=.20)],"A twilight offering briefly replenishes the caster."),
 ("Reaper's Grin","debuff","enemy",4,3,3,"fear",[D(1.20,"psychic",crit_bonus=.1),S("fear",2,.8)],"An eerie presence distracts the target."),
 passive("Hastened Harvest",4,"shadow",[P("initiative",.07),P("crit_damage",.11)],"The reaper moves in the moment between instants."),
 ("Claim the Forsaken","direct","enemy",5,3,3,"unholy",[D(1.42,"unholy",status_bonus={"status":"fear","power":.32})],"Dread opens a path for a devastating harvest."),
 ("Midnight Crescent","area","all_enemies",5,4,4,"spectral",[D(.82,"spectral",crit_bonus=.09)],"A luminous crescent pierces the moonlit arena."),
 ("Soul Harvest","direct","enemy",6,4,4,"spectral",[D(1.72,"spectral",execute=.50,lifesteal=.15)],"A final sweep gathers waning energy."),
 ("Last Light's Fracture","direct","enemy",6,4,4,"silver",[D(.96,"silver",crit_bonus=.15),D(.90,"spectral",pierce=.25)],"Two opposed crescent blades break a fragile aura."),
 passive("Harvester of Echoes",6,"spectral",[P("crit",.09),P("crit_damage",.14)],"Lingering echoes refine the reaper's judgment."),
])
rows("bloodmancer",[
 ("Crimson Thirst","direct","enemy",1,1,1,"blood",[D(.95,"blood",lifesteal=.23)],"A red thread siphons energy through the Veil."),
 ("Sanguine Thorn","dot","enemy",1,1,1,"blood",[D(.80,"blood"),S("bleeding",3,.56)],"A crimson thorn sustains a lingering wound."),
 passive("Vitae Reserve",1,"blood",[P("hp",.06)],"A reservoir of living essence bolsters vitality."),
 ("Vein of Morrow","direct","enemy",2,2,2,"blood",[D(1.16,"blood",lifesteal=.30)],"A pulsing ribbon returns a portion of power."),
 ("Red Covenant","buff","self",2,2,2,"blood",[S("blood_frenzy",2),H(.12)],"A transient pact awakens vigor."),
 ("Scarlet Rain","area","random_enemies",3,3,3,"blood",[D(.93,"blood"),S("bloodbound",2,.72)],"Scarlet motes bind two uncertain enemies."),
 passive("Scarlet Memory",3,"blood",[T("blood",.10),op("round_heal",.018)],"A fading memory sustains the caster slowly."),
 ("Bloodline Pulse","support","ally",3,2,3,"healing",[H(.18),S("regeneration",1)],"The pulse transfers a measure of vitality."),
 ("Cursed Blood","debuff","enemy",4,3,3,"curse",[D(1.16,"blood"),S("cursed",2,.75),S("healing_reduction",2,.65)],"Blood becomes a vessel for a weakening curse."),
 ("Crimson Mirror","buff","self",4,2,3,"blood",[B(.20),S("mirror_ward",2)],"A red mirror shields the caster with returning force."),
 passive("Veins of Iron",4,"blood",[P("hp",.09),P("resistance",.05)],"A tempered vitae reservoir resists erosion."),
 ("Feast on Echoes","direct","enemy",5,3,3,"blood",[D(1.41,"blood",lifesteal=.38,status_bonus={"status":"bleeding","power":.27})],"Lingering bleeding echoes nourish the caster."),
 ("Scarlet Circle","area","all_enemies",5,4,4,"blood",[D(.73,"blood",lifesteal=.17),S("bleeding",2,.4)],"Red energy circles the hostile ranks."),
 ("Heart of the Covenant","support","all_allies",6,4,4,"healing",[H(.18),S("blood_frenzy",1)],"A red pulse restores the entire fellowship."),
 ("Blood of the Eclipse","direct","enemy",6,4,4,"blood",[D(1.76,"blood",lifesteal=.43,hurt_bonus=.23)],"The eclipse gathers depleted power into a single pulse."),
 passive("Unending Chalice",6,"blood",[op("round_heal",.024),T("blood",.12)],"The chalice restores a limited measure each turn."),
])
rows("hexbinder",[
 ("Profane Mark","debuff","enemy",1,1,1,"curse",[D(.87,"unholy"),S("cursed",2,.67)],"An insolent glyph clings to the hostile aura."),
 ("Rot Sigil","dot","enemy",1,1,1,"toxic",[D(.84,"toxic"),S("poisoned",2,.65)],"Greenish curse-light erodes a protective boundary."),
 passive("Crooked Tongue",1,"curse",[P("status_accuracy",.065)],"The hexbinder's symbols rarely lose their shape."),
 ("Grave Thread","debuff","enemy",2,2,2,"toxic",[D(1.09,"toxic"),S("grave_rot",2,.76)],"A mouldering knot slows and weakens its bearer."),
 ("Witchglass Fracture","control","enemy",2,2,3,"psychic",[D(.9,"psychic"),S("reduced_accuracy",2,.82)],"Fractured witchglass distorts the senses."),
 ("Chapel of Thorns","area","all_enemies",3,3,3,"curse",[D(.61,"unholy"),S("cursed",2,.69)],"Thorn-like inscriptions cross the field."),
 passive("Sigil Reader",3,"curse",[P("status_accuracy",.06),P("initiative",.035)],"The hexbinder reads shifting conditions quickly."),
 ("Hollow Benediction","debuff","enemy",3,2,2,"spectral",[D(1.15,"spectral"),op("dispel",1),S("bloodbound",2,.48)],"A false blessing strips away protective energy."),
 ("Black Knot","control","enemy",4,3,3,"curse",[D(1.14,"psychic"),S("possessed",1,.75)],"A tightening knot interrupts one hostile action."),
 ("Ashen Hex","dot","random_enemies",4,3,3,"fire",[D(.97,"fire"),S("burning",3,.70)],"Two cinders attach to wandering hostile auras."),
 passive("Thorned Seal",4,"toxic",[T("toxic",.12),P("status_resistance",.07)],"Years of warded practice teach resistance."),
 ("Curse Unbound","direct","enemy",5,3,3,"unholy",[D(1.48,"unholy",status_bonus={"status":"cursed","power":.37})],"A previously inscribed curse suddenly expands."),
 ("Black Orchard","debuff","all_enemies",5,4,4,"toxic",[D(.68,"toxic"),S("poisoned",3,.62),S("weakened",2,.40)],"A spectral orchard sows weakening motes."),
 ("Mourning Bell","control","all_enemies",6,4,4,"fear",[D(.77,"psychic"),S("fear",2,.76),op("dispel",1)],"A crooked bell casts an interruption across the arena."),
 ("Hex of Four Shadows","direct","enemy",6,4,4,"curse",[D(1.55,"unholy",status_bonus={"status":"grave_rot","power":.43}),S("healing_reduction",3,.76)],"Four shadows converge into a stubborn curse."),
 passive("Boundless Sigil",6,"curse",[P("status_accuracy",.10),T("unholy",.10)],"The deepest glyphs preserve their binding force."),
])
rows("warden",[
 ("Ivory Ward","direct","enemy",1,1,1,"holy",[D(.92,"holy"),B(.05,to="self")],"A silver tracing sends a modest wave of power."),
 ("Wardstone Pulse","direct","enemy",1,1,1,"physical",[D(.91,"physical"),S("suppressed",1,.55)],"Ringing wardstones disorient hostile manifestations."),
 passive("Quiet Fortification",1,"barrier",[op("opening_shield",.12)],"Prepared sigils provide early protection."),
 ("Glass Sanctuary","support","ally",2,2,2,"barrier",[B(.22),S("sanctified",1)],"A clear ward covers one ally."),
 ("Violet Bastion","buff","self",2,2,2,"barrier",[B(.20),S("resistance_bonus",2)],"An amethyst barrier strengthens the caster."),
 ("Shared Seal","support","all_allies",3,3,3,"barrier",[B(.13)],"A web of luminous lines spreads protective power."),
 passive("Wardcraft Adept",3,"barrier",[P("hp",.07),P("defense",.05)],"The warden knows how to stand beneath the pressure."),
 ("Resonant Rebuff","area","random_enemies",3,3,3,"spectral",[D(.94,"spectral"),S("suppressed",2,.55)],"Two targets hear the ward's returning note."),
 ("Mirror of Stillness","support","ally",4,3,3,"silver",[B(.23),S("mirror_ward",2),op("cleanse",1)],"A silver mirror catches a portion of danger."),
 ("Oath of the Gate","support","all_allies",4,3,4,"holy",[S("protected",2),S("blessed",1)],"A brief protective oath joins the defenders."),
 passive("Wardstone Core",4,"barrier",[P("resistance",.09),op("opening_shield",.11)],"A solid ward preserves a reservoir of power."),
 ("Counterchime","direct","enemy",5,3,3,"silver",[D(1.32,"silver"),S("counterattack",2,to="self")],"A chime sounds as the warden prepares a reply."),
 ("Prism Covenant","support","random_allies",5,3,3,"barrier",[B(.25),op("cleanse",2)],"Two allies shelter behind prismatic wards."),
 ("Divine Sanctuary","support","all_allies",6,4,5,"holy",[B(.19),S("sanctified",2),op("cleanse",1)],"A luminous haven shelters all companions for a moment."),
 ("Veil's Closed Gate","buff","self",6,4,4,"barrier",[S("veilwalk",1),B(.27),op("cleanse",2)],"Closing a momentary gate wards away incoming force."),
 passive("Custodian of the Seal",6,"barrier",[op("passive_reflect",.12),P("defense",.09)],"A perfected ward returns a fraction of damage."),
])
rows("revenant",[
 ("Graveborn Strike","direct","enemy",1,1,1,"physical",[D(1.01,"physical",hurt_bonus=.15)],"An ancient will drives a stubborn blow."),
 ("Mire Pulse","direct","enemy",1,1,1,"toxic",[D(.91,"toxic"),S("poisoned",2,.52)],"Grave-cold energy clings to a fading defense."),
 passive("Graveborn Resilience",1,"shadow",[P("hp",.07)],"A relentless essence endures the first assault."),
 ("Restless Fury","direct","enemy",2,2,2,"physical",[D(1.19,"physical"),S("increased_attack",1,to="self")],"The revenant's restless motion becomes momentum."),
 ("Returner's Breath","buff","self",2,2,3,"healing",[H(.18),S("regeneration",1)],"A brief echo of breath restores forgotten vigor."),
 ("Earth Below","area","all_enemies",3,3,3,"toxic",[D(.65,"toxic"),S("grave_rot",2,.65)],"The grave's echo weighs upon the opposing side."),
 passive("Bones of Night",3,"barrier",[P("defense",.075),P("status_resistance",.045)],"Unbroken resolve persists beneath a hardened shell."),
 ("Returning Echo","direct","enemy",3,2,2,"spectral",[D(1.18,"spectral",hurt_bonus=.35)],"Lost vigor becomes the focus of a vengeful echo."),
 ("Fallow Rebirth","buff","self",4,3,3,"healing",[H(.23),op("cleanse",2)],"A restorative echo unbinds lingering maladies."),
 ("Gravewind Surge","direct","random_enemies",4,3,3,"toxic",[D(1.0,"toxic"),S("slowed",2,.7)],"Gravewinds rise around two restless foes."),
 passive("Second Promise",4,"shadow",[op("survive",.14)],"One unfulfilled promise holds the revenant at the edge of defeat."),
 ("Claw of the Remembered","direct","enemy",5,3,3,"physical",[D(1.47,"physical",hurt_bonus=.45),S("bleeding",2,.52)],"Forgotten strength returns in a desperate surge."),
 ("Crypt Tide","area","all_enemies",5,4,4,"spectral",[D(.75,"spectral"),S("haunted",2,.66)],"The remembered dead whisper across the arena."),
 ("Ashes into Dawn","buff","self",6,4,5,"healing",[H(.34),B(.15),S("increased_defense",2)],"A cold flame briefly restores the revenant."),
 ("The Unburied","direct","enemy",6,4,4,"physical",[D(1.8,"physical",hurt_bonus=.45,pierce=.22)],"Relentless purpose concentrates its remaining energy."),
 passive("Unfinished Passage",6,"shadow",[op("round_heal",.025),P("resistance",.065)],"The unresolved passage grants a limited persistent recovery."),
])
rows("nightstalker",[
 ("Midnight Ambush","direct","enemy",1,1,1,"shadow",[D(.99,"physical",crit_bonus=.07)],"A shadowy feint conceals a sudden manifestation."),
 ("Moonlit Flash","direct","enemy",1,1,1,"ballistic",[D(.97,"ballistic",pierce=.10)],"A glimmering arc appears beyond the enemy's aura."),
 passive("Quiet Footfall",1,"shadow",[P("initiative",.07)],"The stalker travels the narrow moments between shadows."),
 ("Ethereal Step","direct","enemy",2,2,2,"spectral",[D(1.06,"spectral"),S("ethereal",2,to="self")],"The stalker briefly slips sideways into the Veil."),
 ("Moth's Dazzle","debuff","enemy",2,2,2,"psychic",[D(1.06,"psychic"),S("reduced_accuracy",1,.73)],"A flickering silver moth confuses perception."),
 ("Moonlit Hunt","area","random_enemies",3,3,3,"silver",[D(1.03,"silver",crit_bonus=.1)],"A pair of bright arcs follows two fleeting shapes."),
 passive("Sleeper's Shadow",3,"shadow",[P("evasion",.055),P("crit",.05)],"A shadow-stilled stance sharpens evasion."),
 ("Vanishing Crescent","direct","enemy",3,2,2,"physical",[D(1.22,"physical",execute=.32)],"A silent crescent seeks an unsteady aura."),
 ("Lunar Frenzy","buff","self",4,2,3,"blood",[S("lunar_rage",2),S("increased_initiative",2)],"The intensity of moonlight speeds the stalker."),
 ("Behind the Veil","control","enemy",4,3,3,"shadow",[D(1.35,"spectral"),S("fear",1,.82)],"A sudden spectral appearance unsettles the target."),
 passive("Pursuit of Night",4,"shadow",[P("initiative",.065),P("accuracy",.065)],"Attention to subtle movement avoids missed openings."),
 ("Two Glimmers","direct","enemy",5,3,3,"ballistic",[D(.79,"ballistic",crit_bonus=.12),D(.77,"silver",pierce=.18)],"Two flashes mark opposed paths across the Veil."),
 ("Duskfall Waltz","area","all_enemies",5,4,4,"shadow",[D(.80,"physical"),S("exposed",1,.48)],"A rotating dance reveals surface vulnerabilities."),
 ("Blackout Pulse","direct","enemy",6,4,4,"psychic",[D(1.64,"psychic",crit_bonus=.18,status_bonus={"status":"fear","power":.28})],"Darkened perception opens a fleeting critical moment."),
 ("The Last Vanishing","direct","enemy",6,4,4,"spectral",[D(1.67,"spectral"),S("veilwalk",1,to="self")],"The stalker strikes before vanishing beyond sight."),
 passive("Nocturnal Instinct",6,"shadow",[P("crit",.09),P("evasion",.07)],"The night becomes a source of quiet precision."),
])
rows("channeler",[
 ("Soul Lantern","direct","enemy",1,1,1,"holy",[D(.94,"holy"),H(.035,to="self")],"Shared light sends a small resonance through the caster."),
 ("Mending Echo","support","ally",1,1,2,"healing",[H(.17)],"A gentle echo repairs a torn aura."),
 passive("Soothing Presence",1,"healing",[P("healing",.07)],"The channeler is anchored by a calming presence."),
 ("Violet Renewal","support","ally",2,2,2,"healing",[H(.23),op("cleanse",1)],"Violet light refreshes a companion's inner flame."),
 ("Spirit Chime","direct","enemy",2,2,2,"spectral",[D(1.18,"spectral"),S("haunted",1,.60)],"A distant chime interrupts a hostile resonance."),
 ("Shared Breath","support","random_allies",3,3,3,"healing",[H(.16),S("regeneration",1)],"Two companions receive renewal through the Veil."),
 passive("Keeper of the Flame",3,"healing",[P("hp",.075),P("status_resistance",.035)],"The channeler's inner flame is difficult to dislodge."),
 ("Beacon of Resolve","buff","all_allies",3,3,3,"holy",[S("inspired",1),S("blessed",1)],"A radiant beacon briefly unites the fellowship."),
 ("Angelic Intervention","support","ally",4,3,5,"revive",[op("revive",.22),H(.07)],"A rare intervention calls a fallen companion back once."),
 ("Luminous Cascade","area","all_enemies",4,3,3,"holy",[D(.66,"holy"),S("weakened",1,.66)],"Restorative light disrupts hostile manifestations."),
 passive("Gentle Passage",4,"healing",[op("round_heal",.02),P("hp",.07)],"A gentle passage renews the caster each turn."),
 ("Shelter of Embers","support","all_allies",5,4,4,"healing",[H(.17),B(.06)],"Warmth spreads around all surviving companions."),
 ("Orison of Clarity","support","random_allies",5,3,3,"holy",[op("cleanse",3),H(.19),op("ap",1)],"A quiet ritual cleanses and renews two allies."),
 ("Chorus Across the Veil","support","all_allies",6,4,4,"healing",[H(.20),S("blessed",1),op("cleanse",1)],"A chorus calls the fellowship into shared renewal."),
 ("Remembered Dawn","support","ally",6,4,5,"revive",[op("revive",.30),B(.12),S("sanctified",1)],"The remembered dawn restores a fallen ally once."),
 passive("Anchor of Life",6,"healing",[P("hp",.10),P("status_resistance",.08),op("opening_shield",.08)],"An enduring anchor protects the channeler's restorative presence."),
])
rows("harbinger",[
 ("Cinder Omen","direct","enemy",1,1,1,"fire",[D(.93,"fire"),S("burning",2,.55)],"A small omen of flame announces approaching dread."),
 ("Dread Presence","debuff","enemy",1,1,1,"fear",[D(.89,"psychic"),S("fear",2,.63)],"A foreboding pulse rattles a hostile presence."),
 passive("Harbinger's Echo",1,"unholy",[P("attack",.05)],"Every manifestation reverberates through the realm."),
 ("Ember Choir","area","all_enemies",2,3,3,"fire",[D(.60,"fire")],"A scattering of embers reaches the hostile side."),
 ("Hellfire Dominion","direct","enemy",2,2,2,"unholy",[D(1.21,"unholy"),S("cursed",1,.6)],"A ring of impossible flame surrounds one aura."),
 ("Spectral Chains","control","random_enemies",3,3,3,"spectral",[D(.95,"spectral"),S("slowed",2,.7)],"Two spectral links weigh upon hostile manifestations."),
 passive("Red Sky",3,"fire",[T("fire",.105),P("status_accuracy",.045)],"A crimson sky lends heat to each omen."),
 ("Falling Omen","area","all_enemies",3,3,3,"psychic",[D(.63,"psychic"),S("haunted",2,.65)],"Falling shadows signal a gathering danger."),
 ("Shadow Manifestation","area","random_enemies",4,3,3,"shadow",[D(1.12,"unholy"),S("fear",1,.75)],"Two coalescing shadows disturb their targets."),
 ("Cathedral of Smoke","debuff","all_enemies",4,4,4,"fire",[D(.68,"fire"),S("reduced_accuracy",2,.70)],"A cathedral-shaped smoke cloud unsettles the field."),
 passive("Herald of Ruin",4,"unholy",[P("crit",.06),T("unholy",.095)],"The herald's arrival sharpens destructive manifestations."),
 ("Unholy Pact","direct","enemy",5,3,3,"unholy",[D(1.48,"unholy",status_bonus={"status":"cursed","power":.37}),S("dread_aura",2,to="self")],"A pact turns a lingering curse into a stronger omen."),
 ("Midnight Firestorm","area","all_enemies",5,4,4,"fire",[D(.80,"fire"),S("burning",2,.48)],"An advancing wave of firelight engulfs the hostile ranks."),
 ("The Dread Horizon","area","all_enemies",6,4,4,"fear",[D(.86,"psychic"),S("fear",2,.75)],"An impossible horizon shakes hostile resolve."),
 ("Crimson Eclipse","direct","enemy",6,4,4,"unholy",[D(1.81,"unholy",pierce=.27),op("drain_ap",2)],"An eclipsing shadow drains an enemy's remaining spark."),
 passive("Voice of the End",6,"unholy",[P("status_accuracy",.08),op("team_attack",.03)],"Allied powers coalesce around a formidable omen."),
])
# Broadly learnable shared manifestations preserve open combinations. All class
# trees have starter attacks/passives without relying on these eight.
rows(None,[
 ("Wanderer's Will","buff","self",2,1,2,"psychic",[S("focused",2),op("ap",1)],"A moment of clarity reveals a path onward."),
 ("Glimmer of Hope","support","ally",2,2,3,"healing",[H(.16),S("focused",1)],"A shared glimmer renews one companion."),
 ("Mark the Stranger","debuff","enemy",3,2,2,"curse",[D(1.06,"psychic"),S("exposed",2,.68)],"An unfamiliar sigil exposes a fault in hostile light."),
 ("Mirror Sigil","support","ally",4,3,3,"silver",[B(.20),S("mirror_ward",1)],"A reflective symbol grants temporary shelter."),
 ("Embrace the Unknown","direct","enemy",5,3,3,"spectral",[D(1.48,"spectral",pierce=.22)],"A traveler summons the power of the unseen."),
 ("Convergence","buff","all_allies",6,3,4,"holy",[S("focused",2),S("increased_initiative",1)],"Opposing energies briefly align across the field."),
 passive("Memento Mori",2,"shadow",[P("status_resistance",.065)],"A remembered truth anchors the mind."),
 passive("Keystone of the Veil",6,"spectral",[P("defense",.07),op("opening_shield",.09)],"The keeper carries a remnant of the Veil's protection."),
])
assert len(AB)==200
write("abilities",AB)

# Three themed talent branches per class, with valid stat keys only.
def branch(id,name,steps,mastery):return dict(id=id,name=name,steps=steps.split(),mastery=mastery.split())
talent_specs={
 "executioner":[("judgment","Judgment","attack accuracy crit","attack crit_damage"),("silver","Silver Discipline","initiative accuracy crit_damage","initiative attack"),("resolve","Resolve","hp defense status_resistance","hp defense")],
 "guardian":[("vow","Guardian's Vow","hp defense resistance","hp defense"),("mirror","Mirror Ward","defense shield_power resistance","shield_power defense"),("rebuke","Rebuke","attack crit status_resistance","attack crit")],
 "occultist":[("insight","Hidden Insight","status_accuracy accuracy initiative","status_accuracy initiative"),("eclipse","Eclipse","attack accuracy crit_damage","attack crit_damage"),("concentration","Concentration","hp status_resistance resistance","status_resistance hp")],
 "exorcist":[("rite","Purifying Rite","status_accuracy accuracy attack","status_accuracy attack"),("recovery","Recovery","healing_power shield_power hp","healing_power shield_power"),("faith","Enduring Faith","status_resistance defense resistance","defense status_resistance")],
 "reaper":[("crescent","Crescent","attack crit crit_damage","attack crit_damage"),("passage","Twilight Passage","initiative evasion accuracy","initiative evasion"),("tithe","Tithe","hp resistance attack","hp resistance")],
 "bloodmancer":[("vitae","Vitae","hp healing_power resistance","hp healing_power"),("crimson","Crimson Arts","attack status_accuracy crit_damage","attack status_accuracy"),("reserve","Scarlet Reserve","defense hp status_resistance","defense hp")],
 "hexbinder":[("sigil","Deep Sigils","status_accuracy initiative accuracy","status_accuracy initiative"),("orchard","Black Orchard","attack crit crit_damage","attack crit_damage"),("warded","Warded Speech","status_resistance resistance hp","hp status_resistance")],
 "warden":[("seal","Seal of Shelter","shield_power defense hp","shield_power defense"),("chime","Chime","accuracy initiative attack","attack initiative"),("beacon","Beacon","status_resistance resistance healing_power","status_resistance healing_power")],
 "revenant":[("grave","Graveborn","hp defense resistance","hp resistance"),("fury","Restless Fury","attack crit accuracy","attack crit"),("echo","Remembered Echo","healing_power hp initiative","hp initiative")],
 "nightstalker":[("dusk","Duskfall","evasion initiative crit","initiative evasion"),("ambush","Ambush","attack crit crit_damage","attack crit_damage"),("veil","Hidden Veil","accuracy status_resistance resistance","accuracy resistance")],
 "channeler":[("lantern","Soul Lantern","healing_power hp healing_power","healing_power hp"),("orison","Orison","status_resistance defense shield_power","shield_power defense"),("chime","Resonant Chime","accuracy attack initiative","attack initiative")],
 "harbinger":[("omen","Cinder Omen","attack crit_damage crit","attack crit_damage"),("dread","Dread Horizon","status_accuracy initiative accuracy","status_accuracy initiative"),("pact","Pact","hp defense status_resistance","hp defense")],
}
write("talents",{k:[branch(*x) for x in val] for k,val in talent_specs.items()})

def synergy(id,name,desc,groups=None,fg=None,distinct=0,effects=None,faction_min=0):
    return dict(id=id,name=name,description=desc,groups=groups or [],faction_groups=fg or [],distinct_classes=distinct,faction_min=faction_min,effects=effects or [])
def stat(s,p,cls=None):return dict(type="stat",stat=s,power=p,classes=cls or [])
def combo(roles,statuses,p):return dict(type="damage_combo",roles=roles,statuses=statuses,power=p)
write("synergies",[
 synergy("mh_guarded_hunt","Guarded Hunt","Guardian/Warden + Executioner/Reaper: defenders gain 4% defense, attackers 5% attack.",[["guardian","warden"],["executioner","reaper"]],effects=[stat("defense",.04,["guardian","warden"]),stat("attack",.05,["executioner","reaper"])]),
 synergy("mh_sanctuary","Shared Sanctuary","Channeler/Exorcist + Warden: all gain 4% defense.",[["channeler","exorcist"],["warden"]],effects=[stat("defense",.04)]),
 synergy("mh_hex_harvest","Harvested Curse","Hexbinder/Occultist + Reaper/Executioner: 12% additional damage on a curse laid by their partner.",[["hexbinder","occultist"],["reaper","executioner"]],effects=[combo([["hexbinder","occultist"],["reaper","executioner"]],["cursed","haunted","exposed"],.12)]),
 synergy("mh_crimson_echo","Crimson Echo","Bloodmancer + Revenant: 10% additional damage when a partner marked the target with bleeding or bloodbinding.",[["bloodmancer"],["revenant"]],effects=[combo([["bloodmancer"],["revenant"]],["bleeding","bloodbound"],.10)]),
 synergy("mh_nightfall_order","Nightfall Order","Nightstalker + Harbinger: 5% initiative to the party.",[["nightstalker"],["harbinger"]],effects=[stat("initiative",.05)]),
 synergy("mh_many_paths","Many Paths","Four distinct classes: all gain 3% initiative.",distinct=4,effects=[stat("initiative",.03)]),
 synergy("mh_contrary_heaven","Contrary Heaven","Angel and Demon: all gain 3% status resistance and 3 percentage points of status accuracy.",fg=[["angels"],["demons"]],effects=[stat("status_resistance",.03),stat("status_accuracy",.03)]),
 synergy("mh_blood_chorus","Blood Chorus","Two Vampires: they recover 8% more HP from healing and lifesteal.",fg=[["vampires"],["vampires"]],effects=[{**stat("healing",.08),"factions":["vampires"]}]),
 synergy("mh_lunar_pack","Lunar Pack","Two Werewolves: they gain 1.5% initiative.",fg=[["werewolves"],["werewolves"]],effects=[{**stat("initiative",.015),"factions":["werewolves"]}]),
 synergy("mh_divine_chorus","Divine Chorus","Two Angels: they receive 5% greater healing.",fg=[["angels"],["angels"]],effects=[{**stat("healing",.05),"factions":["angels"]}]),
 synergy("mh_ghostly_conclave","Ghostly Conclave","Two Spirits: they gain 3 percentage points of status accuracy.",fg=[["spirits"],["spirits"]],effects=[{**stat("status_accuracy",.03),"factions":["spirits"]}]),
 synergy("mh_watchful_circle","Watchful Circle","Two Hunters: coordinated focus grants them 4% attack.",fg=[["hunters"],["hunters"]],effects=[{**stat("attack",.04),"factions":["hunters"]}]),
])
