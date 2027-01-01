#!/usr/bin/env python3
"""The Dreaming: original, fictional module data. Dream symbols are game mechanics, not real psychology."""
import copy,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/the-dreaming'; OLD=ROOT/'modules/dead-mans-frontier'
def orig(k): return json.loads((OLD/k).read_text())
def save(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def rows(*v):return [{'value':x,'weight':1} for x in v]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
de={}; fr={}; es={}; it={}
def tr(e,g=None,f=None,s=None,i=None):
 de[e]=g or e;fr[e]=f or e;es[e]=s or e;it[e]=i or e;return e
def title(s):return s.replace('_',' ').title()
palette=['#cbb6df','#a097d0','#8fc4ca','#d7adca','#d9c690','#92b9d1','#b9acdc','#e2c7af','#94c8bc','#b0cddd','#c6adc4','#9d8bd2','#bdbbd8','#c6d6df','#a7d6d1','#dbc6b0']
# Roles and their thematic damage pools and preferred attributes.
C=[
('Lucid Architect','Luzider Architekt','controller','support','dream paradox','intelligence willpower discipline','Architecture, observation and deliberate reshaping of the dream'),
('Dreamwalker','Traumwanderer','damage','support','dream memory','agility perception willpower','a familiar traveler navigating strange paths'),
('Nightmare Weaver','Albtraumweber','controller','damage','nightmare shadow','intelligence willpower perception','constructive use of dark imagery and dread'),
('Memory Keeper','Erinnerungshüter','healer','support','memory emotion','willpower intelligence charisma','preserving fading scenes and restoring companions'),
('Reality Anchor','Realitätsanker','tank','support','dream symbolic','endurance vitality discipline','holding impossible space together'),
('Mirror Duelist','Spiegelduellant','damage','tank','reflection physical','dexterity agility perception','symmetry, precise reflections and responses'),
('Somnambulist','Schlafwandler','damage','controller','paradox dream','agility endurance perception','drifting unpredictably across spatial paths'),
('Dream Shepherd','Traumhirte','summoner','support','emotion dream','charisma willpower discipline','gathering scattered imaginary companions'),
('Paradoxist','Paradoxist','controller','damage','paradox symbolic','intelligence perception agility','contradictory geometry and unusual conditions'),
('Illusionist','Illusionist','summoner','controller','reflection dream','intelligence charisma dexterity','temporary constructs and duplicate reflections'),
('Emotional Conduit','Emotionsleiter','support','healer','emotion memory','charisma willpower intelligence','sharing emotional resonance among allies'),
('Shadow Hunter','Schattenjäger','damage','controller','shadow nightmare','perception dexterity agility','quiet motion in folded shadow'),
('Symbolist','Symbolist','controller','support','symbolic astral','intelligence perception discipline','interacting with invented symbolic shapes'),
('Oneiric Alchemist','Traumalchemist','healer','controller','dream emotion','intelligence dexterity discipline','trading dream conditions and restoration'),
('Time Drifter','Zeitwanderer','controller','damage','paradox memory','agility perception intelligence','offsetting initiative and causal echoes'),
('Threshold Guardian','Schwellenwächter','tank','controller','symbolic dream','vitality endurance discipline','guarding liminal passages'),
('Echo Collector','Echosammler','support','damage','memory reflection','perception charisma intelligence','collecting traces of earlier events'),
('False Prophet','Falscher Prophet','controller','damage','nightmare symbolic','charisma intelligence perception','questioning predictable impressions and beliefs'),
('Reality Sculptor','Realitätsformer','controller','support','paradox dream','intelligence discipline willpower','folding terrain into temporary configurations'),
('Nightmare Guardian','Albtraumwächter','tank','controller','nightmare shadow','vitality endurance willpower','protecting allies using shadowed barriers'),
('Fragmented Warrior','Fragmentierter Krieger','damage','tank','reflection paradox','strength dexterity endurance','assembling shifting fragments into an action'),
('Imaginary Companion','Imaginärer Gefährte','support','summoner','emotion dream','charisma discipline willpower','companionship, teamwork and shared comfort'),
('Lucid Healer','Luzider Heiler','healer','support','dream emotion','willpower intelligence charisma','gentle reconstruction and stabilizing clarity'),
('Silent Observer','Stiller Beobachter','controller','support','shadow reflection','perception intelligence discipline','attentive observation and precise intervention'),
('Reverie Dancer','Reverietänzer','damage','support','dream astral','agility dexterity charisma','graceful movement across air and light'),
('Dream Cartographer','Traumkartograf','support','controller','symbolic memory','perception discipline intelligence','discovering paths and connections'),
('Memory Thief','Erinnerungsdieb','damage','controller','memory shadow','dexterity intelligence agility','borrowing traces of enemies and granting them back'),
('Awakener','Erwecker','controller','support','astral dream','willpower perception discipline','dissolving illusions and controlled awakening'),
('Sleepwalker Knight','Schlafwandler-Ritter','tank','damage','physical dream','strength vitality endurance','steadfast protection through uncertain surroundings'),
('Dream Composer','Traumkomponist','support','controller','emotion symbolic','charisma intelligence perception','assembling distinct motifs into harmonious effects')]
CIDS=[slug(c[0]) for c in C]
DAMAGE=['physical','dream','nightmare','memory','reflection','emotion','astral','shadow','paradox','symbolic']
DMGDE=['Physisch','Traum','Albtraum','Erinnerung','Reflexion','Emotion','Astral','Schatten','Paradox','Symbolisch']
for x,g in zip(DAMAGE,DMGDE):tr(x,g);tr(title(x),g)
REGIONS=[('lucid_gardens','The Lucid Gardens','Die luziden Gärten'),('endless_hallway','The Endless Hallway','Der endlose Korridor'),('forgotten_city','The Forgotten City','Die vergessene Stadt'),('inverted_sea','The Inverted Sea','Das umgekehrte Meer'),('clockless_district','The Clockless District','Das uhrenlose Viertel'),('childhood_echo','The Childhood Echo','Echo der Kindheit'),('midnight_carnival','The Midnight Carnival','Der Mitternachtsjahrmarkt'),('silent_school','The Silent School','Die stille Schule'),('floating_isles','The Floating Isles','Die schwebenden Inseln'),('mirror_kingdom','The Mirror Kingdom','Das Spiegelreich'),('pale_forest','The Pale Forest','Der blasse Wald'),('impossible_library','The Impossible Library','Die unmögliche Bibliothek'),('house_without_end','The House Without End','Das Haus ohne Ende'),('fractured_horizon','The Fractured Horizon','Der zerbrochene Horizont'),('nightmare_depths','The Nightmare Depths','Die Albtraumtiefen'),('threshold','The Threshold','Die Schwelle')]
RIDS=[r[0] for r in REGIONS]
S=[
('dreamwalkers','Dreamwalkers','Traumwanderer','humanoid','An ordinary adult humanlike figure with visibly impossible reflection and subtle dreamlight, distinct facial features','dream', 'lucid_gardens','endless_hallway',
['Lantern Walker','Rain Traveler','Doorway Pilgrim','Lucid Wanderer','Far Passenger','Morning Witness','Mapless Visitor']),
('nightmares','Nightmares','Albtraumwesen','chimera','Uncanny nonhuman body of folded velvet shadow, asymmetrical long contours and an invented sensory crest, no gore','nightmare','nightmare_depths','pale_forest',
['Velvet Folding','Ceiling Crawler','Trembling Maw','Corner Shape','Tangled Silhouette','Quiet Colossus','Staircase Beast']),
('memory_echoes','Memory Echoes','Erinnerungsechos','mist','Fading ethereal shape built from overlapping aged photographs and translucent missing portions, no solid flesh','memory','childhood_echo','forgotten_city',
['Sepia Echo','Rainy Evening','Hazy Summer','Unfinished Portrait','Distant Station','Forgotten Garden','Empty Chair Echo']),
('imaginary_beings','Imaginary Beings','Imaginäre Wesen','chimera','Impossible original toy-like or storybook form, bright fantastical patterned surfaces and irregular silhouette, no mundane human anatomy','emotion','midnight_carnival','lucid_gardens',
['Patchwork Friend','Painted Companion','Carnival Creature','Ribbon Familiar','Silk Wanderer','Button Companion','Imaginary Sailor']),
('shadowfolk','Shadowfolk','Schattenvolk','mist','Dark featureless silhouette composed solely of light-blocking mist, thin edge light, no ordinary eyes or skin','shadow','pale_forest','nightmare_depths',
['Long Shadow','Lantern Shadow','Corner Shadow','Moonlit Shadow','Paper Shadow','Dusk Shape','Horizon Shade']),
('mirrorborn','Mirrorborn','Spiegelgeborene','construct','Body formed from clearly reflective silver mirror panels and suspended fractured glass; no human skin; surreal scenery reflected across facets','reflection','mirror_kingdom','fractured_horizon',
['Prism Reflection','Mercury Form','Mosaic Mirror','Silver Facet','Twin Reflection','Obsidian Mirror','Kaleidoscope Soul']),
('emotionals','Emotionals','Emotionswesen','abstract','Abstract manifestation made of pure translucent color, expressive rhythmic contours, floating ribbons and shapes, no ordinary human face','emotion','lucid_gardens','childhood_echo',
['Golden Joy','Blue Melancholy','Curious Spiral','Hopeful Ember','Quiet Wonder','Violet Tension','Nostalgic Glow']),
('faceless','Faceless','Gesichtslose','humanoid','Humanoid figure with completely smooth featureless head where face would be, no eyes nose or mouth, gentle unnatural proportions','dream','silent_school','endless_hallway',
['Blank Witness','Smooth Passenger','Quiet Host','Maskless Figure','Pale Listener','Distant Stranger','Still Visitor']),
('sketchborn','Sketchborn','Skizzenwesen','construct','Literally hand-drawn linework standing in space, partly unfinished ink contours and visible pencil textures; not a realistic human','symbolic','impossible_library','silent_school',
['Graphite Shape','Ink Figure','Chalk Outline','Charcoal Sketch','Blue Pencil','Unfinished Line','Paper Doodle']),
('porcelain_souls','Porcelain Souls','Porzellanseelen','humanoid','Porcelain doll-like body, white ceramic glazing and visible decorative seams and ceramic joints, never conventional flesh','reflection','house_without_end','childhood_echo',
['Glazed Wanderer','Crackle Porcelain','Blue Ceramic','Rose China','Ivory Marionette','Moon Vessel','Painted Doll']),
('cloudborn','Cloudborn','Wolkengeborene','mist','Actual voluminous billows of mist and cloud forming an impossible changing body; transparent edges and no solid flesh','astral','floating_isles','inverted_sea',
['Nimbus Form','Silver Mist','Rain Cloud','Sunlit Cumulus','Evening Haze','Storm Spiral','Vapor Ribbon']),
('fractured','Fractured','Fragmentierte','construct','Disconnected floating pieces of a body separated by clear air; shards obey impossible geometry and are joined by thin light, no wounds','paradox','fractured_horizon','clockless_district',
['Orbiting Shards','Fracture Spiral','Broken Horizon','Joined Distance','Split Silhouette','Time Fragments','Drifting Mosaic']),
('paperfolk','Paperfolk','Papiervolk','construct','Actually composed of folded paper and layered origami, visible creases and printed texture without readable text; no human skin','symbolic','impossible_library','midnight_carnival',
['Origami Walker','Folded Bird','Paper Lantern','Cardboard Figure','Creased Ribbon','Book Leaf','Paper Sail']),
('astral_forms','Astral Forms','Astralformen','abstract','Nonphysical constellation entity built from starlight, small orbiting stars and translucent cosmic particles; no ordinary face or anatomy','astral','floating_isles','threshold',
['Starling Light','Nebula Knot','Comet Figure','Lunar Orbit','Solar Thread','Celestial Veil','Distant Galaxy']),
('living_symbols','Living Symbols','Lebendige Symbole','abstract','Entirely non-humanoid symbolic objects and geometric arrangements floating in space; no human body, limbs, face, eyes or clothing','symbolic','impossible_library','mirror_kingdom',
['Living Key','Floating Door','Sentient Spiral','Orbital Hourglass','Awake Compass','Wandering Bell','Turning Stair']),
('dream_chimeras','Dream Chimeras','Traumchimären','chimera','Invented dream creature combining incompatible animal and abstract shapes in a gentle or uncanny impossible anatomy, not a human in costume','paradox','inverted_sea','pale_forest',
['Feathered Spiral','Whale Moth','Petal Stag','Lantern Serpent','Mirror Owl','Cloud Ray','Glass Fox'])]
SIDS=[s[0] for s in S]
# Each subtype has a distinct motif and a heightened version of that same visual identity.
classmap={
'humanoid':CIDS,
'mist':[x for x in CIDS if x not in ('mirror_duelist','sleepwalker_knight','fragmented_warrior')],
'construct':[x for x in CIDS if x not in ('somnambulist','sleepwalker_knight','reverie_dancer')],
'abstract':[x for x in CIDS if x not in ('mirror_duelist','shadow_hunter','fragmented_warrior','sleepwalker_knight')],
'chimera':[x for x in CIDS if x not in ('lucid_healer','mirror_duelist','sleepwalker_knight')]}
SLOT_NAMES=[('dream_focus','Dream Focus','Traumfokus'),('memory_anchor','Memory Anchor','Erinnerungsanker'),('primary_symbol','Primary Symbol','Primärsymbol'),('secondary_symbol','Secondary Symbol','Sekundärsymbol'),('lucid_artifact','Lucid Artifact','Luzides Artefakt'),('emotional_fragment','Emotional Fragment','Emotionsfragment'),('manifestation_core','Manifestation Core','Manifestationskern'),('reflection','Reflection','Reflexion'),('dream_vessel','Dream Vessel','Traumgefäß'),('familiar_object','Familiar Object','Vertrauter Gegenstand')]
SLOTS=[s[0] for s in SLOT_NAMES]
OMIT=['skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows','freckles','piercing','body_build','tattoo','body_material','ears','scales','horns','wings','eye_patch','earrings','scar','fangs','fur','headwear','clothes','accessory','armor_style']
profiles={};factions={};sets={};rules=[]
for i,(sid,name,g,body,visual,element,r1,r2,variants) in enumerate(S):
 tr(name,g);tr(visual,g+' — charakteristische sichtbare Erscheinung.');allowed=classmap[body]
 # Broadly useful but limited differences; no relation to morality or gender.
 strong,weak=element,DAMAGE[(DAMAGE.index(element)+3)%len(DAMAGE)]
 genderless=body in ('abstract','mist','chimera') or sid in ('sketchborn','paperfolk')
 p=dict(name=name,species=sid,name_pool=sid,description=visual,portrait_hint=visual,actual_age_max=180,allowed_classes=allowed,resistances={strong:.09,weak:-.06},status_resistances={},appearance={},subtypes=[],attribute_bonus={('willpower','agility','perception','intelligence')[i%4]:1},growth_bonus={},portrait_pool_subtypes=True,portrait_pool_legacy=False,portrait_pool_forms=True,nonbiological=sid!='dreamwalkers')
 if genderless:p['portrait_pool_genderless']=True
 p['visual']={'anatomy':visual,'composition':'centered pulled-back square portrait showing the complete nonhuman morphology' if body!='humanoid' else 'centered adult upper torso portrait, unmistakable dream anatomy','nonhumanoid':body!='humanoid','genderless':genderless,'omit_traits':OMIT if sid!='dreamwalkers' else [],'clothing':'no clothing unless physically integral to this selected form' if body!='humanoid' else 'stylized muted surreal dream attire adapted to anatomy','lighting':'soft moonlight and midnight blue / dusky violet, readable silhouette'}
 for j,sn in enumerate(variants):
  vid=sid+'_'+slug(sn);specific=f'{visual}; unmistakable {sn.lower()} motif, silhouette defined by {sn.lower()} rather than generic costume'
  ordinary=sn+' — ordinary manifestation';alt_form={'nightmares':'nightmare_form','mirrorborn':'reflection_form','fractured':'fragmented_form','imaginary_beings':'imaginary_form','astral_forms':'astral_form'}.get(sid,'lucid_form');lucid=sn+' — '+alt_form.replace('_form','')+' manifestation'
  form2=f'{specific}; luminous clear contours and orbiting geometric traces of lucid awareness'
  moves={'humanoid':['walk','float'],'construct':['float','fold'],'mist':['float','drift'],'abstract':['float','phase'],'chimera':['walk','float','crawl']}[body]
  p['subtypes'].append(dict(id=vid,name=tr(sn,sn),taxon_id=sid,taxon_name=name,variant_kind='form',scientific_name='Oneiric '+sn,weight=1,forms=[{'value':ordinary,'weight':1,'combat_form':'ordinary_form'},{'value':lucid,'weight':1,'combat_form':alt_form}],traits=specific,portrait_hint=specific,visual={'anatomy':specific},form_visuals={ordinary:{'anatomy':specific},lucid:{'anatomy':form2}},appearance={},resistances={strong:[0,.015,-.015][j%3]},attribute_bonus={},growth_bonus={},anatomy_id=body,size_id=['intimate','human_scale','monumental'][j%3],movement_ids=moves,habitat_ids=[r1,r2],natural_slots=SLOTS if body=='humanoid' else SLOTS[:-1]))
 profiles[sid]=p;factions[sid]=dict(id=sid,name=name,description=visual,theme=name,color=palette[i],bonus_stat=['accuracy','status_accuracy','healing','defense','evasion','initiative','status_resistance','attack'][i%8],bonus_two=.016,bonus_three=.025,bonus_four=.033,bonus_five=.042,set_id='lineage_'+sid,set_name=name+' Aspect',name_pool=sid,icon_prompt='A single centered original icon representing '+visual+', medium neutral gray, no text')
 sets['lineage_'+sid]={'name':name+' Aspect','theme':visual,'bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.007}},'boss_only':True,'faction_only':True,'faction_id':sid}
 rules.append({'target':'class','when':{'faction':[sid]},'allow':allowed})
save('content/species.json',profiles)
save('content/compatibility.json',{'version':1,'rules':rules})
# Canonical body plans permit dream objects rather than human equipment on nonhumanoids.
atypes={}
for body,allowed in classmap.items():
 atypes[body]={'name':title(body),'allowed_movements':{'humanoid':['walk','float'],'construct':['float','fold'],'mist':['float','drift'],'abstract':['float','phase'],'chimera':['walk','float','crawl']}[body],'allowed_slots':SLOTS if body=='humanoid' else SLOTS[:-1],'allowed_classes':allowed}
habitats={rid:{'name':tr(n,g),'scene_ids':[rid],'modifiers':{},'matched_modifiers':{'status_resistance':.035},'movement_bonuses':{'float':{'initiative':.025}}} for rid,n,g in REGIONS}
save('content/anatomy.json',{'enabled':True,'types':atypes,'sizes':{'intimate':{'name':'Intimate Scale','modifiers':{'evasion':.025}},'human_scale':{'name':'Human Scale','modifiers':{}},'monumental':{'name':'Monumental Scale','modifiers':{'defense':.04,'initiative':-.035}}},'movements':{k:{'name':title(k),'modifiers':{'initiative':.015} if k in ('float','phase') else {}} for k in ('walk','float','fold','drift','phase','crawl')},'habitats':habitats,'origin_from_habitat':False,'age_phases':{'young_adult':'Newly formed','adult':'Established','mature':'Ancient'},'class_requirements':{}})
# Gender-neutral poetic titles for the truly abstract bodies; no LLM authors names.
FIRST_F='Evelyn Sable Mnemosyne Alice Clara Thea Aster Dahlia Ophelia Mirabel Lyra Nora Vesper Flora Daphne Eira Selene Lucia Phoebe Celeste Aria Octavia Helena Vera Juniper Elara Cassia Odessa Isadora Liora'.split()
FIRST_M='Aster Orion Silas Adrian Elias Julian Dorian Milo Caspian Lucian Atlas Rowan Ezra Gabriel Noel Felix Vincent Ivo Lumen Jasper Soren Oscar Arthur August Linus Remy Tobias Hugo Ellis Theo'.split()
FIRST_N='Sable Aster Echo River Vesper Rowan Wren Arden Winter Vale Haven Indigo Nova Sol Ash Sage Sky Finch Rain Clove Robin Lumen Jules Briar Quinn Ivory Morgan'.split()
LAST='Nevermore Glass Hollow Reverie Somber Lark Dreamwell Halflight Silverleaf Mist Bloom Moonwell Ashen Haze Pale Bluebell Tide Lumen Nightfall Snow Quiet Whispersong Astra Shade Sable Dawncloth Duskline Stillwell Elmsong Frost Willow Thorne Dreamline Clover Grey Starfall Rosewood Noonday'.split()
PREFIX=['The Last','The Forgotten','The Quiet','The Unwritten','The Distant','The Wandering','The Sleepless','The Silver','The Silent','The Returning','The Impossible','The Pale','The Waiting','The Moonlit','The Familiar','The Unnamed','The Hidden','The Hollow','The Luminous','The Imagined','The First','The Fading','The Painted','The Unfinished']
NOUN=['Passenger','Witness','Door','Mirror','Pianist','Garden','Lantern','Memory','Morning','Visitor','Bell','Keeper','Childhood Friend','Stranger','Horizon','Key','Companion','Question','Signal','Clock','Path','Library','Photograph','Constellation','Feather','Whisper','Staircase','Page','Window','Bird','Letter','River','Star','Shadow','Echo']
titles=[a+' '+b for a in PREFIX for b in NOUN]+['Nobody','One More Morning','The Woman Behind the Door','The Forgotten Child\'s Friend','Mirror of Yesterday','The Man Without a Face','The Keeper of Unfinished Dreams']+['Echo-'+str(i) for i in range(1,151)]
names={}
for sid,n,g,body,*_ in S:
 if body!='humanoid':
  names[sid]={'first':titles,'first_female':titles,'first_male':titles,'first_nonbinary':titles,'last':['Dream'],'alias':titles,'name_mode':'mononym','naming_convention':'A complete poetic title or nonhuman designation.'}
 else:names[sid]={'first':list(dict.fromkeys(FIRST_F+FIRST_M+FIRST_N)),'first_female':FIRST_F,'first_male':FIRST_M,'first_nonbinary':FIRST_N,'last':LAST,'alias':titles,'name_mode':'pair','naming_convention':'Imagined humanoid name with optional poetic dream title.'}
save('names/names.json',{'pool_policy':'strict','alias_policy':'deterministic','alias_probability':.62,**names['dreamwalkers'],'pools':names})
# Primary species groups are separate from political/philosophical affinity.
GOV=[
('lucid_order','The Lucid Order','Der luzide Orden','Conscious but deliberately bounded control of a dream; argues over when intervention respects its inhabitants.','a silver open eye within a ring','status_accuracy'),
('somnambulists','The Somnambulists','Die Schlafwandler','Travelers who let their routes develop without a master plan, sharing routes with lost wanderers.','a wandering crescent and footprints','evasion'),
('memory_keepers','The Memory Keepers','Die Erinnerungshüter','Preserve fragments of forgetting; disagree over whether change can be a form of care.','a closed photo album with light','healing'),
('architects','The Architects','Die Architekten','Construct strange safe havens and public routes; debate whose memories should guide rebuilding.','an impossible three sided stair','defense'),
('nightmare_court','The Nightmare Court','Der Albtraumhof','Accepts fear and darkness without assuming cruelty. Their conflicting courts seek negotiated safety.','an ornate black moon and violet halo','status_resistance'),
('imaginary_collective','The Imaginary Collective','Das imaginäre Kollektiv','Protect invented beings and seek space for imagination independent of their creators.','a patchwork star with unclosed edges','healing'),
('forgotten_ones','The Forgotten Ones','Die Vergessenen','Mutual aid among entities whose dreamers moved on; some restore old homes, others choose new identities.','an empty chair with a small flame','resistance'),
('mirror_assembly','The Mirror Assembly','Die Spiegelversammlung','Study alternative selves through reflected environments; welcome different interpretations.','a split reflective oval','accuracy'),
('stillness','The Stillness','Die Stille','Practice gentle stabilizing work in threatened peaceful places; resist coercive uniformity.','a quiet still water ripple','defense'),
('paradox','The Paradox','Das Paradox','Challenge rigid assumptions and explore contradictory realities; debate the cost of disorder.','a folded geometric paradox figure','initiative'),
('lantern_bearers','The Lantern Bearers','Die Laternenträger','Guide lost travelers with shared paths and signals while protecting their individual decisions.','a pale golden lantern with star','healing'),
('unwritten','The Unwritten','Die Ungeschriebenen','Claim the right to exist without a fixed story; offer sanctuary and free association.','an open blank book with one star','attack')]
GIDS=[x[0] for x in GOV];groups=[];members=[];rep={};synergies=[]
for i,(id,n,g,desc,motif,stat) in enumerate(GOV):
 tr(n,g);tr(desc,g+' — eigenständige Philosophie innerhalb der Traumwelt; weder grundsätzlich gut noch böse.')
 members.append(dict(id=id,name=n,description=desc,color=palette[i],weight=1,icon_prompt='Single centered symbolic surreal dream icon: '+motif+', medium neutral gray, no text'))
 rep[id]=dict(id=id,name=n,description=desc,theme=motif,color=palette[i],bonus_stat=stat,bonus_two=.018,bonus_three=.018,bonus_four=.018,bonus_five=.018,set_id='circle_'+id,set_name=n+' Resonance',relations={GIDS[(i+3)%12]:'Cooperates on sheltering lost dreamers.',GIDS[(i+7)%12]:'Disagrees over acceptable ways to change shared dreams.'},icon_prompt='Centered '+motif+', medium gray')
 sets['circle_'+id]={'name':n+' Resonance','theme':motif,'bonuses':{'2':{'initiative':1.5},'4':{'defense':2.1,'status_accuracy':.006}},'boss_only':True,'groups':{'affiliation':[id]}}
 synergies.append(dict(id='dream_circle_'+id,name=n+' Concord',description='Two compatible members of this circle work together.',groups=[],faction_groups=[],distinct_classes=0,distinct_factions=0,faction_min=0,group_conditions={'affiliation':{'members':{id:2}}},effects=[{'type':'stat','stat':stat,'power':.018}]))
groups.append({'id':'affiliation','name':tr('Dream Circle','Traumkreis'),'members':members})
EMOTIONS=[('Joy','Freude','emotion','status_resistance'),('Fear','Angst','nightmare','evasion'),('Anger','Wut','nightmare','attack'),('Sadness','Traurigkeit','memory','defense'),('Curiosity','Neugier','symbolic','status_accuracy'),('Hope','Hoffnung','dream','healing'),('Nostalgia','Nostalgie','memory','accuracy'),('Serenity','Gelassenheit','dream','resistance'),('Wonder','Staunen','astral','initiative'),('Loneliness','Einsamkeit','shadow','status_resistance'),('Confidence','Zuversicht','reflection','crit'),('Confusion','Verwirrung','paradox','evasion')]
SYMBOLS=[('Door','Tür'),('Mirror','Spiegel'),('Key','Schlüssel'),('Clock','Uhr'),('Moon','Mond'),('Sun','Sonne'),('Staircase','Treppe'),('Ocean','Ozean'),('Feather','Feder'),('Candle','Kerze'),('Window','Fenster'),('Mask','Maske'),('Book','Buch'),('Train','Zug'),('Bridge','Brücke'),('Lantern','Laterne'),('Forest','Wald'),('Eye','Auge'),('House','Haus'),('Labyrinth','Labyrinth'),('Crown','Krone'),('Hourglass','Sanduhr'),('Bird','Vogel'),('Mountain','Berg'),('Butterfly','Schmetterling'),('Shadow','Schatten'),('Music Box','Spieluhr'),('Flower','Blume'),('Star','Stern'),('Empty Chair','Leerer Stuhl'),('Rain','Regen'),('Storm','Sturm'),('River','Fluss'),('Compass','Kompass'),('Bell','Glocke'),('Thread','Faden'),('Photograph','Fotografie'),('Broken Glass','Zerbrochenes Glas'),('Footsteps','Fußspuren'),('Horizon','Horizont')]
emotion_members=[]
for i,(n,g,typ,stat) in enumerate(EMOTIONS):
 tr(n,g)
 emotion_members.append({'id':slug(n),'name':n,'description':n+' is an invented tactical affinity, not a diagnosis.','resistances':{typ:.02,DAMAGE[(DAMAGE.index(typ)+4)%10]:-.012},'color':palette[i],'icon_prompt':'Centered surreal abstract '+n+' metaphor as original gemstone icon, medium gray, no face or text'})
groups.append({'id':'emotion','name':tr('Dominant Emotion','Dominante Emotion'),'members':emotion_members})
symbol_members=[]
for i,(n,g) in enumerate(SYMBOLS):
 tr(n,g);stat=['accuracy','evasion','status_accuracy','status_resistance','initiative','defense'][i%6]
 desc=f'{n}: invented dream symbol, confers a small passive {stat.replace("_"," ")} bonus.'
 symbol_members.append({'id':slug(n),'name':n,'description':desc,'color':palette[i%16],'resistances':{DAMAGE[i%10]:.012},'icon_prompt':'Single unmistakable original centered surreal '+n+' icon in silver and midnight lavender, neutral gray, no text'})
for dim,label,g in [('primary_symbol','Primary Symbol','Primärsymbol'),('secondary_symbol','Secondary Symbol','Sekundärsymbol')]:
 d={'id':dim,'name':tr(label,g),'members':copy.deepcopy(symbol_members)}
 if dim=='secondary_symbol':d['distinct_from']=['primary_symbol']
 groups.append(d)
for dim,n,g in [('origin_region','Origin Region','Ursprungsregion'),('preferred_region','Familiar Region','Vertraute Region'),('uncomfortable_region','Uncomfortable Region','Unangenehme Region')]:
 d={'id':dim,'name':tr(n,g),'members':[{'id':i,'name':tr(name,ger),'description':'A distinct fictional dream landscape.'} for i,name,ger in REGIONS]}
 if dim=='uncomfortable_region':d['distinct_from']=['preferred_region']
 groups.append(d)
depths=[('Surface Dream','Oberflächentraum'),('Deep Dream','Tiefer Traum'),('Fractured Dream','Fragmentierter Traum'),('Nightmare Layer','Albtraumebene'),('Lucid Layer','Luzide Ebene'),('Threshold','Schwelle')]
groups.append({'id':'dream_depth','name':tr('Dream Depth','Traumtiefe'),'members':[{'id':slug(n),'name':tr(n,g)} for n,g in depths]})
save('content/groupings.json',groups)
for i,(a,b,stat) in enumerate([('door','key','initiative'),('mirror','eye','status_accuracy'),('clock','hourglass','initiative'),('moon','ocean','resistance'),('book','photograph','healing'),('lantern','shadow','defense'),('bird','feather','evasion'),('train','bridge','accuracy'),('rain','river','resistance'),('flower','butterfly','healing'),('bell','music_box','status_resistance'),('thread','labyrinth','accuracy')]):
 synergies.append({'id':'dream_symbol_'+a+'_'+b,'name':title(a)+' and '+title(b),'description':'Two different companions carrying compatible symbols gain a bounded team advantage. These are entirely fictional associations.','groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_pairs':[{'dimensions':['primary_symbol','secondary_symbol'],'members':[a,b]}],'effects':[{'type':'stat','stat':stat,'power':.018}]})
for i,(a,b,stat) in enumerate([('hope','fear','status_resistance'),('curiosity','wonder','initiative'),('serenity','sadness','defense'),('nostalgia','loneliness','healing'),('anger','confidence','attack'),('joy','confusion','evasion')]):
 synergies.append({'id':'dream_emotion_'+a+'_'+b,'name':title(a)+' and '+title(b),'description':'Complementary emotions provide a balanced fictional synergy.','groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_pairs':[{'dimensions':['emotion'],'members':[a,b]}],'effects':[{'type':'stat','stat':stat,'power':.02}]})
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s:1 for s in SIDS},label='Existence Form',label_plural='Existence Forms',group_label='Existence Form',reputation_dimension='affiliation',reputation_factions=rep,tiers=[[0,'Stranger'],[15,'Familiar'],[50,'Companion'],[120,'Trusted'],[250,'Recognized'],[450,'Dream Legend']],shop_supplies={'id':'supplies','name':'Shared Dream Cache','tier':1,'cost':4,'kind':'materials','materials':{'memory_dust':5,'lucid_shards':4,'symbolic_thread':2,'reverie_petals':1}})
save('content/factions.json',fd);save('content/synergies.json',synergies)
save('content/dream_identity.json',{'enabled':True,'origin_dimension':'origin_region','origin_dreams':['A train journey that never reached its station','A garden outside an unfamiliar childhood home','A library whose last book was blank','A window looking into yesterday','A silent carnival under a blue moon','An apartment in which every door opened into the same hall','A beach with the ocean overhead','A city under permanent morning light','A school of impossible corridors','A distant island above a silver horizon','A rehearsed conversation never spoken','A room with a clock counting in reverse','A field of floating paper birds','A mirror that remembered other people','A lantern at the far end of a bridge','An unvisited house that somehow felt familiar'],'memory_fragments':['An Unopened Letter','A Familiar Photograph','The Last Page','Yesterday’s Umbrella','A Song Without a Name','The Empty Playground','A Broken Pocket Watch','The Key to Nowhere','A Forgotten Birthday','A Light in the Distance','An Unmade Bed','The Unmailed Postcard','A Ticket for Tomorrow','A Candle Still Burning','Rain Against Glass','The Unfinished Lullaby']})
# Ability-independent specs, all game counters finite.
resources=[]
for id,n,g,col,max_,sta,regen in [('lucidity','Lucidity','Luzidität','#cabbea',10,5,1),('stability','Anchor Charge','Ankerladung','#92cbd1',10,6,1),('focus','Focus','Fokus','#d0b6d4',10,7,2),('reminiscence','Reminiscence','Erinnerungskraft','#d9c697',10,6,2)]:
 resources.append({'id':id,'name':tr(n,g),'color':col,'max':max_,'start':sta,'regen':regen,'action_gain':0,'regen_timing':'round','description':'Bounded fictional dream RPG resource.','icon_prompt':'A single centered abstract unreal glyph for '+n+', '+col+', medium neutral gray, no text'})
save('content/combat_resources.json',{'definitions':resources,'classes':{x:[r['id'] for r in resources] for x in CIDS},'groups':{'faction':{}},'default':[r['id'] for r in resources],'ap_mode':'both'})
classes=[]
for i,(n,g,role,second,types,attrs,description) in enumerate(C):
 id=CIDS[i];typ,typ2=types.split();tr(n,g)
 stat='defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'
 resource=['lucidity','focus','reminiscence'][i%3]
 classes.append(dict(id=id,name=n,role=role,secondary_role=second,role_label=role.title(),description=description+'.',preferred=attrs.split(),tags=[typ,typ2,role,'dream'],mastery=[n+' Mastery','taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role in ('support','summoner') else 'damage',stat],icon='target',portrait_hint='abstract visual motifs of '+description+' adapted to actual entity morphology, no requirement to be humanoid',icon_prompt='Single centered original surrealist profession emblem for '+n+' using '+description+', medium neutral gray, no text',gear_recommendation='Compatible dream focus, symbolic motif and memory anchor.',resource=resource,allowed_factions=[s for s,p in profiles.items() if id in p['allowed_classes']]))
save('content/classes.json',classes);save('content/mastery.json',{c['id']:c['mastery'] for c in classes});save('content/damage_types.json',DAMAGE)
for x in ('balancing','rarity','character_rules','chronicle'):save('content/'+x+'.json',orig('content/'+x+'.json'))
# Status definitions with explicit effects; all names/IDs are authored.
STATUS=[
('stunned','Disoriented Pause','Orientierungspause','negative','paradox',{},0,0,{'stun':True}),
('weakened','Weakened','Geschwächt','negative','dream',{'attack':-.12},0,0,{}),
('exposed','Exposed','Ungeschützt','negative','reflection',{'defense':-.12},0,0,{}),
('marked','Marked','Markiert','negative','symbolic',{'damage_taken':.09},0,0,{}),
('slowed','Slowed','Verlangsamt','negative','paradox',{'initiative':-.14},0,0,{}),
('silenced','Silent World','Stille Welt','negative','shadow',{},0,0,{'silence':True}),
('blinded','Unclear Sight','Unklarer Blick','negative','shadow',{'accuracy':-.12},0,0,{}),
('feared','Abstract Dread','Abstrakter Schrecken','negative','nightmare',{'attack':-.10,'accuracy':-.07},0,0,{}),
('guarded','Guarded','Geschützt','positive','dream',{'defense':.13},0,0,{}),
('inspired','Inspired','Inspiriert','positive','emotion',{'attack':.07,'accuracy':.04},0,0,{}),
('fortified','Fortified','Verstärkt','positive','physical',{'defense':.15},0,0,{}),
('warded','Warded','Abgeschirmt','positive','dream',{'status_resistance':.12},0,0,{}),
('regenerating','Regenerating','Regenerierend','positive','memory',{},0,.026,{}),
('haste','Quickened','Beschleunigt','positive','paradox',{'initiative':.14},0,0,{}),
('cloaked','Concealed','Verborgen','positive','shadow',{'evasion':.12},0,0,{}),
('temporary_immunity','Brief Clarity','Kurze Klarheit','positive','astral',{},0,0,{'immunity':True}),
('lucidity','Lucid Awareness','Luzide Wahrnehmung','positive','dream',{'accuracy':.055,'status_accuracy':.07},0,0,{}),
('reality_anchor','Anchored Reality','Verankerte Realität','positive','symbolic',{'damage_taken':-.09,'status_resistance':.08},0,0,{}),
('illusion','Illusion','Illusion','negative','reflection',{'accuracy':-.13,'initiative':-.05},0,0,{}),
('nightmare_mark','Nightmare Mark','Albtraummarke','negative','nightmare',{'damage_taken':.05},.017,0,{}),
('reverie','Reverie','Tagtraum','positive','emotion',{'evasion':.07},0,.012,{}),
('reflection','Reflection','Reflexion','positive','reflection',{'status_resistance':.05},0,0,{'reflect':.07}),
('fragmented','Fragmented','Fragmentiert','negative','paradox',{'defense':-.09,'evasion':-.05},0,0,{}),
('memory_trace','Memory Trace','Erinnerungsspur','negative','memory',{'initiative':-.06},.013,0,{}),
('grounded','Grounded','Bodengebunden','negative','physical',{'evasion':-.11,'initiative':-.09},0,0,{}),
('echoed','Echoed','Nachhall','negative','dream',{'status_resistance':-.08},.012,0,{}),
('focused','Focused','Fokussiert','positive','symbolic',{'accuracy':.09,'crit':.05},0,0,{}),
('counterattack','Reactive Reflection','Reaktive Reflexion','positive','reflection',{},0,0,{'counter':True}),
('hope','Hopeful','Hoffnungsvoll','positive','emotion',{'status_resistance':.08},0,.01,{}),
('disarmed','Unsettled','Verunsichert','negative','physical',{'attack':-.08},0,0,{'disarm':True}),
('rooted','Lost Footing','Halt verloren','negative','paradox',{'initiative':-.12,'evasion':-.05},0,0,{}),
('shaken','Shaken','Erschüttert','negative','dream',{'accuracy':-.05,'initiative':-.08},0,0,{}),
('burning','Burning Starlight','Brennendes Sternlicht','negative','astral',{},.020,0,{}),
('bleeding','Fading Trace','Verblassende Spur','negative','memory',{},.016,0,{}),
('poisoned','Tainted Memory','Getrübte Erinnerung','negative','memory',{},.018,0,{}),
('shielded','Sheltered','Geborgen','positive','dream',{'damage_taken':-.09},0,0,{}),
('empowered','Empowered','Gestärkt','positive','emotion',{'attack':.10},0,0,{}),
('restoring','Restoring','Erholend','positive','memory',{},0,.02,{}),
('blessed','Comforted','Getröstet','positive','emotion',{'defense':.06,'status_resistance':.08},0,0,{}),
('charged','Lucid Reserve','Luzide Reserve','positive','dream',{'attack':.08},0,0,{'resource_condition':{'resource':'lucidity','min':2}}),
('shadowed','Shadowed','Beschattet','positive','shadow',{'initiative':.07,'evasion':.06},0,0,{})]
stdefs=[];stn={};std={}
for id,n,g,kind,typ,mods,dot,hot,flags in STATUS:
 tr(n,g);stn[id]=n;std[id]=g
 description=n+': '+('; '.join([f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()]+([f'{dot*100:.1f}% health lost per turn'] if dot else [])+([f'{hot*100:.1f}% health recovered per turn'] if hot else [])) or 'A bounded temporary game effect.')
 tr(description,g+': Begrenzter vorübergehender Kampfzustand.')
 stdefs.append(dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=description,icon_prompt='A single bold centered original symbol for '+n+', cinematic surrealism, medium gray, no text.',**flags))
save('content/status_effects.json',stdefs)
# Each summon is an ephemeral authored apparition with no recursive summon or revive.
summons=[]
for i,(id,n,g,cl,typ,vis) in enumerate([
('familiar_stranger','Familiar Stranger','Vertrauter Fremder','dream_shepherd','dream','a faceless soft-edged translucent silhouette carrying a moonlit paper lantern'),
('reflection_double','Reflection Double','Spiegel-Doppel','illusionist','reflection','a faceted floating mirror duplicate with visible transparent reflections'),
('imaginary_friend','Imaginary Friend','Imaginärer Freund','imaginary_companion','emotion','an original folded-paper creature held together by luminous ribbons'),
('echo_bird','Echo Bird','Echovogel','echo_collector','memory','a small flock-shaped apparition composed of aged photograph fragments'),
('nightmare_mote','Nightmare Mote','Albtraumfunke','nightmare_weaver','nightmare','an original small folded shadow creature with no identifiable human face'),
('symbolic_key','Symbolic Key','Symbolischer Schlüssel','symbolist','symbolic','a luminous nonhumanoid floating key encircled by broken rings')]):
 tr(n,g);op='heal' if i in (0,2) else 'shield' if i==5 else 'damage';power=.085 if op!='damage' else .45;target='ally' if op!='damage' else 'enemy'
 effects=[{'op':op,'power':power,**({'type':typ} if op=='damage' else {})}]
 summons.append(dict(id=id,name=n,description=vis,portrait_hint=vis,animation=typ,archetype=cl,duration=2,owner_death='remove',order='after_owner',target_priority='normal',resources=[],stats={'hp':.30,'attack':.32,'defense':.56,'initiative':.85},damage_type=typ,basic_action=op,basic_power=power,abilities=[],ai_priority='healing' if op=='heal' else 'protection' if op=='shield' else 'control',skills=[{'id':'summon_skill_dream_'+id,'name':n+' Echo','description':'Bounded support from an ephemeral dream entity.','target':target,'category':'support' if op!='damage' else 'direct','ap':2,'cooldown':2,'accuracy':.94,'critical':False,'animation':typ,'effects':effects}]))
save('content/summons.json',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':9,'max_total_per_owner':3,'lifetime':'rounds','templates':summons})
# Server-defined rules: finite duration, priorities, explicit exclusions.
RULES=[
('time_has_no_meaning','Time Has No Meaning','Zeit hat keine Bedeutung',2,45,['shadows_move_first'],{'round':3},{'initiative':-.07},{'initiative_order':'reverse'}),
('gravity_is_gone','Gravity Is Gone','Schwerkraft ist verschwunden',2,35,['there_is_no_ground'],{'round':5},{'evasion':.05},{}),
('everything_echoes','Everything Echoes','Alles hallt nach',2,60,['silent_world'],{'stability_max':55},{},{'echo_damage':.10,'echo_heal':.08}),
('world_is_watching','The World Is Watching','Die Welt schaut zu',2,40,[],{'round':2},{'defense':.04},{'action_resources':[{'resource':'lucidity','amount':1,'ops':['shield','heal']}]}),
('words_become_reality','Words Become Reality','Worte werden Wirklichkeit',3,55,['silent_world'],{'round':6},{'status_accuracy':.08},{'classes':['symbolist','lucid_architect','dream_composer','dream_cartographer']}),
('nothing_stays_same','Nothing Stays the Same','Nichts bleibt gleich',2,50,[],{'stability_max':45},{'initiative':.04},{'resource_regen':{'focus':1,'reminiscence':-1}}),
('familiar_faces','Familiar Faces','Vertraute Gesichter',3,35,[],{'round':2},{'healing':.06},{'min_affinity':15}),
('silent_world','The Silent World','Die stille Welt',2,75,['everything_echoes','words_become_reality'],{'stability_max':35},{'healing':-.10},{}),
('shadows_move_first','Shadows Move First','Schatten bewegen sich zuerst',2,55,['time_has_no_meaning'],{'round':4},{'initiative':.12},{'species':['shadowfolk','nightmares','faceless']}),
('there_is_no_ground','There Is No Ground','Es gibt keinen Boden',3,70,['gravity_is_gone'],{'stability_max':40},{'evasion':.03},{'clear_statuses':['grounded','rooted'],'blocked_statuses':['grounded','rooted']}),
('something_feels_wrong','Something Feels Wrong','Etwas fühlt sich falsch an',2,30,[],{'stability_max':60},{'status_resistance':-.04},{}),
('it_was_only_a_dream','It Was Only a Dream','Es war nur ein Traum',1,85,[],{'phase':2},{},{'clear_statuses':['illusion','nightmare_mark','fragmented','memory_trace']})]
ruleids=[x[0] for x in RULES]
ruledefs=[]
for i,n,g,dur,priority,conf,trig,mods,extra in RULES:
 desc=n+' — finite fictional combat rule; '+(', '.join(f'{k} {v*100:+.0f}%' for k,v in mods.items()) if mods else 'bounded echo, resource or cleansing behavior.')
 tr(n,g);tr(desc,g+' — begrenzte fiktionale Kampfregel.')
 ruledefs.append(dict(id=i,name=n,description=desc,duration=dur,priority=priority,conflicts=conf,trigger=trig,mods=mods,**extra))
forms=[dict(id=id,name=tr(n,g),mods=mods,abilities=[],replace_abilities=False) for id,n,g,mods in [
('ordinary_form','Ordinary Form','Gewöhnliche Gestalt',{'defense':.05}),('lucid_form','Lucid Form','Luzide Gestalt',{'status_accuracy':.08,'initiative':.06}),('nightmare_form','Nightmare Form','Albtraumgestalt',{'attack':.12,'defense':-.06}),('fragmented_form','Fragmented Form','Fragmentierte Gestalt',{'evasion':.10,'status_resistance':-.04}),('reflection_form','Reflection Form','Spiegelgestalt',{'defense':.09,'accuracy':.05}),('imaginary_form','Imaginary Form','Imaginäre Gestalt',{'status_resistance':.1,'attack':-.04}),('astral_form','Astral Form','Astrale Gestalt',{'initiative':.11,'evasion':.05})]]
combos=[]
for i,(status,typ,extra,n) in enumerate([('illusion','reflection','exposed','Mirror Doubt'),('memory_trace','memory','echoed','Recollection'),('nightmare_mark','nightmare','feared','Dark Resonance'),('fragmented','paradox','slowed','Broken Time'),('marked','symbolic','echoed','Symbol Accord'),('echoed','dream','marked','Dream Echo')]):
 combos.append({'id':'dream_combo_'+str(i),'name':n,'required_statuses':[status],'damage_types':[typ],'require_partner':True,'bonus_damage':.08,'effects':[{'op':'status','status':extra,'duration':1,'chance':.6}],'consume_statuses':[status],'cooldown':2,'max_per_turn':1})
save('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Basic Action','Basisaktion'),'disarm_types':['physical'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2,'forms':forms,'encounter':{'stability_name':'Reality Stability','initial_stability':78,'round_delta':-3,'individual_initial':70,'individual_round_delta':-1,'max_active':2,'max_layers':6,'rules':ruledefs,'stability_affinity':{'reality_anchor':'stable','threshold_guardian':'stable','paradoxist':'unstable','fragmented_warrior':'unstable'}}})
# Class-specific named curriculum. Eighteen mechanically distinct techniques each.
# Pattern is based on role but includes damage types, different targeted status effects,
# resource changes, finite transforms, bounded encounter operations and ultimate actions.
names_by_class=[
('Reality Check','Blueprint of Doubt','The Door Was Never There','Painted Sky','Impossible Architecture','Clarity in Angles'),
('Unfamiliar Familiarity','Sudden Clarity','A Path by Moonlight','Gravity Is Optional','Cross the Quiet Bridge','Doorway Instinct'),
('Silent Scream','Falling Forever','Velvet Terror','Shadow of the Sleeper','Nightmare Invitation','Dark Comfort'),
('Borrowed Memory','Childhood Comfort','A Familiar Photograph','Lasting Impression','Restored Afternoon','Remembered Kindness'),
('Anchor the Horizon','False Awakening','Keep the Floor Still','Shelter of Certainty','The Familiar Room','Gravity Holds'),
('Mirror of Regret','Reflected Blade','Two Sides of Yesterday','Silver Counter','Portrait in Pieces','Mirrored Clarity'),
('Unplanned Passage','Step Through Distance','Footprints in Reverse','Errant Momentum','The Ground Floats','Wandering Instinct'),
('Familiar Stranger','Gather the Lost','Lantern Song','Traveling Together','Gathered Reverie','Sheltered Companion'),
('Reality Contradiction','Impossible Gravity','The Longest Minute','Nothing Stays the Same','Circular Cause','Contradictory Self'),
('Reflection Double','The Borrowed Face','Shifting Reflection','Now You See Nothing','Two Possible Selves','False Image'),
('Quiet Wonder','Shared Feeling','Nostalgic Comfort','Thread of Hope','Sunlight for Another','Emotional Balance'),
('The Unseen Corner','Silent Pursuit','Distant Footsteps','Lantern Extinguished','A Shadow Moves First','Folded Darkness'),
('Door and Key','Words Become Reality','A Painted Symbol','Moon and Ocean','Echoed Geometry','Pattern Recognition'),
('Glass of Yesterday','Distill the Reverie','Convert the Echo','Neutralize the Nightmare','Remembrance Ink','Measured Wonder'),
("Yesterday's Tomorrow",'Endless Staircase','Clock Without Hands','A Minute Reversed','Tomorrow Recalled','Temporal Sense'),
('Guard the Threshold','No Passage Here','Gateway Shelter','Border of Waking','The Last Door','Bounded Passage'),
('Déjà Vu','Echo of an Echo','Song Repeated','A Familiar Signal','Collected Traces','Resonant Recall'),
('Forgotten Name','The False Voice','Convincing Doubt','A Prediction Unmade','An Empty Promise','Measured Deception'),
('Dream Within a Dream','Reality in Pieces','Fold the Landscape','Rearrange the Sky','Rebuilt Horizon','Sculpted Certainty'),
('Nightmare Shelter','Keep the Darkness Close','Still the Dread','Protective Shadow','Ward of Midnight','Comfort in Dark'),
('Fragmented Identity','Shattered Resolve','A Blade in Pieces','Assemble the Self','Pieces of Tomorrow','Unbroken Fragment'),
('Shared Imaginary Friend','Familiar Laughter','Together Again','A Place Beside You','Our Common Dream','Companion Resonance'),
('Healing Clarity','The Warm Morning','Light in the Distance','Remember the Good','Heal the Fracture','Lucid Kindness'),
('Something Feels Wrong','Observe the Empty Hall','Notice the Missing Clock','Witness in Silence','The Quiet Check','Attentive Stillness'),
('Reverie Step','Waltz on Water','A Dance Without Ground','Turn Through Moonlight','Fluid Motion','Evening Rhythm'),
('A Map of Nowhere','Chart the Endless Hall','Familiar Footsteps','The Unmarked Door','The Lantern Route','Navigational Memory'),
('Stolen Reverie','Borrow a Reflection','Yesterday in Your Pocket','Empty the Photograph','The Missing Name','Thief of Echoes'),
('Wake Up','Break the False Image','A Light Above the Sea','Question the Scene','The Last Illusion','Waking Instinct'),
('Sleepwalker Guard','Knight of No Road','Hollow Armor','The Unmoving Hall','Steadfast Vigil','Dreaming Resolve'),
('Unwritten Ending','The Unfinished Melody','A Song Without a Name','A Dream in Harmony','The Final Refrain','Composed Resonance')]
# Mechanic for the first four defining abilities, preserving individual class focus.
opening=[
('check','attack','counter_rule','activate'),('attack','clarity','heal','activate'),('fear','delay','area','shield'),('borrow','heal','cleanse','extend'),
('anchor','survive_buff','counter_rule','teamshield'),('mimic','attack','reflect','attack'),('attack','evasion','delay','activate'),('summon','heal','teamshield','teamheal'),
('anchor_down','delay','advance','activate'),('summon','illusion','shift','dispel'),('teamheal','gift','heal','buff'),('attack','evasion','mark','dispel'),
('mark','activate','area','gift'),('heal','cleanse','borrow','dispel'),('delay','drain','activate','delay'),('teamshield','attack','anchor','counter_rule'),
('echo','attack','gift','summon'),('dispel','illusion','fear','drain'),('advance','anchor_down','activate','counter_rule'),('shield','reflect','fear','teamshield'),
('shift','attack','area','anchor'),('summon','heal','buff','teamheal'),('heal','teamheal','cleanse','clarity'),('check','mark','counter_rule','dispel'),
('evasion','attack','activate','shift'),('buff','anchor','delay','counter_rule'),('borrow','mimic','drain','illusion'),('check','counter_rule','dispel','attack'),
('shield','anchor','teamshield','attack'),('advance','gift','echo','teamheal')]
class_motifs=['Blueprint','Crossing','Nightmare','Keepsake','Anchor','Reflection','Drift','Flock','Paradox','Illusion','Feeling','Shadow','Glyph','Elixir','Hour','Threshold','Echo','Prophecy','Sculpture','Ward','Fragment','Companion','Clarity','Witness','Dance','Map','Memory','Awakening','Vigil','Melody']
rolepaths={'damage':['attack','area','mark','evasion','passive','mimic','delay','shift','attack','burst','ultimate','area_ultimate'],
'controller':['illusion','check','activate','drain','passive','counter_rule','area','shift','mark','burst','ultimate','area_ultimate'],
'healer':['teamheal','heal','anchor','gift','passive','cleanse','shield','shift','extend','sanctuary','ultimate_heal','ultimate_ward'],
'tank':['shield','teamshield','anchor','reflect','passive','cleanse','delay','shift','attack','sanctuary','ultimate_ward','ultimate'],
'support':['gift','teamheal','buff','check','passive','anchor','mark','shift','echo','sanctuary','ultimate_heal','ultimate_ward'],
'summoner':['summon','teamheal','shield','gift','passive','check','buff','shift','echo','sanctuary','ultimate_ward','ultimate']}
effects=[];skills=[]
def eff(op,power,**kw): return {'op':op,'power':power,**kw}
def hit(typ,power,**kw):return eff('damage',round(power,5),type=typ,**kw)
def st(s,d=2,ch=.72,**kw):return {'op':'status','status':s,'duration':d,'chance':ch,**kw}
def effect_text(e):
 op=e['op'];p=e.get('power',0)
 if op=='damage':return f"{title(e['type'])} damage ×{p:.3f}"
 if op=='status':return f"{stn[e['status']]} ({e['duration']} turns, {e['chance']:.0%})"
 if op in ('resource','drain_resource','transfer_resource'):return f"{title(op)} {p} {e['resource']}"
 if op=='summon':return 'Conjure bounded '+title(e['summon'])
 if op=='shapeshift':return f"Adopt {title(e['form'])} for {e['duration']} turns"
 if op=='mimic':return 'Borrow one safe equipped ability temporarily'
 if op in ('heal','shield','revive','survive','round_heal','opening_shield'):return f'{title(op)} {p:.1%} of max HP'
 if op=='passive_mod':return f'{title(e["stat"])} passive {p:+.1%}'
 return f'{title(op)} {p}'
def add_skill(i,j,n,code,ger=None):
 c=classes[i];cid=c['id'];typ,typ2=C[i][4].split();resource=c['resource'];role=c['role'];p=.92+(i*18+j)/4500 # distinct power curves
 cat,target,ap,cd,cost='direct','enemy',2,1,1
 mod=None;es=[]
 h=lambda x,**kw:hit(typ,x*p,**kw)
 status=['illusion','nightmare_mark','memory_trace','fragmented','echoed','marked','slowed','exposed','feared'][i%9]
 buff=['lucidity','reality_anchor','reverie','reflection','hope','focused','warded','haste','cloaked'][i%9]
 sup=lambda x:round(x+(i*18+j)/20000,4)
 if code=='attack':es=[h(1.12,pierce=.06+i%4*.025),st(status,1,.46)]
 elif code=='area':cat,target,ap,cd,cost='area','all_enemies',3,2,2;es=[h(.55),st(status,2,.56)]
 elif code=='mark':cat='debuff';es=[h(.74),st('marked',2,.76),st(status,1,.48)]
 elif code=='fear':cat='control';es=[h(.70),st('feared',2,.74),st(status,1,.44)]
 elif code=='delay':cat='control';cd=2;es=[h(.68),st('slowed',2,.78),eff('drain_ap',1)]
 elif code=='dispel':cat='control';cd=2;es=[h(.68),eff('dispel',1),st(status,1,.58)]
 elif code=='check':
  cat='control';cd=2;cost=1;resource='lucidity';es=[h(.74),eff('dispel',1),eff('resource',1,resource='lucidity',to='self')];mod={'clear_statuses':['illusion'],'individual_delta':5}
 elif code=='counter_rule':
  cat,target,cd,cost='support','self',3,2;resource='lucidity';es=[eff('shield',sup(.06)),st('lucidity',1,1)];mod={'counter':ruleids[(i+j)%12],'stability_delta':8}
 elif code=='activate':
  cat,target,cd,cost='buff','self',3,2;resource='lucidity';es=[st(buff,2,1),eff('shield',sup(.045))];mod={'activate':ruleids[(i+j*3)%12],'stability_delta':-4}
 elif code=='advance':
  cat,target,ap,cd,cost='support','self',3,4,4;resource='lucidity';es=[eff('shield',sup(.085)),st('lucidity',1,1)];mod={'advance_layer':True,'stability_delta':-10}
 elif code=='anchor':
  cat,target,cd,cost='support','ally',2,2;resource='lucidity';es=[eff('shield',sup(.12)),st('reality_anchor',2,1),eff('resource',1,resource='stability')];mod={'stability_delta':10,'individual_delta':10}
 elif code=='anchor_down':
  cat,cd,cost='debuff',2,2;resource='lucidity';es=[h(.72),st('fragmented',2,.7)];mod={'stability_delta':-12,'individual_delta':-8}
 elif code=='clarity':
  cat,target,ap,cd,cost='support','self',1,2,0;es=[eff('resource',3,resource='lucidity'),st(buff,1,1),eff('shield',sup(.035))];mod={'individual_delta':5}
 elif code=='evasion':
  cat,target,ap,cd,cost='buff','self',1,2,1;es=[st('cloaked',2,1),st('haste',2,1),eff('shield',sup(.04))]
 elif code=='illusion':
  cat='debuff';cd=2;es=[h(.78),st('illusion',2,.75)]
 elif code=='heal':
  cat,target,ap,cd,cost='support','ally',2,1,1;es=[eff('heal',sup(.19)),st(buff,2,1)]
 elif code=='teamheal':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;es=[eff('heal',sup(.08)),st('regenerating',2,1)]
 elif code=='cleanse':
  cat,target,cd,cost='support','ally',2,1;es=[eff('cleanse',2),eff('heal',sup(.10)),st('warded',1,1)]
 elif code=='extend':
  cat,target,cd,cost='support','ally',2,1;es=[st('regenerating',3,1),eff('heal',sup(.085)),st(buff,3,1)]
 elif code=='teamshield':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;es=[eff('shield',sup(.08)),st('guarded',2,1)]
 elif code=='shield':
  cat,target,cd='support','ally',2;es=[eff('shield',sup(.16)),st(buff,2,1)]
 elif code=='reflect':
  cat,target,cd='buff','self',2;es=[st('reflection',2,1),st('counterattack',2,1),eff('shield',sup(.045))]
 elif code=='gift':
  cat,target,ap,cd,cost='support','ally',1,2,1;es=[eff('resource',2,resource='lucidity'),st('inspired',2,1),eff('heal',sup(.036))]
 elif code=='buff':
  cat,target,cd,cost='buff','all_allies',3,2;es=[st(buff,2,1),eff('shield',sup(.045))]
 elif code=='drain':
  cat,cd='control',2;es=[h(.66),eff('drain_resource',2,resource='lucidity'),st(status,2,.58)]
 elif code=='borrow':
  cat,cd,cost='control',2,2;es=[h(.66),eff('transfer_resource',2,resource='reminiscence',direction='steal'),eff('dispel',1)]
 elif code=='mimic':
  cat,cd,cost='control',3,2;es=[h(.55),{'op':'mimic','duration':2,'power':1}]
 elif code=='shift':
  cat,target,ap,cd,cost='buff','self',2,3,2;resource='lucidity';es=[{'op':'shapeshift','duration':2,'power':1,'form':forms[(i+j)%7]['id'],'to':'self'},eff('shield',sup(.06))]
 elif code=='summon':
  cat,target,ap,cd,cost='support','self',3,4,3;resource='lucidity';es=[eff('summon',1,summon=summons[(i+j)%6]['id']),eff('shield',sup(.06))]
 elif code=='survive_buff':
  cat,target,cd,cost='support','self',3,2;es=[eff('heal',sup(.17)),eff('shield',sup(.16)),st('reality_anchor',2,1)]
 elif code=='echo':
  cat,cd,cost='direct',2,2;es=[h(.64),hit(typ2,.33*p),st('echoed',2,.66)]
 elif code=='passive':
  cat,target,ap,cd,cost='passive','self',0,0,0;es=[eff('passive_mod',sup(.035),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),eff('passive_type',sup(.06),type=typ)]
 elif code=='survive':
  cat,target,ap,cd,cost='passive','self',0,0,0;es=[eff('survive',sup(.12)),eff('passive_mod',sup(.025),stat='defense')]
 elif code=='burst':
  ap,cd,cost=3,3,3;es=[h(1.43,pierce=.14),st(status,2,.68)]
 elif code=='sanctuary':
  cat,target,ap,cd,cost='support','all_allies',3,3,3;es=[eff('shield',sup(.08)),eff('heal',sup(.07)),st('warded',2,1)]
 elif code=='ultimate':
  ap,cd,cost=4,4,4;es=[h(1.60,execute=.30,pierce=.13),st(status,2,.70)]
 elif code=='area_ultimate':
  cat,target,ap,cd,cost='area','all_enemies',4,4,4;es=[h(.83),hit(typ2,.23*p),st(status,2,.61)]
 elif code=='ultimate_heal':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;es=[eff('heal',sup(.14)),eff('cleanse',1),st('hope',2,1)]
 elif code=='ultimate_ward':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;es=[eff('shield',sup(.13)),st('reality_anchor',2,1),eff('resource',1,resource='stability')]
 else:raise ValueError(code)
 if n=='False Awakening':
  cat,target,ap,cd,cost,es='passive','self',0,0,0,[eff('survive',sup(.13)),eff('passive_mod',sup(.035),stat='defense')];mod=None
 # Give an ordinary role-safe attack in the first two ranks; AP preserved, lucid
 # abilities consume both types of resource, cannot be copied or grant loops.
 rank,lev=([(1,1)]*4+[(1,6),(1,8),(1,11),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)])[j]
 desc=n+' — '+'; '.join(effect_text(e) for e in es)
 if mod:desc+='; '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in mod.items())
 tr(n,ger or n);tr(desc,(ger or n)+' — '+('Begrenzte Traumregelinteraktion; ' if mod else '')+'; '.join(effect_text(e) for e in es))
 result={'id':'dream_'+cid+'_'+slug(n),'name':n,'description':desc,'category':cat,'target':target,'rank':rank,'level':lev,'ap':ap,'cooldown':cd,'max_level':5,'accuracy':.94 if target in ('enemy','all_enemies') else 1.,'critical':target in ('enemy','all_enemies'),'effects':es,'tags':[typ,typ2,cid],'weight':1.4 if j<4 else 1,'icon':cat,'animation':typ if target in ('enemy','all_enemies') else 'healing' if any(e['op']=='heal' for e in es) else 'summon' if any(e['op']=='summon' for e in es) else 'barrier','icon_prompt':'Centered surreal illustrative emblem for '+n+'; one motif representing '+code.replace('_',' ')+' and '+typ+', neutral gray, no text','classes':[cid]}
 if cat!='passive' and cost:result['resource_costs']={resource:cost}
 if j>=16:
  result['ability_type']='ultimate';result['cooldown']=max(cd,4);result['resource_costs']={'lucidity':max(cost,4),**({resource:1} if resource!='lucidity' else {})}
 elif cat=='passive':result['ability_type']='reaction' if any(e['op']=='survive' for e in es) else 'passive'
 else:
  result['ability_type']='active'
  if not mod and all(e['op'] in ('damage','status','heal','shield','cleanse','dispel') for e in es):result['copyable']=True
 if mod:result['encounter_effect']=mod
 skills.append(result)
for i,c in enumerate(classes):
 a=names_by_class[i];prefix=class_motifs[i]
 extra=[prefix+' Advanced '+s for s in ['Veil','Trace','Resonance','Reserve','Memory','Counterpoint','Passage','Shift','Impression','Crescendo','Finale','Beyond']]
 plan=list(opening[i])+['passive','clarity']+rolepaths[c['role']]
 # Define all six named intro techniques, then distinct advanced techniques.
 for j,(n,code) in enumerate(zip([*a,*extra],plan)):add_skill(i,j,n,code)
# Passive symbol and emotional traits add stable individual mechanics.
for i,(n,g) in enumerate(SYMBOLS):
 id='dream_symbol_affinity_'+slug(n);stat=['accuracy','evasion','status_accuracy','status_resistance','initiative','defense'][i%6]
 desc=n+' — small innate symbolic '+stat.replace('_',' ')+' bonus; fictional association.'
 skills.append({'id':id,'name':tr(n+' Affinity',g+'-Affinität'),'description':desc,'category':'passive','target':'self','rank':1,'level':1,'ap':0,'cooldown':0,'max_level':1,'accuracy':1,'critical':False,'effects':[eff('passive_mod',round(.011+i/100000,5),stat=stat)],'tags':['symbolic'],'weight':1,'icon':'passive','animation':'symbolic','ability_type':'passive','groups':{'primary_symbol':[slug(n)]},'icon_prompt':'Single centered abstract engraving of '+n+', medium gray, no text'})
 groups[2]['members'][i]['passives']=[id]
 # Secondary has modest resistance instead of redundant primary passive.
for i,(n,g,typ,stat) in enumerate(EMOTIONS):
 id='dream_emotion_affinity_'+slug(n);desc=n+' — a small fictional tactical benefit and a tradeoff.'
 stat1={'healing':'healing_power'}.get(stat,stat)
 # Stat caps are engine-defined; use status resistance for specialized healing affinity.
 if stat1=='healing_power':stat1='status_resistance'
 skills.append({'id':id,'name':tr(n+' Resonance',g+'-Resonanz'),'description':desc,'category':'passive','target':'self','rank':1,'level':1,'ap':0,'cooldown':0,'max_level':1,'accuracy':1,'critical':False,'effects':[eff('passive_mod',round(.013+i/100000,5),stat=stat1)],'tags':[typ],'weight':1,'icon':'passive','animation':typ,'ability_type':'passive','groups':{'emotion':[slug(n)]},'icon_prompt':'Single centered luminous abstract emblem of '+n+', neutral gray, no text'})
 groups[1]['members'][i]['passives']=[id]
save('content/groupings.json',groups)
# Ensure all 592 mechanical definitions are genuinely distinguishable.
assert len(skills)==592,len(skills)
save('content/abilities.json',skills)
# Dream gear slots, artifact sets, memory fragments, generated bases and real
# conditional relic data. Every entity can wear metaphysical slots; a familiar
# physical object is only allowed on a humanoid body.
assets=[
('memory_dust','Memory Dust','Erinnerungsstaub','soft powder of imagined photographic grain'),
('lucid_shards','Lucid Shards','Luzide Splitter','crystalline lavender fragments'),
('symbolic_thread','Symbolic Thread','Symbolfaden','silver spools looping impossibly'),
('dream_glass','Dream Glass','Traumglas','clear glass pane reflecting stars'),
('reverie_petals','Reverie Petals','Traumblüten','floating pale rose flower petals'),
('night_ink','Night Ink','Nachttinte','a closed ink vessel with midnight-blue swirls'),
('dream_silk','Dream Silk','Traumseide','folded iridescent silk without pattern'),
('echo_stone','Echo Stone','Echostein','smooth opalescent stone with concentric ripples'),
('silver_moonlight','Silver Moonlight','Silbernes Mondlicht','sealed silver moonbeam in an oval glass'),
('impossible_keys','Impossible Keys','Unmögliche Schlüssel','impossible interlocking decorative keys'),
('remembered_light','Remembered Light','Erinnertes Licht','tiny luminous amber glass orb'),
('threshold_fragments','Threshold Fragments','Schwellenfragmente','geometric portal-shaped fragments')]
MIDS=[a[0] for a in assets]
# Artifact lists are deliberately hand-authored original names per slot.
bases_names=[
['Clock Without Hands','Dreamwalker Compass','The Unwritten Book','Spiral of Stillness','Atlas of Nowhere','Key to No Door','Feather of Falling','A Song Without a Name'],
['A Familiar Photograph','The Last Page','An Unopened Letter','Yesterday’s Umbrella','The Empty Playground','A Broken Pocket Watch','A Forgotten Birthday','A Light in the Distance'],
['Living Door Sigil','Mirror of Elsewhere','Crescent of Wonder','The Open Eye','The Pale Hourglass','Lantern Symbol','Paper Bird Sigil','The Untied Knot'],
['Silver Key Symbol','The Echo Star','The Quiet Bell','A Floating Feather','Golden Spiral','The Woven Compass','Window to Nowhere','The Last Footstep'],
['Lantern of the Waking','The Sleeping Crown','Pocket of Yesterday','Orbiting Prism','The False Horizon','Dream in a Bottle','Time Reversed','A Path Not Taken'],
['Golden Hope','Nostalgic Pearl','Quiet Courage','Wonder’s Spark','Joyful Fragment','Anger in Amber','Curiosity Crystal','Rose of Serenity'],
['Astral Manifestation Core','Porcelain Heart','Paper Fold Core','Mirror Nucleus','Clockwork Cloud','Thought Constellation','Fractured Sphere','Echo Lantern Core'],
['Silver Reflection','Mirror of Regret','Yesterday’s Reflection','The Hidden Reflection','Folded Glass','Moonless Mirror','Stillwater Disc','A Second Self'],
['Vessel of Twilight','A Glass of Morning','The Moon in a Cup','A Dream Jar','The Indigo Casket','An Untravelled Vessel','Violet Reliquary','Lantern Vessel'],
['The Childhood Coat','Porcelain Mask','Woolen Scarf','The Stranger’s Hat','The Favorite Book','The Familiar Ring','An Ordinary Umbrella','The Last Ticket']]
# Reserve named boss, raid, tower and bounty sets.
dungeon=['endless_staircase','empty_hotel','destinationless_train','mirror_rooms','forgotten_names_forest','silent_playground','unwritten_books','false_awakening_house']
boss=['faceless_king','last_nightmare','nameless_architect','forgotten_reflection','sleeper_beneath_sea','infinite_childlike_shadow','dream_that_dreams','unfinished_ending']
boss_ids=['dungeon_'+s for s in dungeon]+['boss_'+s for s in boss]
raid_ids=['raid_'+s for s in boss]
all_sets=copy.deepcopy(sets)
for k in GIDS:all_sets['circle_'+k].pop('groups',None);all_sets['circle_'+k]['requirements']={'group:affiliation':[k]}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 all_sets['dream_set_'+id]={'name':n+' Concord','theme':'Imagined dream artifacts of '+n.lower(),'bonuses':{'2':{['hp','attack','defense','initiative'][i%4]:2},'4':{'status_accuracy':.007,'status_resistance':.006}},'boss_only':False}
for i,id in enumerate(boss_ids+raid_ids+['endless_descent','dream_bounty']):
 all_sets[id+'_set']={'name':title(id.replace('boss_','').replace('dungeon_','').replace('raid_',''))+' Relics','theme':'Original surreal fragments inspired by '+title(id),'bonuses':{'2':{'defense':1.5},'3':{'accuracy':.007},'4':{'attack':2.1,'status_resistance':.007}},'boss_only':True}
gear=orig('content/gear_rules.json')
gear.update(slots=SLOTS,slot_labels={id:tr(n,g) for id,n,g in SLOT_NAMES},sets=all_sets,bases={},affixes={},prefix=['Fading','Vivid','Remarkable','Lucid','Legendary','Mythic'],boss_sets={id:id+'_set' for id in boss_ids},raid_sets={id:id+'_set' for id in raid_ids},tower_set='endless_descent_set',bounty_set='dream_bounty_set',material_definitions=[],slot_metadata={},categories={},slot_requirements={},slot_exclusions={},workshop_materials={'components':'memory_dust','alloy':'lucid_shards','cores':'threshold_fragments'},workshop_extra={'salvage':{'symbolic_thread':1},'upgrade':{'echo_stone':1},'reroll':{'dream_glass':1}})
for id,n,g,vis in assets:gear['material_definitions'].append(dict(id=id,name=tr(n,g),description=n+': fictional resource recovered from dream encounters.',icon_prompt=f'Single centered surreal original icon of {vis}; medium gray background, full margins, no text'))
equipment=[]
for i,(id,n,g) in enumerate(SLOT_NAMES):
 stat=['attack','defense','accuracy','status_accuracy','initiative','status_resistance','hp','evasion','resistance','crit'][i]
 gear['slot_metadata'][id]={'type':id,'optional':True}
 allowed_sids=[sid for sid,n,g,body,*_ in S if body=='humanoid'] if id=='familiar_object' else SIDS
 gear['categories'][id]={'id':id,'name':n,'description':'Original fictional dream artifacts suited to '+n.lower()+'.','slots':[id],'icon':'package','icon_prompt':'One centered '+n.lower()+' object with impossible geometry and cinematic dream illumination, neutral gray, no text','prompt':'One centered original isolated '+n.lower()+' artifact, clear silhouette, medium gray, no text','sets':[k for k in all_sets if not k.startswith('lineage_') or k[8:] in allowed_sids],**({'requirements':{'factions':allowed_sids}} if id=='familiar_object' else {})}
 gear['affixes'][id]=[[stat],list(dict.fromkeys([stat,'attack','accuracy','hp','defense','initiative','status_resistance','crit','evasion']))]
 bl=[]
 for j,b in enumerate(bases_names[i]):
  bid=slug(b);vis=f'One unmistakable {b.lower()} as an isolated original surreal artifact with translucent dreamlight and an impossible small detail'
  row=dict(id=bid,name=b,category=id,visual=vis)
  if j==6:row.update(requirements={'classes':[CIDS[(i+j)%30],CIDS[(i+j+7)%30]]},binding_chance=.35)
  bl.append(row)
  catalog=dict(id='catalog_'+id+'_'+bid,name=b,slot=id,category=id,bonuses={stat:2.1 if stat in ('hp','attack','defense','initiative') else .007},cost=16+j*4,rank=min(6,1+j))
  if id=='familiar_object':catalog['requirements']={'factions':allowed_sids}
  equipment.append(catalog)
 gear['bases'][id]=bl
save('content/gear_rules.json',gear);save('content/equipment.json',equipment)
fd['sets']={k:v for k,v in all_sets.items() if k.startswith('lineage_')};save('content/factions.json',fd)
# Crafting and augmentation in the existing generic system. New materials and
# resources remain compatible with the standard economy.
craft=orig('content/crafting.json')
craft.update(stations={},categories={},recipes={},components={},enchantments={},combat_materials=[])
def art(n):return 'Single centered original surreal game emblem of '+n+', pale silver and violet, neutral medium gray, no text'
for id,n,g in [('reality_workshop','Reality Workshop','Realitätswerkstatt'),('memory_archive','Memory Archive','Erinnerungsarchiv'),('symbol_forge','Symbol Workshop','Symbolwerkstatt')]:
 craft['stations'][id]={'id':id,'name':tr(n,g),'description':'A fictional place for forming bounded dream artifacts.','icon_prompt':art(n),'background_prompt':'Impossible workshop: soft moonlit floating shelves, contained dream fragments and open luminous windows, panoramic surrealism, no text.'}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 craft['categories'][id]={'id':id,'name':n+' Formation','description':'Form new '+n.lower()+' items using remembered materials.','icon_prompt':art(n)}
 for j in range(3):
  rid='dream_recipe_'+id+'_'+str(j);name=['Fading','Lucid','Vivid'][j]+' '+n+' Formation'
  craft['recipes'][rid]={'id':rid,'name':name,'description':'Create one fictional artifact from compatible dream objects.','icon_prompt':art(name),'station':['reality_workshop','memory_archive','symbol_forge'][i%3],'category':id,'cost':{'training':8+j*9,'promotion':j*5,'materials':{MIDS[(i+j)%12]:3+j,MIDS[(i+j+2)%12]:2}},'duration':j*20,'unlocks':{'min_level':1+j*20},'result':{'kind':'gear','base_ids':[id+':'+x['id'] for x in gear['bases'][id][:6]],'rarity_weights':{str(j+1):4,str(j+2):2},'level':1+j*18,'amount':1}}
for i,(id,n,g,vis) in enumerate(assets):
 if i<9:
  craft['components'][id]={'id':id,'name':n,'description':'An optional bounded augmentation.','icon_prompt':art(n),'type':['focus','balance','reserve'][i%3],'material_id':id,'rarity':2+i%4,'bonuses':{['accuracy','evasion','status_accuracy','status_resistance','defense','attack'][i%6]: .006 if i%6<4 else 1.5}}
for i,(id,n,stat) in enumerate([('lucid_light','Lucid Light','accuracy'),('memory_echo','Memory Echo','status_resistance'),('quiet_gravity','Quiet Gravity','evasion'),('gentle_reverie','Gentle Reverie','healing_power'),('mirror_focus','Mirror Focus','status_accuracy'),('silver_path','Silver Path','initiative')]):
 craft['enchantments'][id]={'id':id,'name':n,'description':'A bounded magical game enhancement.','icon_prompt':art(n),'rarity':3,'max_level':2,'bonuses':{stat:1.0 if stat=='initiative' else .007},'cost':{'training':8,'promotion':0,'materials':{'echo_stone':2,'memory_dust':1}},'remove_cost':{'training':2,'promotion':0,'materials':{}},'removable':True,'remove_refund':0}
for tid,defn in craft['socket_types'].items():
 defn.update(name=title(tid)+' Symbol Socket',description='A bounded fictional augmentation receptacle.',icon_prompt=art(tid+' symbol socket'))
for i in [1,3,5]:craft['combat_materials'].append({'min_rank':i,'rolls':2+i//2,'chance':.92,'amount':[1,i//2+2],'weights':{id:4 if j<4 else 2 if j<8 else 1 for j,id in enumerate(MIDS)}})
save('content/crafting.json',craft)
market=orig('content/market.json');market['supplies'].update(name='Dream Reserve',description='Fictional materials recovered from a quiet dream.',materials={'memory_dust':5,'lucid_shards':4,'symbolic_thread':3,'reverie_petals':2,'night_ink':2});save('content/market.json',market)
progression=orig('content/progression.json');progression['tier_names']=['New Dreamer','Wanderer','Companion','Lucid Voyager','Dream Architect','Beyond Waking']
for entry,n in zip(progression['token_definitions'],['Standard Manifestation','Uncommon Manifestation','Rare Manifestation','Epic Manifestation','Legendary Manifestation','Mythic Manifestation']):entry['name']=n
save('content/progression.json',progression)
# Existing regional conditional relic implementation. Signed effects include a
# tactical tradeoff, and dream phase changes adjust a finite resource.
curses={}
for i,(n,good,bad,phase) in enumerate([
('Clock Without Hands','initiative','defense','deep_dream'),('Mirror of Elsewhere','status_accuracy','evasion','fractured_dream'),
('Lantern of the Waking','defense','attack','lucid_layer'),('The Unwritten Book','status_accuracy','accuracy','surface_dream'),
('Key to No Door','evasion','status_resistance','threshold'),('Pocket of Yesterday','accuracy','initiative','deep_dream'),
('The Sleeping Crown','attack','status_resistance','nightmare_layer'),('Feather of Falling','evasion','defense','fractured_dream')]):
 curses[slug(n)]={'name':n,'description':n+' — conditional fictional combat advantage and a bounded cost.','modifiers':{good:.025,bad:-.018},'phase_modifiers':{phase:{good:.045}},'phase_regen':{phase:{'lucidity':1 if i%2==0 else -1}}}
standing=[{'id':'memory','name':'Remembered Paths','description':'Aid the preservation of fragments and shared dreams.'},{'id':'lucid','name':'Lucid Paths','description':'Help maintain consensual control and stability.'},{'id':'unwritten','name':'Open Paths','description':'Protect alternatives and free imagined identities.'}]
regions=[]
for i,(rid,n,g) in enumerate(REGIONS):regions.append({'id':rid,'name':n,'description':'An authored surreal dream region and its connected paths.','scene':rid,'scenes':[rid],'axis':standing[i%3]['id'],'offer_threshold':0,'affiliation':GIDS[i%12]})
bindings=[]
for i,(id,n,g,vis) in enumerate([('memory_lantern','Memory Lantern','Erinnerungslaterne','a pale warm lantern-shaped light at the heart'),('mirror_anchor','Mirror Anchor','Spiegelanker','a hovering silver facet near the silhouette'),('floating_key','Floating Key','Schwebender Schlüssel','a geometrical lucid key symbol by the figure')]):
 bindings.append({'id':id,'name':tr(n,g),'description':'A voluntary dream artifact bond with an explicit bounded tradeoff.','min_rank':1,'min_level':2,'costs':[8,18,35],'modifiers':{'defense':.04+i*.005,'initiative':-.025},'phase_modifiers':{'lucid_layer':{'status_resistance':.035}},'phase_regen':{'nightmare_layer':{'lucidity':-1}},'passive':{'op':'opening_shield','power':.065},'visual':vis})
events=[{'id':'dream_event_'+r['id'],'name':r['name']+' Echo','description':'Resolve the local disturbance and help the inhabitants of this dream.','region':r['id'],'axis':r['axis'],'required':0,'wins':1+i%3,'standing':5+i%3,'reward':18+i} for i,r in enumerate(regions)]
save('content/frontier_systems.json',{'enabled':True,'bindings':bindings,'standing':standing,'regions':regions,'events':events,'curses':curses,'discovery_group':'affiliation'})
# Four mastery branches per class and twelve thematic specializations.
def talent_effect(stat,amount):
 return {'stat':stat,'label':title(stat),'mode':'relative' if stat in ('hp','attack','defense','initiative','healing_power','shield_power') else 'add','amount':amount}
trees=[]
for i,(cid,c) in enumerate(zip(CIDS,classes)):
 tid='dream_tree_'+cid;n=c['name']+' Specialization';root=tid+'_root'
 nodes=[dict(id=root,name=c['name']+' Foundation',description='Unlock the four bounded paths.',position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt=art(n))]
 stats=['status_accuracy','defense','status_resistance','initiative']
 for j,path in enumerate([class_motifs[i]+' Mastery','Memory Preservation','Reality Stabilization','Lucid Control']):
  pid=tid+'_path'+str(j);x=110+j*245;stat=stats[j]
  nodes.append(dict(id=pid,name=path,description='A bounded dream specialization.',position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root,'ranks':1}],effects=[talent_effect(stat,.015)],icon_prompt=art(path)))
  extra=talent_effect('resource_regen:lucidity',1) if j==3 else talent_effect('damage_resistance:'+C[i][4].split()[0],.025) if j==2 else talent_effect('opening_shield',.035) if j==1 else talent_effect('damage_bonus:'+C[i][4].split()[0],.035)
  nodes.append(dict(id=pid+'_mastery',name=path+' Mastery',description='Choose one advanced specialization.',position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.023),extra],exclusive_group=tid+'_exclusive',icon_prompt=art(path)))
 trees.append(dict(id=tid,name=n,description='Choose one of four advanced paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=art(n),background_prompt='Dark midnight paper, pale violet star map, faint luminous corners, no text'))
for i,(n,stat,resource) in enumerate([('Lucid Control','status_accuracy','lucidity'),('Nightmare Mastery','attack','focus'),('Reality Stabilization','defense','stability'),('Memory Preservation','status_resistance','reminiscence'),('Emotional Resonance','healing_power','lucidity'),('Dream Shaping','initiative','lucidity'),('Symbolic Affinity','accuracy','focus'),('Astral Manifestation','evasion','lucidity'),('Reflection Mastery','defense','stability'),('Temporal Perception','initiative','focus'),('Imaginary Companionship','healing_power','reminiscence'),('Threshold Navigation','status_resistance','stability')]):
 tid='dream_special_'+slug(n);root=tid+'_root'
 nodes=[dict(id=root,name=n+' Foundation',description='A small optional dream specialization.',position={'x':320,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect(stat,.009)],icon_prompt=art(n)),
 dict(id=tid+'_clarity',name=n+' Clarity',description='Advanced bounded pool development.',position={'x':320,'y':240},cap=1,cost=2,level=20,rank=2,requires=[{'id':root,'ranks':2}],effects=[talent_effect('resource_max:'+resource,1)],icon_prompt=art(n))]
 trees.append(dict(id=tid,name=n,description='A universal dream discipline.',classes=[],groups=[],cap=3,nodes=nodes,icon_prompt=art(n),background_prompt='Subtle diffuse midnight and silver dream texture, no text'))
save('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':trees})
traits=[]
for i,(n,g,kind,mods) in enumerate([
('Lucid Curiosity','Luzide Neugier','positive',{'status_accuracy':.022,'xp':.015}),('Quiet Wonder','Stilles Staunen','positive',{'initiative':.02,'status_resistance':.016}),('Familiar Comfort','Vertrauter Trost','positive',{'team_support':.024,'status_resistance':.02}),('Restless Dreaming','Rastloses Träumen','mixed',{'initiative':.027,'accuracy':-.015}),('Uncertain Resolve','Unsicherer Wille','mixed',{'evasion':.025,'status_resistance':-.012}),('Memory Collector','Erinnerungssammler','positive',{'expedition_reward':.022,'accuracy':.014}),('Patient Observer','Geduldiger Beobachter','positive',{'status_accuracy':.025,'defense':.012}),('Dream Companion','Traumgefährte','positive',{'team_support':.025,'defense':.015}),('Gentle Melancholy','Sanfte Melancholie','mixed',{'defense':.026,'initiative':-.015}),('Unwritten Courage','Ungeschriebener Mut','positive',{'attack':.025,'resistance:dream':.022}),('Curved Perspective','Verbogene Perspektive','mixed',{'accuracy':.023,'evasion':-.01}),('Unbounded Imagination','Grenzenlose Fantasie','positive',{'status_accuracy':.025,'expedition_reward':.02})]):
 desc=n+' — a fictional character personality characteristic.'
 traits.append(dict(id='dream_trait_'+slug(n),name=tr(n,g),name_de=g,description=desc,description_de=g+' — fiktionales Charaktermerkmal.',kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=[],groups={},effects=mods))
save('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
ach=[]
for i,(metric,target,n) in enumerate([('compendium_taxa',1,'First Dream Record'),('compendium_taxa',4,'Four Existence Forms'),('compendium_taxa',8,'Half the Dream'),('compendium_taxa',12,'Many Realities'),('compendium_taxa',16,'Every Existence Form'),('compendium_variants',10,'Ten Manifestations'),('compendium_variants',25,'Dream Archive'),('compendium_variants',50,'Deep Collection'),('compendium_variants',75,'Unwritten Bestiary'),('compendium_variants',112,'Complete Manifestations'),('compendium_groups',4,'Four Dream Lineages'),('compendium_groups',12,'Dream Journal Complete')]):
 ach.append({'id':'compendium_dream_'+str(i),'name':n,'metric':metric,'target':target,'label':'Dream records','category':'Dream Journal','reward':{'training':20+i*10,'promotion':10+i*5,'tokens':{'standard':1+i//6},'materials':{},'gear_specs':[],'farm_marks':2}})
save('content/compendium.json',{'enabled':True,'name':tr('Dream Journal','Traumtagebuch'),'description':'Record original fictional dream entities and varieties.','achievements':ach})
# Theme: intentional surreal composition, predictable and accessible interface.
theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='themed',background='#141426',text='#eeeaf8',accent='#c3a7e9',secondary='#8fc9d0',panel='#222139',border='#514967',sidebar='#19172a',header='#26203b',buttonStart='#bea3e3',buttonEnd='#9278b7',buttonText='#181123',muted='#c5bdd7',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',rarityColors=['#bac0c7','#94c4ab','#87b7e0','#c2a8eb','#ecc981','#e39bb8'],vfxPalette={k:[motion,col] for k,motion,col in [('physical','slash','#c4c6de'),('dream','arcane','#bba6e8'),('nightmare','shadow','#9a82cf'),('memory','rays','#d2ba92'),('reflection','sparks','#c4e0ea'),('emotion','vortex','#e0a7c7'),('astral','rays','#d6e5f2'),('shadow','shadow','#8276ac'),('paradox','vortex','#a4a8e8'),('symbolic','arcane','#b8d5be'),('healing','heal','#a9d8c6'),('barrier','guard','#9db8d3'),('summon','portal','#b8a5da')]})
arttheme=OUT/'.art-theme.json'
if arttheme.exists():theme.update(json.loads(arttheme.read_text()))
terms=[('WORLD','THE DREAMING','THE DREAMING','LE RÊVE','EL SUEÑO','IL SOGNO'),('Headquarters','The Sanctuary','Das Refugium','Le Sanctuaire','El Santuario','Il Santuario'),('Recruit','Manifestation','Manifestation','Manifestation','Manifestación','Manifestazione'),('Recruitment','Manifestation','Manifestation','Manifestation','Manifestación','Manifestazione'),('Roster','Dream Collection','Traumsammlung','Collection onirique','Colección onírica','Collezione onirica'),('Campaign','Beyond the Waking World','Jenseits der Wachwelt','Au-delà du monde éveillé','Más allá de la vigilia','Oltre il mondo della veglia'),('Arena','The Lucid Arena','Die luzide Arena','Arène lucide','Arena lúcida','Arena lucida'),('Factions','Dream Circles','Traumkreise','Cercles du rêve','Círculos del sueño','Cerchi del sogno'),('Faction','Existence Form','Existenzform','Forme d’existence','Forma de existencia','Forma di esistenza'),('Workshop','Reality Workshop','Realitätswerkstatt','Atelier de réalité','Taller de realidad','Officina della realtà'),('Crafting','Dream Formation','Traumformung','Formation onirique','Formación onírica','Formazione onirica'),('Inventory','Dream Artifacts','Traumartefakte','Artefacts du rêve','Artefactos del sueño','Artefatti del sogno'),('Training','Lucid Development','Luzide Entwicklung','Développement lucide','Desarrollo lúcido','Sviluppo lucido'),('Dungeons','Lost Dreams','Verlorene Träume','Rêves perdus','Sueños perdidos','Sogni perduti'),('Raids','Collective Nightmares','Kollektive Albträume','Cauchemars collectifs','Pesadillas colectivas','Incubi collettivi'),('Tower','The Endless Descent','Der endlose Abstieg','La descente sans fin','El descenso infinito','La discesa infinita'),('Endgame Tower','The Endless Descent','Der endlose Abstieg','La descente sans fin','El descenso infinito','La discesa infinita'),('Expeditions','Dream Journeys','Traumreisen','Voyages oniriques','Viajes oníricos','Viaggi onirici'),('Relationships','Shared Memories','Gemeinsame Erinnerungen','Souvenirs partagés','Recuerdos compartidos','Ricordi condivisi'),('Collection','Artifact Collection','Artefaktsammlung','Collection d’artefacts','Colección de artefactos','Collezione di artefatti'),('Achievements','Lasting Impressions','Bleibende Eindrücke','Impressions durables','Impresiones duraderas','Impressioni durature'),('Mastery','Lucid Mastery','Luzide Meisterschaft','Maîtrise lucide','Maestría lúcida','Maestria lucida'),('Species','Existence Form','Existenzform','Forme d’existence','Forma de existencia','Forma di esistenza'),('Subspecies','Manifestation Variant','Manifestationsvariante','Variante de manifestation','Variante de manifestación','Variante di manifestazione'),('Dream Composer','Dream Composer','Traumkomponist','Compositeur de rêves','Compositor de sueños','Compositore di sogni')]
terminology={lang:{row[0]:row[i] for row in terms} for lang,i in [('en',1),('de',2),('fr',3),('es',4),('it',5)]}
for k,n,g,f,s,ii in terms:tr(n,g,f,s,ii)
save('config/theme.json',{'theme':theme,'terminology':terminology})
# Manifest declares only installed optional content systems.
manifest=orig('manifest.json');manifest.update(id='the-dreaming',name='The Dreaming',version='1.0.0',engine_versions=['1.11.x'],description='An original surreal RPG of dreams, memories, and impossible landscapes.',long_description='16 original existence forms and 112 variations, 30 classes, 592 abilities, 12 circles, lucid resources, finite dream rules and recurring dreams. All dream psychology is fictional gameplay.',genre='Surrealism / Dreams / Psychological Fantasy')
manifest['content'].update(anatomy='content/anatomy.json',dream_identity='content/dream_identity.json',scenario_paths='content/scenario_paths.json',encounter_layers='content/encounter_layers.json')
manifest['mechanics']=list(dict.fromkeys([x for x in manifest['mechanics'] if x!='expedition_vehicles']+['anatomy','dream_identity','scenario_paths','encounter_layers']))
save('manifest.json',manifest)
# Preserve other authors’ locale records if the generator is rerun. Actual
# proper nouns are kept as authored; the core supports explicit translated labels.
locs={'de':de,'fr':fr,'es':es,'it':it}
worldloc=OUT/'.world-locales.json'
for lang,d in locs.items():
 p=OUT/'locales'/f'{lang}.json';existing=json.loads(p.read_text()) if p.exists() else {}
 existing.update(d)
 if worldloc.exists():existing.update(json.loads(worldloc.read_text()).get(lang,{}))
 save('locales/'+lang+'.json',existing)
english={k:k for d in locs.values() for k in d};p=OUT/'locales/en.json'
if p.exists():english={**json.loads(p.read_text()),**english}
if worldloc.exists():english.update(json.loads(worldloc.read_text()).get('en',{}))
save('locales/en.json',english)
save('README.md',{}) if False else None
(OUT/'README.md').write_text('# The Dreaming · 1.0.0\n\nOriginal fictional dream RPG for Worldbound v1.11.x. All dream symbols, resources, emotions, and events are invented game mechanics, not psychological interpretation. Art generation is optional and may use Compact or Detailed shared pools.\n\n112 authored subtype identities (224 visual manifestations), 30 classes, 592 abilities, 12 dream circles, 16 regions, 40 symbols, 12 emotions and 42 talent trees.\n')
print(f'The Dreaming: {len(profiles)} forms of existence, {sum(len(x["subtypes"]) for x in profiles.values())} variants, {len(skills)} abilities, {len(trees)} talents, {len(equipment)} artifacts.')

if __name__=='__main__':
 import runpy
 runpy.run_path(str(ROOT/'scripts/localize_dream_core.py'))
