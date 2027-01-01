"""Worldbound 1.4 portrait art direction for the original five worlds.

This authoring helper edits declarative content only. Existing identity keys,
recruitment weights, class restrictions, and other gameplay fields are preserved.
Visual profiles describe positive, readable anatomy and suppress incompatible
legacy appearance details when portraits are rebuilt. No stored images are changed.
"""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]/'modules'
def load(m,rel): return json.loads((ROOT/m/rel).read_text())
def save(m,rel,obj): (ROOT/m/rel).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def V(anatomy='',composition='',details='',omit=(),clothing='',accessories='',environment='',lighting='',nonhumanoid=False,genderless=False,allow=()):
    pairs={'anatomy':anatomy,'composition':composition,'details':details,'omit_traits':list(omit),'clothing':clothing,'accessories':accessories,'environment':environment,'lighting':lighting,'nonhumanoid':nonhumanoid,'genderless':genderless,'allow_traits':list(allow)}
    return {k:v for k,v in pairs.items() if v}
def weighted(*vals):return [{'value':v,'weight':1} for v in vals]
def patch_appearance(profile,**choices):
    profile.setdefault('appearance',{}).update({k:weighted(*v) for k,v in choices.items()})
def forms(profile,visuals):
    existing={f['value'] for s in profile['subtypes'] for f in s['forms']}
    assert set(visuals)==existing,(profile['name'],existing^set(visuals))
    profile['form_visuals']=visuals
def subtypes(p,visuals):
    assert set(visuals)=={s['id'] for s in p['subtypes']},p['name']
    for row in p['subtypes']: row['visual']=visuals[row['id']]
def sub(p,id):return next(s for s in p['subtypes'] if s['id']==id)

def override_form(p,form,**choices):
    p.setdefault('form_overrides',{}).setdefault(form,{}).update({k:weighted(*v) for k,v in choices.items()})

HUMAN='Centered head-and-shoulders portrait showing the complete head and shoulders, with a little breathing space.'
WIDE='Centered upper-body portrait, zoomed out just enough to include the whole head, shoulders and unmistakable anatomical silhouette.'
TORSO='Centered portrait from the head to the waist, leaving space around the whole body contour and anatomical features.'
WING='Centered waist-up portrait with both wing roots and the side silhouette of the wings visible; frame all of the head and wing tips if space permits.'
SPECTRE='Centered spectral upper-body portrait, torso and partially dissolved lower body in view; the background is visible through the translucent figure.'
FULL='Centered full-body portrait with the complete figure in view, uncluttered silhouette and sufficiently large facial focal point for a small square image.'
HAIR=('hair_color','hair_texture','hair_length','hairstyle','facial_hair','eyebrows')
FLESH=('skin','face','eye_shape','freckles','scar','tattoo','piercing')
GENERIC_HUMAN=('body_build',*HAIR,*FLESH,'ears','headwear')
# Values below are anatomy-specific, not a style prescription. Use one primary
# motif with distinct silhouette at 256 px and leave actual rendering to Art Direction.

def horror():
    m='modern-horror';p=load(m,'content/species.json');a=load(m,'content/appearance.json')
    for field in ('ears','fur','body_material','scales','elemental_aura','armor_style','headwear'):
        a.setdefault(field,weighted('none'))
    # Hunters are humans, not supernatural creatures; their role is signalled by props.
    v=p['hunters'];v['visual']=V('Ordinary adult human anatomy, natural human face and skin.',HUMAN,
        clothing='Functional weatherproof modern clothing; visible practical occult-investigator protective gear appropriate to the class.',
        accessories='Personal ward amulet, protective charm or small symbolic ritual object; keep the face readable.',environment='Rain-dark Vesperbridge alley or abandoned municipal building.',lighting='Soft cool streetlight and warm lantern rim light.')
    subtypes(v,{'vigilant':V(details='Attentive eyes and weathered investigative fieldwear.',accessories='Small protective pendant or marked field journal.'),
        'sealkeeper':V(details='Quiet, focused presence and ash seal markings on protective gloves.',accessories='Visible silver ward medallion.'),
        'wanderer':V(details='Travel-worn fabric, practical layered clothing and distinctive individual features.',accessories='Personal travel charm.')})
    forms(v,{'human':V(details='Natural adult human figure; occult details reside in clothing and carried objects, not altered anatomy.')})

    v=p['vampires'];v['visual']=V('Vampire with unnaturally cool pallor, visible elongated upper vampire fangs and otherworldly predatory eyes in a distinct face.',HUMAN,
        details='Predatory cheekbones, cold skin undertone and a glimpse of fang points even with a restrained expression.',
        clothing='Fitted midnight clothing in a variety of modern formal or nocturnal combat styles.',environment='Shadowed nocturnal city, dim gothic windows or rain-dark stone.',lighting='Silvery nocturnal edge lighting revealing the eyes and fangs.')
    subtypes(v,{'courtborn':V(details='Elegant vampiric countenance, delicate but unmistakable sharp upper fangs and red or silver reflective eyes.',accessories='Antique silver clasp or ruby-toned court jewelry.'),
        'feral':V(details='Bestial cheek and brow structure, pronounced muscular jaw, visibly long canine teeth, dark veins on cool desaturated skin.',omit=('freckles','face'),nonhumanoid=True),
        'dayveil':V(details='Seemingly composed courtier with visibly pale cool undertone, unnatural irises and tiny fang tips; the disguise remains imperfect rather than an ordinary human.')})
    forms(v,{'elegant humanoid':V(details='Elegant humanlike vampire face with small elongated visible upper fangs and aristocratic poise.'),
        'near-human with exposed fangs':V(details='Parted lips show long pointed vampire fangs; luminous ruby or silver irises.'),
        'monstrous humanoid':V('Monstrous vampire with deformed predatory facial planes, protruding cheek bones, pointed ears, elongated fangs, dark subcutaneous veins and crimson glowing eyes.',WIDE,omit=('face','freckles','eye_shape'),nonhumanoid=True),
        'predatory nocturnal form':V('Bestial nocturnal vampire, extended angular jaw, visible pointed ear silhouette, prominent pointed fangs and luminous eyes.',WIDE,omit=('face','freckles','eye_shape'),nonhumanoid=True),
        'near-human':V(details='Disguised vampire with subtle yet unmistakable tiny exposed upper fang tips, uncanny reflective irises and bloodless skin.',omit=('fangs',))})
    patch_appearance(v,skin=('cool chalk-pale complexion','natural complexion with visibly cold desaturated undertone','deep brown skin with an unnatural cool pallor','marble-grey pale complexion with faint dark veins'),eye_color=('deep ruby reflective irises','cold silver luminous eyes','pale amber reflective irises'),fangs=('visible elongated vampire fangs',))
    patch_appearance(sub(v,'courtborn'),fangs=('delicate visible upper fangs','subtle sharp upper canines'))
    patch_appearance(sub(v,'dayveil'),fangs=('tiny fang tips visible at parted lips',),skin=('cool desaturated complexion','pale marble-like complexion'),eye_color=('silver reflective irises','faint ruby-glowing irises'))
    v['portrait_pool_forms']=True

    v=p['undead'];v['visual']=V('Reanimated undead being with unmistakably lifeless anatomy rather than a living complexion: cool desaturated body surface, sunken or hollow facial structures and unnatural dead eyes.',WIDE,
        clothing='Age-worn, weathered fabric and grave-associated layered garments, adjusted to the class.',environment='Ancient cemetery, catacomb entrance or misted abandoned hall.',lighting='Cold moonlight with a soft grave-lantern edge light.',omit=('freckles',))
    subtypes(v,{'zombie':V('Zombie with flaking dry skin, desaturated green-grey pallor, deep-set sunken cheeks and milky dead eyes; visibly reanimated corpse.',WIDE,details='Threadbare damaged old garment, slack muscles and uneven posture; decay is non-graphic.',omit=('face','eye_shape')),
        'ghoul':V('Ghoul with a skeletal gaunt build, unnaturally long fingers and forearms, elongated angular jaw, uneven pointed teeth and ashen grey leathery skin.',TORSO,details='Scavenger anatomy, hollow sockets and a predatory hunched silhouette; show one long-fingered clawed hand.',omit=('body_build','face','eye_shape'),nonhumanoid=True),
        'returner':V(details='Partly restored undead face, subtle wax-like texture, pale lifeless eyes and fine cracks near the temple; recognizably dead despite preserved features.'),
        'remembered':V(details='Sentient undead face with visible pale burial sigils and an uncanny white gaze; weathered grey skin and grave ritual ornament.')})
    forms(v,{'reanimated humanoid':V(details='Dried cracked facial skin and pale dead pupils are conspicuous; no active blood or gore.'),
        'gaunt humanoid':V(details='Long fingers and pronounced protruding cheekbones remain visible in the portrait.'),
        'grave-adapted creature':V('Grave ghoul with an elongated hunched silhouette, disproportionate arms and oversized hands, pointed crooked teeth and a narrow predatory skull.',TORSO,omit=('body_build','face','eye_shape','hair_length','hairstyle'),nonhumanoid=True),
        'restored humanlike form':V(details='Restored but uncanny waxlike face and visibly milky grey eyes; burial marks at the temples.'),
        'intelligent undead humanoid':V(details='Cold grey reanimated flesh and luminous dead eyes, distinct deliberate expression.')})
    patch_appearance(v,skin=('grey-green lifeless skin','chalk-white dry skin','desaturated ash-grey skin'),eye_color=('milky dead white eyes','clouded silver eyes','dull blue-white glow'),clothes=('worn threadbare coat','weathered funerary fabric','tattered class-appropriate layers'))
    patch_appearance(sub(v,'zombie'),skin=('dry green-grey decayed skin','flaking ashen lifeless skin'),face=('sunken decayed facial planes','weathered hollow cheeks with dry cracked texture'),eye_color=('cloudy milky-white eyes','lifeless dim grey eyes'))
    patch_appearance(sub(v,'ghoul'),face=('elongated predatory gaunt skull','sharp protruding cheekbones and jutting jaw'),eye_color=('dim yellow-white dead eyes','hollow grey-white eyes'),fangs=('uneven pointed ghoul teeth',))
    patch_appearance(sub(v,'returner'),skin=('cold waxlike pale skin with fine surface cracks','desaturated preserved grey flesh'),eye_color=('milky silver-grey eyes','unnatural pale glow'))
    v['portrait_pool_subtypes']=True

    v=p['werewolves'];v['visual']=V('Werewolf whose visible anatomy follows the selected lunar transformation exactly; retain a distinctly lupine gaze in every form.',WIDE,
        clothing='Travel-worn modern fieldwear adapted to the transformed anatomy; keep fur and the face unobstructed.',environment='Moonlit woodland or abandoned suburb beneath the silver moon.',lighting='Silver-blue moonlight with a warm edge accent.')
    subtypes(v,{'moonbound':V(details='Lunar reflective eyes and a clear moon-facing expression.'),
        'silverfang':V(details='Pale silver or charcoal wolf-fur highlights and especially pronounced ivory canine teeth.'),
        'duskkin':V(details='Dark amber or warm-grey lunar pupils and quiet twilight coloring.')})
    wolf_omit=('face','eye_shape','eyebrows','freckles','tattoo','piercing','facial_hair','hair_length','hair_texture','hairstyle','hair_color')
    forms(v,{'human disguise':V('Adult werewolf in human disguise with mostly human anatomy; distinctly luminous amber wolf eyes and subtly enlarged canine teeth glimpsed at parted lips.',HUMAN,details='Pupils reflect the moon; no full lupine muzzle or fur in this concealed form.',omit=('fangs',)),
        'hybrid lupine form':V('Visibly furry werewolf hybrid with pointed wolf ears high on the skull, pronounced canine muzzle and nose, elongated fangs, yellow luminous wolf eyes, fur spreading across the face, neck and muscular body.',TORSO,details='Visible wolf jaw and coarse cheek fur; one clawed hand makes the transformation unmistakable.',omit=wolf_omit,nonhumanoid=True),
        'fully transformed wolf-like humanoid':V('Entire head is a true wolf head with long protruding canine muzzle, black wet nose, upright wolf ears and sharp fangs; dense wolf fur covers the bipedal bestial body; digitigrade stance and clawed hands.',TORSO,details='Thick natural lupine mane around the throat merges into shoulder fur.',omit=wolf_omit,nonhumanoid=True)})
    override_form(v,'human disguise',eye_color=('luminous amber wolf eyes','moon-reflective pale grey eyes'),fangs=('subtly enlarged canine teeth',))
    override_form(v,'hybrid lupine form',skin=('thick grey and charcoal fur patches','russet and cream facial fur','silver-grey facial fur'),ears=('upright wolf ears',),fur=('coarse speckled wolf fur','dense grey and black wolf coat','russet wolf fur'),facial_hair=('none',),hair_color=('none',),hairstyle=('none',),hair_texture=('none',),hair_length=('none',))
    override_form(v,'fully transformed wolf-like humanoid',ears=('upright lupine ears',),fur=('thick charcoal wolf fur','dense silver-grey wolf fur','deep umber wolf fur'),hair_color=('none',),hair_texture=('none',),hair_length=('none',))
    v['portrait_pool_forms']=True

    v=p['demons'];v['visual']=V('Demonic otherworldly being with clearly inhuman luminous or unnaturally patterned eyes, infernal facial structure and visible supernatural traces.',WIDE,
        details='Unnatural eye glow and supernatural surface patterns remain visible even when the manifestation is subdued.',clothing='Varied nocturnal ritual or combat garments tailored around horns and any wings.',environment='Veil fissure, dim occult interior or otherworldly city ruin.',lighting='Infernal ember or violet side light revealing unusual surface texture.')
    subtypes(v,{'cinderborn':V(details='Ember-orange glowing fissures across dark or copper-toned skin; glowing amber eyes and heat shimmer.'),
        'contractor':V(details='Angular infernal features, vivid luminous vow sigils at wrist or temple and uncanny golden irises.'),
        'abyssal':V(details='Obsidian-violet coloring and dark vapor radiating from the body, alien facial structure, void-lit eyes.')})
    forms(v,{'horned humanoid':V('Horned demon, prominent solid curved or angular horns visibly growing from the brow and unnatural textured skin.',WIDE,details='Leave the horns fully visible above the head.',omit=('horns','headwear')),
        'ember-lit otherworldly manifestation':V('Demon with coal-dark textured hide, glowing orange-red cracks, molten ember eyes and smoke-black horns merging with flame, inhuman facial ridges.',TORSO,omit=('face','skin','eye_shape','hair_texture'),nonhumanoid=True),
        'humanlike guise':V('Veiled demon in humanlike guise with small glowing sigils under the skin, unnatural gold or violet eyes and subtle inhuman angular facial ridges.',HUMAN,details='Subtle concealed form: no protruding horns are required; visible sigils and eyes provide the infernal tell.',omit=('horns',)),
        'shadow-bound humanoid':V('Demon standing within coils of black supernatural vapor; smoke-like edge contours, obsidian horn ridges and glowing void eyes.',TORSO,omit=('face','eye_shape','freckles')),
        'otherworldly horned manifestation':V('Otherworldly horned demon with spiraling obsidian horns, textured shadow-black and violet hide, luminous fissures and a nonhuman angular face partly dissolved into vapor.',TORSO,omit=('face','eye_shape','freckles','hair_texture'),nonhumanoid=True)})
    patch_appearance(v,skin=('deep ember-maroon hide','ashen violet leathery skin','obsidian-grey skin with infernal markings','warm copper skin with a luminous undertone'),eye_color=('ember-orange supernatural eyes','piercing luminous violet eyes','gold infernal irises'))
    patch_appearance(sub(v,'contractor'),eye_color=('metallic gold glowing irises','infernal violet eyes'))
    override_form(v,'horned humanoid',horns=('prominent swept-back horns','solid curved horn pair','angular obsidian horns'))
    override_form(v,'humanlike guise',eye_color=('unnatural gold luminous eyes','faint violet infernal glow'),occult_marks=('glowing vow sigils','subtle ember glyphs at temples'))
    v['portrait_pool_forms']=True

    v=p['angels'];v['visual']=V('Celestial angelic being; visibly supernatural luminous eyes, holy light and celestial markings, with the selected wing manifestation clearly expressed.',WIDE,
        clothing='Celestial-inspired modern ceremonial armor, layered bright linen and metallic thread, arranged so wings or ethereal outlines are not hidden.',environment='Broken cathedral or a celestial rift above the night city.',lighting='A clear halo-like heavenly rim light and radiant silver edges.')
    subtypes(v,{'radiant':V(details='Radiant ivory and gold light, pristine feathers or feather-shaped luminous outline, serene luminous eyes.'),
        'fallen':V(details='Weathered ashen feathers or fractured light outline, glowing broken halo and visibly luminous broken sigil.'),
        'watcher':V(details='Opalescent translucent light, constellation-like symbols and clear celestial eye glow.')})
    forms(v,{'winged celestial humanoid':V('Angelic humanoid with unmistakable broad white or silver feathered wings rising from both shoulder blades, luminous eyes and a bright halo.',WING),
        'concealed celestial form':V('Veiled celestial angel with luminous gold eyes, fine holy markings on the temples and a visible translucent feather-shaped radiance behind the shoulders.',WIDE,details='The solid wings are concealed; ethereal wing outlines and a faint halo remain readable.',omit=('wings',)),
        'winged fallen celestial':V('Fallen angel with large visibly weathered ash-grey or dark feathered wings, fragmented luminous halo behind the head and glowing eyes.',WING),
        'weathered humanlike guise':V('Weathered celestial in humanlike guise with faint broken halo, luminous eyes and silver celestial glyphs; ash-grey feather-shaped light traces on the shoulders.',WIDE,omit=('wings',)),
        'humanlike guise':V('Celestial in a partly concealed humanlike guise with opalescent supernatural eyes, holy symbols glowing beneath the temples and subtle feather-shaped beams behind shoulders.',WIDE,omit=('wings',)),
        'luminous celestial manifestation':V('Radiant otherworldly angel with clearly visible translucent luminous feather wings, starlight halo and opalescent glowing eyes.',WING,omit=('wings',))})
    patch_appearance(v,eye_color=('luminous silvery eyes','glowing celestial gold irises','opalescent white eyes'))
    patch_appearance(sub(v,'watcher'),wings=('luminous translucent feather-shaped wings',),eye_color=('opalescent luminous eyes','silver starlight eyes'))
    override_form(v,'winged celestial humanoid',wings=('broad luminous white feather wings','wide silver feather wings'))
    override_form(v,'luminous celestial manifestation',wings=('opalescent translucent feather wings','silver-white wing-shaped light'))
    v['portrait_pool_forms']=True

    v=p['killers'];v['visual']=V('Adult human with ordinary anatomical features; individual unsettling expression and wardrobe, not a generic black-clad masked figure.',HUMAN,
        clothing='Individually distinctive modern streetwear, dyed fabrics, weathered jackets or personal theatrical clothing.',environment='Dim hotel corridor, empty rainy street or abandoned urban interior.',lighting='Directional moody light rendering the individual expression or mask legible.')
    subtypes(v,{'masked':V(details='A distinctive made-object mask with ceramic, fabric or theatre texture, expressive visible eyes where possible.',accessories='Only use the selected mask; it belongs to this manifestation.'),
        'phantom':V(details='Ordinary unmasked adult, restrained expression and memorable distinctive casual clothes.',omit=('accessory',)),
        'obsessed':V(details='Unmasked intense individual with an unusual personal emblem, faded symbolic tattoo or vintage accessory.')})
    forms(v,{'human in mysterious mask':V(details='A readable singular theatrical mask frames the eyes; show individual clothing and silhouette.'),
        'unassuming human':V(details='Unmasked unassuming human, subtle uncomfortable gaze and varied everyday attire.'),
        'human':V(details='Distinct natural facial features and suggestive personal clothing, without a required mask.')})
    patch_appearance(v,clothes=('weathered burgundy bomber jacket','faded mustard field coat','old charcoal dress coat over teal sweater','dusty purple cardigan and dark denim','olive modern workwear','worn patterned jacket'))

    v=p['spirits'];v['visual']=V('Ghostly spirit made of visibly translucent ectoplasm, semi-transparent body and dissolving contours, supernatural glowing eyes; lit background features are visible through the body itself.',SPECTRE,
        details='Float slightly above the scene, with wisps of mist continuous with the body; show physical translucency in the depicted subject.',omit=('freckles','scar','tattoo','piercing','facial_hair','hair_texture','face','eye_shape','eyebrows'),
        clothing='Spectral garments exist as translucent outlines and frayed flowing ribbons, never hiding the immaterial effect.',environment='Hazy abandoned city or cemetery with recognizable windows or stone visible through the figure.',lighting='Pale silver and violet backlight catches ghostly vapor edges.',nonhumanoid=True)
    subtypes(v,{'poltergeist':V(details='Agitated floating ectoplasmic bands, discontinuous fragmented torso contours and levitating fragments of its own silhouette.'),
        'restless':V(details='Soft pale blue mist, peacefully floating shoulders and gentle spectral eye glimmer through a transparent face.'),
        'shadow':V('A nearly faceless dark shadow-spirit made of black vapor, with two faint glowing points for eyes and a partially transparent silhouette.',SPECTRE,omit=('skin','hair_color','hair_length','hairstyle','eyebrows'),nonhumanoid=True),
        'apparition':V(details='Faint recognizable former appearance but the face and body visibly flicker as translucent afterimages.'),
        'cursed':V(details='Glowing violet spectral ribbons and luminous binding glyphs embedded into the immaterial outline.')})
    forms(v,{'semi-materialized humanoid':V(details='Upper torso partly visible as translucent ectoplasm; fingertips dissolve into smoky threads.'),
        'floating silhouette':V('Hovering roughly person-shaped silhouette made of broken bands of ghost-light and vapor, not a material human body.',SPECTRE,omit=('hair_color','hair_length','hairstyle','skin','body_build'),nonhumanoid=True),
        'translucent humanlike form':V(details='Transparent humanlike outline rather than opaque flesh; windows or fog can visibly be seen through the torso.'),
        'dark spectral silhouette':V(details='Dark smoke entity with a dissolving edge, faint spectral eyes and interior transparency.'),
        'semi-materialized humanlike form':V(details='Layered flickering transparent humanlike apparition with a soft doubled outline and dissolving shoulders.'),
        'spectral humanoid':V(details='Violet ghost-shaped torso visibly dissolves below waist into luminous ectoplasm.'),
        'luminous silhouette':V('Luminous nonmaterial spirit silhouette, bright occult bindings suspended within its semi-transparent outline.',SPECTRE,omit=('hair_color','hair_length','hairstyle','skin','body_build'),nonhumanoid=True)})
    patch_appearance(v,skin=('translucent pale blue ectoplasm','transparent smoky grey ether','semi-transparent silver ghostlight'),body_material=('translucent spectral ectoplasm','ethereal glowing vapor'),clothes=('spectral flowing robe outline','translucent worn modern clothing','frayed translucent garment'),accessory=('faint translucent ring outline','ethereal silver chain','ghostlike pendant made of light','none'),eye_color=('dim silver glowing eyes','pale lavender ghostlight eyes','opaque white luminous ghost eyes'))
    v['portrait_pool_forms']=True
    # Preserve the palette but make the existing optional special traits explicit.
    save(m,'content/appearance.json',a);save(m,'content/species.json',p)
    update_prompt(m,'Square, centered single-character portrait of $subject. $traits. Character class: $archetype. $supernatural. Modern Horror: secret supernatural factions in the rain-lashed metropolis of Vesperbridge. Keep the specified anatomy, manifestation and identifying supernatural features unmistakable in the final framing. Distinct individual equipment and clothing appropriate to the class and species; uncluttered atmosphere, non-graphic, no lettering or borders.',
        'Square centered portrait of imposing fictional adult Modern Horror boss $label, $hint. Class: $archetype. $description. Vesperbridge and the occult Veil. Frame the whole distinctive anatomical silhouette including horns, fangs, wings, fur or translucent body when present; readable features at small size, atmospheric mist, crimson, silver and violet highlights. Non-graphic, no lettering.',
        ['body_build','skin','face','eye_shape','eye_color','hair_color','hair_texture','hair_length','hairstyle','eyebrows','facial_hair','freckles','scar','tattoo','piercing','ears','horns','wings','fangs','fur','scales','body_material','elemental_aura','occult_marks','spectral_presence','clothes','armor_style','accessory'])
    hints={'executioner':'Distinct reinforced short coat, class insignia and guarded gauntlets', 'guardian':'Reinforced protective shoulder gear and ward insignia', 'occultist':'Ritual notebook, layered woven fabric and subtle protective geometric charm', 'exorcist':'Silver-circle talisman and formal protective ritual clothing', 'reaper':'Dark layered class garment with stylized crescent sigil', 'bloodmancer':'Crimson ritual thread, antique glass amulet and discreet blood-magic glyphs', 'hexbinder':'Surface-bound sigils, corded charms and a distinctive ritual collar', 'warden':'Heavy weatherproof cloak and visible ward medallion', 'revenant':'Grave-worn layered outfit and faded engraved armor', 'nightstalker':'Dark functional class clothing with face and distinct anatomy clear', 'channeler':'Class robes with subtle glowing threaded pattern and ritual pendant', 'harbinger':'Unusual ceremonial layered outfit with a symbolic ominous crest'}
    update_classes(m,hints)
    update_boss_hints(m,{
        'vault_echo_keeper':'elongated semi-transparent spectral stationmaster apparition with silver chain visible through empty upper torso, blank translucent facial contour and dissolving edges; platform lights visible through the figure',
        'vault_crimson_regent':'elegant pale vampire with clearly visible elongated upper fangs, ruby eyes, ruby ceremonial collar and antique silver filigree',
        'vault_grave_herald':'ancient mummified undead king with dried cracked skin, hollow cheeks, milky dead eyes, tarnished diadem and gray-blue aura, no gore',
        'vault_lunar_alpha':'massive fully transformed werewolf with true lupine head, long muzzle, upright wolf ears, visible canine fangs, clawed hands, silvery black fur and moonstone crest',
        'vault_veil_oracle':'starry translucent spectral robe, translucent face with orbiting silver lights, semi-transparent torso suspended within fog; backdrop visibly passes through it',
        'vault_archon_silence':'radiant angel with full silver feather wings, alabaster armor, fragmented light halo and white luminous eyes, include both wing roots in frame',
        'vault_ash_king':'demon king with vast black horns growing from high brows, angular inhuman face, ember-glowing skin cracks, red translucent wings and furnace-colored crown',
        'vault_ashen_halo':'fallen angel with six broken luminous feather wings, obsidian silver halo, luminous eyes and violet ceremonial veil',
        'vault_the_new_compact':'impossible nonmaterial starless spirit silhouette, visible translucent smoke contours and hollow points of violet light beneath a silver runic crown'})


def update_prompt(m,character,boss=None,traits=None):
    rel='prompts/prompts.json';p=load(m,rel)
    p.setdefault('legacy_character_portrait',p['character_portrait']);p['character_portrait']=character
    p.setdefault('legacy_portrait_traits',p.get('portrait_traits') or ['body_build','skin','face','eye_shape','eye_color','hair_color','hair_texture','hairstyle','facial_hair','freckles','scar','tattoo','piercing','clothes','accessory'])
    if boss:
        p.setdefault('legacy_boss_portrait',p['boss_portrait']);p['boss_portrait']=boss
    if traits:p['portrait_traits']=traits
    save(m,rel,p)
def update_classes(m,hints):
    rel='content/classes.json';p=load(m,rel)
    for c in p:
        if c['id'] in hints:c.setdefault('portrait_hint',hints[c['id']])
    save(m,rel,p)
def update_boss_hints(m,hints):
    rel='content/bosses.json';p=load(m,rel)
    assert set(hints)<={v['id'] for v in p}
    for b in p:
        if b['id'] in hints:b['portrait_hint']=hints[b['id']]
    save(m,rel,p)

def arcane():
    m='arcane-realms';p=load(m,'content/species.json');a=load(m,'content/appearance.json')
    # Add separate neutral anatomy detail choices without inventing gameplay IDs.
    a.setdefault('fangs',weighted('none'))
    a.setdefault('fur',weighted('none'))
    for key in ('humans','high_elves','dark_elves','wood_elves','dwarves','orcs','goblins','trolls','undead','dragonkin','lizardfolk','fae','infernals','celestials','elementals','constructs'):
        v=p[key]
        forms(v,{'adult humanoid':V(details=('Natural human adult anatomy with individual facial features.' if key=='humans' else 'The adult humanoid presentation retains the selected species-specific facial structure, material and proportions.'))})
    v=p['humans'];v['visual']=V('Adult human with natural human anatomy and diverse individualized features.',HUMAN,clothing='Tailored Eldervale travel gear and medieval fantasy class wardrobe.',environment='Market town, valley settlement or guild hall of Eldervale.')
    subtypes(v,{'sunborne':V(details='Warm sun motifs worked into a garment clasp or trim.'),'riverborn':V(details='Layered river-blue fabric with a woven waterway ornament.'),'highland':V(details='Weathered woven layers with a small knotted mountain ornament.')})
    v=p['high_elves'];v['visual']=V('High elf with visibly very long tapering pointed ears extending from both sides of the head, elongated refined facial planes, high cheekbones and jewel-like clear eyes.',WIDE,details='Hair and headwear do not hide the distinctive ears.',omit=('eye_shape','face','headwear'),clothing='Fine bright woven fabrics, silver clasps and arcane glass ornament suited to class.',environment='Bright glass citadel or high arcane observatory.')
    subtypes(v,{'starborn':V(details='Tiny starlike reflections in the eyes and silver constellation trim.'),'glasskin':V(details='Pale iridescent complexion with a subtle luminous glass-like sheen.'),'dawnborn':V(details='Warm golden undertones and dawn-colored ornamentation.')})
    v=p['dark_elves'];v['visual']=V('Dark elf with nonhuman long pointed ears, sharp high cheekbones, deep violet, slate or indigo skin and luminous ruby, amber or silver eyes.',WIDE,details='Keep both tapering ears in the clear silhouette.',omit=('eye_shape','face','headwear'),clothing='Layered shadowglass-accented fabrics and engraved silver or obsidian craftwork.',environment='Subterranean lantern city, obsidian archway or violet grotto.',lighting='Violet and cool silver light on dark elven features.')
    subtypes(v,{'gloam':V(details='Low amethyst glow in pointed ears and subtle twilight-colored textile trim.'),'cavern':V(details='Mineral-dark complexion and pale reflective cavern eyes.'),'nocturne':V(details='Deep indigo or violet coloring accompanied by silver nightlike glints.')})
    v=p['wood_elves'];v['visual']=V('Wood elf with visible elongated pointed ears tapering sideways, nimble lithe anatomy and defined angular cheekbones with leaf-dark luminous eyes.',WIDE,details='The long elven ears remain uncovered by hair or headgear.',omit=('headwear','face'),clothing='Woven forest fibers, leaf-pattern clasps and practical forest class garb.',environment='Leafy old-growth forest, greenwood canopy or root sanctuary.')
    subtypes(v,{'canopy':V(details='Canopy leaf motifs and small climbing ornaments.'),'riverleaf':V(details='Woven reed ornaments and river-green details.'),'briar':V(details='Thorn-like carved jewelry and amber woodland eyes.')})
    v=p['dwarves'];v['visual']=V('Dwarf with short compact adult proportions, broad powerful hands, broad face, stocky muscular shoulders and a stout shorter torso, not an ordinary tall human in a helmet.',TORSO,details='Use a half-body portrait so the compact shoulders and characteristic proportions read clearly.',omit=('face','body_build'),clothing='Dense woven fabric, engraved mountain metalwork and sturdy craft-guild gear.',environment='Stone mountain hall or warmly lit workshop.')
    subtypes(v,{'granite':V(details='Stone-grain hammered ornament and grey mineral craftwork.'),'copperhall':V(details='Warm copper filigree and layered clan fabrics.'),'frosthold':V(details='Icy mountain coloring and insulated woven layers.')})
    v=p['orcs'];v['visual']=V('Orc with clearly protruding lower ivory tusks, wide heavy jaw, bony pronounced brow ridge, broad flattened nose, strong thick neck, pointed ears and massive muscular nonhuman shoulders.',TORSO,details='Recognizable tusked orc face and robust anatomy, not a human with green makeup.',omit=('face','eye_shape','body_build','headwear'),clothing='Robust practical metal, leather and woven class gear sized to the broad orc frame.',environment='Open steppe, red-rock encampment or fortress gate.')
    subtypes(v,{'steppe':V(details='Steppe hidework and horn-carved clasps, tawny green undertones.'),'mesa':V(details='Mesa-sand-colored clothing and ochre leather with jade or grey-green skin.'),'ashland':V(details='Ash-dark textiles, visibly darkened olive or grey-green complexion and scorched mineral ornaments.')})
    patch_appearance(v,body_build=('massive muscular broad orc frame','powerfully stocky orc adult','heavy-boned orc shoulders'),face=('strong brow ridge and heavy tusked orc jaw','broad flattened nose and protruding lower tusks'),fangs=('prominent curved lower ivory tusks','short wide lower tusks'),ears=('large pointed orc ears','tapered nonhuman orc ears'))
    v=p['goblins'];v['visual']=V('Adult goblin with oversized protruding pointed ears, oversized reflective eyes, hooked or pronounced nose, sharply angular cheekbones and a small compact wiry body with long nimble fingers.',TORSO,details='Distinct goblin skull proportions and long ear silhouettes dominate the thumbnail.',omit=('headwear','face','body_build','eye_shape'),clothing='Small fitted layered clothes of patched textiles and ingenious class accessories.',environment='Alchemical canal workshop, burrow tunnel or compact forge.')
    subtypes(v,{'canal':V(details='Water-stained practical clothing and small brass canal jewelry.'),'burrow':V(details='Earth-toned fabrics and large reflective low-light eyes.'),'forge':V(details='Warm metallic fasteners, soot-marked craft fabric and distinctly inventive ornament.')})
    patch_appearance(v,face=('angular goblin skull with long hooked nose','wide expressive eyes and jutting small goblin chin'),ears=('oversized jutting goblin ears','very long pointed goblin ears'),eye_shape=('large reflective goblin eyes','oversized almond goblin eyes'))
    v=p['trolls'];v['visual']=V('Troll with massive or elongated nonhuman anatomy, long powerful arms, heavy shoulders, unusually large knobbly brow, broad blunt jaw and pointed oversized ears.',TORSO,details='Coarse stone-like or bark-textured skin, bulky neck and visibly oversized hands; not an ordinary human.',omit=('face','body_build','eye_shape','headwear'),clothing='Coarse durable travel fabric, heavy hide and naturally shaped metalwork scaled to tall anatomy.',environment='Ancient stone ravine, misty grove or tall wind-carved rocks.')
    subtypes(v,{'crag':V(details='Stone-grey weathered skin, craggy facial ridges and mineral clasps.'),'mire':V(details='Mossy grey-green textured skin and reed-fiber adornment.'),'grove':V(details='Bark-like earth-brown texture, green moss in surface crevices and branch-pattern craftwork.')})
    patch_appearance(v,face=('coarse knobbly troll brow and broad long jaw','long heavy brow and blunt rugged troll nose'),skin=('rough stone-grey skin','mossy green barklike skin','blue-grey leathery hide','earth-brown knobbled skin'),ears=('long broad pointed troll ears','elongated tapering troll ears'))

    v=p['undead'];v['visual']=V('Unmistakably undead animated body with dead luminous eyes or hollow magically lit eye sockets. Surface material and anatomy follow the individual subtype precisely.',WIDE,details='Dry weathering and ancient supernatural signs without graphic gore.',omit=('body_build','freckles','piercing','eyebrows','hair_color','hair_texture','hairstyle','hair_length','facial_hair','eye_shape','headwear'),clothing='Weathered fantasy garment or preserved armor appropriate to the exact undead body material.',environment='Forgotten ossuary, dim lantern ruin or remembrance hall.',nonhumanoid=True,genderless=True)
    subtypes(v,{'skeleton':V('Animated bare bone skeleton, exposed skull with empty magically glowing eye sockets, skeletal jaw and visible ivory or weathered bony ribs and fingers, no organic skin.',TORSO,omit=('skin','face','eye_color','tattoo','scar','ears'),genderless=True,nonhumanoid=True),
        'revenant':V('Preserved undead flesh with gaunt angular sunken cheeks, grey pale weathered skin and cold luminous pupils, visibly lifeless yet sentient.',WIDE,omit=('face',)),
        'zombie':V('Visible dry decayed skin, deep hollow cheeks, milky dead eyes and weathered fabric; shambling reanimated corpse, non-graphic.',WIDE,omit=('face',)),
        'lich':V('Enchanted bare skull, luminous sockets, articulated skeleton, ancient arcane runes glowing on bone and skeletal fingers under ceremonial robes.',TORSO,omit=('skin','face','eye_color','tattoo','scar','ears'),genderless=True,nonhumanoid=True),
        'cursed_dead':V('Cursed undead with lavender-grey dead skin, spectral veins, partially dissolved facial contours and glowing eyes.',WIDE,omit=('face',))})
    v['portrait_pool_subtypes']=True
    patch_appearance(sub(v,'cursed_dead'),body_material=('faintly spectral preserved undead flesh',),face=('partially dissolved spectral facial planes',))

    reptile_omit=(*HAIR,'face','eye_shape','freckles','tattoo','piercing','skin','headwear','ears')
    v=p['dragonkin'];v['visual']=V('Dragonkin with unmistakable dragon-like reptilian head, protruding draconic muzzle with distinct nostrils, layered scale hide over the face and body, graduated head crests or horns and slit reptilian pupils.',WIDE,details='No ordinary human skin, lips, human nose or human hairstyle; keep the crest and scale pattern visible. Dragon wings when the chosen traits specify them.',omit=reptile_omit,clothing='Tailored plated fantasy garments fitted around crest, neck and scaled shoulders.',environment='High glass cliffs and warm or windswept stone citadels.',nonhumanoid=True)
    subtypes(v,{'embercrest':V(details='Warm crimson, copper or golden dragon scales and ember-colored light in the crest.'),'stormcrest':V(details='Cool azure, obsidian or silver scales and electric glimmers along the crest.'),'frostcrest':V(details='Ivory and glacial-blue scale pattern with frost-toned crests.')})
    v['portrait_pool_subtypes']=True
    v=p['lizardfolk'];v['visual']=V('Lizardfolk with fully reptilian face, long defined muzzle, flattened scale-covered nostrils, scales across the entire head and neck, slit pupils, bony cranial or fin ridge and reptilian jaws.',WIDE,details='Organic reptile anatomy rather than a human face. Clawed fingers and tail may be visible depending on framing.',omit=reptile_omit,clothing='River- and desert-inspired lightweight wrapped class clothing adapted around the scale ridge.',environment='River ruins, coastal salt flats or lush ancient wetlands.',nonhumanoid=True)
    subtypes(v,{'delta':V(details='Moist jade or emerald scale pattern and fine aquatic ridges.'),'saltflat':V(details='Sand-colored dry scales, ridged crest and warm ochre accents.'),'rainforest':V(details='Emerald or blue patterned scales and lush green-rimmed crest.')})
    patch_appearance(sub(v,'delta'),scales=('moist jade scales','emerald river scales'),skin=('moist jade scales','emerald river scales'))
    patch_appearance(sub(v,'saltflat'),scales=('pale sand scales','warm ochre dry scales'),skin=('pale sand scales','warm ochre dry scales'))
    patch_appearance(sub(v,'rainforest'),scales=('bright emerald pattern scales','blue-green mottled scales'),skin=('bright emerald pattern scales','blue-green mottled scales'))
    v['portrait_pool_subtypes']=True

    v=p['fae'];v['visual']=V('Fae with sharply tapered elongated pointed ears, opalescent iridescent face planes, unusual jewel-like eyes and delicate otherworldly proportions; wing structure if possessed.',WIDE,details='Fae ears and ethereal details remain distinct in small portraits.',omit=('face','eye_shape','headwear'),clothing='Fine luminous woven petals, soft cloth and reflective jewelry fitted to wing roots where present.',environment='Living mirror plane, moonlit grove or impossible petal reflections.')
    subtypes(v,{'moonwing':V('Moonwing fae with unmistakable luminous translucent mothlike or gossamer membranes emerging behind the shoulders.',WING,omit=('wings',)),
        'bloom':V('Petal fae, with delicate blossom-shaped ear ornaments, translucent petals along temples and fine flowering luminescence.',WIDE),
        'mirror':V('Mirror fae with prismatic otherworldly skin, angular iridescent face planes and reflective opalescent eyes.',WIDE)})
    patch_appearance(sub(v,'moonwing'),wings=('luminous moth wings','translucent opalescent gossamer wings'))
    v['portrait_pool_subtypes']=True
    v=p['infernals'];v['visual']=V('Infernal with unmistakable solid curved or angular horns protruding naturally from the brow, pointed ears, unusual textured red, umber, lavender or obsidian skin and glowing supernatural eyes.',WIDE,details='A visibly otherworldly facial structure, angular bone ridges and subtle elemental traces; keep horn silhouette visible.',omit=('face','headwear'),clothing='Expressive engraved metalwork or flowing fantasy garb cut around horns and nonhuman features.',environment='Ember-plane borderland, black rock or warmly lit passage.')
    subtypes(v,{'ember':V(details='Deep ember-toned skin with a soft orange luminous surface pattern.'),'ash':V(details='Desaturated ashen complexion and pale streaks on horns with faint mineral sparks.'),'obsidian':V(details='Obsidian-dark skin, angular glossy horn ridges and dim violet eye glow.')})
    patch_appearance(sub(v,'ember'),skin=('deep ember red','warm dark red with glowing freckles'),elemental_aura=('warm ember glow',))
    patch_appearance(sub(v,'ash'),skin=('ash-grey textured skin','charcoal red-grey skin'),elemental_aura=('pale drifting ash sparks',))
    patch_appearance(sub(v,'obsidian'),skin=('obsidian-black textured skin','deep violet-black mineral skin'),elemental_aura=('dim violet glow',))
    v=p['celestials'];v['visual']=V('Radiant celestial with visibly unearthly luminous irises, soft celestial halo and golden or opalescent luminous surface markings; luminous feathered or light-made wings if possessed.',WIDE,details='Recognizable celestial radiance and anatomy rather than an ordinary human portrait.',omit=('headwear',),clothing='Elegant ivory and gold or constellation-threaded clothing adapted around wing roots.',environment='Lantern heights, elevated celestial city or star-filled archway.')
    subtypes(v,{'dawn':V('Dawn celestial with visible folded ivory feather wings, brilliant dawn-gold halo and golden luminous eyes.',WING,omit=('wings',)),
        'starlight':V('Starlight celestial with translucent light-made wings, constellation patterns along the shoulders and luminous star-toned eyes.',WING,omit=('wings',)),
        'halo':V(details='An unmistakable luminous ring behind the head; soft golden glyphs beneath the temples, with solid wings only if the selected traits request them.')})
    patch_appearance(sub(v,'dawn'),wings=('folded ivory feathered wings',),elemental_aura=('soft dawn-gold halo',))
    patch_appearance(sub(v,'starlight'),wings=('translucent star-like light wings',),elemental_aura=('faint starfield halo',))
    patch_appearance(sub(v,'halo'),elemental_aura=('prominent celestial halo',))
    v['portrait_pool_subtypes']=True

    v=p['elementals'];v['visual']=V('Sentient elemental aether given form; entire body and face are visibly composed of the chosen element, not skin merely painted in elemental colors. The humanoid silhouette is sculpted from elemental material itself.',TORSO,details='A bright elemental facial focal point and dynamic material silhouette remain clear; no organic hair, skin or human anatomy.',omit=GENERIC_HUMAN,clothing='Minimal compatible runic bands, separated metal ornaments or translucent aether garment that do not obscure elemental body.',environment='An elemental fracture or natural environment corresponding to its chosen element.',genderless=True,nonhumanoid=True)
    subtypes(v,{'fire':V('A fire being entirely made of flowing amber and scarlet flame, tongues of fire define limbs, flame outlines define the face; bright ember eyes and a core of incandescent light.',TORSO),
        'water':V('A water being composed entirely of rippling clear blue liquid, visible flowing currents defining face and arms, droplets merging and separating from its translucent silhouette.',TORSO),
        'earth':V('Living earth elemental made of layered stone and soil plates, mineral cracks, floating rock shoulders and a bright gem-like core between rock plates.',TORSO),
        'air':V('Air elemental formed entirely of translucent swirling air currents, visible spiral vapor contours, floating coils and luminous eyes within a vortex-like face.',TORSO),
        'frost':V('Frost elemental entirely made of sharp faceted blue-white ice crystals; transparent ice facets, frosty vapor and a luminous icy core.',TORSO),
        'lightning':V('Electrical elemental formed entirely from luminous violet-blue filaments and branching arcs, visibly open spaces between energy bands and intensely lit facial focal point.',TORSO)})
    patch_appearance(v,clothes=('minimal floating runic bands','translucent aether shroud','small metal accents hovering near elemental shoulders'),armor_style=('segmented ward runes suspended in the chosen elemental body','floating protective glyph bands','none'),accessory=('suspended elemental focus crystal','rune-inscribed metal ring floating near the core','none'))
    v['portrait_pool_subtypes']=True

    v=p['constructs'];v['visual']=V('Self-aware crafted construct, articulated body and face built entirely from the chosen stone, metal, crystal, armor or mechanical parts; visibly inanimate material moved by a luminous rune heart.',TORSO,details='Visible seams, joints and nonorganic facial focal points rather than ordinary human features.',omit=GENERIC_HUMAN,clothing='Compatible engraved armor plates, inset runic ornaments or selective draped textiles; crafted structure remains visible.',environment='Runic workshop, ancient vault or enchanted forge.',nonhumanoid=True,genderless=True)
    subtypes(v,{'stone_guardian':V('Stone guardian made from carved mineral blocks, discontinuous stone seams, visible chiseled angular face and rune-lit eye hollows.',TORSO),
        'metal_golem':V('Metal golem built entirely from dark iron or bronze articulated plates, rivets, glowing axle joints and carved mechanical face.',TORSO),
        'crystal_construct':V('Crystal construct assembled from faceted transparent amethyst, quartz or sapphire prisms, with shimmering internal light visibly passing through the facets.',TORSO),
        'enchanted_armor':V('Empty enchanted suit of segmented armor held together by magic, glowing hollows between plates and in the empty visor, no organic wearer.',TORSO),
        'arcane_automaton':V('Arcane automaton with visibly mechanical articulated brass, copper, porcelain or wooden panels, rotating joints, patterned rune plates and an illuminated mechanical face.',TORSO)})
    patch_appearance(v,clothes=('small fabric mantle fitted around mechanical shoulders','engraved integral crafted body plates','none'),armor_style=('engraved modular armor plates','integrated runic protective panels','articulated crafted shoulder plating'),accessory=('mechanically inset rune focus','small engraved artisan clasp','none'))
    v['portrait_pool_subtypes']=True

    save(m,'content/appearance.json',a);save(m,'content/species.json',p)
    update_prompt(m,'Square centered single-character portrait of $subject. $traits. Character class: $archetype. $supernatural. Arcane Realms, original high-fantasy world of Eldervale under the Aetherglass Accord. Keep chosen anatomy, distinct silhouette, surface material and magic visible. Show coherent class equipment and patterns with restrained magical details, deep blue, violet, silver, antique gold or forest-green accents. Uncluttered fantasy atmosphere. One adult being, readable in small thumbnails, no modern objects, lettering or borders.',
        'Square centered portrait of fictional high-fantasy boss $label, $hint. Class: $archetype. $description. Arcane Realms: monumental unique original Eldervale creature or champion. Use the specified anatomy, body material, and distinctive nonhuman silhouette; composition includes all distinguishing features. Dramatic light, deep blue and antique gold accents, no text, modern details or graphic injury.')

def olympus():
    m='legends-of-olympus';p=load(m,'content/species.json');a=load(m,'content/appearance.json')
    for key in ('fangs','fur') : a.setdefault(key,weighted('none'))
    descriptors={
      'mortals':V('Adult mortal human citizen of the ancient Greek-inspired world, with natural human anatomy and individual features.',HUMAN,clothing='Class-appropriate linen, bronze and leather of the mythical Aegean.',environment='Greek polis, temple court or sea-facing colonnade.'),
      'demigods':V('Human hero with subtly radiant divine ancestry, warm supernatural gleams in the eyes and a clear glowing divine mark on the skin.',WIDE,clothing='Individual heroic bronze and linen attire.',environment='Mythic Aegean temple steps, olive grove or sanctuary.'),
      'olympian_descendants':V('Adult divine descendant with humanlike frame, golden radiance, unmistakably luminous divine eyes and an ethereal halo-like light above the head.',WIDE,clothing='Classical embroidered celestial linen and bronze or gold ornaments.',environment='Olympian sanctuary or ancient marble portico.'),
      'titanborn':V('Towering Titanborn giant with massive rock-like anatomy, coarse mineral skin, oversized brow and shoulders and glowing mineral seams on face and arms.',TORSO,details='Clearly gigantic rocky body rather than a normal human with grey makeup.',omit=('face','body_build','eye_shape','tattoo','piercing','freckles'),clothing='Large scaled bronze armor and heavy classical woven textile cut for giant shoulders.',environment='Massive column, mountain cliff or crag indicating giant scale.'),
      'amazons':V('Adult mortal warrior with natural human anatomy, distinctive individual athletic frame and composed expression.',WIDE,clothing='Patterned classical scale armor, fine leather or patterned textiles and bronze jewelry suited to the class.',environment='Amazonian sanctuary, ancient woodland or Aegean battle court.'),
      'spartoi':V('Earthborn Spartoi with visibly scaled draconic patches on the cheeks, neck and forearms, mineral-bright pupils and angular facial planes on a powerful humanoid body.',WIDE,details='Visible dragon-tooth origin appears as natural scaled anatomy, mineral eyes and sculpted earth-like features.',omit=('face','eye_shape','freckles'),clothing='Ancient bronze protective layers sized around scaled shoulders.',environment='Earth-cut temple ramp or ancient stone arena.'),
      'centaurs':V('True centaur: complete four-legged horse body, equine barrel, horse tail and equine hooves, a human upper torso rises naturally from the horse shoulders; no human legs.',FULL,details='All four equine legs and the human upper torso are visibly part of a single being; choose a three-quarter side view with clear horse-body silhouette.',omit=('body_build','clothes','armor_style','headwear'),clothing='Classical fabric and protective bronze fitted to the human torso and equine harness; equine body remains clearly visible.',environment='Spacious meadow, grove or mythic Aegean hillside.',nonhumanoid=True),
      'cyclopes':V('Cyclops giant humanoid with exactly one large central cyclopean eye in the middle of the forehead, centered over the nose and no second eyes or paired eye sockets. Broad coarse giant facial anatomy with heavy brow and stone-like physique.',WIDE,details='The one central eye is the clear focal point and must be fully visible. One eye only.',omit=('face','eye_shape','body_build','headwear','eyebrows'),clothing='Oversized bronze or linen fitted to broad shoulders.',environment='Stone forge, rocky island or giant-sized temple ruin.',nonhumanoid=True),
      'gorgons':V('Gorgon with dozens of clearly distinct living serpents in place of scalp hair, visible serpent heads and sinuous bodies, scaled forehead and neck and slit serpentine pupils.',WIDE,details='Widen framing for the complete snake-hair silhouette; no ordinary hair substitutes for snakes.',omit=(*HAIR,'headwear','face','eye_shape','freckles'),clothing='Patterned ancient textiles, several bronze clasps and scale-compatible class armor.',environment='Mythical rocky sanctuary or old marble colonnade.',nonhumanoid=True),
      'satyrs':V('Satyr with clear goat horns, pointed goat ears, hairy goat lower body, two digitigrade goat legs and cloven hooves; expressive mythic humanoid upper torso.',FULL,details='Include horns and both goat legs and hooves in the square composition; fur is coarse and visible.',omit=('body_build','headwear'),clothing='Classical fabrics or leather fitted to the humanoid torso without obscuring goat anatomy.',environment='Olive grove, wooded Aegean valley or pastoral shrine.',nonhumanoid=True),
      'nymphs':V('Nymph nature spirit with vines or blossoms emerging through hair, luminous nature eyes and clearly water-like or bark-textured skin accents on face and shoulders.',WIDE,details='Natural motifs are part of the body itself, not just a floral necklace.',omit=('headwear',),clothing='Flowing natural woven garments, classical vegetation motifs.',environment='Spring sanctuary, forest stream or ancient living grove.'),
      'sirens':V('Mythological siren with humanoid head merging into a distinctly bird-shaped feathered body, broad bird wings, plumage-covered torso and talons rather than human legs.',FULL,details='Show wings, feathered belly and avian feet together, with its recognizable humanlike expressive face as focal point.',omit=('body_build',*HAIR,'headwear','clothes','armor_style','face'),clothing='Small classical bronze ornaments and textile bands adapted to avian anatomy, leaving feathers and wings visible.',environment='Sea cliffs, wave-worn Greek island shrine or rocky cape.',nonhumanoid=True),
      'harpies':V('Mythological harpy with wide feathered wings, powerful avian body shape, feather-covered torso and bird talons; clear nonhuman avian shoulder and body silhouette.',FULL,details='Both feathered wings and bird talons visible; no ordinary human lower body or extra limbs.',omit=('body_build',*HAIR,'headwear','clothes','armor_style','face'),clothing='Small classical bronze ornaments and unobtrusive leather straps fitted to the avian figure.',environment='Windswept Aegean cliff or mountain temple.',nonhumanoid=True),
      'tritons':V('Triton with aquatic humanoid upper torso merging into an unmistakable complete fish tail, finned ears, webbed fingers and iridescent scales over the aquatic body; no human legs.',FULL,details='Include complete curving fish tail and fin silhouette in view while maintaining face prominence.',omit=('body_build',*HAIR,'headwear','clothes','armor_style','face','freckles'),clothing='Ancient aquatic bronze and shell ornaments or tailored upper-body class armor, tail not obscured.',environment='Light-filled shallow sea sanctuary or underwater ruins.',nonhumanoid=True),
      'underworld_shades':V('Shade from the underworld, visibly translucent spectral upper torso and drifting pale ghost-light with dissolving body contours and luminous eyes. The scene is visible through the shade itself.',SPECTRE,details='Floating spectral ribbons, pale ethereal hands and an immaterial lower silhouette.',omit=GENERIC_HUMAN,clothing='Translucent shadowy flowing Greek robes.',environment='Asphodel underworld, solemn riverbank or misted ancient portal.',nonhumanoid=True,genderless=True),
      'divine_automata':V('Mythological divine automaton made entirely of articulated hammered bronze or carved marble, sculpted mechanical face with luminous eye hollows, visible axle joints and carved plates connected by golden glow, no organic skin.',TORSO,details='Clear separation between crafted machine parts and intricate classical Greek forge marks; no human hairstyle or living facial texture.',omit=GENERIC_HUMAN,clothing='Forged bronze plates and woven bands positioned so articulated joints remain visible.',environment='Hephaestian forge, classical workshop or divine temple chamber.',nonhumanoid=True,genderless=True)
    }
    assert set(descriptors)==set(p)
    for key,v in p.items():
        v['visual']=descriptors[key]
        # Olympus's two existing subtypes are homeland variants of the same
        # anatomical form, not separate species. Keep the existing form IDs.
        for i,s in enumerate(v['subtypes']):
            place = 'Small homeland emblem or trim consistent with the named lineage.' if i==0 else 'A distinct regional sanctuary or traveling lineage ornament drawn from the existing homeland tradition.'
            s['visual']=V(details=place)
        forms(v,{f['value']:V(details='Keep this exact mythic anatomical form prominent in the portrait; preserve the complete defining silhouette.') for s in v['subtypes'] for f in s['forms']})
    patch_appearance(p['titanborn'],body_material=('coarse basalt-like mineral skin','granite ridges with mineral glow'),face=('massive giant brow and stone-textured cheeks',))
    patch_appearance(p['spartoi'],body_material=('earthborn humanoid skin with draconic scales',),scales=('dragon-scale patches at jaw and forearms','ochre mineral scales at the neck'),eye_color=('metallic mineral eyes','luminous stone-green pupils'))
    patch_appearance(p['cyclopes'],body_material=('coarse giant skin with mineral texture',),eye_shape=('exactly one central cyclopean eye',),eye_color=('one amber eye','one silver eye','one deep brown eye'),headwear=('none',))
    patch_appearance(p['gorgons'],body_material=('organic serpentine scales',),scales=('deep green serpent scales','bronze serpentine scales','slate reptile scales'),eye_color=('gold reptilian slit pupils','green serpentine slit pupils'))
    patch_appearance(p['satyrs'],body_material=('human upper torso with coarse furry goat lower body',),horns=('short curved goat horns','long ridged goat horns'),ears=('pointed goat ears',),fur=('coarse russet goat fur','thick brown goat fur'))
    patch_appearance(p['nymphs'],elemental_aura=('water glimmer','soft living green bloom'),skin=('water-blue luminous skin','olive bark-textured skin','pearl skin with vine accents'))
    patch_appearance(p['sirens'],body_material=('feathered avian body',),wings=('vibrant wide feathered wings','dark iridescent bird wings','bronze-toned bird wings'))
    patch_appearance(p['harpies'],body_material=('feathered avian body',),wings=('large feathered wings','dark powerful bird wings','bronze-toned wide bird wings'))
    patch_appearance(p['underworld_shades'],clothes=('translucent ghostly Greek robes','ethereal floating shadow garment'),armor_style=('spectral outlines of ancient armor','transparent shadowy linen'),accessory=('ghostly votive outline','faint spectral amulet'))
    patch_appearance(p['divine_automata'],clothes=('engraved integral classical plating','small woven sash fitted around mechanical chassis','none'),armor_style=('articulated bronze protective plates','integral carved marble armor','engraved forge-made paneling'),accessory=('inset luminous forge mark','small engraved classical ornament'))
    patch_appearance(p['tritons'],ears=('finned aquatic ears',),scales=('teal iridescent scales','silver marine scales','blue-green aquatic scales'),body_material=('organic aquatic body with fish tail',))
    save(m,'content/appearance.json',a);save(m,'content/species.json',p)
    update_prompt(m,'Square centered single-character portrait of $subject. $traits. Mythic Greek Aegean, Legends of Olympus. Vocation: $archetype. $supernatural. Preserve the exact supplied nonhuman anatomy and body material; the selected species-specific framing shows its distinguishing silhouette at small size. Classical bronze armor, linen and patterned Greek textiles adapted to the anatomy and vocation. One adult being, no modern objects, lettering or watermarks.',
        'Square centered portrait of imposing mythic Greek boss $label, $hint. Class: $archetype. $description. Legends of Olympus. Composition preserves the unique mythological anatomical silhouette, including any indicated wings, horns, singular eye, snake hair, equine or aquatic body, or mechanical joints. Classical Greek-inspired ornament, material and atmosphere. No modern objects, lettering, gore or watermark.')


def arena():
    m='arena-of-empires';p=load(m,'content/species.json')
    # All existing nations are humans. Culture is expressed through the actual
    # generated textiles, jewelry and equipment rather than invented anatomy.
    culture={'romans':'Roman-era linen, woven red trim and bronze clasps.', 'greeks':'Greek woven geometric borders and bronze leaf ornaments.', 'germanic_tribes':'Woven wool, regional cloak pin and simple iron ornament.', 'gauls':'Colorful woven cloth, decorative brooch and regional metalwork.', 'thracians':'Woven patterned border accents and regional bronze craftwork.', 'numidians':'North African woven layers and light practical regional ornament.', 'egyptians':'Egyptian-inspired woven linen, turquoise or bronze details.', 'nubians':'Nubian regional woven layers, gold and bronze decorative work.', 'parthians':'Patterned eastern woven textiles and regional metal ornaments.', 'iberians':'Iberian woven cloth, regional pins and natural material ornaments.', 'britons':'Woolen fabrics, colorful woven trim and bronze regional brooches.', 'sarmatians':'Steppe-inspired woven garments, leather and regional metalwork.'}
    for k,v in p.items():
        v['visual']=V('Adult human athlete with ordinary human anatomy and individual facial features.',HUMAN,details='The cultural origin is expressed through authentic individual regional clothing, ornament, hairstyle or arena equipment, not a standardized facial stereotype.',clothing=culture[k],environment='Historically inspired classical arena or training courtyard.',lighting='Clear warm daylight on the athlete.')
        subtypes(v,{'local_school':V(details='A regional arena-school clasp or woven badge.'),'travelled_school':V(details='Personal training ornament reflecting several schools.'),'cosmopolitan':V(details='Individual combination of regional textile and small trade-community ornaments.')})
        forms(v,{'arena athlete':V(details='Adult human athlete wearing historically plausible competitive arena attire.')})
    save(m,'content/species.json',p)
    update_prompt(m,'Square, exactly centered portrait of a fictional adult $gender gladiator aged $age. Appearance: $traits. Arena class: $archetype. $supernatural. Arena of Empires, a historically inspired classical Roman-era world. Individual natural facial features, expressive stance fitting the character, plausible regional clothing and gladiatorial kit, bronze and iron accents; sandstone arena terraces softly out of focus. One adult human, identifiable face and complete head, uncluttered silhouette readable at 128–256 pixels. No modern objects, anachronistic plate armor, magic, fantasy species, text, letters, borders or graphic gore.')
    update_classes(m,{'murmillo':'Bronze fish-crested arena helmet and substantial curved shield motif','thraex':'Thracian-style helmet and regional bronze shield accents','retiarius':'Recognizable net-pattern fabric and light gladiatorial shoulder protection','secutor':'Rounded distinctive bronze helmet and smooth protective arena gear','hoplomachus':'Greek-inspired round shield profile and bronze arena protection','dimachaerus':'Distinct matched decorative sword motifs on practical classical attire','provocator':'Bronze breastplate motif and a class-appropriate arena helmet','sagittarius':'Classical archery attire and a visible stylized bow emblem','scissor':'Recognizable bronze segmented armored sleeve and class emblem','bestiarius':'Leather and linen exhibition gear with animal-motif badge','tactician':'Classical command sash and distinctive school clasp','medicus':'Practical clean layered linen field garb and medical satchel','pugilist':'Wrapped hands, simple arena clothing and athletic shoulders','skirmisher':'Light travel-worn classical tournament wear with small protective shoulder pieces'})


def underworld():
    m='underworld-dynasty'
    # Underworld has no species dictionary and is human. No fake species or
    # compatibility keys are introduced; the generic prompt handles it.
    update_prompt(m,'Square centered head-and-shoulders portrait of a fictional adult $gender aged $age, $traits. Character class: $archetype. $supernatural. Underworld Dynasty, a contemporary urban noir setting. Individual natural human features and expressive lighting, class-appropriate modern clothes and unobtrusive accessories, simple atmospheric dark city background. One adult character; no lettering or borders.')
    update_classes(m,{'brawler':'Individual streetwear and padded athletic layers','enforcer':'Heavy modern coat and distinctive reinforced clothing','bodyguard':'Smart durable protective clothing and security-inspired class gear','marksman':'Precision-themed modern utility clothing and discreet optical insignia','infiltrator':'Unobtrusive tailored urban clothing with understated accessories','saboteur':'Industrial utility jacket and abstract technical patch','hacker':'Personalized casual techwear and subtle digital accessories','technician':'Workwear with a distinctive tool-bag strap and protective collar','medic':'Clean modern field jacket, class medical symbol or satchel','strategist':'Sharp practical tailored clothes, individual planning motif','negotiator':'Distinct tailored contemporary formal or casual wear','mastermind':'Contemporary expressive layered clothing and distinctive refined individual detail'})

if __name__=='__main__':
    horror();arcane();olympus();arena();underworld()
