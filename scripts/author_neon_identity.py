#!/usr/bin/env python3
"""Original Neon Divide morphology, affiliations and immutable identity source data."""
import json,re,copy
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'modules/neon_divide';G=R/'modules/great_expedition';C=R/'modules/carnival_of_shadows'
def load(root,p):return json.loads((root/p).read_text())
def out(p,x):
 f=O/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
L={l:{} for l in ['en','de','fr','es','it']}
def tr(s,*t):
 for l,v in zip(L,[s,*t]):L[l][s]=v
 return s
CI='street_samurai urban_mercenary corporate_enforcer chrome_brawler tactical_marksman security_specialist bodyguard drone_commander neural_operative signal_hacker digital_analyst network_guardian cyber_intelligence_specialist virtual_duelist synthetic_controller signal_disruptor cybernetic_surgeon implant_engineer biotechnician field_medic robotics_engineer systems_technician augmentation_specialist drone_engineer corporate_negotiator information_broker urban_nomad underground_journalist bioadaptation_specialist synthetic_philosopher'.split()
S_RAW='''Humans|Menschen|Humains|Humanos|Umani|organic|Natural adult human anatomy, ordinary skin and eyes, absolutely no visible cybernetic parts or electronic markings|Market Resident: practical urban wear;Highrise Resident: understated tailored wear;Transit Resident: layered commuter attire;Garden Resident: plant-inspired fabrics;Workshop Resident: simple workwear;Perimeter Resident: weathered civilian travel clothing
Lightly Augmented Humans|Leicht augmentierte Menschen|Humains légèrement augmentés|Humanos ligeramente aumentados|Umani leggermente aumentati|augmented|Predominantly organic adult with precisely one small inherent technological accent chosen by subtype, no other inferred modifications|Temple Seam: tiny metallic temple seam;Optical Accent: one softly luminous artificial iris;Wrist Inlay: minimal inset wrist plate;Ear Interface: compact external ear interface;Neck Panel: one narrow decorative neck seam;Hand Accent: one small metallic finger sheath
Cyborgs|Cyborgs|Cyborgs|Cíborgs|Cyborg|augmented|Partially organic adult with selected inherent mechanical structure; retain natural face and organic tissue, never a full robot|Arm Assembly: one sculpted mechanical arm;Leg Assembly: one visible articulated mechanical lower limb;Torso Segment: fitted sculpted thoracic panel over organic body;Ocular Cluster: one artificial eye and small matching face panel;Spinal Harness: limited built-in metallic back outline;Shoulder Frame: one compact articulated shoulder assembly
Full Conversion Cyborgs|Vollkonversionscyborgs|Cyborgs intégralement convertis|Cíborgs de conversión completa|Cyborg a conversione totale|converted|Predominantly artificial body housing a former human consciousness, unmistakable engineered shell with only explicitly specified human features|Ceramic Shell: pale ceramic humanoid shell;Alloy Frame: layered metallic articulated silhouette;Softshell Conversion: engineered textile-like sheath over mechanical structure;Industrial Conversion: broad artificial frame with muted steel surfaces;Human Visage: sculpted recognizable adult face over artificial body;Articulated Conversion: angular lightweight synthetic frame
Androids|Androiden|Androïdes|Androides|Androidi|android|Entirely synthetic humanoid person, individually authored artificial construction rather than actual organic tissue or a generic human|Porcelain Android: glazed articulated ceramic plates;Alloy Android: brushed alloy sculptural limbs;Polymer Android: matte polymer body and panel contours;Expressive Android: adult-like sculpted face with subtle artificial seams;Crawler Android: distinctly nonhumanoid low articulated android chassis;Orbital Android: nonhumanoid levitating ring-shaped engineered android body
Synthetic Organisms|Synthetische Organismen|Organismes synthétiques|Organismos sintéticos|Organismi sintetici|bioform|Artificially created biomechanical organism, clearly distinct living engineered tissues and nonmetallic construction unless specified|Fibrous Organism: layered woven-looking living fibers;Silicate Organism: translucent mineral-like dermal plates;Gel Organism: softly translucent flexible tissue;Coral Organism: branching organic contours;Mycelial Organism: fine filamentous surface;Chitin Organism: smooth organic segmented shell
Bioengineered Humans|Biotechnologisch veränderte Menschen|Humains bio-modifiés|Humanos bioingenierizados|Umani bioingegnerizzati|organic|Adult organic human with precisely authored biological modifications, no mechanical implants, no shining circuitry|Pigment Adaptation: subtle unusual organic pigment;Dermal Adaptation: finely textured natural dermis;Ocular Adaptation: naturally unusual iris patterns;Fiber Adaptation: muscular but organic silhouette;Thermal Adaptation: natural dense hair and subtle organic skin detail;Sensory Adaptation: distinct organic ear contours
Clones|Klone|Clones|Clones|Cloni|organic|Individual natural adult organic human with unique features, not an identical copy of any existing person, no visible implants|First Generation: individually varied natural features and plain tailored clothes;Community Clone: practical communal civilian wear;Independent Clone: individual fashion and expressive face;Lab Graduate: clean minimal civilian clothing no lab equipment;Garden Clone: textured botanical fabric;Nomad Clone: layered functional outdoor attire
Transferred Minds|Übertragene Bewusstseine|Consciences transférées|Conciencias transferidas|Menti trasferite|converted|A distinct formerly embodied consciousness living in a selected engineered shell, no assumption of present organic flesh|Memory Vessel: sculpted adultlike artificial head;Glass Vessel: translucent artificial head shell with localized glow;Articulated Vessel: engineered humanoid with clearly separated joints;Compact Vessel: stout synthetic frame;Floating Vessel: nonhumanoid levitating artificial orb;Faceted Vessel: nonhumanoid polygonal artificial construct
Digital Entities|Digitale Entitäten|Entités numériques|Entidades digitales|Entità digitali|digital|Entirely fictional digital consciousness rendered as a nonhumanoid abstract visible signal, no human skin, no real interface code|Luminous Knot: knotted glowing soft signal bands;Pixel Swarm: constellation of bright invented pixel shapes;Prism Signal: floating facets of translucent signal geometry;Wave Entity: parallel curved glowing waveforms;Halo Cluster: overlapping floating rings;Memory Lattice: intricate luminous spatial lattice
Holographic Beings|Holografische Wesen|Êtres holographiques|Seres holográficos|Esseri olografici|digital|Clearly nonphysical holographic projection with translucent visible light planes, no actual human skin or mechanical body|Projected Figure: transparent adultlike silhouette;Ribbon Projection: floating band of vivid soft light;Kinetic Prism: floating intersecting transparent facets;Light Bloom: abstract flowerlike luminous folds;Echo Shape: multiple layered translucent silhouettes;Orb Projection: softly pulsing translucent sphere
Autonomous Machines|Autonome Maschinen|Machines autonomes|Máquinas autónomas|Macchine autonome|machine|Distinct intelligent nonhumanoid artificial machine, visibly engineered independent mechanical form, never a human in costume|Utility Crawler: compact nonhumanoid tracked structure;Hover Companion: nonhumanoid floating rounded shell;Articulated Walker: machine body on several jointed supports;Sensor Tower: compact upright machine with rounded sensor assembly;Orbital Frame: ring-shaped mobile machine;Service Platform: low broad mobile artificial platform'''
F_RAW='''Megacorporations|Megakonzerne|Mégacorporations|Megacorporaciones|Megacorporazioni|Research, resources and corporate influence|blue vertical glass emblem|resource_regen
Street Syndicates|Straßensyndikate|Syndicats de rue|Sindicatos callejeros|Sindacati di strada|Flexible tactics and improvised fictional technology|rust orange angular street emblem|initiative
Ghost Network|Geisternetzwerk|Réseau fantôme|Red fantasma|Rete fantasma|Fictional signal artistry and digital resilience|teal spectral wave emblem|status_accuracy
Chrome Legion|Chromlegion|Légion de chrome|Legión de cromo|Legione cromata|Engineered forms and mechanical resilience|silver segmented chrome emblem|defense
Organic Resistance|Organischer Widerstand|Résistance organique|Resistencia orgánica|Resistenza organica|Organic independence and biological adaptation|green unfurling leaf emblem|resistance
Synthetic Collective|Synthetisches Kollektiv|Collectif synthétique|Colectivo sintético|Collettivo sintetico|Artificial life, mutual care and coordination|violet geometric collective emblem|team_support
Black Market Federation|Schwarzmarktföderation|Fédération du marché noir|Federación del mercado negro|Federazione del mercato nero|Unusual experimental fictional designs|amber abstract mosaic emblem|accuracy
Neon Nomads|Neonnomaden|Nomades néon|Nómadas neón|Nomadi neon|Mobility and community independence|magenta cyan travel emblem|evasion
Biotech Consortium|Biotech-Konsortium|Consortium biotechnologique|Consorcio biotecnológico|Consorzio biotecnologico|Biological care and fictional adaptations|green and gold branching emblem|healing
Corporate Security|Konzernsicherheit|Sécurité corporative|Seguridad corporativa|Sicurezza aziendale|Protection and coordinated teamwork|navy geometric shield emblem|defense
Underground Clinics|Untergrundkliniken|Cliniques clandestines|Clínicas clandestinas|Cliniche sotterranee|Medicine and responsible technical care|warm white circular care emblem|healing
Digital Ascendants|Digitale Aufsteiger|Ascendants numériques|Ascendentes digitales|Ascendenti digitali|Digital consciousness and fictional manifestations|purple luminous ascending rings|status_resistance'''
S=[]
for row in S_RAW.splitlines():
 n,*v=row.split('|');sid=slug(n);s={ 'id':sid,'name':tr(n,*v[:4]),'body':v[4],'visual':v[5],'subs':[tuple(x.split(': ',1)) for x in v[6].split(';')]};assert len(s['subs'])==6;S.append(s)
SIDS=[s['id'] for s in S];F=[row.split('|') for row in F_RAW.splitlines()];FIDS=[slug(x[0]) for x in F]
HUM=['main_hand','off_hand','headwear','upper_body','outerwear','legwear','footwear','gloves','utility_belt','class_equipment','technical_accessory','personal_keepsake','protective_equipment'];DIG=['class_equipment','technical_accessory','personal_keepsake','interface_module','projection_focus'];MAC=['class_equipment','technical_accessory','personal_keepsake','protective_equipment','interface_module','external_frame','sensor_mount']
DIST='glass_district chrome_quarter neon_market lower_city synthetic_gardens signal_district old_metro industrial_basin biosector nomad_perimeter entertainment_mile null_zone'.split()
DCLS=[CI[i] for i in [7,8,9,10,11,12,13,14,15,21,23,24,25,27,29]];MCLS=[x for i,x in enumerate(CI) if i not in (16,18,19,24,28)]
app=load(C,'content/appearance.json');wt=lambda x:[{'value':v,'weight':1} for v in x]
app.update(origin=wt(DIST),headwear=wt(['none','plain soft cap','simple cloth headband','plain weather hood']),clothes=wt(['modest futuristic civilian jacket','tailored highrise urban clothing','layered raincoat','plain technical workwear','worn urban travel clothing','colorful independent streetwear','minimal synthetic fabric clothing']),accessory=wt(['none','plain fabric scarf','small geometric pendant','simple spectacles','fabric shoulder bag']),background=wt(['original futuristic megacity district','quiet residential street','neon-lit fictional community center','muted futuristic interior']),skin_detail=wt(['natural human skin detail','subtle fine lines','natural individual facial features']),hairstyle=wt(['neatly parted','short side-parted','natural curls','loose natural coils','soft wavy bun','short cropped','tidy brushed-back style','bald','braid']),personality=wt(['cheerful','gentle','reserved','playful','warm','curious','determined','mischievous','thoughtful','eccentric','disciplined','quietly ambitious','optimistic','pragmatic','patient','skeptical']),motivation=wt(['Build a welcoming neighborhood.','Learn another craft.','Support kind friends.','Protect individual autonomy.','Find a peaceful independent life.','Explore what identity means.']))
out('content/appearance.json',app);out('content/character_rules.json',load(G,'content/character_rules.json'))
OMIT=[k for k in app if k not in ('personality','motivation','moral_alignment','origin','supernatural_traits')];profiles={};forms={};sets={};rules=[];types={};DAMAGE='physical ballistic electrical thermal chemical digital kinetic biological energy'.split()
for i,s in enumerate(S):
 sid,n,b,visual=s['id'],s['name'],s['body'],s['visual'];non=b in ('digital','machine','bioform');allows=DCLS if b=='digital' else MCLS if b=='machine' else CI;slots=DIG if b=='digital' else MAC if b=='machine' else HUM if b!='bioform' else [*MAC,'main_hand','off_hand'];move=['float'] if b=='digital' else ['walk','float'] if b in ('machine','converted') else ['walk'];p=dict(name=n,species=sid,name_pool=sid,description=visual,portrait_hint=visual,actual_age_max=500,allowed_classes=allows,resistances={'digital':.07,'biological':-.04} if b=='organic' else {'biological':.06,'digital':-.04} if b in ('android','machine','converted','digital') else {'electrical':-.03,'physical':.035},status_resistances={},appearance={},subtypes=[],attribute_bonus={},growth_bonus={},portrait_pool_subtypes=True,portrait_pool_legacy=False,portrait_pool_forms=True,nonbiological=b in ('digital','android','machine','converted'))
 if non:p.update(portrait_pool_genderless=True,gender_weights={'unspecified':1})
 p['visual']=dict(anatomy=visual,composition='Centered square complete silhouette of exact authored nonhuman form.' if non else 'Centered square bust portrait of exact authored body construction.',nonhumanoid=non,genderless=non,omit_traits=OMIT if non else ['body_material','skin_detail','ears','shape','surface','texture','material','silhouette','motion','eyebrows'] if b in ('android','converted') else [],clothing='Only anatomically appropriate clothing or no clothing for nonhumanoid form.',lighting='Readable original neon city lighting and natural shadows, no trademarks.')
 for j,(sub,detail) in enumerate(s['subs']):
  vid=sid+'_'+slug(sub);native=sub+' — original body';v={'details':detail};ns=slots;nv=non or (sid in ('transferred_minds','androids') and j>=4);an=b if not nv or non else 'machine';ns=MAC if nv and not non else slots;mv=['float'] if sid in ('transferred_minds','androids') and j>=4 else ['float'] if b=='digital' else ['walk'];p['subtypes'].append(dict(id=vid,name=sub,taxon_id=sid,taxon_name=n,variant_kind='form',scientific_name='Fictional '+sub,weight=1,forms=[dict(value=native,weight=1)],traits=detail,portrait_hint=detail,visual={**v,'nonhumanoid':nv,'genderless':nv,'omit_traits':OMIT if nv else []},form_visuals={native:v},appearance={},resistances={},attribute_bonus={},growth_bonus={},anatomy_id=an,size_id='standard_scale',movement_ids=mv,habitat_ids=[DIST[i]],natural_slots=ns,**({'gender_weights':{'unspecified':1},'portrait_pool_genderless':True} if nv else {})))
 profiles[sid]=p;f=dict(id=sid,name=n,description=visual,theme=n,color=['#8de1c9','#a8e0f0','#c6bdff','#f2d6a5'][i%4],bonus_stat=['resistance','accuracy','attack','defense','accuracy','healing','hp','initiative','status_resistance','status_accuracy','evasion','defense'][i],bonus_two=.010,bonus_three=.015,bonus_four=.020,bonus_five=.025,set_id='form_'+sid,set_name=n+' Collection',name_pool=sid,icon_prompt='Centered original neon emblem of '+n+' construction, neutral gray, no text or logo.')
 forms[sid]=f;sets['form_'+sid]=dict(name=f['set_name'],theme=n+' anatomy',bonuses={'2':{'initiative':2},'4':{'defense':2,'accuracy':.007}},boss_only=True,faction_only=True,faction_id=sid);rules.append({'target':'class','when':{'faction':[sid]},'allow':allows});types[b]=dict(name=b.title(),allowed_movements=move,allowed_slots=slots,allowed_classes=CI if b=='machine' else allows)
out('content/species.json',profiles);out('content/anatomy.json',dict(enabled=True,types=types,sizes={'standard_scale':{'name':'Individual scale','modifiers':{}}},movements={k:{'name':k.title(),'modifiers':{}} for k in ('walk','float')},habitats={h:{'name':h.replace('_',' ').title(),'scene_ids':[h],'modifiers':{},'matched_modifiers':{},'movement_bonuses':{}} for h in DIST},origin_from_habitat=False,age_phases={'young_adult':'Young Adult','adult':'Adult','mature':'Mature'},class_requirements={}))
out('content/compatibility.json',{'version':1,'rules':rules})
restr={3:[SIDS[i] for i in (1,2,3,4,8,11)],4:[SIDS[i] for i in (0,6,7)],5:[SIDS[i] for i in (4,5,8,11)],8:[SIDS[i] for i in (0,1,5,6,7)],11:[SIDS[i] for i in (4,8,9,10)]};members=[];rep={}
for i,row in enumerate(F):
 n=tr(*row[:5]);d,m,st=row[5:];fid=FIDS[i];allowed=restr.get(i,SIDS);f=dict(id=fid,name=n,description=d,theme=m,color=['#64d6ea','#adc1ff','#adfac8','#e3c1ff'][i%4],bonus_stat=st if st not in ('resource_regen','team_support') else ('resistance' if i==0 else 'healing'),bonus_two=.022,bonus_three=.029,bonus_four=.036,bonus_five=.043,set_id='affiliation_'+fid,set_name=n+' Collection',icon_prompt='A single centered original invented future insignia: '+m+'. Neutral gray, no text, brands or existing logos.',relations={FIDS[(i+1)%12]:'Temporary fictional neighborhood agreements.',FIDS[(i+6)%12]:'Different visions of the future.'});rep[fid]=f;members.append(dict(id=fid,name=n,classes=CI,species=allowed,weight=1,description=d,icon_prompt=f['icon_prompt']))
base=load(G,'content/factions.json');base.update(factions=forms,sets=sets,assignment='explicit',label='Body form',label_plural='Body forms',group_label='Body form',reputation_dimension='affiliation',reputation_factions=rep,weights={s:4 if s=='humans' else 1 for s in SIDS},tiers=[[0,'Visitor'],[15,'Contact'],[50,'Associate'],[120,'Trusted Ally'],[250,'Community Leader'],[450,'Neon Legend']]);base['shop_supplies'].update(name='Community Supply Case',materials={'technical_components':4,'biotech_resources':3,'smart_fabric':3,'polymer':2});out('content/factions.json',base)
nam=load(G,'names/names.json');base_human=copy.deepcopy(nam['pools']['humans']);aliases=['Afterglow','Quiet Signal','Northlight','Aster','Copper Sky','Blue Thread','Glass Tide','Soft Echo','Daybreak','Silver Rain','Nova Vale','Violet Line','Pale Current','Ember Lane','Starling','Mosaic','Open Sky','Nightglass','City Bloom','Bright Path'];pools={}
for i,s in enumerate(S):
 sid=s['id'];p=copy.deepcopy(base_human)
 if s['body'] in ('android','machine','digital','bioform'):
  first=['Aeri','Aven','Coda','Dara','Eko','Fenn','Glint','Hale','Iri','Jora','Kiro','Luma','Mori','Nera','Oryn','Pavo','Quill','Rell','Sola','Tavi','Venn','Wren','Xia','Yori','Zia'];last=['Axis','Bloom','Chord','Delta','Echo','Facet','Gleam','Horizon','Ion','Jade','Knot','Lattice','Mosaic','Nova','Orbit','Prism','Quanta','Relay','Signal','Thread','Umbra','Vale','Wave','Zenith'];p=dict(first=first,last=last,first_female=first,first_male=first,first_nonbinary=first,name_mode='pair')
 p.update(alias=aliases,naming_convention='Retain assigned independent invented future city identity.');pools[sid]=p
out('names/names.json',{**base_human,'pools':pools,'name_mode':'pair','pool_policy':'strict','alias_policy':'deterministic','alias_probability':.2,'alias':aliases})
out('content/groupings.json',[dict(id='affiliation',name=tr('Affiliation','Zugehörigkeit','Affiliation','Afiliación','Affiliazione'),members=members),dict(id='home_origin',name='Home district',members=[dict(id=h,name=h.replace('_',' ').title(),species=SIDS) for h in DIST])])
# Distinct bounded battle and development effects, with authored conditions.
TRAITS='''Cybernetic Affinity|Kybernetische Affinität
Neural Efficiency|Neuronale Effizienz
Natural Reflexes|Natürliche Reflexe
Organic Resilience|Organische Widerstandskraft
Heat Tolerant|Hitzetolerant
Mechanical Intuition|Mechanische Intuition
Synthetic Precision|Synthetische Präzision
Digital Awareness|Digitales Bewusstsein
Adaptive Biology|Adaptive Biologie
High Compatibility|Hohe Kompatibilität
Loyal Companion|Treuer Gefährte
Overclock Enthusiast|Übertaktungsfan
Independent Thinker|Unabhängiger Denker
Experimental Design|Experimentelles Design
Technological Skeptic|Technikskeptiker
Efficient Power Usage|Effizienter Energieverbrauch
Systems Fragility|Systemanfälligkeit
Urban Survivor|Stadtüberlebenskünstler
Quiet Analyst|Stiller Analyst
Patient Mentor|Geduldiger Mentor
Careful Mechanic|Sorgfältiger Mechaniker
Tireless Helper|Unermüdlicher Helfer
Optimistic Outlook|Optimistische Sicht
Steady Hands|Ruhige Hände
Sharp Memory|Scharfes Gedächtnis
Gentle Humor|Sanfter Humor
Circuit Empathy|Schaltkreis-Empathie
Unusual Perspective|Ungewöhnliche Perspektive
Community Builder|Gemeinschaftsstifter
Pragmatic Response|Pragmatische Reaktion
Trusted Partner|Verlässlicher Partner
Calm Under Pressure|Gelassen unter Druck
Urban Navigator|Stadtkenner
Measured Judgment|Besonnenes Urteil
Attention to Detail|Sinn für Details
Cautious Experimenter|Vorsichtiger Experimentator
Original Inventor|Origineller Erfinder
Persistent Student|Hartnäckiger Schüler
Stray Companion|Umherziehender Begleiter
Precise Timing|Präzises Timing
Soft-Spoken Leader|Leise Führung
Resilient Frame|Robuster Rahmen
Thoughtful Caregiver|Umsichtiger Betreuer
Signal Listener|Signalhörer
Bright Curiosity|Lebhafte Neugier
Flexible Mind|Flexibler Verstand
Organic Purist|Organischer Purist
Gentle Synth|Sanfter Synth
Quiet Determination|Stille Entschlossenheit
Fickle Focus|Schwankender Fokus
Stable Identity|Stabile Identität
Novel Viewpoint|Neuartiger Blickwinkel
Friendly Stranger|Freundlicher Fremder
Long Memory|Langes Gedächtnis
Improvisational Artist|Improvisationskünstler
Resourceful Neighbor|Einfallsreicher Nachbar
Patient Observer|Geduldiger Beobachter
Prudent Explorer|Umsichtiger Entdecker
Honest Negotiator|Ehrlicher Verhandler
Meticulous Technician|Akribischer Techniker
Fragile Confidence|Zerbrechliches Selbstvertrauen
Restless Ambition|Rastloser Ehrgeiz
Imperfect Timing|Unvollkommenes Timing
Heavy Frame|Schwerer Rahmen
Signal Fatigue|Signalmüdigkeit
Slow Recovery|Langsame Erholung
Overeager Learner|Übereifriger Schüler
Solitary Focus|Einsamer Fokus
Shared Purpose|Gemeinsamer Zweck
Community Guardian|Gemeinschaftswächter
Careful Steward|Sorgfältiger Verwalter
Steady Charge|Stabile Ladung
Resolute Organic|Entschlossener Organischer
Luminous Presence|Leuchtende Präsenz
Resilient Network|Belastbares Netzwerk
Practical Artist|Praktischer Künstler
Quiet Initiative|Stille Initiative
Adaptable Shell|Anpassungsfähige Hülle
Patient Researcher|Geduldiger Forscher
Open Mind|Offener Geist
Wary Optimist|Vorsichtiger Optimist
Resourceful Traveler|Einfallsreicher Reisender
Kindhearted Rival|Gutherziger Rivale
Thoughtful Engineer|Nachdenklicher Ingenieur'''.splitlines()
keys=['resource_regen','accuracy','initiative','resistance','defense','status_accuracy','crit','status_resistance','hp','xp','team_synergy','attack','support_healing','expedition_reward','team_support','evasion','low_hp_damage','low_hp_healing','crit_damage'];trait_rows=[]
for i,line in enumerate(TRAITS):
 n,de=line.split('|');tr(n,de);k=keys[i%len(keys)];q=keys[(i//len(keys)+i*3+1)%len(keys)];q=keys[(keys.index(q)+1)%len(keys)] if q==k else q;e={k:round(.022+(i%7)*.004,3),q:round(.014+(i%9)*.003,3)}
 special=[{'resource_regen':.06,'defense':.016},{'resource_regen':.09,'status_resistance':.014},{'initiative':.045,'evasion':.02},{'resistance:digital':.08,'hp':.03},{'resistance:thermal':.08,'status_resistance':.026},{'support_healing':.07,'accuracy':.02},{'accuracy':.044,'crit':.017},{'resistance:digital':.07,'status_resistance':.032},{'hp':.044,'low_hp_healing':.052},{'resource_regen':.04,'xp':.045},{'team_synergy':.046,'team_support':.024},{'attack':.055,'resistance:thermal':-.055},{'status_resistance':.042,'resistance:digital':.033},{'crit_damage':.055,'resource_regen':.044},{'resistance:digital':.055,'low_hp_healing':.05},{'resource_regen':.105,'initiative':.018},{'defense':-.027,'resistance:electrical':-.055},{'expedition_reward':.07,'resistance:chemical':.04}]
 if i<len(special):e=special[i]
 if i in (49,60,61,62,63,64,65,66,67):e[q]=-e[q]
 gate={0:[*SIDS[1:5],SIDS[8]],3:[SIDS[0],SIDS[6],SIDS[7]],6:[SIDS[4],SIDS[11]],8:[SIDS[5],SIDS[6]],14:[SIDS[0],SIDS[6],SIDS[7]],46:[SIDS[0],SIDS[6],SIDS[7]],47:[SIDS[4],SIDS[5]],63:[SIDS[2],SIDS[3],SIDS[11]],72:[SIDS[0],SIDS[6],SIDS[7]],73:[SIDS[9],SIDS[10]]}.get(i,[])
 desc=n+': '+', '.join(a.replace('_',' ')+f' {v*100:+.1f}%' for a,v in e.items())+'.';dede=de+': '+', '.join(a.replace('_',' ')+f' {v*100:+.1f}%' for a,v in e.items())+'.';tr(desc,dede);trait_rows.append(dict(id='neon_trait_'+slug(n),name=n,name_de=de,description=desc,description_de=dede,kind='mixed' if min(e.values())<0<max(e.values()) else 'negative' if max(e.values())<0 else 'positive',effects=e,weight=1,classes=[],species=gate,subtypes=[],factions=[],groups={},excludes=[]))
assert len(trait_rows)>=80
out('content/individualization.json',dict(traits_enabled=True,potential_enabled=True,include_biography=True,traits=trait_rows));out('content/chronicle.json',dict(enabled=True,llm_enabled=True,events=['recruited','first_victory','rank_advanced','nemesis_defeated','chapter_completed','personal_challenge','ability_mastered','class_mastery','neon_body_modification']))
cfg=dict(enabled=True,year=2186,affiliation_dimension='affiliation',origin_dimension='home_origin',visible_forms=[SIDS[i] for i in (0,1,2,3,4,6,7,8)],long_lived=[SIDS[i] for i in (1,2,3,4,6,8)],older_classes=[CI[i] for i in (12,16,17,18,20,24,29)],younger_classes=[CI[i] for i in (0,1,3,26)],professions=['Community gardener','Transit attendant','Research librarian','Clothing designer','Workshop apprentice','Neighborhood volunteer','Clinic assistant','Cafe attendant','Independent artisan','Housing coordinator','Amateur musician','Public storyteller'],artificial_professions=['Independent service companion','Community archive assistant','Synthetic workshop resident','Local educator','Original fictional art construct','Transit station caretaker'],social_backgrounds=['Ordinary district family','Independent cooperative','Public education community','Communal housing block','Small neighborhood workshop','Privately educated resident','Travelling community','Independent civic association'],technology_attitudes=['Curious but cautious','Enthusiastic about new possibilities','Prefers organic life','Skeptical about unnecessary alterations','Comfortable with existing form','Concerned about unequal access','Pragmatic and independent'],modification_motives=['Values bodily autonomy','Prefers familiar appearance','Wants equal access to care','Seeks a new creative experience','Content with present body','Protects long-term independence','Considers only voluntary changes'],convictions=['People deserve equal dignity regardless of construction.','Identity should be self-defined.','Every community deserves dependable care.','Friendship matters more than prestige.','Useful technology should serve ordinary people.','Personal choices should remain voluntary.'],ai_attitudes=['Treats artificial persons as neighbors','Curious about unfamiliar minds','Values informed personal consent','Prefers to learn before deciding','Enjoys cooperation across forms','Believes individual dignity is not material-dependent'],goals=['Open a small local gathering place.','Finish an original creative project.','Reconnect with old friends.','Make affordable care available.','Learn an unfamiliar art.','Travel the city for pleasure.','Help a new community flourish.','Lead a quiet independent life.'],identity_views=['Continuity of memories','Self-chosen relationships','Personal convictions and choices','Shared experiences','Freedom to change or remain unchanged','A distinct individual perspective'],conditions=['Carefully maintained','Ordinary signs of age','Recently refurbished original shell','Well-loved original surfaces','Visible benign cosmetic wear'],development_stages=['Established independent design','Mature self-directed development','Early independent exploration','Well-tested original form'],species_origins={s['id']:s['visual'] for s in S})
out('content/neon_identity.json',cfg)
for row in [('Neon identity','Neon-Identität','Identité néon','Identidad neón','Identità neon'),('Original body form','Ursprüngliche Körperform','Forme corporelle initiale','Forma corporal original','Forma corporea originale'),('Current body form','Aktuelle Körperform','Forme corporelle actuelle','Forma corporal actual','Forma corporea attuale'),('Visible age','Sichtbares Alter','Âge apparent','Edad aparente','Età apparente'),('Actual age','Tatsächliches Alter','Âge réel','Edad real','Età reale'),('Manufacture year','Herstellungsjahr','Année de fabrication','Año de fabricación','Anno di fabbricazione'),('Original profession','Ursprünglicher Beruf','Profession initiale','Profesión original','Professione originale'),('Home district','Heimatbezirk','Quartier d’origine','Distrito de origen','Distretto d’origine'),('Social background','Sozialer Hintergrund','Milieu social','Contexto social','Contesto sociale'),('Technology attitude','Technikhaltung','Attitude technologique','Actitud tecnológica','Atteggiamento tecnologico'),('Modification motivation','Motivation zur Modifikation','Motivation de modification','Motivación para modificar','Motivazione alle modifiche'),('Personal conviction','Persönliche Überzeugung','Conviction personnelle','Convicción personal','Convinzione personale'),('Relationship to AI','Verhältnis zur KI','Relation à l’IA','Relación con IA','Rapporto con IA'),('Former affiliation','Frühere Zugehörigkeit','Ancienne affiliation','Afiliación anterior','Affiliazione precedente'),('Personal goal','Persönliches Ziel','Objectif personnel','Objetivo personal','Obiettivo personale'),('Identity perspective','Identitätsverständnis','Vision de l’identité','Perspectiva de identidad','Visione dell’identità'),('Physical condition','Körperlicher Zustand','État physique','Estado físico','Condizione fisica'),('Development stage','Entwicklungsstufe','Stade de développement','Etapa de desarrollo','Fase di sviluppo'),('Installed visible modifications','Installierte sichtbare Modifikationen','Modifications visibles installées','Modificaciones visibles instaladas','Modifiche visibili installate'),('Body modification','Körpermodifikation','Modification corporelle','Modificación corporal','Modifica corporea')]:tr(*row)
(R/'scripts/neon-identity-locales.json').write_text(json.dumps(L,ensure_ascii=False,indent=2)+'\n')
print('Neon identity',len(S),sum(len(s['subs']) for s in S),len(F),len(trait_rows))
