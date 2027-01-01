#!/usr/bin/env python3
"""The Grand Debate: an original inclusive fictional Greek academy RPG.
All numerical values are fictional; no physical conflict, objective ranking
of schools, invented historical quotations, or claims of real intelligence."""
import copy,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/the-grand-debate'; OLD=ROOT/'modules/dead-mans-frontier'
def orig(k): return json.loads((OLD/k).read_text())
def save(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def title(s):return s.replace('_',' ').title()
de={};fr={};es={};it={}
def tr(e,g=None,f=None,s=None,i=None):
 de[e]=g or e;fr[e]=f or e;es[e]=s or e;it[e]=i or e;return e
palette=['#b8a47f','#bd8578','#83a8a4','#91a17e','#a8a0b7','#c2ad92','#a9b5b4','#b1a089','#cabb9c','#be8f72','#bd9da8','#b89966']
C=[
('Logician','Logiker','damage','controller','logic deduction','intelligence discipline perception','Connects authored premises and conclusions through formal validity.','original geometric tablet and thoughtfully arranged classical garment'),
('Dialectician','Dialektiker','controller','support','deduction reflection','intelligence willpower charisma','Builds and reviews structured exchanges.','quiet natural earth-toned garment and open wax tablet'),
('Rhetorician','Rhetoriker','damage','support','rhetoric reflection','charisma intelligence perception','Presents ideas and gains audience influence separately from validity.','well-kept classical Greek himation and confident expressive posture'),
('Skeptic','Skeptiker','controller','support','logic reflection','perception intelligence willpower','Examines claims and suspends unearned judgment.','modest travel garment and reflective expression'),
('Provocateur','Provokateur','controller','damage','rhetoric logic','charisma perception agility','Raises challenging questions and tests unsupported advantages.','individual simple chiton and animated but peaceful expression'),
('Natural Philosopher','Naturphilosoph','controller','support','observation induction','perception intelligence discipline','Contributes observations and evidence to bounded argument structures.','simple outdoors classical garment and botanical study motif'),
('Mathematician','Mathematiker','damage','controller','logic deduction','intelligence perception discipline','Applies formal patterns and checks their assumptions.','original wax tablet with abstract geometric ornament'),
('Geometer','Geometer','damage','controller','deduction analogy','intelligence dexterity discipline','Constructs reproducible staged proofs.','peaceful scholarly garment and decorative bronze compass motif'),
('Ethicist','Ethiker','support','controller','ethics reflection','willpower charisma intelligence','Explores competing values using fictional structured deliberation.','quiet warm-toned mantle and reflective expression'),
('Metaphysician','Metaphysiker','damage','support','logic analogy','willpower intelligence perception','Explores abstract principles without claiming a final answer to open questions.','modest scholarly garment and abstract geometric motif'),
('Epistemologist','Erkenntnistheoretiker','controller','support','logic observation','intelligence perception discipline','Examines whether claims have sufficient support.','original notebook-like wax tablet and attentive gaze'),
('Historian','Historiker','support','controller','induction analogy','intelligence perception charisma','Connects authored comparative examples without inventing real historical facts.','period-inspired garment and sealed archival scroll'),
('Mediator','Mediator','healer','support','ethics reflection','charisma willpower discipline','Restores Resolve and builds shared understanding.','calm warm garment and approachable expression'),
('Teacher','Lehrer','healer','support','reflection logic','charisma intelligence willpower','Shares Insight and brings supportive learners into an argument.','plain classical scholarly clothing and one closed writing tablet'),
('Mentor','Mentor','tank','healer','reflection ethics','charisma willpower discipline','Encourages steady, bounded development and composure.','warm layered classical garment with a thoughtful posture'),
('Orator','Redner','damage','support','rhetoric ethics','charisma perception willpower','Builds audience influence and publicly presents authored conclusions.','elegant public-speaking attire in warm colors'),
('Scholar','Gelehrter','support','controller','observation logic','intelligence discipline perception','Manages finite Evidence, Insight and team support.','simple scholarly mantle and modest collection of scrolls'),
('Poet','Dichter','support','damage','analogy rhetoric','charisma willpower perception','Uses expressive analogy and audience influence.','earth-toned original garment and small scroll, expressive gaze'),
('Archivist','Archivist','support','controller','observation reflection','intelligence discipline perception','Preserves and reconnects authored arguments.','plain ivory garment and neatly rolled original scroll'),
('Questioner','Fragender','controller','support','logic reflection','perception charisma intelligence','Asks questions and checks assumptions without automatic invalidation.','worn simple chiton and curious expression'),
('Systematic Thinker','Systematiker','controller','damage','deduction logic','intelligence discipline perception','Strengthens coherent staged argument structures.','neatly arranged mantle and structured wax tablet motif'),
('Free Thinker','Freidenker','damage','support','analogy reflection','intelligence agility charisma','Corrects and changes positions with flexible game tactics.','individual modest traveler garment and relaxed posture'),
('Astronomer','Astronom','controller','support','observation induction','perception intelligence discipline','Observes patterns and collects evidence through authored stages.','scholarly cloak and abstract astronomical ornament'),
('Political Philosopher','Politischer Philosoph','support','controller','ethics rhetoric','charisma intelligence discipline','Explores public deliberation and alternative objectives.','classic public forum attire and original parchment motif'),
('Legal Thinker','Rechtsdenker','controller','support','logic ethics','intelligence perception discipline','Examines definitions, rules and disagreements.','calm formal classical robe and original wax tablet'),
('Moral Critic','Moralkritiker','controller','damage','ethics logic','willpower perception intelligence','Checks ethical consistency without assigning automatic moral authority.','modest plain classical garment, attentive demeanor'),
('Analogy Master','Analogienmeister','damage','support','analogy induction','charisma intelligence perception','Connects suitable examples while keeping analogies distinct from proof.','original classical scholar mantle with two abstract motifs'),
('Empirical Observer','Empirischer Beobachter','controller','support','observation induction','perception intelligence dexterity','Provides checks and observations using predefined evidence.','natural linen garment and small botanical study scroll'),
('Contemplative','Kontemplativer Denker','healer','tank','reflection ethics','willpower discipline endurance','Restores composure and maintains patience.','simple peaceful garment in olive and earth tones'),
('Interdisciplinary Scholar','Interdisziplinärer Gelehrter','support','controller','logic analogy','intelligence charisma perception','Connects complementary perspectives and finite resources.','layered original classical scholarly garment and scroll motif')]
CIDS=[slug(c[0]) for c in C]
F=[
('stoics','Stoics','Stoiker','Historically inspired emphasis on virtue, rational judgment and self-control. This fictional academy favors steady composure and resistance.','olive branch within a calm concentric ring','status_resistance'),
('cynics','Cynics','Kyniker','Historically inspired independence from conventional status and material excess. This fictional school favors candid challenges.','simple clay cup and open circle','status_accuracy'),
('skeptics','Skeptics','Skeptiker','Historically inspired critical examination and suspension of unsupported judgment. Fictional members favor checks and alternatives.','balanced question-shaped abstract spiral','accuracy'),
('epicureans','Epicureans','Epikureer','Historically inspired pursuit of tranquility, friendship and considered desires. This fictional circle favors restoration and cooperation.','paired olive sprigs in a garden arch','healing'),
('platonists','Platonists','Platoniker','Historically inspired interest in knowledge, forms and abstract principles. The fictional academy favors structured arguments.','marble geometric arch and abstract ideal shape','status_accuracy'),
('peripatetics','Peripatetics','Peripatetiker','Historically inspired investigation, classification and logical reasoning. The fictional study circle favors observation.','column and small scroll under a walking path motif','accuracy'),
('pythagoreans','Pythagoreans','Pythagoreer','Historically inspired interest in number, harmony and structured relationships. Fictional members value patterns and cooperation.','interlocking geometric triangles and bronze circle','initiative'),
('atomists','Atomists','Atomisten','Historically inspired investigation of natural explanations and material composition. Fictional members favor evidence-based discussion.','small repeated abstract circles and pottery motif','status_accuracy'),
('eleatics','Eleatics','Eleaten','Historically inspired questions about being and consistency. The fictional academy favors enduring argumentative positions.','single unbroken bronze ring','defense'),
('heracliteans','Heracliteans','Herakliteer','Historically inspired inquiry into change and opposites. Fictional scholars adapt to changing discussion perspectives.','two river curves forming a balanced oval','initiative'),
('cyrenaics','Cyrenaics','Kyrenaiker','Historically inspired focus on individual present experience. Fictional members value attentive flexible responses.','sunlit simple shell and open hand-shaped abstraction','evasion'),
('sophists','Sophists','Sophisten','Historically inspired diverse teaching traditions of public speech and rhetoric. Fictional members pursue audience communication; popularity is distinct from truth.','open scroll and stylized forum arch','crit')]
FIDS=[x[0] for x in F]
# All demographic origins are independent. Narrow compatibility rules reflect
# fictional curricular specialization, not a judgment of philosophical merit.
denied={'stoics':{'provocateur'},'cynics':{'systematic_thinker'},'skeptics':{'orator'},'epicureans':{'provocateur'},'platonists':{'empirical_observer'},'peripatetics':{'poet'},'pythagoreans':{'political_philosopher'},'atomists':{'metaphysician'},'eleatics':{'free_thinker'},'heracliteans':{'legal_thinker'},'cyrenaics':{'metaphysician'},'sophists':{'astronomer'}}
factions={};sets={};rules=[];synergies=[]
for i,(id,n,g,desc,motif,stat) in enumerate(F):
 tr(n,g)
 factions[id]={'id':id,'name':n,'description':desc,'theme':motif,'color':palette[i],'bonus_stat':stat,'bonus_two':.018,'bonus_three':.025,'bonus_four':.034,'bonus_five':.042,'set_id':'school_'+id,'set_name':n+' Study Set','name_pool':'hellenic','icon_prompt':'Centered original classical Greek philosophical circle emblem: '+motif+', medium gray, no text','relations':{FIDS[(i+3)%12]:'Shares some study methods while retaining distinct views.',FIDS[(i+7)%12]:'Maintains respectful disagreement about shared questions.'}}
 sets['school_'+id]={'name':n+' Study Set','theme':motif,'bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.007}},'boss_only':True,'faction_only':True,'faction_id':id}
 rules.append({'target':'class','when':{'faction':[id]},'allow':[c for c in CIDS if c not in denied[id]]})
 synergies.append({'id':'debate_school_'+id,'name':n+' Study Circle','description':'Two scholars of this fictional academy share a bounded cooperation bonus, not superior truth.','groups':[],'faction_groups':[[id]],'distinct_classes':0,'distinct_factions':0,'faction_min':2,'effects':[{'type':'stat','stat':stat,'power':.018}]})
for a,b,stat in [('logician','dialectician','status_accuracy'),('skeptic','questioner','accuracy'),('rhetorician','orator','initiative'),('natural_philosopher','empirical_observer','accuracy'),('mathematician','geometer','status_accuracy'),('ethicist','mediator','healing'),('mentor','teacher','defense'),('archivist','historian','resistance'),('scholar','interdisciplinary_scholar','initiative'),('epistemologist','legal_thinker','status_accuracy'),('contemplative','poet','healing'),('free_thinker','analogy_master','evasion'),('political_philosopher','moral_critic','status_resistance'),('astronomer','systematic_thinker','accuracy')]:
 synergies.append({'id':'debate_pair_'+a+'_'+b,'name':title(a)+' & '+title(b),'description':'Complementary scholars share a small tactical advantage within this fictional debate.','groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.023}]})
fd=orig('content/factions.json');fd.update(factions=factions,sets=sets,weights={s:1 for s in FIDS},label='Philosophical School',label_plural='Philosophical Schools',group_label='Philosophical School',tiers=[[0,'Visitor'],[15,'Attendee'],[50,'Fellow Student'],[120,'Recognized Scholar'],[250,'Respected Colleague'],[450,'Distinguished Thinker']],shop_supplies={'id':'supplies','name':'Study Material Bundle','tier':1,'cost':4,'kind':'materials','materials':{'papyrus_sheets':5,'wax_tablets':4,'writing_ink':2,'olive_branches':1}})
for k in ('reputation_dimension','reputation_factions'):fd.pop(k,None)
save('content/factions.json',fd);save('content/compatibility.json',{'version':1,'rules':rules});save('content/synergies.json',synergies)
DAMAGE=['deduction','induction','analogy','observation','ethics','rhetoric','logic','reflection']
for e,g,f,s,ii in [('deduction','Deduktion','Déduction','Deducción','Deduzione'),('induction','Induktion','Induction','Inducción','Induzione'),('analogy','Analogie','Analogie','Analogía','Analogia'),('observation','Beobachtung','Observation','Observación','Osservazione'),('ethics','Ethik','Éthique','Ética','Etica'),('rhetoric','Rhetorik','Rhétorique','Retórica','Retorica'),('logic','Logik','Logique','Lógica','Logica'),('reflection','Reflexion','Réflexion','Reflexión','Riflessione')]:tr(e,g,f,s,ii)
resources=[]
for id,n,g,col,max_,sta,regen in [('evidence','Evidence','Evidenz','#b8a079',10,4,1),('insight','Insight','Erkenntnis','#89a6a4',10,4,1),('coherence','Coherence','Konsistenz','#92a180',20,8,1),('focus','Focus','Konzentration','#c2b5a2',10,7,2)]:
 resources.append({'id':id,'name':tr(n,g),'color':col,'max':max_,'start':sta,'regen':regen,'action_gain':0,'regen_timing':'round','description':'Finite fictional debate resource; not a measure of real intelligence or truth.','icon_prompt':'Single original classical ivory and terracotta scholarly motif for '+n+', centered neutral gray, no text'})
save('content/combat_resources.json',{'definitions':resources,'classes':{x:[r['id'] for r in resources] for x in CIDS},'groups':{'faction':{}},'default':[r['id'] for r in resources],'ap_mode':'both'})
classes=[]
roles={'damage':'Argumentation','controller':'Inquiry','support':'Collaboration','healer':'Composure','tank':'Resilience'}
for i,(n,g,role,second,types,attrs,description,vis) in enumerate(C):
 id=CIDS[i];typ,typ2=types.split();tr(n,g);stat='defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'
 resource='evidence' if id in ('logician','mathematician','geometer','natural_philosopher','empirical_observer','astronomer') else 'insight' if role in ('controller','support','healer') else 'focus'
 classes.append(dict(id=id,name=n,role=role,secondary_role=second,role_label=roles[role],description=description+' Numerical values are fictional game mechanics.',preferred=attrs.split(),tags=[typ,typ2,role,'debate'],mastery=[n+' Mastery','taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role=='support' else 'damage',stat],icon='book-open',portrait_hint=vis,icon_prompt='Single centered original classical scholarly emblem for '+n+'; abstract '+typ+' motif, medium neutral gray, no writing or weapons',gear_recommendation='Compatible study materials, scrolls and classical scholarly accessories.',resource=resource,allowed_factions=[f for f in FIDS if id not in denied[f]]))
save('content/classes.json',classes);save('content/mastery.json',{c['id']:c['mastery'] for c in classes});save('content/damage_types.json',DAMAGE)
for x in ('balancing','rarity','character_rules','chronicle'):save('content/'+x+'.json',orig('content/'+x+'.json'))
# All opposition effects model position, coherence and participation within a
# structured fictional discussion. No injury or impairment of real persons.
STATUS=[
('stunned','Pause to Reconsider','Prüfpause','negative','logic',{},0,0,{'stun':True}),
('weakened','Unpersuasive','Wenig überzeugend','negative','rhetoric',{'attack':-.12},0,0,{}),
('exposed','Unexamined Assumption','Ungeprüfte Annahme','negative','logic',{'defense':-.12},0,0,{}),
('marked','Premise Identified','Prämisse erkannt','negative','deduction',{'damage_taken':.09},0,0,{}),
('slowed','Delayed Conclusion','Verzögerte Schlussfolgerung','negative','reflection',{'initiative':-.14},0,0,{}),
('silenced','Presentation Pause','Vortragspause','negative','rhetoric',{},0,0,{'silence':True}),
('blinded','Unclear Assessment','Unklare Beurteilung','negative','observation',{'accuracy':-.12},0,0,{}),
('feared','Under Discussion','In Diskussion','negative','ethics',{'attack':-.10,'accuracy':-.07},0,0,{}),
('guarded','Carefully Reasoned','Sorgfältig begründet','positive','logic',{'defense':.13},0,0,{}),
('inspired','Inspired','Inspiriert','positive','analogy',{'attack':.07,'accuracy':.04},0,0,{}),
('fortified','Steadfast','Standhaft','positive','reflection',{'defense':.15},0,0,{}),
('warded','Considered Position','Überlegte Haltung','positive','ethics',{'status_resistance':.12},0,0,{}),
('regenerating','Regaining Composure','Fassung wiederfinden','positive','reflection',{},0,.026,{}),
('haste','Clear Presentation','Klarer Vortrag','positive','rhetoric',{'initiative':.14},0,0,{}),
('cloaked','Quiet Reflection','Stille Reflexion','positive','reflection',{'evasion':.12},0,0,{}),
('temporary_immunity','Brief Deliberation','Kurze Überlegung','positive','logic',{},0,0,{'immunity':True}),
('coherent','Coherent','Konsistent','positive','logic',{'defense':.08,'status_resistance':.06},0,0,{}),
('evidence_ready','Evidence Ready','Evidenz bereit','positive','observation',{'accuracy':.055,'status_accuracy':.07},0,0,{}),
('insightful','Insightful','Erkenntnisreich','positive','reflection',{'status_accuracy':.08},0,0,{}),
('composure','Composure','Fassung','positive','reflection',{'damage_taken':-.09,'status_resistance':.08},0,0,{}),
('questioned','Questioned','Hinterfragt','negative','logic',{'status_resistance':-.08},0,0,{}),
('reflective','Reflective','Reflektiert','positive','reflection',{'initiative':.03},0,.012,{}),
('clarified','Clarified','Geklärt','positive','deduction',{'accuracy':.08,'status_resistance':.04},0,0,{}),
('consensus','Consensus','Übereinstimmung','positive','ethics',{'status_resistance':.08,'defense':.07},0,0,{}),
('rhetorical','Rhetorical Momentum','Rhetorischer Schwung','positive','rhetoric',{'initiative':.08,'evasion':.03},0,0,{}),
('uncertain','Uncertain','Unsicher','negative','logic',{'accuracy':-.08,'status_accuracy':-.06},0,0,{}),
('contradiction','Inconsistent Claim','Inkonsistente Behauptung','negative','logic',{'defense':-.09,'evasion':-.05},0,0,{}),
('reconsidering','Reconsidering','In Überprüfung','positive','reflection',{'evasion':.05},0,0,{}),
('focused','Focused','Fokussiert','positive','logic',{'accuracy':.09,'crit':.05},0,0,{}),
('counterattack','Responsive Argument','Erwiderungsargument','positive','logic',{},0,0,{'counter':True}),
('reassured','Reassured','Beruhigt','positive','ethics',{'status_resistance':.08},0,.01,{}),
('disarmed','Revising Position','Position überarbeiten','negative','logic',{'attack':-.08},0,0,{}),
('rooted','Returning to Premise','Rückkehr zur Prämisse','negative','deduction',{'initiative':-.12,'evasion':-.05},0,0,{}),
('shaken','Doubted','Bezweifelt','negative','logic',{'accuracy':-.05,'initiative':-.08},0,0,{}),
('burning','Demanding Argument','Anspruchsvolles Argument','negative','logic',{},.020,0,{}),
('bleeding','Unresolved Question','Offene Frage','negative','reflection',{},.016,0,{}),
('poisoned','Unsettled Definition','Ungeklärte Definition','negative','logic',{},.018,0,{}),
('shielded','Supported Position','Gestützte Position','positive','ethics',{'damage_taken':-.09},0,0,{}),
('empowered','Supported Conclusion','Gestützte Schlussfolgerung','positive','deduction',{'attack':.10},0,0,{}),
('restoring','Composed','Gefasst','positive','reflection',{},0,.02,{}),
('blessed','Encouraged','Ermutigt','positive','ethics',{'defense':.06,'status_resistance':.08},0,0,{}),
('charged','Evidence Reserve','Evidenzreserve','positive','observation',{'attack':.08},0,0,{'resource_condition':{'resource':'evidence','min':2}}),
('shadowed','Considering Alternatives','Alternativen erwägen','positive','analogy',{'initiative':.07,'evasion':.06},0,0,{})]
FALLACIES=[
('circular_reasoning','Circular Reasoning','Zirkelschluss','circular','The conclusion is presupposed by its own purported support.'),
('false_dilemma','False Dilemma','Falsches Dilemma','false_choice','An argument treats a limited set of options as exhaustive when relevant alternatives remain.'),
('hasty_generalization','Hasty Generalization','Übereilte Verallgemeinerung','generalization','A general conclusion is based on insufficiently representative cases.'),
('straw_man','Straw Man','Strohmann','misrepresentation','A position is misrepresented so that a weaker version is addressed instead.'),
('ad_hominem','Ad Hominem','Ad hominem','personal','A personal characteristic is used as an irrelevant basis for rejecting a claim.'),
('equivocation','Equivocation','Äquivokation','equivocation','A term changes meaning within an inference without acknowledging the change.'),
('unsupported_assumption','Unsupported Assumption','Unbelegte Annahme','unsupported','A relevant premise is assumed without sufficient support.'),
('irrelevant_conclusion','Irrelevant Conclusion','Irrelevante Schlussfolgerung','irrelevant','The suggested conclusion does not address the question established by the premises.'),
('contradictory_premises','Contradictory Premises','Widersprüchliche Prämissen','contradiction','Premises jointly assert incompatible propositions under the same interpretation.'),
('appeal_to_popularity','Appeal to Popularity','Berufung auf Beliebtheit','popularity','Popularity of a proposition is treated as sufficient evidence for its truth.'),
('confirmation_bias','Confirmation Bias','Bestätigungsfehler','confirmation','A tendency to prioritize confirming evidence and neglect relevant disconfirming evidence; a bias rather than necessarily a deductive fallacy.')]
stdefs=[];stn={};std={}
for id,n,g,kind,typ,mods,dot,hot,flags in STATUS:
 tr(n,g);stn[id]=n;std[id]=g
 description=n+': '+('; '.join([f'{({"attack":"argument strength","defense":"intellectual resilience","damage_taken":"argument impact received","status_accuracy":"inquiry accuracy","status_resistance":"position resilience"}.get(k,k.replace("_"," ")))} {v*100:+.0f}%' for k,v in mods.items()]+([f'{dot*100:.1f}% Resolve reconsidered per turn'] if dot else [])+([f'{hot*100:.1f}% Resolve restored per turn'] if hot else [])) or 'A bounded temporary fictional debate effect.')
 tr(description,g+': Begrenzter vorübergehender Debattenzustand.')
 stdefs.append(dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=description,icon_prompt='Single centered classical terracotta scholarly motif for '+n+', medium gray, no text or violent imagery',**flags))
for id,n,g,cond,desc in FALLACIES:
 tr(n,g);stn[id]=n;std[id]=g
 stdefs.append(dict(id=id,name=n,kind='negative',mods={'status_resistance':-.04,'accuracy':-.035},dot=0,hot=0,stack=1,damage_type='logic',description=desc+' This marker is only generated when the authored game chain meets its defined condition; the name alone does not refute a claim.',icon_prompt='Single centered abstract broken-premise ceramic geometry motif, original classical scholarly emblem, medium gray, no text'))
save('content/status_effects.json',stdefs)
# Explicit staged structure and bounded closure rewards. Audience is separately
# measured and never validates a deduction.
ARG=[
('deductive','Deductive Argument','Deduktives Argument','A conclusion follows from premises according to a predefined valid form.',2,2,{'impact':12,'coherence':2,'insight':1}),
('inductive','Inductive Argument','Induktives Argument','A conclusion is supported provisionally by suitable observations, not guaranteed.',2,1,{'impact':10,'coherence':1,'insight':2}),
('analogy','Analogy','Analogie','A comparison connects relevant similarities while differences remain reviewable.',1,2,{'impact':8,'coherence':1,'insight':2}),
('thought_experiment','Thought Experiment','Gedankenexperiment','An authored hypothetical situation helps explore consequences without claiming real-world proof.',1,2,{'impact':9,'coherence':2,'insight':1}),
('counterexample','Counterexample','Gegenbeispiel','A relevant authored instance tests whether a general statement can hold universally.',2,1,{'impact':10,'coherence':1,'insight':2}),
('definition','Definition','Begriffsdefinition','Clarifies terms and their scope before drawing a conclusion.',1,1,{'impact':6,'coherence':3,'insight':1}),
('observation','Observation','Beobachtung','Connects predefined observed information with a qualified statement.',2,1,{'impact':8,'coherence':1,'insight':3}),
('consistency','Consistency Check','Konsistenzprüfung','Tests whether a predefined set of claims can stand together.',2,2,{'impact':8,'coherence':3,'insight':1}),
('hypothetical','Hypothetical Argument','Hypothetisches Argument','Explores an authored conditional inference without asserting its premise is true.',1,2,{'impact':9,'coherence':2,'insight':2}),
('deliberation','Deliberation','Abwägung','Compares competing reasons and may accept an open or qualified conclusion.',1,1,{'impact':6,'coherence':2,'insight':3})]
args=[]
for id,n,g,desc,ec,ic,eff in ARG:
 tr(n,g)
 args.append({'id':id,'name':n,'description':desc,'stages':[{'id':'thesis','name':'Thesis'},{'id':'premise','name':'Premise'},{'id':'reason','name':'Reason','insight_cost':ic},{'id':'evidence','name':'Evidence','evidence_cost':ec},{'id':'conclusion','name':'Conclusion'}],'coherence_required':4 if id in ('deductive','consistency') else 2,'effect':eff})
TOPICS=[
('good_life','What is a good life?','Was ist ein gutes Leben?'),('freedom','What does freedom mean?','Was bedeutet Freiheit?'),('justice','What is justice?','Was ist Gerechtigkeit?'),('certainty','Is certain knowledge possible?','Ist sicheres Wissen möglich?'),('free_will','Do humans have free will?','Haben Menschen einen freien Willen?'),('friendship','What makes friendship valuable?','Was macht Freundschaft wertvoll?'),('opinion_knowledge','How do opinion and knowledge differ?','Was unterscheidet Meinung und Wissen?'),('happiness','What is happiness?','Was bedeutet Glück?'),('truth','What is truth?','Was ist Wahrheit?'),('society','How should societies be organized?','Wie sollten Gesellschaften organisiert sein?'),('nature','What can we know about nature?','Was können wir über die Natur wissen?'),('emotion','What role do emotions play?','Welche Rolle spielen Emotionen?'),('identity','What does personal identity mean?','Was bedeutet persönliche Identität?'),('change','Is change inevitable?','Ist Veränderung unvermeidbar?'),('language','What is the significance of language?','Welche Bedeutung besitzt Sprache?'),('morality','What makes an action moral?','Was macht eine Handlung moralisch?'),('beauty','What is beauty?','Was bedeutet Schönheit?'),('knowledge_origin','How does knowledge emerge?','Wie entsteht Erkenntnis?'),('knowledge_limits','What are the limits of knowledge?','Welche Grenzen besitzt menschliches Wissen?'),('wisdom','What is wisdom?','Was ist Weisheit?')]
topicdefs=[]
for i,(id,n,g) in enumerate(TOPICS):
 tr(n,g);types=[ARG[(i+j*2)%10][0] for j in range(5)]
 if 'deductive' not in types:types.append('deductive')
 topicdefs.append({'id':id,'name':n,'description':'An open philosophical question explored through fictional authored game structures; a resolution is not an absolute answer.','argument_types':types})
RULES=[
('focus_forum','Focused Forum',2,45,[],{'round':2},{'accuracy':.04},{}),
('public_discourse','Public Discourse',2,50,[],{'round':3},{'initiative':.05},{}),
('quiet_reflection','Quiet Reflection',2,45,[],{'round':4},{'healing':.05},{'resource_regen':{'insight':1}}),
('structured_exchange','Structured Exchange',2,55,[],{'round':3},{'status_resistance':.05},{}),
('open_question','Open Question',2,35,[],{'round':2},{'status_accuracy':.05},{'resource_regen':{'evidence':1}}),
('mutual_review','Mutual Review',2,65,[],{'phase':2},{'status_resistance':.05},{'clear_statuses':['questioned','uncertain']}),
('proof_session','Proof Session',2,45,[],{'round':5},{'status_accuracy':.05},{}),
('perspective_shift','Perspective Shift',2,35,[],{'round':6},{},{'resource_regen':{'coherence':1}})]
rulesdefs=[{'id':id,'name':n,'description':'Temporary, bounded fictional discussion condition.','duration':d,'priority':p,'conflicts':conf,'trigger':trigger,'mods':mods,**extra} for id,n,d,p,conf,trigger,mods,extra in RULES]
combos=[]
for i,(status,typ,extra,n) in enumerate([('marked','deduction','questioned','Shared Premise'),('questioned','logic','uncertain','Review Concord'),('contradiction','logic','slowed','Consistency Inquiry'),('uncertain','observation','questioned','Observation Review'),('exposed','ethics','questioned','Ethical Clarity')]):
 combos.append({'id':'debate_combo_'+str(i),'name':n,'required_statuses':[status],'damage_types':[typ],'require_partner':True,'bonus_damage':.06,'effects':[{'op':'status','status':extra,'duration':1,'chance':.6}],'consume_statuses':[status],'cooldown':2,'max_per_turn':1})
thresholds=[{'id':x,'name':n,'at':at,'description':'Neutral optional public-attention signal, never proof of a position.','mods':{},'opponent_intel':0} for x,n,at in [('unknown','Quiet Exchange',0),('observed','Attended',20),('suspected','Noted',40),('identified','Discussed',60),('compromised','Public Record',80)]]
save('content/combat_rules.json',{'basic_type':'logic','basic_name':tr('Considered Statement','Überlegte Aussage'),'disarm_types':[],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2,'encounter':{'stability_name':'Discussion Stability','initial_stability':78,'round_delta':0,'individual_initial':70,'individual_round_delta':0,'max_active':2,'max_layers':6,'rules':rulesdefs},'operations':{'intel_resource':'evidence','influence_resource':'insight','team_intel_max':20,'team_intel_start':0,'team_influence_max':20,'team_influence_start':0,'exposure_start':0,'exposure_thresholds':thresholds,'negotiation':{'enabled':True,'round_limit':10,'goal':14}},'debate':{'evidence_resource':'evidence','insight_resource':'insight','coherence_resource':'coherence','audience_max':20,'shared_max':20,'argument_types':args,'fallacies':[{'id':id,'name':n,'description':desc,'condition':cond,'status_id':id} for id,n,g,cond,desc in FALLACIES],'topics':topicdefs,'basic_argument':'deductive'}})
# 30 distinctive curricula. Stage effects are validated by the debate engine,
# so a rhetorical flourish cannot by itself complete a valid argument.
NAMES=[
['Logical Conclusion','Examine the Premise','Establish a Reason','Conditional Conclusion','Logical Reserve','Formal Logic'],
['Philosophical Dialogue','Reconsider the Claim','Structured Exchange','Connect the Premises','Dialectical Reserve','Dialectical Mastery'],
['An Elegant Argument','Public Presentation','Clearly State the Thesis','Respond to the Audience','Rhetorical Reserve','Rhetorical Excellence'],
['Suspension of Judgment','Question Everything','Test the Grounds','Acknowledge the Unknown','Skeptical Reserve','Critical Inquiry'],
["Cynic's Challenge",'A Challenging Question','Reject the Empty Flourish','Ask for a Reason','Provocateur Reserve','Independent Inquiry'],
['Observation Before Judgment','Appeal to Evidence','Gather the Examples','Qualified Observation','Observation Reserve','Natural Observation'],
['Mathematical Pattern','Formal Premise','Test the Relation','Symmetry of Reason','Pattern Reserve','Mathematical Clarity'],
['Geometric Proof','A Geometric Premise','Construct the Relation','Complete the Figure','Geometric Reserve','Geometric Thinking'],
['Thought Experiment','Distinguish the Cases','Ethical Deliberation','Compare the Values','Ethical Reserve','Ethical Reasoning'],
['The Unanswered Question','Abstract Definition','Consider the Conditional','Two Possible Worlds','Metaphysical Reserve','Metaphysical Reflection'],
['Knowledge and Belief','Investigate the Evidence','Qualify the Claim','Check the Justification','Epistemic Reserve','Inquiry into Knowledge'],
['Compare the Accounts','Historical Example','A Qualified Comparison','Check the Context','Historical Reserve','Comparative Inquiry'],
['Common Ground','Calm Reflection','A Shared Definition','Consider Both Views','Mediation Reserve','Shared Understanding'],
['The Patient Teacher','An Open Question','Explain the Premise','Encourage the Student','Teaching Reserve','Pedagogy'],
['Intellectual Humility','Encouragement','Review Together','Steady Composure','Mentor Reserve','Mentoring Practice'],
['Hear the Audience','Present the Conclusion','Open the Forum','Explain the Reasons','Orator Reserve','Public Discourse'],
['Evidence Collection','Study the Text','Organize the Notes','Share the Insight','Scholarly Reserve','Scholarly Mastery'],
['A Living Analogy','Image and Meaning','Rhythm of Reflection','Audience Connection','Poetic Reserve','Poetic Clarity'],
['Remember the Premise','Retrieve the Record','Archive Connection','Restore the Context','Archive Reserve','Archive Mastery'],
['Socratic Question','Search for Alternatives','Ask for Clarification','Follow the Reason','Questioning Reserve','Questioning Mastery'],
['Reductio ad Absurdum','A Structured Thesis','Check Consistency','Qualified Conclusion','Systematic Reserve','Systematic Mastery'],
['Acknowledged Correction','Alternative Perspective','Consider a Hypothesis','Revisit the Claim','Flexible Reserve','Intellectual Flexibility'],
['Observe the Pattern','A Recorded Observation','Compare the Cycles','A Qualified Prediction','Astronomical Reserve','Astronomical Inquiry'],
['A Question of Justice','Public Deliberation','A Common Principle','Assemble the Perspectives','Political Reserve','Political Reasoning'],
['Define Your Terms','Counterexample','A Relevant Distinction','Check the Rule','Legal Reserve','Rule Inquiry'],
['Review Ethical Consistency','Examine the Value','Ask About Consequences','Correct the Assumption','Ethical Critique Reserve','Ethical Critique'],
['An Illuminating Comparison','Find the Similarity','A Relevant Difference','Qualify the Analogy','Analogical Reserve','Analogy Mastery'],
['Collect a Record','Verify the Observation','Compare the Examples','Evidence Before Conclusion','Empirical Reserve','Empirical Inquiry'],
['Intellectual Perseverance','Patient Silence','Restore Composure','Reflect Together','Contemplative Reserve','Emotional Composure'],
['Connect Perspectives','Philosophical Synthesis','Shared Thesis','A Collaborative Conclusion','Integrated Reserve','Scholarly Collaboration']]
OPEN=[
['conclusion','examine','reason','premise'],['connect','correct','premise','reason'],['audience','conclusion','thesis','audience'],['examine','examine','reason','correct'],
['examine','thesis','review','reason'],['evidence','evidence','premise','conclusion'],['thesis','premise','reason','evidence'],['conclusion','premise','reason','evidence'],
['thesis','examine','shared','reason'],['review','premise','reason','thesis'],['thesis','examine','correct','evidence'],['reason','evidence','premise','examine'],
['shared','restore','connect','shared'],['gift','thesis','premise','restore'],['correct','restore','connect','steady'],['audience','conclusion','thesis','reason'],
['evidence','premise','reason','gift'],['thesis','reason','audience','shared'],['premise','evidence','connect','correct'],['examine','examine','review','reason'],
['examine','thesis','reason','conclusion'],['correct','thesis','reason','premise'],['observation','evidence','reason','conclusion'],['thesis','shared','premise','connect'],
['correct','examine','premise','review'],['examine','premise','reason','correct'],['thesis','reason','examine','conclusion'],['observation','evidence','premise','reason'],
['perseverance','steady','restore','shared'],['connect','shared','thesis','conclusion']]
MOTIFS=['Logic','Dialectic','Rhetoric','Inquiry','Challenge','Nature','Number','Geometry','Ethical','Metaphysical','Knowledge','History','Mediation','Teaching','Mentoring','Oratory','Study','Poetic','Archive','Questioning','Systematic','Perspective','Astronomical','Political','Legal','Critical','Analogy','Empirical','Contemplation','Synthesis']
PATHS={
'damage':['impact','area','premise','conclusion','passive','reason','review','connect','examine','emphasis','ultimate','area_ultimate'],
'controller':['review','examine','evidence','correct','passive','reason','area','premise','connect','emphasis','ultimate','area_ultimate'],
'healer':['teamrestore','restore','steady','gift','passive','correct','support','shared','connect','consensus','ultimate_restore','ultimate_support'],
'tank':['support','teamsupport','steady','response','passive','correct','review','shared','impact','consensus','ultimate_support','ultimate'],
'support':['gift','teamrestore','shared','evidence','passive','connect','premise','reason','audience','consensus','ultimate_restore','ultimate_support']}
CLASSARG=['deductive','consistency','deliberation','counterexample','counterexample','observation','deductive','deductive','thought_experiment','hypothetical','consistency','inductive','deliberation','definition','deliberation','deliberation','observation','analogy','definition','counterexample','consistency','hypothetical','observation','deliberation','definition','consistency','analogy','inductive','deliberation','analogy']
skills=[]
def eff(op,power,**kw): return {'op':op,'power':power,**kw}
def hit(typ,power,**kw):return eff('damage',round(power,5),type=typ,**kw)
def st(s,d=2,ch=.72,**kw):return {'op':'status','status':s,'duration':d,'chance':ch,**kw}
def effect_text(e):
 op=e['op'];p=e.get('power',0)
 if op=='damage':return f"{title(e['type'])} argument impact ×{p:.3f}"
 if op=='status':return f"{stn[e['status']]} ({e['duration']} turns, {e['chance']:.0%})"
 if op in ('resource','drain_resource','transfer_resource'):return f"{title(op)} {p} {e['resource']}"
 if op in ('heal','shield','survive','round_heal','opening_shield'):return f'{ {"heal":"Composure restoration","shield":"Supported position","survive":"Retain a position once","round_heal":"Round reflection","opening_shield":"Initial position support"}[op]} {p:.1%} of max Resolve'
 if op=='passive_mod':return f'{title({"attack":"argument strength","defense":"intellectual resilience"}.get(e["stat"],e["stat"]))} passive {p:+.1%}'
 return f'{title(op)} {p}'
def add(i,j,n,code,ger=None):
 c=classes[i];cid=c['id'];typ,typ2=C[i][4].split();resource=c['resource'];role=c['role'];p=.92+(i*18+j)/4500
 cat,target,ap,cd,cost='direct','enemy',2,1,1
 mod=None;opmod=None;effects=[]
 h=lambda x,**kw:hit(typ,x*p,**kw)
 neg=['questioned','contradiction','uncertain','marked','exposed','slowed','shaken'][i%7]
 buff=['coherent','insightful','clarified','consensus','reflective','rhetorical','evidence_ready','reassured'][i%8]
 sup=lambda x:round(x+(i*18+j)/20000,5)
 # Stages can contribute to the current chain, without rewriting the chain.
 # The engine only closes it if all prerequisites are satisfied.
 if code=='impact':effects=[h(1.12,pierce=.06+i%4*.025),st(neg,1,.46)]
 elif code=='area':cat,target,ap,cd,cost='area','all_enemies',3,2,2;effects=[h(.55),st(neg,2,.56)];mod={'target_coherence':-1}
 elif code=='thesis':
  effects=[h(.78),st('questioned',1,.55)];mod={'contribute':'thesis','argument_type':CLASSARG[i],'coherence':1}
 elif code=='premise':
  cat,target,ap,cd,cost='support','ally',2,1,1;effects=[eff('shield',sup(.06)),st('coherent',1,1)];mod={'contribute':'premise','coherence':1}
 elif code=='reason':
  cat,target,ap,cd,cost='direct','enemy',2,1,1;effects=[h(.87),st('questioned',1,.55)];mod={'contribute':'reason','insight':1}
 elif code=='evidence':
  cat,target,ap,cd,cost='support','self',1,2,0;resource='focus';effects=[eff('resource',1,resource='evidence'),st('evidence_ready',1,1),eff('shield',sup(.025))];mod={'contribute':'evidence','evidence':1}
 elif code=='observation':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('resource',2,resource='evidence'),st('evidence_ready',1,1),eff('shield',sup(.035))];mod={'contribute':'evidence','insight':1}
 elif code=='conclusion':
  cat,target,ap,cd,cost='direct','enemy',2,2,2;resource='evidence';effects=[h(1.02),st('marked',2,.65)];mod={'contribute':'conclusion'}
 elif code=='examine':
  cat,target,ap,cd,cost='control','enemy',2,2,1;resource='insight';effects=[h(.70),eff('dispel',1),st('questioned',2,.7)];mod={'examine':True,'insight':1}
 elif code=='review':
  cat,target,ap,cd,cost='control','enemy',2,2,1;effects=[h(.69),st('slowed',2,.72),eff('drain_ap',1)];mod={'examine':True,'target_coherence':-1}
 elif code=='correct':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',1),eff('heal',sup(.10)),st('clarified',2,1)];mod={'correct':True,'coherence':1}
 elif code=='connect':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='insight';effects=[eff('shield',sup(.05)),st('consensus',2,1)];mod={'connect':True,'shared':1,'insight':1}
 elif code=='shared':
  cat,target,ap,cd,cost='support','all_allies',2,2,1;effects=[eff('heal',sup(.065)),st('consensus',1,1)];mod={'shared':2,'coherence':1};opmod={'negotiation_power':1}
 elif code=='audience':
  cat,target,ap,cd,cost='support','self',2,2,1;resource='focus';effects=[st('rhetorical',2,1),eff('shield',sup(.055))];mod={'audience':2+(i%2)}
 elif code=='gift':
  cat,target,ap,cd,cost='support','ally',1,2,1;resource='focus';effects=[eff('resource',2,resource='insight'),st('insightful',1,1),eff('heal',sup(.035))];mod={'insight':1}
 elif code=='steady':
  cat,target,ap,cd,cost='support','self',1,2,1;effects=[eff('heal',sup(.12)),st('composure',2,1)];mod={'coherence':2}
 elif code=='restore':
  cat,target,ap,cd,cost='support','ally',2,1,1;effects=[eff('heal',sup(.19)),st(buff,2,1)];mod={'coherence':1}
 elif code=='teamrestore':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('heal',sup(.08)),st('regenerating',2,1)];mod={'shared':1}
 elif code=='support':
  cat,target,cd='support','ally',2;effects=[eff('shield',sup(.16)),st(buff,2,1)];mod={'coherence':1}
 elif code=='teamsupport':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('shield',sup(.08)),st('guarded',2,1)];mod={'shared':1}
 elif code=='response':
  cat,target,cd='buff','self',2;effects=[st('coherent',2,1),st('counterattack',2,1),eff('shield',sup(.045))]
 elif code=='perseverance':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('round_heal',sup(.016)),eff('passive_mod',sup(.024),stat='defense')]
 elif code=='passive':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('passive_mod',sup(.032),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),eff('passive_type',sup(.06),type=typ)]
 elif code=='emphasis':
  ap,cd,cost=3,3,3;effects=[h(1.43,pierce=.14),st(neg,2,.68)];mod={'coherence':1,'audience':1 if typ=='rhetoric' else 0}
 elif code=='consensus':
  cat,target,ap,cd,cost='support','all_allies',3,3,3;effects=[eff('shield',sup(.08)),eff('heal',sup(.07)),st('consensus',2,1)];mod={'shared':2,'coherence':1}
 elif code=='ultimate':
  ap,cd,cost=4,4,4;effects=[h(1.60,execute=.30,pierce=.13),st(neg,2,.7)];mod={'contribute':'conclusion','coherence':1}
 elif code=='area_ultimate':
  cat,target,ap,cd,cost='area','all_enemies',4,4,4;effects=[h(.83),hit(typ2,.23*p),st(neg,2,.61)];mod={'examine':True,'insight':1}
 elif code=='ultimate_restore':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('heal',sup(.14)),eff('cleanse',1),st('reassured',2,1)];mod={'shared':3,'correct':True};opmod={'negotiation_power':2}
 elif code=='ultimate_support':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('shield',sup(.13)),st('consensus',2,1),eff('resource',1,resource='focus')];mod={'shared':2,'coherence':2}
 else:raise ValueError(code)
 lv,rank=None,None
 rank,lv=([(1,1)]*4+[(1,6),(1,8),(1,11),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)])[j]
 desc=n+' — '+'; '.join(effect_text(e) for e in effects)
 if mod:desc+='; '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in mod.items())
 tr(n,ger or n);tr(desc,(ger or n)+' — '+('Begrenzte fiktionale Debattenaktion; ' if mod else '')+'; '.join(effect_text(e) for e in effects))
 a={'id':'debate_'+cid+'_'+slug(n),'name':n,'description':desc,'category':cat,'target':target,'rank':rank,'level':lv,'ap':ap,'cooldown':cd,'max_level':5,'accuracy':.94 if target in ('enemy','all_enemies') else 1.,'critical':target in ('enemy','all_enemies'),'effects':effects,'tags':[typ,typ2,cid],'weight':1.4 if j<4 else 1,'icon':'book-open','animation':typ if target in ('enemy','all_enemies') else 'reflection' if any(e['op']=='heal' for e in effects) else 'logic','icon_prompt':'Centered original classical scholarly emblem for '+n+'; one fictional '+code.replace('_',' ')+' symbol, neutral medium gray, no text, weapon, injury or violence','classes':[cid]}
 if cat!='passive' and cost:a['resource_costs']={resource:cost}
 if j>=16:
  a['ability_type']='ultimate';a['cooldown']=max(cd,4);a['resource_costs']={resource:max(cost,4)}
 elif cat=='passive':a['ability_type']='passive'
 else:
  a['ability_type']='active'
  if not mod and not opmod and all(e['op'] in ('damage','status','heal','shield','cleanse','dispel') for e in effects):a['copyable']=True
 if mod:a['debate_effect']={k:v for k,v in mod.items() if v}
 if opmod:a['operation_effect']=opmod
 skills.append(a)
for i,c in enumerate(classes):
 a=NAMES[i];prefix=MOTIFS[i]
 extra=[prefix+' Advanced '+s for s in ['Review','Reserve','Coordination','Response','Discipline','Exchange','Readiness','Support','Assessment','Resolution','Finale','Conclusion']]
 plan=list(OPEN[i])+['passive','gift']+PATHS[c['role']]
 for j,(n,code) in enumerate(zip([*a,*extra],plan)):add(i,j,n,code)
sig=lambda a:(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('debate_effect',{}),sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True))
assert len(skills)==540 and len({sig(a) for a in skills})==540
assert len({a['name'] for a in skills})==540
save('content/abilities.json',skills)
# Twelve scholarly equipment slots; no weapon or armor objects.
SLOT_NAMES=[
('philosophical_text','Philosophical Text','Philosophischer Text'),('personal_notes','Personal Notes','Persönliche Notizen'),('writing_instrument','Writing Instrument','Schreibwerkzeug'),('mathematical_instrument','Mathematical Instrument','Mathematisches Instrument'),('symbolic_artifact','Symbolic Artifact','Symbolischer Gegenstand'),('clothing','Clothing','Gewandung'),('sandals','Sandals','Sandalen'),('headwear','Headwear','Kopfbedeckung'),('laurel_wreath','Laurel Wreath','Lorbeerkranz'),('school_emblem','School Emblem','Schulembleme'),('research_material','Research Material','Forschungsmaterial'),('class_accessory','Class Accessory','Klassenzubehör')]
SLOTS=[x[0] for x in SLOT_NAMES]
MAT=[
('papyrus_sheets','Papyrus Sheets','Papyrusbögen','rolled and flat blank papyrus sheets'),
('wax_tablets','Wax Tablets','Wachstafeln','small ivory and wooden wax tablet'),
('writing_ink','Writing Ink','Schreibtinte','sealed clay ink vessel'),
('bronze_fittings','Bronze Fittings','Bronzeteile','small abstract ornamental bronze instrument fittings'),
('clay_tokens','Clay Tokens','Tonmarken','round terracotta tokens with simple geometric motifs'),
('olive_branches','Olive Branches','Olivenzweige','a small natural olive branch'),
('parchment_fragments','Parchment Fragments','Pergamentfragmente','blank folded original parchment fragments'),
('geometry_notes','Geometry Notes','Geometrienotizen','small wax tablet bearing simple abstract geometric shapes, no text'),
('observation_records','Observation Records','Beobachtungsaufzeichnungen','a closed original folded observation scroll'),
('scholarly_letters','Scholarly Letters','Gelehrtenbriefe','a rolled and bound papyrus letter with blank seal'),
('laurel_leaves','Laurel Leaves','Lorbeerblätter','fresh laurel leaves with tiny natural texture'),
('academy_seals','Academy Seals','Akademiesiegel','small invented classical ceramic seals with abstract motifs')]
MIDS=[a[0] for a in MAT]
BASES=[
['Scroll of Unanswered Questions','The Unfinished Manuscript','A Preliminary Inquiry','The Open Treatise','Scroll of Quiet Reflection','A Garden Dialogue','The Anonymous Thesis','The Unwritten Conclusion'],
["The Observer's Notebook",'Study Notes on Change','A Record of Questions','The Student’s Wax Tablet','Notes Beside an Olive Tree','The Comparative Record','The Margin of Doubt','A Carefully Revised Page'],
['Bronze Stylus','Olivewood Writing Tool','Ivory Tablet Stylus','Writing Reed','The Patient Scribe’s Stylus','The Unworn Pen','Plain Ink Vessel','A Scholar’s Writing Slate'],
['Bronze Compass','Abacus of Harmony','The Geometer’s Rule','A Circle Measuring Tool','Pattern Tablet','Counting Stones','Bronze Divider','The Scholar’s Number Frame'],
['A Simple Clay Cup','The Empty Lantern','The Quiet Olive Branch','Balanced Marble Token','The Unbroken Ring','A Small Earthen Vessel','A Simple Pebble','The Reflection Bowl'],
['Modest Chiton','Traveler’s Himation','Olive Grove Mantle','Marble Academy Garment','The Teacher’s Cloak','Forum Robe','Terracotta Trimmed Garment','Linen Study Clothing'],
['Well-Worn Sandals','Travel Sandals','Garden Sandals','Plain Scholar’s Sandals','Harbor Walking Sandals','Olive Grove Sandals','Portico Sandals','The Patient Traveler’s Sandals'],
['Linen Headwrap','Plain Traveling Hat','The Student’s Ribbon','Simple Hairband','Braided Olive Band','Classical Scholar’s Headband','Garden Sun Hat','Ivory Woven Band'],
['Laurel of Eloquence','Olive Grove Wreath','The Shared Laurel','Laurel of Quiet Study','The Modest Wreath','A Wreath of Questions','Golden Laurel Ornament','Laurel of Collaboration'],
['Stoa Study Emblem','Academy Geometric Emblem','Garden Circle Emblem','Forum Study Emblem','The Lamp of Inquiry','Open Scroll Emblem','Bronze Circle Emblem','Shared Olive Emblem'],
['Wax Tablet of First Principles','Philosophical Correspondence','Botanical Study Folio','Observation Scroll','Geometric Pattern Record','The List of Alternatives','A Comparative Archive','The Unresolved Question File'],
['The Teacher’s Note','A Carefully Drawn Diagram','The Public Speaker’s Scroll','The Archivist’s Register','The Mentor’s Letter','The Observer’s Lens Motif','The Student’s Study Folio','The Mediator’s Shared Definition']]
challenges=['paradox_of_certainty','unanswerable_question','assembly_of_contradictions','infinite_regress','labyrinth_of_premises','symposium_twelve_schools','great_examination','limits_of_knowledge']
boss=['first_principles','patient_doubter','public_orator','geometry','justice','good_life','synoptic_scholar','grand_symposium']
boss_ids=['challenge_'+s for s in challenges]+['boss_'+s for s in boss]
raid_ids=['raid_'+s for s in boss]
all_sets=copy.deepcopy(sets)
for i,(id,n,g) in enumerate(SLOT_NAMES):
 all_sets['scholarly_set_'+id]={'name':n+' Study Set','theme':'Original classical Greek study motifs of '+n.lower()+' with a parchment and bronze palette','bonuses':{'2':{['hp','attack','defense','initiative'][i%4]:2},'4':{'status_accuracy':.006,'status_resistance':.006}},'boss_only':False}
for i,id in enumerate(boss_ids+raid_ids+['ascension_reason','debate_challenge']):
 all_sets[id+'_set']={'name':title(id.replace('boss_','').replace('challenge_','').replace('raid_',''))+' Scholarly Collection','theme':'Original classical academy emblem and coordinated study instruments','bonuses':{'2':{'defense':1.5},'3':{'accuracy':.007},'4':{'attack':2.1,'status_resistance':.007}},'boss_only':True}
gear=orig('content/gear_rules.json')
gear.update(slots=SLOTS,slot_labels={id:tr(n,g) for id,n,g in SLOT_NAMES},sets=all_sets,bases={},affixes={},prefix=['Ordinary','Considered','Refined','Distinguished','Legendary','Mythic'],boss_sets={id:id+'_set' for id in boss_ids},raid_sets={id:id+'_set' for id in raid_ids},tower_set='ascension_reason_set',bounty_set='debate_challenge_set',material_definitions=[],slot_metadata={},categories={},slot_requirements={},slot_exclusions={},workshop_materials={'components':'papyrus_sheets','alloy':'bronze_fittings','cores':'wax_tablets'},workshop_extra={'salvage':{'parchment_fragments':1},'upgrade':{'geometry_notes':1},'reroll':{'academy_seals':1}})
for id,n,g,vis in MAT:gear['material_definitions'].append(dict(id=id,name=tr(n,g),description=n+': fictional scholarly resource from study and discussion.',icon_prompt=f'Single centered original classical oil-painted depiction of {vis}; medium gray background, full margins, no writing'))
equipment=[]
specials={'Scroll of Unanswered Questions':{'op':'passive_mod','power':.022,'stat':'status_accuracy'},'Bronze Compass':{'op':'passive_mod','power':.022,'stat':'accuracy','resource_condition':{'resource':'evidence','min':2}},"The Observer's Notebook":{'op':'passive_mod','power':.025,'stat':'accuracy','resource_condition':{'resource':'evidence','min':3}},'Laurel of Eloquence':{'op':'passive_mod','power':.02,'stat':'initiative'},'Well-Worn Sandals':{'op':'passive_mod','power':.022,'stat':'evasion'},'Wax Tablet of First Principles':{'op':'passive_mod','power':.025,'stat':'status_accuracy','resource_condition':{'resource':'coherence','min':3}},'A Simple Clay Cup':{'op':'round_heal','power':.02},'The Unfinished Manuscript':{'op':'passive_mod','power':.022,'stat':'status_resistance'},'Abacus of Harmony':{'op':'passive_mod','power':.02,'stat':'accuracy'},'Philosophical Correspondence':{'op':'passive_mod','power':.021,'stat':'healing'},'The Empty Lantern':{'op':'passive_mod','power':.025,'stat':'status_accuracy','resource_condition':{'resource':'insight','min':2}}}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 stat=['attack','defense','accuracy','status_accuracy','initiative','defense','evasion','hp','crit','resistance','status_resistance','attack'][i]
 gear['slot_metadata'][id]={'type':id,'optional':True}
 gear['categories'][id]={'id':id,'name':n,'description':'Original fictional classical scholarly object for '+n.lower()+'.','slots':[id],'icon':'book-open','icon_prompt':'One centered '+n.lower()+' study object with classical Greek form, medium gray, no text','prompt':'One isolated original classical antiquity '+n.lower()+' scholarly object, medium-gray background, natural terracotta and bronze materials, no actual writing or weapon','sets':list(all_sets)}
 gear['affixes'][id]=[[stat],list(dict.fromkeys([stat,'attack','accuracy','hp','defense','initiative','status_resistance','crit','evasion']))]
 bl=[]
 for j,b in enumerate(BASES[i]):
  bid=slug(b);vis=f'One original classical {b.lower()} scholarly item isolated on medium neutral gray, natural terracotta, wood or parchment materials, no existing historical artifact replication, no weapon or writing'
  row=dict(id=bid,name=b,category=id,visual=vis)
  if b in specials:row['passive_effects']=[specials[b]]
  if j==6:row.update(requirements={'classes':[CIDS[(i+j)%30],'scholar'] if CIDS[(i+j)%30]!='scholar' else ['scholar','teacher']},binding_chance=.35)
  bl.append(row)
  catalog=dict(id='catalog_'+id+'_'+bid,name=b,slot=id,category=id,bonuses={stat:2.1 if stat in ('hp','attack','defense','initiative') else .007},cost=16+j*4,rank=min(6,1+j))
  if b in specials:catalog['passive_effects']=[specials[b]]
  equipment.append(catalog)
 gear['bases'][id]=bl
save('content/gear_rules.json',gear);save('content/equipment.json',equipment)
def art(n):return 'Single centered original classical parchment and terracotta scholarly emblem of '+n+', medium gray, no writing or weapons'
craft=orig('content/crafting.json')
craft.update(stations={},categories={},recipes={},components={},enchantments={},combat_materials=[])
for id,n,g in [('scriptorium','Scriptorium','Schreibstube'),('mathematical_workshop','Mathematical Workshop','Mathematische Werkstatt'),('study_exchange','Study Material Exchange','Austausch von Studienmaterial')]:
 craft['stations'][id]={'id':id,'name':tr(n,g),'description':'A fictional academy location for managing study materials.','icon_prompt':art(n),'background_prompt':'Wide peaceful classical study room with scroll shelves, olive trees outside a colonnade, warm natural sunlight, no actual writing.'}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 craft['categories'][id]={'id':id,'name':n+' Study Exchange','description':'Acquire new compatible scholarly game items using abstract materials.','icon_prompt':art(n)}
 for j in range(3):
  rid='debate_recipe_'+id+'_'+str(j);name=['Ordinary','Refined','Distinguished'][j]+' '+n+' Study Exchange'
  craft['recipes'][rid]={'id':rid,'name':name,'description':'Acquire one fictional scholarly item using compatible game materials.','icon_prompt':art(name),'station':['scriptorium','mathematical_workshop','study_exchange'][i%3],'category':id,'cost':{'training':8+j*9,'promotion':j*5,'materials':{MIDS[(i+j)%12]:3+j,MIDS[(i+j+2)%12]:2}},'duration':j*20,'unlocks':{'min_level':1+j*20},'result':{'kind':'gear','base_ids':[id+':'+x['id'] for x in gear['bases'][id][:6]],'rarity_weights':{str(j+1):4,str(j+2):2},'level':1+j*18,'amount':1}}
for i,(id,n,g,vis) in enumerate(MAT):
 if i<9:
  stat=['accuracy','evasion','status_accuracy','status_resistance','defense','attack'][i%6]
  craft['components'][id]={'id':id,'name':n,'description':'A small optional fictional scholarly augmentation.','icon_prompt':art(n),'type':['focus','balance','reserve'][i%3],'material_id':id,'rarity':2+i%4,'bonuses':{stat:.006 if i%6<4 else 1.5}}
for i,(id,n,stat,value) in enumerate([('evidence_reserve','Evidence Reserve','resource_regen:evidence',1),('insight_reserve','Insight Reserve','resource_start:insight',1),('coherent_reserve','Coherent Reserve','resource_start:coherence',1),('quiet_study','Quiet Study','evasion',.007),('structured_inquiry','Structured Inquiry','status_accuracy',.007),('precise_observation','Precise Observation','accuracy',.007)]):
 craft['enchantments'][id]={'id':id,'name':n,'description':'A bounded abstract scholarly game enhancement.','icon_prompt':art(n),'rarity':3,'max_level':1 if stat.startswith('resource_') else 2,'bonuses':{stat:value},'cost':{'training':8,'promotion':0,'materials':{'papyrus_sheets':2,'writing_ink':1}},'remove_cost':{'training':2,'promotion':0,'materials':{}},'removable':True,'remove_refund':0}
for tid,defn in craft['socket_types'].items():defn.update(name=title(tid)+' Study Accent',description='A bounded fictional augmentation receptacle.',icon_prompt=art(tid+' study accent'))
for i in [1,3,5]:craft['combat_materials'].append({'min_rank':i,'rolls':2+i//2,'chance':.92,'amount':[1,i//2+2],'weights':{id:4 if j<4 else 2 if j<8 else 1 for j,id in enumerate(MIDS)}})
save('content/crafting.json',craft)
market=orig('content/market.json');market['supplies'].update(name='Study Material Reserve',description='Original fictional scholarly materials.',materials={'papyrus_sheets':5,'wax_tablets':4,'writing_ink':3,'bronze_fittings':2,'olive_branches':2});save('content/market.json',market)
progression=orig('content/progression.json');progression['tier_names']=['New Student','Attendee','Fellow Student','Established Scholar','Distinguished Thinker','Academy Fellow']
for entry,n in zip(progression['token_definitions'],['Standard Invitation','Uncommon Invitation','Rare Invitation','Epic Invitation','Legendary Invitation','Mythic Invitation']):entry['name']=n
save('content/progression.json',progression)
# Four class branches and twelve optional scholarly disciplines.
def talent_effect(stat,amount):
 name={'attack':'Argument Strength','defense':'Intellectual Resilience','hp':'Resolve','healing_power':'Composure Restoration','shield_power':'Position Support','damage_resistance':'Argument Resilience','damage_bonus':'Argument Impact','opening_shield':'Initial Position Support'}.get(stat,title(stat))
 return {'stat':stat,'label':name,'mode':'relative' if stat in ('hp','attack','defense','initiative','healing_power','shield_power') else 'add','amount':amount}
trees=[]
for i,(cid,c) in enumerate(zip(CIDS,classes)):
 tid='debate_tree_'+cid;n=c['name']+' Specialization';root=tid+'_root'
 nodes=[dict(id=root,name=c['name']+' Foundation',description='Unlock four bounded paths of fictional study.',position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt=art(n))]
 stats=['status_accuracy','defense','status_resistance','initiative']
 for j,path in enumerate([MOTIFS[i]+' Mastery','Considered Position','Critical Inquiry','Scholarly Collaboration']):
  pid=tid+'_path'+str(j);x=110+j*245;stat=stats[j]
  nodes.append(dict(id=pid,name=path,description='A bounded scholarly specialization.',position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root,'ranks':1}],effects=[talent_effect(stat,.015)],icon_prompt=art(path)))
  extra=talent_effect('resource_regen:'+c['resource'],1) if j==3 else talent_effect('damage_resistance:'+C[i][4].split()[0],.025) if j==2 else talent_effect('opening_shield',.035) if j==1 else talent_effect('damage_bonus:'+C[i][4].split()[0],.035)
  nodes.append(dict(id=pid+'_mastery',name=path+' Mastery',description='Choose one advanced specialization.',position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.023),extra],exclusive_group=tid+'_exclusive',icon_prompt=art(path)))
 trees.append(dict(id=tid,name=n,description='Choose one of four advanced paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=art(n),background_prompt='Warm parchment study design, olive leaves and subtle bronze edges, no writing'))
for i,(n,stat,resource) in enumerate([('Formal Logic','attack','evidence'),('Rhetorical Excellence','initiative','focus'),('Critical Inquiry','status_accuracy','insight'),('Ethical Reasoning','status_resistance','insight'),('Natural Observation','accuracy','evidence'),('Geometric Thinking','status_accuracy','coherence'),('Emotional Composure','healing_power','focus'),('Intellectual Flexibility','evasion','insight'),('Pedagogy','healing_power','insight'),('Philosophical Synthesis','defense','coherence'),('Public Discourse','initiative','focus'),('Scholarly Collaboration','status_resistance','insight')]):
 tid='debate_special_'+slug(n);root=tid+'_root'
 nodes=[dict(id=root,name=n+' Foundation',description='A small optional intellectual specialization.',position={'x':320,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect(stat,.009)],icon_prompt=art(n)),
 dict(id=tid+'_reserve',name=n+' Reserve',description='Advanced bounded pool development.',position={'x':320,'y':240},cap=1,cost=2,level=20,rank=2,requires=[{'id':root,'ranks':2}],effects=[talent_effect('resource_max:'+resource,1)],icon_prompt=art(n))]
 trees.append(dict(id=tid,name=n,description='A universal scholarly discipline.',classes=[],groups=[],cap=3,nodes=nodes,icon_prompt=art(n),background_prompt='Natural warm parchment and olive-green classical ornament, no writing'))
save('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':trees})
TRAITS=[
('Curious','Neugierig','positive',{'status_accuracy':.025,'xp':.015}),('Considered','Besonnen','positive',{'status_resistance':.025,'defense':.016}),
('Persistent','Hartnäckig','mixed',{'defense':.026,'initiative':-.012}),('Provocative','Provokant','mixed',{'status_accuracy':.027,'team_support':-.012}),
('Sarcastic','Sarkastisch','mixed',{'accuracy':.025,'team_support':-.014}),('Calm','Gelassen','positive',{'status_resistance':.022,'defense':.018}),
('Analytical','Analytisch','positive',{'accuracy':.025,'status_accuracy':.012}),('Reflective','Nachdenklich','positive',{'status_resistance':.024,'xp':.014}),
('Open-Minded','Aufgeschlossen','positive',{'team_support':.025,'evasion':.014}),('Skeptical','Skeptisch','mixed',{'status_accuracy':.028,'team_support':-.017}),
('Patient','Geduldig','positive',{'status_resistance':.024,'defense':.018}),('Eloquent','Wortgewandt','positive',{'team_support':.022,'initiative':.018}),
('Self-Critical','Selbstkritisch','mixed',{'status_accuracy':.025,'initiative':-.014}),('Principled','Prinzipientreu','positive',{'status_resistance':.024,'defense':.018}),
('Resourceful','Improvisationsfähig','positive',{'accuracy':.026,'expedition_reward':.014}),('Eccentric','Exzentrisch','mixed',{'status_accuracy':.021,'accuracy':-.015}),
('Sociable','Gesellig','positive',{'team_support':.025,'evasion':.015}),('Contemplative','Kontemplativ','positive',{'status_accuracy':.025,'xp':.018}),
('Direct','Direkt','mixed',{'attack':.023,'team_support':-.015}),('Conciliatory','Versöhnlich','positive',{'team_support':.026,'status_resistance':.015}),
('Detail-Oriented','Detailorientiert','positive',{'accuracy':.026,'status_accuracy':.015}),('Abstract Thinker','Abstrakt denkend','positive',{'xp':.028,'evasion':.011}),
('Observant','Beobachtungsstark','positive',{'accuracy':.026,'status_accuracy':.012}),('Independent','Unabhängig','mixed',{'initiative':.026,'team_support':-.012})]
traits=[]
for n,g,kind,mods in TRAITS:
 desc=n+' — a fictional character personality characteristic; not psychological diagnosis and not determined by origin or gender.'
 traits.append(dict(id='debate_trait_'+slug(n),name=tr(n,g),name_de=g,description=desc,description_de=g+' — fiktionales Charaktermerkmal.',kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=[],groups={},effects=mods))
save('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
# Calm distinct academy theme and comprehensive nonviolent wording.
theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='themed',background='#27231d',text='#f3ead8',accent='#c19c72',secondary='#9bac87',panel='#38342b',border='#6e5e4d',sidebar='#29251d',header='#494036',buttonStart='#c9a477',buttonEnd='#aa8460',buttonText='#252019',muted='#cfc3ae',font='Inter, system-ui, sans-serif',headingFont='Georgia, serif',rarityColors=['#babfc5','#9dba95','#80afcb','#b4a1c4','#d9ba78','#be7c86'],vfxPalette={k:[motion,col] for k,motion,col in [('deduction','rays','#d2bd94'),('induction','rays','#b2b984'),('analogy','arcane','#b8a5c1'),('observation','rays','#8ab5ad'),('ethics','heal','#a9bb95'),('rhetoric','rays','#d6ae88'),('logic','arcane','#cac3a5'),('reflection','heal','#a5bba4'),('healing','heal','#b6cba7'),('barrier','guard','#a8baa4')]})
arttheme=OUT/'.art-theme.json'
if arttheme.exists():theme.update(json.loads(arttheme.read_text()))
elif (OUT/'config/theme.json').exists():
 oldtheme=json.loads((OUT/'config/theme.json').read_text())['theme'];theme.update({k:v for k,v in oldtheme.items() if k in ('scenes','sceneImages','heroImage','defaultScene')})
theme['heroImage']='/api/modules/the-grand-debate/assets/preview.svg'
terms=[
('WORLD','THE GRAND DEBATE','THE GRAND DEBATE','THE GRAND DEBATE','THE GRAND DEBATE','THE GRAND DEBATE'),
('Headquarters','The Academy','Die Akademie','L’Académie','La Academia','L’Accademia'),
('Recruit','Invite Scholars','Gelehrte einladen','Inviter des érudits','Invitar eruditos','Invita studiosi'),
('Recruitment','Invite Scholars','Gelehrte einladen','Inviter des érudits','Invitar eruditos','Invita studiosi'),
('Roster','Circle of Thinkers','Denkzirkel','Cercle de penseurs','Círculo de pensadores','Circolo dei pensatori'),
('Factions','Philosophical Schools','Philosophische Schulen','Écoles philosophiques','Escuelas filosóficas','Scuole filosofiche'),
('Faction','Philosophical School','Philosophische Schule','École philosophique','Escuela filosófica','Scuola filosofica'),
('Campaign','The Pursuit of Wisdom','Das Streben nach Weisheit','La quête de sagesse','La búsqueda de sabiduría','La ricerca della saggezza'),
('Arena','The Agora','Die Agora','L’Agora','El Ágora','L’Agorà'),
('Combat','Debate','Debatte','Débat','Debate','Dibattito'),
('Battle','Debate','Debatte','Débat','Debate','Dibattito'),
('Battles','Debates','Debatten','Débats','Debates','Dibattiti'),
('Health','Resolve','Standfestigkeit','Résolution','Firmeza','Fermezza'),
('HP','Resolve','Standfestigkeit','Résolution','Firmeza','Fermezza'),
('Max HP','Maximum Resolve','Maximale Standfestigkeit','Résolution maximale','Firmeza máxima','Fermezza massima'),
('Attack','Argument Strength','Argumentationsstärke','Force argumentative','Fuerza argumentativa','Forza argomentativa'),
('Defense','Intellectual Resilience','Intellektuelle Standfestigkeit','Résilience intellectuelle','Resiliencia intelectual','Resilienza intellettuale'),
('Critical Hit','Decisive Argument','Entscheidendes Argument','Argument décisif','Argumento decisivo','Argomentazione decisiva'),
('Critical hit','Decisive argument','Entscheidendes Argument','Argument décisif','Argumento decisivo','Argomentazione decisiva'),
('Damage','Argument Impact','Argumentwirkung','Impact argumentatif','Impacto argumentativo','Impatto argomentativo'),
('Healing','Composure Restoration','Fassung wiederherstellen','Rétablissement du calme','Restauración de compostura','Recupero della compostezza'),
('Defeat','Concession','Zugeständnis','Concession','Concesión','Concessione'),
('Enemy','Opponent','Diskussionsgegner','Interlocuteur','Interlocutor','Interlocutore'),
('Enemies','Opponents','Diskussionsgegner','Interlocuteurs','Interlocutores','Interlocutori'),
('Weapon','Philosophical Instrument','Philosophisches Instrument','Instrument philosophique','Instrumento filosófico','Strumento filosofico'),
('Weapons','Philosophical Instruments','Philosophische Instrumente','Instruments philosophiques','Instrumentos filosóficos','Strumenti filosofici'),
('Victory','Debate Resolution','Debattenabschluss','Résolution du débat','Resolución del debate','Risoluzione del dibattito'),
('Combat Power','Intellectual Power','Intellektuelle Stärke','Puissance intellectuelle','Poder intelectual','Potere intellettuale'),
('Power','Intellectual Power','Intellektuelle Stärke','Puissance intellectuelle','Poder intelectual','Potere intellettuale'),
('Inventory','Scholarly Collection','Gelehrtensammlung','Collection érudite','Colección erudita','Collezione accademica'),
('Workshop','Scriptorium','Schreibstube','Scriptorium','Scriptorium','Scriptorium'),
('Training','Intellectual Development','Intellektuelle Entwicklung','Développement intellectuel','Desarrollo intelectual','Sviluppo intellettuale'),
('Dungeons','Philosophical Challenges','Philosophische Herausforderungen','Défis philosophiques','Desafíos filosóficos','Sfide filosofiche'),
('Raids','Grand Symposia','Große Symposien','Grands symposiums','Grandes simposios','Grandi simposi'),
('Tower','The Ascension of Reason','Der Aufstieg der Vernunft','L’ascension de la raison','El ascenso de la razón','L’ascesa della ragione'),
('Endgame Tower','The Ascension of Reason','Der Aufstieg der Vernunft','L’ascension de la raison','El ascenso de la razón','L’ascesa della ragione'),
('Expeditions','Scholarly Journeys','Gelehrtenreisen','Voyages érudits','Viajes eruditos','Viaggi accademici'),
('Contracts','Academic Assignments','Akademische Aufgaben','Missions académiques','Tareas académicas','Incarichi accademici'),
('Relationships','Intellectual Connections','Intellektuelle Beziehungen','Liens intellectuels','Vínculos intelectuales','Legami intellettuali'),
('Collection','Scholarly Collection','Gelehrtensammlung','Collection érudite','Colección erudita','Collezione accademica'),
('Compendium','Compendium of Wisdom','Kompendium der Weisheit','Compendium de sagesse','Compendio de sabiduría','Compendio della saggezza'),
('Achievements','Distinctions','Auszeichnungen','Distinctions','Distinciones','Onorificenze'),
('Mastery','Philosophical Mastery','Philosophische Meisterschaft','Maîtrise philosophique','Maestría filosófica','Maestria filosofica'),
('Agent Operations','Debate Formats','Debattenformate','Formats de débat','Formatos de debate','Formati di dibattito'),
('Settlement','Academy Campus','Akademiegelände','Campus de l’académie','Campus de la academia','Campus dell’accademia'),
('Team Intel','Collected Evidence','Gesammelte Evidenz','Éléments recueillis','Evidencia recopilada','Evidenze raccolte'),
('Team Influence','Scholarly Consensus','Gelehrtenkonsens','Consensus érudit','Consenso académico','Consenso accademico'),
('Exposure','Public Attention','Öffentliche Aufmerksamkeit','Attention publique','Atención pública','Attenzione pubblica'),
('Boss','Distinguished Opponent','Herausragender Gesprächspartner','Interlocuteur distingué','Interlocutor destacado','Interlocutore distinto'),
('Bosses','Distinguished Opponents','Herausragende Gesprächspartner','Interlocuteurs distingués','Interlocutores destacados','Interlocutori distinti'),
('Auto Battle','Auto Debate','Automatische Debatte','Débat automatique','Debate automático','Dibattito automatico')]
terminology={lang:{row[0]:row[i] for row in terms} for lang,i in [('en',1),('de',2),('fr',3),('es',4),('it',5)]}
for k,n,g,f,s,ii in terms:tr(n,g,f,s,ii)
save('config/theme.json',{'theme':theme,'terminology':terminology})
manifest=orig('manifest.json');manifest.update(id='the-grand-debate',name='The Grand Debate',version='1.0.0',engine_versions=['1.14.x'],description='Wisdom is earned, not inherited. An original nonviolent fictional Greek philosophical RPG.',long_description='12 philosophical schools, 30 classes, 540 skills, 20 open topics, 10 argument types and finite cooperative debate mechanics.',genre='Ancient Greece / Philosophical RPG')
for k in ('species','frontier_systems','compendium','summons'):manifest['content'].pop(k,None)
manifest['content'].update(intellectual_identity='content/intellectual_identity.json',operations='content/operations.json',scholarly_academy='content/scholarly_academy.json',wisdom_reference='content/wisdom_reference.json',settlement='content/settlement.json',encounter_layers='content/encounter_layers.json')
manifest['mechanics']=list(dict.fromkeys([x for x in manifest['mechanics'] if x not in ('expedition_vehicles','frontier_systems','pacts','compendium','summoning')]+['intellectual_identity','operations','scholarly_academy','wisdom_reference','settlement','encounter_layers','debate','nonviolent']))
save('manifest.json',manifest)
locs={'de':de,'fr':fr,'es':es,'it':it}
for lang,d in locs.items():
 p=OUT/'locales'/f'{lang}.json';existing=json.loads(p.read_text()) if p.exists() else {}
 existing.update(d);existing.update(terminology[lang])
 for loc in (OUT/'.world-locales.json',OUT/'.identity-locales.json',OUT/'locales/.identity-locales.json'):
  if loc.exists():existing.update(json.loads(loc.read_text()).get(lang,{}))
 save('locales/'+lang+'.json',existing)
english={k:k for d in locs.values() for k in d};p=OUT/'locales/en.json'
if p.exists():english={**json.loads(p.read_text()),**english}
english.update(terminology['en'])
for loc in (OUT/'.world-locales.json',OUT/'.identity-locales.json',OUT/'locales/.identity-locales.json'):
 if loc.exists():english.update(json.loads(loc.read_text()).get('en',{}))
save('locales/en.json',english)
(OUT/'README.md').write_text('# The Grand Debate · 1.0.0\n\nWisdom is earned, not inherited. Original nonviolent fictional philosophical academy RPG for Worldbound v1.14.x. Its original scholars and encounters use abstract discussion mechanics and never represent real people’s intellectual aptitude. Open philosophical questions remain open; rhetorical popularity is not proof.\n\n12 schools, 30 professions, 540 distinct abilities, 20 topics, ten authored argument types, eleven deterministic fallacy conditions, 12 scholarly equipment slots, 96 original items, 42 talent trees.\n')
print(f'The Grand Debate: {len(classes)} classes, {len(skills)} skills, {len(equipment)} items, {len(trees)} talent trees.')
if __name__=='__main__':
 import runpy
 runpy.run_path(str(ROOT/'scripts/localize_grand_debate_core.py'))
