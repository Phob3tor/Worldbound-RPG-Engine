#!/usr/bin/env python3
"""Original fictional afterlife bureaucracy satire. All rules are abstract RPG
systems; no assertions about or ridicule of any real faith or its followers."""
import copy,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'modules/celestial-bureaucracy'; OLD=ROOT/'modules/dead-mans-frontier'
def orig(k): return json.loads((OLD/k).read_text())
def save(k,d):
 p=OUT/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def title(s):return s.replace('_',' ').title()
de={};fr={};es={};it={}
def tr(e,g=None,f=None,s=None,i=None):
 de[e]=g or e;fr[e]=f or e;es[e]=s or e;it[e]=i or e;return e
palette=['#c8af86','#a3766d','#86aeb2','#a68d98','#909bb2','#b3afb3','#9ebda3','#b8949a','#d7c3a2','#858c95','#bec8c6','#a18e85','#bba8c7','#97a8a0']
C=[
('Clerk','Sachbearbeiter','support','healer','administrative procedural','discipline intelligence willpower','Reliable forms and tactically useful desk work','neat office attire or paper-compatible professional visual motif'),
('Senior Bureaucrat','Oberbeamter','support','controller','administrative judgment','discipline charisma intelligence','Coordinates team efficiency and policies','ornate but restrained office insignia'),
('Auditor','Rechnungsprüfer','controller','damage','judgment procedural','perception intelligence discipline','Reviews temporary bonuses and applications','precise geometric ledger motifs'),
('Tax Collector','Steuereintreiber','controller','support','administrative karma','intelligence charisma perception','Redistributes finite game resources','fictional financial office badge and brass ledger'),
('Reaper','Sensenmann','damage','tank','spectral physical','strength agility willpower','Abstract direct offensive and protective abilities','original gothic formal office motif independent of species'),
('Union Representative','Gewerkschaftsvertreter','support','tank','karma administrative','charisma willpower discipline','Protects colleagues and builds solidarity','muted union emblem and practical office attire'),
('Miracle Administrator','Wunderverwalter','healer','support','miracle procedural','willpower intelligence charisma','Applies approvals to restorative fictional miracles','pale brass approval motifs and soft fantasy light'),
('Compliance Officer','Compliance-Beauftragter','controller','support','procedural judgment','discipline intelligence perception','Limits harmful temporary effects and red tape','original compliance insignia and tidy attire'),
('Appeals Specialist','Einspruchsspezialist','healer','controller','procedural karma','willpower charisma intelligence','Removes temporary impediments and reviews applications','fictional parchment appeal motif'),
('Filing Assistant','Registraturhilfe','support','controller','ink administrative','dexterity discipline intelligence','Processes finite workload and files','paper file motifs matched to actual anatomy'),
('Executive Assistant','Assistenz der Direktion','support','healer','administrative procedural','discipline charisma intelligence','Supplies finite approval and planning resources','classic gold and navy administrative ornament'),
('Department Director','Abteilungsleiter','support','tank','judgment administrativa' if False else 'judgment administrative','charisma discipline willpower','Coordinates hierarchy without mandatory species or rarity','ornate fictional director insignia'),
('Soul Registrar','Seelenregistrator','controller','support','spectral ink','perception intelligence discipline','Marks entities and registers game-state information','original spectral ledger emblem'),
('Reincarnation Officer','Wiedergeburtsbeamter','healer','support','miracle karma','willpower intelligence discipline','Bounded revival, restoration and return','circular fictional transit motif'),
('Complaint Handler','Beschwerdesachbearbeiter','controller','healer','procedural karma','charisma willpower intelligence','Mitigates complaints and redistributes temporary statuses','woven complaint-file motif'),
('Forms Specialist','Formularspezialist','controller','support','ink procedural','intelligence dexterity discipline','Delays predefined enemy processes and reduces paperwork','folder and geometric stamp motif'),
('Stamp Master','Stempelmeister','support','controller','administrative ink','dexterity discipline intelligence','Generates and transfers approvals','original elaborate luminous seal motif'),
('Regulatory Inspector','Vorschriftenprüfer','controller','damage','judgment procedural','perception discipline intelligence','Inspects temporary skill conditions','original regulatory insignia'),
('Office Mediator','Büromediator','support','healer','karma administrative','charisma willpower perception','Resolves conflicts with sympathy and bounded effects','quiet balanced ornamental motif'),
('Legal Advisor','Rechtsberater','controller','support','procedural judgment','intelligence charisma discipline','Uses conditional objections and finite review','parchment and brass balance motif'),
('Archive Keeper','Archivhüter','support','controller','ink spectral','intelligence perception discipline','Preserves and recycles bounded effects','layered archival motifs'),
('Documentation Engineer','Dokumentationsingenieur','support','controller','ink technical' if False else 'ink administrative','intelligence dexterity discipline','Improves document and schedule resources','original angular paper-geometric motif'),
('Office Technician','Bürotechniker','tank','healer','physical ink','intelligence endurance dexterity','Repairs fictional devices and supports barriers','closed fantastical tool-case motif'),
('Investigator','Ermittler','controller','damage','judgment spectral','perception intelligence dexterity','Reveals game-defined advantages and files','tarnished archive badge and abstract evidence motif'),
('Debt Collector','Schuldeneintreiber','damage','controller','karma administrative','willpower endurance perception','Makes delayed game resource demands','fictional debt ledger seal and understated attire'),
('Bureaucratic Summoner','Ausschussbeschwörer','summoner','support','spectral procedural','willpower charisma intelligence','Convenes temporary bounded fictional committee members','small floating committee tokens'),
('Underpaid Intern','Unterbezahlter Praktikant','damage','support','administrative physical','agility intelligence perception','Improvises and develops competitively at any rarity','unassuming trainee insignia'),
('Quality Assurance Officer','Qualitätssicherungsbeauftragter','controller','support','procedural judgment','perception discipline intelligence','Improves reliability and reviews temporary conditions','precise test-card motif'),
('Process Optimizer','Prozessoptimierer','support','controller','administrative procedural','intelligence discipline perception','Processes paperwork and speeds finite applications','paired approval-and-timer symbol'),
('Ombudsperson','Ombudsperson','tank','healer','karma miracle','charisma endurance willpower','Protects staff and resolves fictional disputes','small neutral office support emblem')]
CIDS=[slug(c[0]) for c in C]
S=[
('angels','Angels','Engel','Fictional winged civil servants, unmistakable luminous halos or feathered wings.'),
('demons','Demons','Dämonen','Fictional horned office staff with supernatural pigmentation and distinct anatomy.'),
('grim_reapers','Grim Reapers','Sensenmänner','Fictional manifested skeletal or spectral administrative workers.'),
('spirits','Spirits','Geister','Translucent incorporeal office entities, no ordinary flesh.'),
('departed_humans','Departed Humans','Verstorbene Menschen','Original humanlike adults who have joined this fictional afterlife administration.'),
('cherubim','Cherubim','Cherubim','Small fantastical winged beings, original supernatural forms not real religious representation.'),
('celestial_constructs','Celestial Constructs','Himmlische Konstrukte','Fictional office automatons constructed from celestial metals and materials.'),
('living_documents','Living Documents','Lebendige Dokumente','Living paper, folders and rolls with real paper morphology rather than humans.'),
('living_seals','Living Seals','Lebendige Siegel','Animated authorization and seal shapes in nonhuman morphology.'),
('soul_constructs','Soul Constructs','Seelenkonstrukte','Original abstract soul-light and geometric fictional constructed anatomy.'),
('forgotten_deities','Forgotten Deities','Vergessene Gottheiten','Original invented fantasy deities without proper jurisdiction, no real-world religion.'),
('regulatory_entities','Regulatory Entities','Vorschriftenwesen','Abstract embodied fictional rules and regulatory structures.'),
('inkborn','Inkborn','Tintengeborene','Living ink and parchment fragments with nonhuman contours.'),
('paper_golems','Paper Golems','Papiergolems','Folded and layered paper constructs with palpable paper structure, not costume.')]
SIDS=[s[0] for s in S]
F=[
('eternal_affairs','Department of Eternal Affairs','Abteilung für ewige Angelegenheiten','Coordinates ordinary eternal affairs. Its oldest resolution concerns a filing cabinet nobody can retire.','antique brass hourglass and ivory border','initiative'),
('infernal_revenue_service','Infernal Revenue Service','Infernalische Finanzbehörde','Books invented supernatural taxes and negotiates impossible budgets; reformers and traditionalists disagree.','burgundy ledger and decorative brass coin','attack'),
('office_of_reincarnation','Office of Reincarnation','Amt für Wiedergeburt','Reassigns fictional souls according to bounded applications; a circular chair plan caused a century of routing disputes.','circular transit arrows and small registration star','healing'),
('ministry_of_miracles','Ministry of Miracles','Ministerium für Wunder','Reviews licenses for entirely invented miracles and argues whether a queue should really require a queue.','pale geometric sun around an approval seal','healing'),
('final_judgments','Bureau of Final Judgments','Amt für Endbewertungen','Records evaluations within this fictional world; its staff disagree on what a final review can mean.','symmetrical brass balance and open document','defense'),
('unfinished_business','Department of Unfinished Business','Abteilung für unerledigte Angelegenheiten','Helps displaced and restless invented spirits close unfinished stories, when paperwork permits.','misty folder with open silver circle','resistance'),
('celestial_compliance','Celestial Compliance Agency','Himmlische Compliance-Agentur','Interprets fictional regulations and handles the paradox of a policy regulating its own existence.','original compliance checkmark inside a geometric shield','status_accuracy'),
('divine_complaints','Office of Divine Complaints','Amt für göttliche Beschwerden','Mediates complaints about administrative decisions; half its workers propose shorter forms, the other half require a form for that.','ivory complaint file and burgundy seal','status_resistance'),
('union_of_grim_reapers','Union of Grim Reapers','Gewerkschaft der Sensenmänner','Represents all consenting colleagues. Its collective agreement includes an enforceable quiet lunch break.','original gold union ribbon and stylized dark hourglass','defense'),
('ministry_of_destiny','Ministry of Destiny','Ministerium des Schicksals','Schedules fictional future events without certainties; competing staff have submitted several alternative Mondays.','blue branching threads and modest gold star','accuracy'),
('missing_souls','Department of Missing Souls','Abteilung für vermisste Seelen','Helps misplaced fictional souls and objects find the correct destination, even when destinations change.','open brass map and tiny silver point','evasion'),
('independent_auditors','The Independent Auditors','Die unabhängigen Prüfer','An independent review office that audits the other departments and occasionally audits its own auditors.','charcoal magnifying-glass emblem and ivory register','status_accuracy')]
FIDS=[x[0] for x in F]
factions={};sets={};rep={};synergies=[]
for i,(id,n,g,desc) in enumerate(S):
 tr(n,g)
 factions[id]={'id':id,'name':n,'description':desc,'theme':n+' original supernatural morphology','color':palette[i],'bonus_stat':['accuracy','status_accuracy','healing','defense','evasion','initiative','status_resistance','attack'][i%8],'bonus_two':.016,'bonus_three':.025,'bonus_four':.033,'bonus_five':.042,'set_id':'existence_'+id,'set_name':n+' Office Issue','name_pool':id,'icon_prompt':'Centered original fictional dark fantasy icon of '+desc+', medium gray, no text'}
 sets['existence_'+id]={'name':n+' Office Issue','theme':n+' original office ornament','bonuses':{'2':{'initiative':2},'4':{'defense':2,'accuracy':.007}},'boss_only':True,'faction_only':True,'faction_id':id}
for i,(id,n,g,desc,motif,stat) in enumerate(F):
 tr(n,g)
 rep[id]={'id':id,'name':n,'description':desc,'theme':motif,'color':palette[i],'bonus_stat':stat,'bonus_two':.018,'bonus_three':.025,'bonus_four':.034,'bonus_five':.042,'set_id':'department_'+id,'set_name':n+' Issue','relations':{FIDS[(i+3)%12]:'Cooperates under a negotiated service protocol.',FIDS[(i+7)%12]:'Disagrees over responsibility for a disputed application.'},'icon_prompt':'Single centered original departmental emblem: '+motif+', medium gray, no text'}
 sets['department_'+id]={'name':n+' Issue','theme':motif,'bonuses':{'2':{'initiative':1.5},'4':{'defense':2.1,'status_accuracy':.006}},'boss_only':True,'requirements':{'group:department':[id]}}
 synergies.append({'id':'celestial_department_'+id,'name':n+' Coordination','description':'Two members of this department share a finite cooperation bonus.','groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_conditions':{'department':{'members':{id:2}}},'effects':[{'type':'stat','stat':stat,'power':.018}]})
for i,id in enumerate(['grim_reapers_union','office_workers_union','constructs_guild','archivists_union','independent_professionals']):
 synergies.append({'id':'celestial_union_'+id,'name':title(id)+' Solidarity','description':'Two consenting members of a union gain a bounded support bonus.','groups':[],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'group_conditions':{'union':{'members':{id:2}}},'effects':[{'type':'stat','stat':['defense','healing','resistance','status_accuracy','initiative'][i],'power':.018}]})
for i,(a,b,stat) in enumerate([('clerk','filing_assistant','initiative'),('auditor','regulatory_inspector','status_accuracy'),('miracle_administrator','stamp_master','healing'),('tax_collector','debt_collector','attack'),('reaper','union_representative','defense'),('appeals_specialist','legal_advisor','status_resistance'),('complaint_handler','office_mediator','healing'),('soul_registrar','reincarnation_officer','resistance'),('process_optimizer','documentation_engineer','initiative'),('office_technician','quality_assurance_officer','defense'),('archive_keeper','investigator','accuracy'),('department_director','executive_assistant','status_accuracy'),('underpaid_intern','ombudsperson','evasion'),('forms_specialist','bureaucratic_summoner','status_accuracy')]):
 synergies.append({'id':'celestial_pair_'+a+'_'+b,'name':title(a)+' & '+title(b),'description':'Complementary professionals share a small tactical advantage.','groups':[[a],[b]],'faction_groups':[],'distinct_classes':0,'distinct_factions':0,'faction_min':0,'effects':[{'type':'stat','stat':stat,'power':.023}]})
fd=orig('content/factions.json');fd.update(factions=factions,sets={k:v for k,v in sets.items() if k.startswith('existence_')},weights={s:1 for s in SIDS},label='Existence Form',label_plural='Existence Forms',group_label='Existence Form',reputation_dimension='department',reputation_factions=rep,tiers=[[0,'Unfiled'],[15,'Received'],[50,'Recognized'],[120,'Accredited'],[250,'Trusted'],[450,'Eternal Colleague']],shop_supplies={'id':'supplies','name':'Approved Office Supplies','tier':1,'cost':4,'kind':'materials','materials':{'parchment_sheets':5,'celestial_ink':4,'rubber_seals':2,'coffee_tokens':1}})
save('content/factions.json',fd);save('content/synergies.json',synergies)
DAMAGE=['physical','administrative','judgment','miracle','ink','procedural','karma','spectral']
for e,g,f,s,ii in [('physical','Physisch','Physique','Físico','Fisico'),('administrative','Administrativ','Administratif','Administrativo','Amministrativo'),('judgment','Bewertung','Jugement','Juicio','Giudizio'),('miracle','Wunder','Miracle','Milagro','Miracolo'),('ink','Tinte','Encre','Tinta','Inchiostro'),('procedural','Verfahren','Procédural','Procedimental','Procedurale'),('karma','Karmabalance','Karma','Karma','Karma'),('spectral','Spektral','Spectral','Espectral','Spettrale')]:tr(e,g,f,s,ii)
resources=[]
for id,n,g,col,max_,sta,regen in [('approval','Approval','Genehmigung','#c9aa72',10,4,1),('paperwork','Paperwork','Verwaltungsaufwand','#aa7884',20,0,0),('karma','Karma Balance','Karmabalance','#8ab5ac',20,10,0),('focus','Focus','Fokus','#b9bec9',10,7,2),('stamina','Stamina','Ausdauer','#c5b88c',10,6,2)]:
 d={'id':id,'name':tr(n,g),'color':col,'max':max_,'start':sta,'regen':regen,'action_gain':0,'regen_timing':'round','description':'Finite fictional RPG resource; not a statement about religion, morality, actual work or well-being.','icon_prompt':'Single original fantasy office emblem for '+n+', centered on neutral medium gray, no writing'}
 if id=='paperwork':d['polarity']='negative'
 resources.append(d)
save('content/combat_resources.json',{'definitions':resources,'classes':{x:[r['id'] for r in resources] for x in CIDS},'groups':{'faction':{}},'default':[r['id'] for r in resources],'ap_mode':'both'})
profiles=json.loads((OUT/'content/species.json').read_text()) if (OUT/'content/species.json').exists() else {}
classes=[]
for i,(n,g,role,second,types,attrs,description,vis) in enumerate(C):
 id=CIDS[i];typ,typ2=types.split();tr(n,g);stat='defense' if role=='tank' else 'hp' if role=='healer' else 'status_accuracy' if role=='controller' else 'attack'
 resource='approval' if id in ('miracle_administrator','stamp_master','department_director','reincarnation_officer','bureaucratic_summoner') else 'focus' if role in ('controller','damage') else 'stamina'
 classes.append(dict(id=id,name=n,role=role,secondary_role=second,role_label=role.title(),description=description+'. All game actions are fictional.',preferred=attrs.split(),tags=[typ,typ2,role,'bureaucracy'],mastery=[n+' Qualifications','taken' if role=='tank' else 'healing' if role=='healer' else 'effects' if role=='controller' else 'uses' if role in ('support','summoner') else 'damage',stat],icon='target',portrait_hint=vis,icon_prompt='Single centered original fantasy bureaucracy profession badge for '+n+'; abstract '+typ+' motif, medium neutral gray, no writing',gear_recommendation='Compatible fictional office accessories, seals and relics.',resource=resource,allowed_factions=[s for s in SIDS if not profiles or id in profiles[s]['allowed_classes']]))
save('content/classes.json',classes);save('content/mastery.json',{c['id']:c['mastery'] for c in classes});save('content/damage_types.json',DAMAGE)
if profiles:save('content/compatibility.json',{'version':1,'rules':[{'target':'class','when':{'faction':[id]},'allow':p['allowed_classes']} for id,p in profiles.items()]})
else:save('content/compatibility.json',{'version':1,'rules':[]})
for x in ('balancing','rarity','character_rules','chronicle'):save('content/'+x+'.json',orig('content/'+x+'.json'))
STATUS=[
('stunned','Disoriented Pause','Orientierungspause','negative','physical',{},0,0,{'stun':True}),
('weakened','Weakened','Geschwächt','negative','administrative',{'attack':-.12},0,0,{}),
('exposed','Exposed','Ungeschützt','negative','judgment',{'defense':-.12},0,0,{}),
('marked','Registered','Registriert','negative','ink',{'damage_taken':.09},0,0,{}),
('slowed','Slowed','Verlangsamt','negative','procedural',{'initiative':-.14},0,0,{}),
('silenced','Interrupted','Unterbrochen','negative','procedural',{},0,0,{'silence':True}),
('blinded','Unclear Filing','Unklare Ablage','negative','ink',{'accuracy':-.12},0,0,{}),
('feared','Under Pressure','Unter Druck','negative','judgment',{'attack':-.10,'accuracy':-.07},0,0,{}),
('guarded','Guarded','Geschützt','positive','physical',{'defense':.13},0,0,{}),
('inspired','Inspired','Inspiriert','positive','karma',{'attack':.07,'accuracy':.04},0,0,{}),
('fortified','Fortified','Verstärkt','positive','physical',{'defense':.15},0,0,{}),
('warded','Compliant','Vorschriftsgemäß','positive','procedural',{'status_resistance':.12},0,0,{}),
('regenerating','Recovering','Erholend','positive','miracle',{},0,.026,{}),
('haste','Quickened','Beschleunigt','positive','administrative',{'initiative':.14},0,0,{}),
('cloaked','Out of Office','Außer Haus','positive','administrative',{'evasion':.12},0,0,{}),
('temporary_immunity','Brief Immunity','Kurze Immunität','positive','miracle',{},0,0,{'immunity':True}),
('red_tape','Red Tape','Amtsschimmel','negative','procedural',{'initiative':-.09,'status_accuracy':-.06},0,0,{}),
('under_review','Under Review','In Prüfung','negative','judgment',{'status_resistance':-.08},0,0,{}),
('approved','Approved','Genehmigt','positive','miracle',{'accuracy':.055,'status_accuracy':.07},0,0,{}),
('pending_signature','Pending Signature','Unterschrift ausstehend','negative','procedural',{'initiative':-.08},0,0,{}),
('returned','Returned for Correction','Zur Korrektur zurückgegeben','negative','ink',{'damage_taken':.05},.012,0,{}),
('expedited','Expedited','Beschleunigt bearbeitet','positive','administrative',{'initiative':.08,'evasion':.03},0,0,{}),
('appealed','Appealed','Angefochten','positive','karma',{'status_resistance':.08,'defense':.06},0,0,{}),
('overloaded','Overloaded','Überlastet','negative','administrative',{'defense':-.09,'evasion':-.05},0,0,{}),
('union_solidarity','Union Solidarity','Gewerkschaftssolidarität','positive','karma',{'status_resistance':.08,'defense':.07},0,0,{}),
('compliance_hold','Compliance Hold','Compliance-Sperre','negative','judgment',{'status_accuracy':-.10},0,0,{}),
('overdue','Overdue','Überfällig','negative','administrative',{'initiative':-.06},.013,0,{}),
('focused','Focused','Fokussiert','positive','procedural',{'accuracy':.09,'crit':.05},0,0,{}),
('counterattack','Reactive Objection','Reaktiver Einspruch','positive','judgment',{},0,0,{'counter':True}),
('reassured','Reassured','Beruhigt','positive','karma',{'status_resistance':.08},0,.01,{}),
('disarmed','Unsettled','Verunsichert','negative','physical',{'attack':-.08},0,0,{'disarm':True}),
('rooted','In the Queue','In der Warteschlange','negative','procedural',{'initiative':-.12,'evasion':-.05},0,0,{}),
('shaken','Shaken','Erschüttert','negative','judgment',{'accuracy':-.05,'initiative':-.08},0,0,{}),
('burning','Ink Flare','Tintenflamme','negative','ink',{},.020,0,{}),
('bleeding','Exertion','Anstrengung','negative','physical',{},.016,0,{}),
('poisoned','Tainted Ledger','Getrübtes Register','negative','karma',{},.018,0,{}),
('shielded','Sheltered','Geborgen','positive','miracle',{'damage_taken':-.09},0,0,{}),
('empowered','Empowered','Gestärkt','positive','karma',{'attack':.10},0,0,{}),
('restoring','Restoring','Erholend','positive','miracle',{},0,.02,{}),
('blessed','Reinforced','Verstärkt','positive','miracle',{'defense':.06,'status_resistance':.08},0,0,{}),
('charged','Approval Reserve','Genehmigungsreserve','positive','administrative',{'attack':.08},0,0,{'resource_condition':{'resource':'approval','min':2}}),
('shadowed','On the Waiting List','Auf der Warteliste','positive','spectral',{'initiative':.07,'evasion':.06},0,0,{})]
stdefs=[];stn={};std={}
for id,n,g,kind,typ,mods,dot,hot,flags in STATUS:
 tr(n,g);stn[id]=n;std[id]=g
 description=n+': '+('; '.join([f'{k.replace("_"," ")} {v*100:+.0f}%' for k,v in mods.items()]+([f'{dot*100:.1f}% health lost per turn'] if dot else [])+([f'{hot*100:.1f}% health recovered per turn'] if hot else [])) or 'A bounded temporary fictional game effect.')
 tr(description,g+': Begrenzter vorübergehender Kampfzustand.')
 stdefs.append(dict(id=id,name=n,kind=kind,mods=mods,dot=dot,hot=hot,stack=1,damage_type=typ,description=description,icon_prompt='Single bold centered original wax seal or fantastical office motif for '+n+', medium gray, no writing.',**flags))
save('content/status_effects.json',stdefs)
# Temporary committee apparitions use established finite summons.
summons=[]
for i,(id,n,g,cl,typ,vis) in enumerate([
('temporary_clerk','Temporary Clerk','Aushilfssachbearbeiter','bureaucratic_summoner','administrative','a tiny floating filing folder with original wax seals'),
('audit_observer','Audit Observer','Prüfungsbeobachter','auditor','judgment','a spectral tiny brass ledger and rotating eye-shaped ornament'),
('committee_chair','Committee Chair','Ausschussvorsitz','bureaucratic_summoner','procedural','an animated empty ornamental office chair with hovering paper fragments'),
('union_delegate','Union Delegate','Gewerkschaftsdelegierter','union_representative','karma','a small floating union emblem with folded paper wings'),
('miracle_attendant','Miracle Attendant','Wunderassistenz','miracle_administrator','miracle','a soft luminous invented miniature filing seal'),
('printer_sprite','Printer Sprite','Druckergeist','office_technician','ink','a tiny fictional spectral office printer-shaped abstract silhouette')]):
 tr(n,g);op='heal' if i in (0,4) else 'shield' if i in (2,3) else 'damage';power=.085 if op!='damage' else .45;target='ally' if op!='damage' else 'enemy'
 effects=[{'op':op,'power':power,**({'type':typ} if op=='damage' else {})}]
 summons.append(dict(id=id,name=n,description=vis,portrait_hint=vis,animation=typ,archetype=cl,duration=2,owner_death='remove',order='after_owner',target_priority='normal',resources=[],stats={'hp':.30,'attack':.32,'defense':.56,'initiative':.85},damage_type=typ,basic_action=op,basic_power=power,abilities=[],ai_priority='healing' if op=='heal' else 'protection' if op=='shield' else 'control',skills=[{'id':'summon_skill_celestial_'+id,'name':n+' Action','description':'Bounded assistance from an ephemeral fictional committee member.','target':target,'category':'support' if op!='damage' else 'direct','ap':2,'cooldown':2,'accuracy':.94,'critical':False,'animation':typ,'effects':effects}]))
save('content/summons.json',{'max_per_team':3,'max_per_owner':1,'max_total_per_team':9,'max_total_per_owner':3,'lifetime':'rounds','templates':summons})
# Twelve server-defined applications, each with a finite terminal process.
JUR=[('miracles','Miracles','Wunder'),('taxation','Taxation','Besteuerung'),('reincarnation','Reincarnation','Wiedergeburt'),('complaints','Complaints','Beschwerden'),('auditing','Auditing','Prüfung'),('destiny','Destiny','Schicksal'),('soul_management','Soul Management','Seelenverwaltung'),('compliance','Compliance','Vorschriftenkontrolle'),('employee_affairs','Employee Affairs','Personalangelegenheiten'),('extraordinary_events','Extraordinary Events','Außergewöhnliche Ereignisse')]
JIDS=[r[0] for r in JUR]
CLJ=['employee_affairs','destiny','auditing','taxation','soul_management','employee_affairs','miracles','compliance','complaints','soul_management','employee_affairs','destiny','soul_management','reincarnation','complaints','compliance','miracles','auditing','complaints','compliance','soul_management','extraordinary_events','employee_affairs','auditing','taxation','extraordinary_events','employee_affairs','compliance','destiny','complaints']
def eff(op,power,**kw): return {'op':op,'power':power,**kw}
def hit(typ,power,**kw):return eff('damage',round(power,5),type=typ,**kw)
def st(s,d=2,ch=.72,**kw):return {'op':'status','status':s,'duration':d,'chance':ch,**kw}
APPS=[
('miraculous_restoration','Miraculous Restoration','Wundersame Wiederherstellung','miracles','all_allies',3,1,[eff('heal',.19),st('approved',2,1)]),
('protective_authorization','Protective Authorization','Schutzgenehmigung','employee_affairs','ally',2,1,[eff('shield',.30),st('union_solidarity',2,1)]),
('budget_reallocation','Budget Reallocation','Budgetumschichtung','taxation','all_allies',2,0,[eff('resource',1,resource='approval'),eff('resource',2,resource='focus')]),
('reincarnation_request','Reincarnation Request','Wiedergeburtsantrag','reincarnation','ally',3,1,[eff('revive',.19),eff('heal',.10),eff('cleanse',2)]),
('formal_complaint','Formal Complaint','Formelle Beschwerde','complaints','enemy',1,0,[hit('procedural',.75),st('red_tape',2,.82),eff('dispel',1)]),
('regulatory_injunction','Regulatory Injunction','Verfügung','compliance','enemy',2,1,[hit('judgment',.88),st('compliance_hold',2,.85),eff('dispel',2)]),
('archival_recovery','Archival Recovery','Archivwiederherstellung','soul_management','ally',1,0,[eff('heal',.20),eff('cleanse',1),eff('resource',2,resource='focus')]),
('emergency_processing','Emergency Processing','Notfallbearbeitung','extraordinary_events','all_allies',2,1,[eff('shield',.12),st('expedited',2,1),eff('workload',-10)]),
('compliance_review','Compliance Review','Compliance-Prüfung','auditing','all_enemies',2,1,[eff('dispel',1),st('under_review',2,.78)]),
('maximum_evaluation','Maximum Evaluation','Höchstbewertung','destiny','enemy',3,1,[hit('judgment',1.45),st('overdue',2,.8),eff('workload',12)]),
('collective_agreement','Collective Agreement','Tarifvereinbarung','employee_affairs','all_allies',2,1,[eff('heal',.10),eff('shield',.10),st('union_solidarity',2,1)]),
('closing_documentation','Closing Documentation','Abschlussdokumentation','extraordinary_events','self',1,0,[eff('resource',2,resource='approval'),eff('workload',-15)])]
appdefs=[]
for i,(id,n,g,j,target,cost,sign,app_effects) in enumerate(APPS):
 tr(n,g)
 stages=[{'id':'submitted','name':'Submitted','rounds':1},{'id':'under_review','name':'Under Review','rounds':1 if i%3 else 2},{'id':'approved','name':'Approved','rounds':1}]
 if sign:stages.insert(2,{'id':'pending_signature','name':'Pending Signature','rounds':1})
 appdefs.append({'id':id,'name':n,'description':'Original bounded fictional application. All effects are predefined and terminate by a server deadline.','jurisdiction':j,'stages':stages,'approval_cost':cost,'signatures':sign,'max_delay':2,'priority':4+i%5,'owner_down':'cancel' if i%3 else 'continue','target':target,'effects':app_effects})
pwork=[]
for id,n,g,at,desc,ini,ap,reg,delay in [
('manageable','Manageable Workload','Bewältigbarer Aufwand',0,'No workload penalty.',0,0,0,0),
('growing_backlog','Growing Backlog','Wachsende Rückstände',25,'A small initiative penalty.',-.025,0,0,0),
('administrative_pressure','Administrative Pressure','Verwaltungsdruck',50,'Initiative and regeneration mildly reduced.',-.055,0,1,0),
('critical_overload','Critical Overload','Kritische Überlastung',75,'Slightly reduced initiative and more expensive specialist actions.',-.085,1,1,0),
('bureaucratic_crisis','Bureaucratic Crisis','Bürokratische Krise',100,'Maximum bounded penalties; basic actions and relief remain possible.',-.12,1,1,1)]:
 tr(n,g);pwork.append(dict(id=id,name=n,at=at,description=desc,initiative=ini,ap_penalty=ap,regen_penalty=reg,delay_penalty=delay))
RULES=[
('audit_window','Audit Window',2,55,[],{'round':3},{'status_accuracy':.05},{'classes':['auditor','regulatory_inspector','quality_assurance_officer']}),
('lunch_break','Mandatory Lunch Break',2,45,[],{'round':4},{'healing':.05},{'resource_regen':{'stamina':1}}),
('signature_required','Signature Required',2,60,['expedited_queue'],{'round':5},{'initiative':-.045},{}),
('office_hours','Office Hours',2,35,[],{'round':2},{'accuracy':.04},{}),
('union_meeting','Union Meeting',2,50,[],{'round':3},{'defense':.05},{'affinity':{'dimension':'union','values':['grim_reapers_union','office_workers_union','constructs_guild','archivists_union','independent_professionals']}}),
('system_unavailable','System Unavailable',2,65,[],{'round':6},{'status_accuracy':-.05},{'resource_regen':{'focus':-1}}),
('expedited_queue','Expedited Queue',2,60,['signature_required'],{'round':5},{'initiative':.05},{'resource_regen':{'approval':1}}),
('jurisdiction_shift','Jurisdiction Shift',2,40,[],{'phase':2},{'status_resistance':.04},{'clear_statuses':['red_tape','pending_signature']})]
rulesdefs=[{'id':id,'name':n,'description':'Temporary, bounded fictional administrative condition.','duration':d,'priority':p,'conflicts':conf,'trigger':trigger,'mods':mods,**extra} for id,n,d,p,conf,trigger,mods,extra in RULES]
combos=[]
for i,(status,typ,extra,n) in enumerate([('marked','ink','exposed','Shared Registry'),('under_review','judgment','overdue','Review Concord'),('red_tape','procedural','returned','Checked Application'),('overloaded','administrative','slowed','Paperwork Relief'),('compliance_hold','judgment','under_review','Inspection Review'),('overdue','karma','red_tape','Eternal Deadline')]):
 combos.append({'id':'celestial_combo_'+str(i),'name':n,'required_statuses':[status],'damage_types':[typ],'require_partner':True,'bonus_damage':.08,'effects':[{'op':'status','status':extra,'duration':1,'chance':.6}],'consume_statuses':[status],'cooldown':2,'max_per_turn':1})
thresholds=[{'id':x,'name':n,'at':at,'description':'Neutral optional attention signal for generic administrative consultations.','mods':{},'opponent_intel':0} for x,n,at in [('unknown','Desk Quiet',0),('observed','Received',20),('suspected','Noted',40),('identified','Discussed',60),('compromised','Public Record',80)]]
save('content/combat_rules.json',{'basic_type':'physical','basic_name':tr('Basic Action','Basisaktion'),'disarm_types':['physical'],'revive_cap':1,'enforce_ability_classes':True,'effect_aware_ai':True,'attrition':{'start':10,'damage_per_round':.047,'damage_cap':.85,'recovery_per_round':.075,'recovery_cap':.80},'status_combos':combos,'max_combo_chain':2,'encounter':{'stability_name':'Administrative Stability','initial_stability':78,'round_delta':0,'individual_initial':70,'individual_round_delta':0,'max_active':2,'max_layers':6,'rules':rulesdefs},'operations':{'intel_resource':'focus','influence_resource':'stamina','team_intel_max':20,'team_intel_start':0,'team_influence_max':20,'team_influence_start':0,'exposure_start':0,'exposure_thresholds':thresholds,'negotiation':{'enabled':True,'round_limit':10,'goal':14}},'processes':{'approval_resource':'approval','workload_resource':'paperwork','karma_resource':'karma','initial_workload':0,'round_workload_delta':0,'team_workload_enabled':True,'max_active_per_team':3,'max_active_per_owner':1,'max_total_per_team':12,'karma_max':10,'initial_karma':0,'karma_affinity':{c:['positive','negative','balanced'][i%3] for i,c in enumerate(CIDS)},'jurisdictions':[{'id':j,'name':tr(n,g),'description':'Optional bounded fictional administrative classification.'} for j,n,g in JUR],'class_jurisdictions':{c:list(dict.fromkeys([CLJ[i],JIDS[(i+2)%10]])) for i,c in enumerate(CIDS)},'red_tape_statuses':['red_tape','pending_signature','returned','overloaded'],'workload_thresholds':pwork,'applications':appdefs,'negotiation_application':'closing_documentation','basic_application':'closing_documentation'}})
# 30 individual curricula. Precise numerical effects, finite process actions,
# jurisdiction markers and resource costs distinguish them.
NAMES=[
['Mandatory Lunch Break','Please File This','Coffee Requisition','Expedited Processing','Endless Desk Reserve','Clerical Qualification'],
['This Meeting Could Have Been an Email','Mandatory Training','Minutes of the Meeting','Pending Consultation','Directorate Reserve','Senior Qualification'],
['Under Investigation','Internal Audit','Unscheduled Inspection','Audit the Audit','Audit Reserve','Audit Qualification'],
['Budget Cuts','Revenue Reallocation','Fiscal Reconciliation','Tax Refund Pending','Ledger Reserve','Accounting Qualification'],
['Pension Age: Never','Grim Duty','Final Notice','Request for Reconsideration','Reaper Reserve','Reaper Qualification'],
['Mandatory Team Building','Collective Agreement','Protect the Colleague','Lunch Break Enforcement','Union Reserve','Union Qualification'],
['Miracle Request Submitted','Miraculous Recovery','Divine Rubber Stamp','Approved Intervention','Miracle Reserve','Miracle Qualification'],
['Form 666-B','Compliance Review','According to Paragraph 42','Temporary Exemption','Compliance Reserve','Compliance Qualification'],
['Please Resubmit','Appeal Received','Corrected Documentation','Compensation Pending','Appeal Reserve','Appeal Qualification'],
['Excessive Documentation','All Documents Are Present','Perfectly Filed','Incorrect File Format','Filing Reserve','Filing Qualification'],
['Employee of the Month','Office Supply Request','Sign Here Please','Calendar Coordination','Executive Reserve','Executive Qualification'],
['Administrative Singularity','Closing Committee','Departmental Mandate','Staffing Decision','Director Reserve','Director Qualification'],
['Soul Registry Entry','Missing Attachment','Search the Index','Registered Presence','Registry Reserve','Registry Qualification'],
['Paradise Application Denied','Reincarnation Request','Emergency Reassignment','Return Authorized','Reincarnation Reserve','Reincarnation Qualification'],
['Not My Department','Formal Complaint','Kindly Remain Calm','Complaint Reopened','Complaint Reserve','Complaint Qualification'],
['Please Take a Number','We Will Get Back to You','Your Case Is Being Reviewed','Returned in Triplicate','Form Reserve','Forms Qualification'],
['Absolute Stamp','Signature Received','Authorization Transfer','Request Approved','Stamp Reserve','Stamp Qualification'],
['Unauthorized Apocalypse','Regulatory Injunction','Policy Revision','Temporary Suspension','Inspector Reserve','Inspection Qualification'],
['Office Truce','Common Ground','Reasonable Concession','Shared Breakroom','Mediation Reserve','Mediation Qualification'],
['According to Subparagraph 7','Final Appeal','Clause Reconsidered','Admissible Objection','Legal Reserve','Legal Qualification'],
['Duplicate Application','Archival Recovery','Copy of the Original','Archived Benefit','Archive Reserve','Archive Qualification'],
['The System Is Currently Unavailable','Documentation Upgrade','Batch Processing','Exceptional Filing','Engineering Reserve','Engineering Qualification'],
['The Last Working Printer','Emergency Maintenance','Repair Authorization','Printer Resubmission','Technician Reserve','Technician Qualification'],
['Missing Soul Index','The Unfiled Case','Evidence Under Review','Investigative Reconciliation','Investigation Reserve','Inquiry Qualification'],
['Invoice Overdue','Delayed Payment Request','Balance Collected','Outstanding Amount','Debt Reserve','Collection Qualification'],
['Emergency Committee','Temporary Clerk Requested','Meeting in Quadruplicate','Committee Consensus','Committee Reserve','Committee Qualification'],
['Out of Office','Overqualified Intern','Please Promote Me','Unofficial Solution','Intern Reserve','Intern Qualification'],
['Quality Review','Returned for Testing','Defect Report','Signed-Off Release','Quality Reserve','QA Qualification'],
['Queue Reduction','Emergency Processing','Optimized Request','One Less Form','Optimization Reserve','Process Qualification'],
['A Reasonable Exception','Collective Remedy','Quiet Negotiation','Protection from Paperwork','Ombuds Reserve','Ombuds Qualification']]
OPEN=[
['lunch','clear_work','approval','expedite'],['expedite','brief','application','sign'],['audit','dispel','audit','reveal'],['drain','application','karma_transfer','appeal'],
['survive_buff','attack','delay','application'],['brief','application','shield','clear_work'],['application','heal','approval','sign'],['suppress','application','counter','appeal'],
['delay','appeal','cleanse','approval'],['paper_attack','clear_work','application','delay'],['brief','approval','sign','transfer'],['application','summon','brief','teamshield'],
['mark','delay','reveal','paper_attack'],['revive_block','application','heal','revive'],['appeal','application','teamheal','paper_attack'],['delay','delay','delay','paper_attack'],
['approval','sign','transfer','expedite'],['audit','application','suppress','delay'],['mediate','brief','karma_transfer','teamheal'],['counter','appeal','delay','audit'],
['application','application','reveal','heal'],['drain','approval','expedite','clear_work'],['technical','repair','sign','clear_work'],['mark','reveal','audit','clear_work'],
['paper_attack','application','drain','karma_transfer'],['summon','summon','sign','application'],['cover','attack','approval','clear_work'],['audit','delay','reveal','sign'],
['clear_work','application','expedite','sign'],['appeal','application','mediate','shield']]
# Choose class-affine application per occurrence (target matches the type).
PICKS=[
[11],[2,11],[8],[2],[9],[10],[0],[5],[4],[11],[7],[10],[6],[3],[4],[5],[11],[5],[10],[5],[11,6],[11],[1],[8],[9],[10],[7],[8],[7],[10]]
MOTIFS=['Clerk','Senior','Audit','Taxation','Reaping','Union','Miracle','Compliance','Appeals','Filing','Executive','Directorate','Registry','Reincarnation','Complaints','Forms','Stamp','Regulation','Mediation','Legal','Archive','Documentation','Technical','Investigation','Debt','Committee','Internship','Quality','Optimization','Ombuds']
PATHS={
'damage':['attack','area','mark','paper_attack','passive','delay','drain','application','attack','burst','ultimate','area_ultimate'],
'controller':['paper_attack','reveal','application','drain','passive','audit','area','delay','suppress','burst','ultimate','area_ultimate'],
'healer':['teamheal','heal','clear_work','approval','passive','cleanse','shield','application','appeal','sanctuary','ultimate_heal','ultimate_ward'],
'tank':['shield','teamshield','clear_work','counter','passive','cleanse','delay','application','attack','sanctuary','ultimate_ward','ultimate'],
'support':['transfer','teamheal','brief','clear_work','passive','application','sign','expedite','karma_transfer','sanctuary','ultimate_heal','ultimate_ward'],
'summoner':['summon','teamheal','shield','approval','passive','sign','expedite','application','clear_work','sanctuary','ultimate_ward','ultimate']}
skills=[]
def effect_text(e):
 op=e['op'];p=e.get('power',0)
 if op=='damage':return f"{title(e['type'])} damage ×{p:.3f}"
 if op=='status':return f"{stn[e['status']]} ({e['duration']} turns, {e['chance']:.0%})"
 if op in ('resource','drain_resource','transfer_resource'):return f"{title(op)} {p} {e['resource']}"
 if op=='summon':return 'Convene finite '+title(e['summon'])
 if op in ('heal','shield','revive','survive','round_heal','opening_shield'):return f'{title(op)} {p:.1%} of max HP'
 if op=='passive_mod':return f'{title(e["stat"])} passive {p:+.1%}'
 return f'{title(op)} {p}'
def add(i,j,n,code,ger=None):
 c=classes[i];cid=c['id'];typ,typ2=C[i][4].split();resource=c['resource'];role=c['role'];p=.92+(i*18+j)/4500
 cat,target,ap,cd,cost='direct','enemy',2,1,1
 mod=None;opmod=None;effects=[]
 h=lambda x,**kw:hit(typ,x*p,**kw)
 neg=['red_tape','under_review','returned','overloaded','compliance_hold','overdue','marked','slowed','exposed'][i%9]
 buff=['approved','expedited','appealed','union_solidarity','inspired','focused','warded','haste','cloaked'][i%9]
 sup=lambda x:round(x+(i*18+j)/20000,5)
 # Administrative actions retain ordinary AP/resource limits and carry
 # optional workload, jurisdiction, approval and process metadata.
 if code=='attack':effects=[h(1.12,pierce=.06+i%4*.025),st(neg,1,.46)]
 elif code=='area':cat,target,ap,cd,cost='area','all_enemies',3,2,2;effects=[h(.55),st(neg,2,.56)];mod={'target_workload_delta':4}
 elif code=='mark':cat='debuff';effects=[h(.74),st('marked',2,.76),st(neg,1,.48)];mod={'target_workload_delta':4}
 elif code=='delay':cat='control';cd=2;effects=[h(.68),st('red_tape',2,.76),eff('drain_ap',1)];mod={'delay':1,'target_workload_delta':6}
 elif code=='paper_attack':
  cat='debuff';cd=2;effects=[h(.67),st('overloaded',2,.68)];mod={'target_workload_delta':10+(i%3)*2}
 elif code=='clear_work':
  cat,target,ap,cd,cost='support','ally',1,2,1;effects=[eff('heal',sup(.04)),st('expedited',1,1)];mod={'target_workload_delta':-15,'workload_delta':-5}
 elif code=='approval':
  cat,target,ap,cd,cost='support','ally',1,2,0;resource='focus';effects=[eff('resource',2+(i%2),resource='approval'),st('approved',1,1),eff('shield',sup(.035))];mod={'workload_delta':-4}
 elif code=='lunch':
  cat,target,ap,cd,cost='support','self',1,2,0;effects=[eff('resource',3,resource='stamina'),eff('heal',sup(.09)),st('regenerating',2,1)];mod={'workload_delta':-10}
 elif code=='expedite':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='focus';effects=[st('expedited',2,1),eff('shield',sup(.045))];mod={'expedite':1+(i%2),'target_workload_delta':-5}
 elif code=='sign':
  cat,target,ap,cd,cost='support','ally',1,2,1;resource='focus';effects=[eff('resource',1,resource='approval'),st('approved',2,1),eff('shield',sup(.035))];mod={'sign':1+(i%2)}
 elif code=='appeal':
  cat,target,ap,cd,cost='support','ally',2,2,1;resource='approval';effects=[eff('cleanse',1),st('appealed',2,1),eff('heal',sup(.045))];mod={'appeal':True,'target_workload_delta':-6}
 elif code=='audit':
  cat,target,ap,cd,cost='control','enemy',2,3,1;resource='focus';effects=[h(.66),eff('dispel',1),st('under_review',2,.75)];mod={'audit':True,'target_workload_delta':5};opmod={'reveal':'passives','team_intel_cost':1}
 elif code=='reveal':
  cat,target,ap,cd,cost='debuff','enemy',2,2,1;resource='focus';effects=[h(.54),st('under_review',2,.65),st('approved',1,1,to='self')];mod={'target_workload_delta':3};opmod={'reveal':['resistances','intent','passives'][i%3],'team_intel_delta':1,'team_intel_cost':1}
 elif code=='dispel':
  cat='control';cd=2;effects=[h(.66),eff('dispel',2),st(neg,1,.58)];mod={'audit':True}
 elif code=='revive_block':
  cat='control';cd=3;effects=[h(.52),st('compliance_hold',2,.80)];mod={'audit':True,'delay':1}
 elif code=='suppress':
  cat='control';effects=[h(.60),st('compliance_hold',2,.75),st('red_tape',1,.55)];mod={'delay':1}
 elif code=='application':
  app=appdefs[PICKS[i][j%len(PICKS[i])]];target=app['target'];cat='support' if target not in ('enemy','all_enemies') else 'control'
  ap,cd,cost=2,3,1;resource='focus';effects=[h(.40),st('under_review',1,.65)] if target in ('enemy','all_enemies') else [eff('shield',sup(.040)),st('approved',1,1)]
  mod={'submit':app['id'],'workload_delta':4,'jurisdiction':app['jurisdiction']}
 elif code=='transfer':
  cat,target,ap,cd,cost='support','ally',1,2,1;resource='focus';effects=[eff('transfer_resource',2,resource='approval',direction='give'),st('approved',2,1),eff('shield',sup(.035))]
 elif code=='karma_transfer':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[st('appealed',2,1),eff('heal',sup(.065))];mod={'karma_transfer':1+(i%2),'karma_delta':-1}
 elif code=='mediate':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('cleanse',1),st('reassured',2,1),eff('heal',sup(.10))];mod={'karma_delta':1,'target_workload_delta':-5};opmod={'team_influence_delta':2,'negotiation_power':2}
 elif code=='technical':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('shield',sup(.10)),st('expedited',2,1)];mod={'sign':1,'expedite':1};opmod={'objective_progress':{'technical':1}}
 elif code=='brief':
  cat,target,ap,cd,cost='buff','all_allies',2,2,1;effects=[st('union_solidarity',2,1),st('haste',1,1),eff('shield',sup(.036))];mod={'workload_delta':-5};opmod={'team_intel_delta':1}
 elif code=='cover':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('shield',sup(.12)),st('cloaked',2,1)];mod={'target_workload_delta':-4}
 elif code=='heal':
  cat,target,ap,cd,cost='support','ally',2,1,1;effects=[eff('heal',sup(.19)),st(buff,2,1)]
 elif code=='teamheal':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('heal',sup(.08)),st('regenerating',2,1)]
 elif code=='revive':
  cat,target,ap,cd,cost='support','ally',4,4,3;resource='approval';effects=[eff('revive',sup(.20)),eff('heal',sup(.07))]
 elif code=='cleanse':
  cat,target,cd,cost='support','ally',2,1;effects=[eff('cleanse',2),eff('heal',sup(.10)),st('warded',1,1)];mod={'target_workload_delta':-4}
 elif code=='teamshield':
  cat,target,ap,cd,cost='support','all_allies',3,3,2;effects=[eff('shield',sup(.08)),st('guarded',2,1)]
 elif code=='shield':
  cat,target,cd='support','ally',2;effects=[eff('shield',sup(.16)),st(buff,2,1)]
 elif code=='counter':
  cat,target,cd='buff','self',2;effects=[st('appealed',2,1),st('counterattack',2,1),eff('shield',sup(.045))]
 elif code=='repair':
  cat,target,ap,cd,cost='support','ally',2,2,1;effects=[eff('heal',sup(.11)),eff('shield',sup(.10)),st('expedited',1,1)];mod={'target_workload_delta':-5}
 elif code=='drain':
  cat,cd='control',2;effects=[h(.66),eff('drain_resource',2,resource='approval'),st(neg,2,.58)];mod={'target_workload_delta':3}
 elif code=='summon':
  cat,target,ap,cd,cost='support','self',3,4,2;resource='approval';effects=[eff('summon',1,summon=summons[(i+j)%6]['id']),eff('shield',sup(.06))]
 elif code=='survive_buff':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('survive',sup(.13)),eff('passive_mod',sup(.03),stat='defense')]
 elif code=='passive':
  cat,target,ap,cd,cost='passive','self',0,0,0;effects=[eff('passive_mod',sup(.032),stat=['accuracy','status_accuracy','evasion','initiative','defense','status_resistance'][i%6]),eff('passive_type',sup(.06),type=typ)]
 elif code=='burst':
  ap,cd,cost=3,3,3;effects=[h(1.43,pierce=.14),st(neg,2,.68)];mod={'target_workload_delta':5}
 elif code=='sanctuary':
  cat,target,ap,cd,cost='support','all_allies',3,3,3;effects=[eff('shield',sup(.08)),eff('heal',sup(.07)),st('warded',2,1)];mod={'workload_delta':-8}
 elif code=='ultimate':
  ap,cd,cost=4,4,4;effects=[h(1.60,execute=.30,pierce=.13),st(neg,2,.7)];mod={'target_workload_delta':8}
 elif code=='area_ultimate':
  cat,target,ap,cd,cost='area','all_enemies',4,4,4;effects=[h(.83),hit(typ2,.23*p),st(neg,2,.61)];mod={'target_workload_delta':8}
 elif code=='ultimate_heal':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('heal',sup(.14)),eff('cleanse',1),st('reassured',2,1)];mod={'workload_delta':-10,'sign':1}
 elif code=='ultimate_ward':
  cat,target,ap,cd,cost='support','all_allies',4,4,4;effects=[eff('shield',sup(.13)),st('union_solidarity',2,1),eff('resource',1,resource='stamina')];mod={'workload_delta':-8,'expedite':1}
 else:raise ValueError(code)
 if mod and 'jurisdiction' not in mod:mod['jurisdiction']=CLJ[i]
 rank,lv=([(1,1)]*4+[(1,6),(1,8),(1,11),(1,15),(2,20),(2,25),(2,30),(3,35),(3,40),(3,46),(4,55),(4,65),(5,80),(6,105)])[j]
 desc=n+' — '+'; '.join(effect_text(e) for e in effects)
 if mod:desc+='; '+', '.join(k.replace('_',' ')+' '+str(v) for k,v in mod.items())
 if n=='Paradise Application Denied':desc+='; temporary compliance restriction on revival-tagged abilities.'
 tr(n,ger or n);tr(desc,(ger or n)+' — '+('Begrenzte fiktionale Verwaltungsaktion; ' if mod else '')+'; '.join(effect_text(e) for e in effects))
 a={'id':'celestial_'+cid+'_'+slug(n),'name':n,'description':desc,'category':cat,'target':target,'rank':rank,'level':lv,'ap':ap,'cooldown':cd,'max_level':5,'accuracy':.94 if target in ('enemy','all_enemies') else 1.,'critical':target in ('enemy','all_enemies'),'effects':effects,'tags':[typ,typ2,cid,*(['revival'] if code=='revive' else [])],'weight':1.4 if j<4 else 1,'icon':cat,'animation':typ if target in ('enemy','all_enemies') else 'healing' if any(e['op']=='heal' for e in effects) else 'summon' if any(e['op']=='summon' for e in effects) else 'barrier','icon_prompt':'Centered original fantasy office seal emblem for '+n+'; one fictional '+code.replace('_',' ')+' symbol, neutral medium gray, no text','classes':[cid]}
 if cat!='passive' and cost:a['resource_costs']={resource:cost}
 if j>=16:
  a['ability_type']='ultimate';a['cooldown']=max(cd,4);a['resource_costs']={resource:max(cost,4)}
 elif cat=='passive':a['ability_type']='reaction' if any(e['op']=='survive' for e in effects) else 'passive'
 else:
  a['ability_type']='active'
  if not mod and not opmod and all(e['op'] in ('damage','status','heal','shield','cleanse','dispel') for e in effects):a['copyable']=True
 if mod:a['process_effect']=mod
 if opmod:a['operation_effect']=opmod
 skills.append(a)
for i,c in enumerate(classes):
 a=NAMES[i];prefix=MOTIFS[i]
 extra=[prefix+' Advanced '+s for s in ['Review','Reserve','Coordination','Response','Discipline','Exchange','Readiness','Support','Assessment','Escalation','Finale','Conclusion']]
 plan=list(OPEN[i])+['passive','approval']+PATHS[c['role']]
 for j,(n,code) in enumerate(zip([*a,*extra],plan)):add(i,j,n,code)
sig=lambda a:(a['target'],json.dumps(a['effects'],sort_keys=True),json.dumps(a.get('process_effect',{}),sort_keys=True),json.dumps(a.get('operation_effect',{}),sort_keys=True))
assert len(skills)==540 and len({sig(a) for a in skills})==540
assert len({a['name'] for a in skills})==540
save('content/abilities.json',skills)
# Compliance suppresses revival-tagged specials rather than ordinary actions.
for x in stdefs:
 if x['id']=='compliance_hold':x.update(suppress_tags=['revival'],prevents_revive=True)
save('content/status_effects.json',stdefs)
# Twelve physical or metaphysical equipment slots. Anatomical compatibility
# comes from species definitions and the existing equipment placement rules.
SLOT_NAMES=[
('primary_office_tool','Primary Office Tool','Hauptbürowerkzeug'),('secondary_office_tool','Secondary Office Tool','Nebenbürowerkzeug'),('headwear','Headwear','Kopfbedeckung'),('eyewear','Eyewear','Brille'),('uniform','Uniform','Uniform'),('footwear','Footwear','Schuhe'),('official_badge','Official Badge','Dienstabzeichen'),('authorization_seal','Authorization Seal','Genehmigungssiegel'),('employee_credentials','Employee Credentials','Mitarbeiterausweis'),('administrative_relic','Administrative Relic','Verwaltungsrelikt'),('document_case','Document Case','Dokumententasche'),('class_accessory','Class Accessory','Klassenzubehör')]
SLOTS=[x[0] for x in SLOT_NAMES]
MAT=[
('parchment_sheets','Parchment Sheets','Pergamentbögen','a small pile of invented ivory parchment sheets without writing'),
('celestial_ink','Celestial Ink','Himmlische Tinte','sealed gold-edged flask with luminous blue fantasy ink'),
('rubber_seals','Rubber Seals','Gummistempel','decorative rounded original stamping tokens'),
('brass_clips','Brass Clips','Messingklammern','ornamental brass paperclips and abstract loops'),
('approval_slips','Approval Slips','Genehmigungszettel','folded ivory paper forms with blank wax seals'),
('archive_threads','Archive Threads','Archivfäden','spools of red and green archival thread'),
('coffee_tokens','Coffee Tokens','Kaffeemarken','bronze tokens with abstract coffee-cup motif'),
('ledger_fragments','Ledger Fragments','Registerfragmente','torn blank parchment and ledger binding edges'),
('union_marks','Union Marks','Gewerkschaftsmarken','small invented brass union medallions'),
('compliance_badges','Compliance Badges','Compliance-Abzeichen','small original geometric enamel badges'),
('miracle_dust','Miracle Dust','Wunderstaub','luminous fantasy particles held in a sealed glass capsule'),
('eternal_credentials','Eternal Credentials','Ewigkeitsausweise','closed ornamental fantasy card case with no actual text')]
MIDS=[a[0] for a in MAT]
BASES=[
['Infinite Ballpoint Pen','Platinum Stapler','Infernal Calculator','The Last Working Printer','Eternal Filing Quill','Celestial Adding Machine','Compliance Ruler','Queue Number Dispenser'],
['The Sacred Paperclip','Coffee Mug of Eternal Wakefulness','The Uncooperative Printer','Office Hourglass','Miracle Ticket Dispenser','Agenda Bell','Rubber Eraser of Reconsideration','Union Lunchbox'],
['Officially Approved Halo','Bureaucrat’s Hat','The Deputy’s Crown','Regulatory Circlet','Administrative Cap','Archive Hood','Commissioner’s Headband','Eternal Office Hat'],
['Unreasonably Thick Glasses','Auditor’s Spectacles','Infinite Reading Lens','Compliance Monocle','Clerk’s Glasses','Miracle Inspection Lens','Registry Bifocals','Department 404 Frames'],
['Standard Office Uniform','Burgundy Director’s Coat','Infernal Accounting Suit','Ivory Clerk’s Vest','Celestial Administrative Robe','Union Overalls','Archive Apron','Formal Committee Jacket'],
['Deadline Walking Shoes','Eternal Office Slippers','Approved Boots','Reincarnation Transit Shoes','Complaint Queue Clogs','Auditor’s Formal Shoes','Union Service Boots','Practical Clerk’s Shoes'],
['Junior Clerk Badge','Senior Reaper Badge','Department 404 Badge','Committee Observer Badge','Union Member Emblem','Official Audit Insignia','Miracle Department Emblem','The Commissioner’s Lapel Pin'],
['Rubber Stamp of Absolute Authority','Divine Wax Seal','Infernal Tax Seal','The Denied Stamp','Signature Seal','Archive Filing Seal','Emergency Approval Seal','Independent Audit Seal'],
['Form 42-C Revised Edition','Employee 000001 Credential','Authorization Slip','Official Lunch Permit','The Invisible Promotion Notice','Eternal Transit Pass','Miracle License','Temporary Credential'],
['Ergonomic Throne','The Infinite Inbox','Eternal Office Clock','Red Tape Spool','The Empty Suggestion Box','Apparatus of Reasonable Objections','Dust of Proper Procedure','The Unread Memo'],
['Binder of Unresolved Complaints','Briefcase of Classified Eternity','The Missing Attachment Folder','The Unfiled Dossier','Tax Assessment Case','Reincarnation Archive','Regulatory Briefcase','Staffing Decision Folder'],
['The Committee Gavel','Auditor’s Ledger','Process Optimizer’s Token','Apparently Approved Clipboard','Form 666-B Portfolio','The Departmental Almanac','Secretary’s Organizer','The Intern’s To-Do List']]
dungeon=['basement_of_unfiled_applications','forbidden_archive','elevator_without_buttons','printer_maintenance_sector','expired_credentials_office','hall_of_endless_signatures','abandoned_complaint_department','overflowing_inbox']
boss=['auditor_general','infinite_printer','commissioner_delays','eternal_tax_collector','committee_twelve','unappealable_judge','nameless_director','final_administrator']
boss_ids=['dungeon_'+s for s in dungeon]+['boss_'+s for s in boss]
raid_ids=['raid_'+s for s in boss]
all_sets=copy.deepcopy(sets)
for i,(id,n,g) in enumerate(SLOT_NAMES):
 all_sets['celestial_set_'+id]={'name':n+' Office Issue','theme':'Original fantastical office motifs of '+n.lower()+' with a parchment and brass palette','bonuses':{'2':{['hp','attack','defense','initiative'][i%4]:2},'4':{'status_accuracy':.006,'status_resistance':.006}},'boss_only':False}
for i,id in enumerate(boss_ids+raid_ids+['infinite_inbox','celestial_bounty']):
 all_sets[id+'_set']={'name':title(id.replace('boss_','').replace('dungeon_','').replace('raid_',''))+' Approved Issue','theme':'Original supernatural administrative emblem and coordinated equipment','bonuses':{'2':{'defense':1.5},'3':{'accuracy':.007},'4':{'attack':2.1,'status_resistance':.007}},'boss_only':True}
gear=orig('content/gear_rules.json')
gear.update(slots=SLOTS,slot_labels={id:tr(n,g) for id,n,g in SLOT_NAMES},sets=all_sets,bases={},affixes={},prefix=['Temporary','Standard','Certified','Approved','Legendary','Mythic'],boss_sets={id:id+'_set' for id in boss_ids},raid_sets={id:id+'_set' for id in raid_ids},tower_set='infinite_inbox_set',bounty_set='celestial_bounty_set',material_definitions=[],slot_metadata={},categories={},slot_requirements={},slot_exclusions={},workshop_materials={'components':'parchment_sheets','alloy':'brass_clips','cores':'rubber_seals'},workshop_extra={'salvage':{'ledger_fragments':1},'upgrade':{'miracle_dust':1},'reroll':{'approval_slips':1}})
for id,n,g,vis in MAT:gear['material_definitions'].append(dict(id=id,name=tr(n,g),description=n+': fictional resource from game encounters.',icon_prompt=f'Single centered original supernatural office depiction of {vis}; medium gray background, full margins, no actual writing'))
equipment=[]
specials={'Infinite Ballpoint Pen':{'op':'passive_mod','power':.022,'stat':'initiative'},'Platinum Stapler':{'op':'opening_shield','power':.045},'Rubber Stamp of Absolute Authority':{'op':'passive_mod','power':.025,'stat':'status_accuracy','resource_condition':{'resource':'approval','min':2}},'Coffee Mug of Eternal Wakefulness':{'op':'round_heal','power':.02},'Officially Approved Halo':{'op':'passive_mod','power':.022,'stat':'healing','resource_condition':{'resource':'approval','min':3}},'Infernal Calculator':{'op':'passive_mod','power':.02,'stat':'accuracy'},'Binder of Unresolved Complaints':{'op':'passive_mod','power':.02,'stat':'status_resistance'},'The Sacred Paperclip':{'op':'opening_shield','power':.04},'Form 42-C Revised Edition':{'op':'passive_mod','power':.021,'stat':'initiative','resource_condition':{'resource':'approval','min':3}},'Briefcase of Classified Eternity':{'op':'passive_mod','power':.023,'stat':'accuracy','resource_condition':{'resource':'focus','min':3}},'Ergonomic Throne':{'op':'round_heal','power':.025},'The Last Working Printer':{'op':'passive_mod','power':.023,'stat':'initiative','resource_condition':{'resource':'paperwork','min':0,'max':4}}}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 stat=['attack','defense','hp','accuracy','defense','initiative','status_accuracy','status_resistance','accuracy','hp','evasion','crit'][i]
 gear['slot_metadata'][id]={'type':id,'optional':True}
 allowed_sids=[sid for sid,p in profiles.items() if any(id in v['natural_slots'] for v in p['subtypes'])] if profiles else SIDS
 gear['categories'][id]={'id':id,'name':n,'description':'Original fictional supernatural office equipment for '+n.lower()+'.','slots':[id],'icon':'package','icon_prompt':'One centered '+n.lower()+' object with fantasy office style, medium gray, no text','prompt':'One isolated original afterlife administrative '+n.lower()+' object, medium-gray background, clear silhouette, no actual writing','sets':[k for k in all_sets if not k.startswith('existence_') or k[10:] in allowed_sids],**({'requirements':{'factions':allowed_sids}} if len(allowed_sids)!=len(SIDS) else {})}
 gear['affixes'][id]=[[stat],list(dict.fromkeys([stat,'attack','accuracy','hp','defense','initiative','status_resistance','crit','evasion']))]
 bl=[]
 for j,b in enumerate(BASES[i]):
  bid=slug(b);vis=f'One original fantastical {b.lower()} item isolated on medium neutral gray, brass and parchment-like office materials, no existing franchise design or writing'
  row=dict(id=bid,name=b,category=id,visual=vis)
  if b in specials:row['passive_effects']=[specials[b]]
  if j==6:row.update(requirements={'classes':[CIDS[(i+j)%30],'clerk'] if CIDS[(i+j)%30]!='clerk' else ['clerk','senior_bureaucrat']},binding_chance=.35)
  bl.append(row)
  catalog=dict(id='catalog_'+id+'_'+bid,name=b,slot=id,category=id,bonuses={stat:2.1 if stat in ('hp','attack','defense','initiative') else .007},cost=16+j*4,rank=min(6,1+j))
  if b in specials:catalog['passive_effects']=[specials[b]]
  if len(allowed_sids)!=len(SIDS):catalog['requirements']={'factions':allowed_sids}
  equipment.append(catalog)
 gear['bases'][id]=bl
save('content/gear_rules.json',gear);save('content/equipment.json',equipment)
# The standard random generator, crafting recipes, sockets and enchantments.
def art(n):return 'Single centered original supernatural parchment and brass emblem of '+n+', medium gray, no writing'
craft=orig('content/crafting.json')
craft.update(stations={},categories={},recipes={},components={},enchantments={},combat_materials=[])
for id,n,g in [('office_supply_department','Office Supply Department','Büromaterialabteilung'),('seal_workshop','Seal Workshop','Siegelwerkstatt'),('archive_exchange','Archive Exchange','Archivtausch')]:
 craft['stations'][id]={'id':id,'name':tr(n,g),'description':'A fictional game location for managing equipment.','icon_prompt':art(n),'background_prompt':'Wide supernatural workshop with closed cases and softly lit filing shelves, no actual writing.'}
for i,(id,n,g) in enumerate(SLOT_NAMES):
 craft['categories'][id]={'id':id,'name':n+' Requisition','description':'Acquire new compatible office game items using abstract materials.','icon_prompt':art(n)}
 for j in range(3):
  rid='celestial_recipe_'+id+'_'+str(j);name=['Temporary','Certified','Approved'][j]+' '+n+' Requisition'
  craft['recipes'][rid]={'id':rid,'name':name,'description':'Acquire one fictional item using compatible game materials.','icon_prompt':art(name),'station':['office_supply_department','seal_workshop','archive_exchange'][i%3],'category':id,'cost':{'training':8+j*9,'promotion':j*5,'materials':{MIDS[(i+j)%12]:3+j,MIDS[(i+j+2)%12]:2}},'duration':j*20,'unlocks':{'min_level':1+j*20},'result':{'kind':'gear','base_ids':[id+':'+x['id'] for x in gear['bases'][id][:6]],'rarity_weights':{str(j+1):4,str(j+2):2},'level':1+j*18,'amount':1}}
for i,(id,n,g,vis) in enumerate(MAT):
 if i<9:
  stat=['accuracy','evasion','status_accuracy','status_resistance','defense','attack'][i%6]
  craft['components'][id]={'id':id,'name':n,'description':'A small optional fictional RPG augmentation.','icon_prompt':art(n),'type':['focus','balance','reserve'][i%3],'material_id':id,'rarity':2+i%4,'bonuses':{stat:.006 if i%6<4 else 1.5}}
for i,(id,n,stat,value) in enumerate([('approval_reserve','Approval Reserve','resource_regen:approval',1),('focus_reserve','Focus Reserve','resource_start:focus',1),('coffee_reserve','Coffee Reserve','resource_start:stamina',1),('quiet_desk','Quiet Desk','evasion',.007),('audited_assessment','Audited Assessment','status_accuracy',.007),('precise_filing','Precise Filing','accuracy',.007)]):
 craft['enchantments'][id]={'id':id,'name':n,'description':'A bounded abstract game enhancement.','icon_prompt':art(n),'rarity':3,'max_level':1 if stat.startswith('resource_') else 2,'bonuses':{stat:value},'cost':{'training':8,'promotion':0,'materials':{'parchment_sheets':2,'celestial_ink':1}},'remove_cost':{'training':2,'promotion':0,'materials':{}},'removable':True,'remove_refund':0}
for tid,defn in craft['socket_types'].items():defn.update(name=title(tid)+' Office Socket',description='A bounded fictional augmentation receptacle.',icon_prompt=art(tid+' office socket'))
for i in [1,3,5]:craft['combat_materials'].append({'min_rank':i,'rolls':2+i//2,'chance':.92,'amount':[1,i//2+2],'weights':{id:4 if j<4 else 2 if j<8 else 1 for j,id in enumerate(MIDS)}})
save('content/crafting.json',craft)
market=orig('content/market.json');market['supplies'].update(name='Office Reserve',description='Original fictional administrative materials.',materials={'parchment_sheets':5,'celestial_ink':4,'rubber_seals':3,'brass_clips':2,'coffee_tokens':2});save('content/market.json',market)
progression=orig('content/progression.json');progression['tier_names']=['New Hire','Probationary Employee','Office Associate','Established Employee','Office Specialist','Eternal Colleague']
for entry,n in zip(progression['token_definitions'],['Standard Employment Certificate','Uncommon Employment Certificate','Rare Employment Certificate','Epic Employment Certificate','Legendary Employment Certificate','Mythic Employment Certificate']):entry['name']=n
save('content/progression.json',progression)
# Existing frontier conditional relic system, now with explicit paperwork tradeoffs.
curses={}
for i,(n,good,bad,phase,resource,delta) in enumerate([
('The Uncooperative Printer','initiative','accuracy','review_period','paperwork',1),('Coffee Mug of Eternal Wakefulness','initiative','status_resistance','lunch_break','stamina',1),
('Rubber Stamp of Absolute Authority','status_accuracy','evasion','opening_hours','approval',1),('The Infinite Inbox','defense','initiative','deadline_crisis','paperwork',1),
('Red Tape Spool','status_resistance','accuracy','review_period','paperwork',1),('Ergonomic Throne','defense','initiative','board_session','stamina',1),
('The Unread Memo','accuracy','defense','closing_hours','approval',-1),('The Denied Stamp','defense','status_accuracy','opening_hours','paperwork',1)]):
 curses[slug(n)]={'name':n,'description':n+' — phase-specific fictional advantage and explicit bounded disadvantage.','modifiers':{good:.025,bad:-.018},'phase_modifiers':{phase:{good:.045}},'phase_regen':{phase:{resource:delta}}}
standing=[{'id':'service','name':'Public Service','description':'Improve cooperation within the fictional administration.'},{'id':'regulation','name':'Regulatory Standing','description':'Support fair bounded procedure.'},{'id':'solidarity','name':'Collegial Standing','description':'Protect colleagues and common interests.'}]
REGIONS=['grand_reception','celestial_headquarters','infernal_revenue_tower','infinite_archive','reincarnation_terminal','miracle_factory','department_404','complaint_labyrinth','boardroom_of_eternity','unfinished_business_wing','union_hall','lost_and_found','destiny_processing_center','audit_chambers','eternal_break_room','restricted_basement']
regions=[{'id':rid,'name':title(rid),'description':'A fictional afterlife administrative workplace and related requests.','scene':rid,'scenes':[rid],'axis':standing[i%3]['id'],'offer_threshold':0,'affiliation':FIDS[i%12]} for i,rid in enumerate(REGIONS)]
bindings=[]
for i,(id,n,g,vis) in enumerate([('office_license','Office License','Bürolizenz','a pale brass fictional authorization emblem near the actual silhouette'),('collective_agreement','Collective Agreement','Tarifvertrag','a hovering burgundy union symbol'),('eternal_service_order','Eternal Service Order','Ewigkeitsdienstanweisung','a floating parchment motif')]):
 bindings.append({'id':id,'name':tr(n,g),'description':'A voluntary fictional administrative bond with explicit bounded tradeoffs.','min_rank':1,'min_level':2,'costs':[8,18,35],'modifiers':{'defense':.04+i*.005,'initiative':-.025},'phase_modifiers':{'review_period':{'status_resistance':.035}},'phase_regen':{'deadline_crisis':{'paperwork':1}},'passive':{'op':'opening_shield','power':.065},'visual':vis})
events=[{'id':'celestial_event_'+r['id'],'name':r['name']+' Incident','description':'Resolve a fictional administrative disturbance with bounded game rewards.','region':r['id'],'axis':r['axis'],'required':0,'wins':1+i%3,'standing':5+i%3,'reward':18+i} for i,r in enumerate(regions)]
save('content/frontier_systems.json',{'enabled':True,'bindings':bindings,'standing':standing,'regions':regions,'events':events,'curses':curses,'discovery_group':'department'})
# Four class branches, thirteen optional professional specializations.
def talent_effect(stat,amount):
 return {'stat':stat,'label':title(stat),'mode':'relative' if stat in ('hp','attack','defense','initiative','healing_power','shield_power') else 'add','amount':amount}
trees=[]
for i,(cid,c) in enumerate(zip(CIDS,classes)):
 tid='celestial_tree_'+cid;n=c['name']+' Specialization';root=tid+'_root'
 nodes=[dict(id=root,name=c['name']+' Foundation',description='Unlock four bounded professional paths.',position={'x':475,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect('initiative',.009)],icon_prompt=art(n))]
 stats=['status_accuracy','defense','status_resistance','initiative']
 for j,path in enumerate([MOTIFS[i]+' Qualifications','Procedural Defense','Union Solidarity','Administrative Efficiency']):
  pid=tid+'_path'+str(j);x=110+j*245;stat=stats[j]
  nodes.append(dict(id=pid,name=path,description='A bounded professional specialization.',position={'x':x,'y':200},cap=3,cost=1,level=8,rank=1,requires=[{'id':root,'ranks':1}],effects=[talent_effect(stat,.015)],icon_prompt=art(path)))
  extra=talent_effect('resource_regen:'+c['resource'],1) if j==3 else talent_effect('damage_resistance:'+C[i][4].split()[0],.025) if j==2 else talent_effect('opening_shield',.035) if j==1 else talent_effect('damage_bonus:'+C[i][4].split()[0],.035)
  nodes.append(dict(id=pid+'_mastery',name=path+' Mastery',description='Choose one advanced specialization.',position={'x':x,'y':405},cap=1,cost=2,level=27,rank=2,requires=[{'id':pid,'ranks':2}],effects=[talent_effect(stat,.023),extra],exclusive_group=tid+'_exclusive',icon_prompt=art(path)))
 trees.append(dict(id=tid,name=n,description='Choose one of four advanced paths.',classes=[cid],groups=[],cap=14,nodes=nodes,icon_prompt=art(n),background_prompt='Dark burgundy fantasy document paper and decorative brass edges, no writing'))
for i,(n,stat,resource) in enumerate([('Administrative Efficiency','initiative','focus'),('Advanced Auditing','status_accuracy','focus'),('Divine Authorization','healing_power','approval'),('Infernal Accounting','accuracy','approval'),('Union Solidarity','status_resistance','stamina'),('Complaint Management','evasion','focus'),('Procedural Defense','defense','stamina'),('Emergency Processing','initiative','approval'),('Regulatory Expertise','status_accuracy','focus'),('Eternal Documentation','accuracy','focus'),('Office Politics','status_resistance','stamina'),('Department Leadership','defense','approval'),('Improvised Solutions','evasion','stamina')]):
 tid='celestial_special_'+slug(n);root=tid+'_root'
 nodes=[dict(id=root,name=n+' Foundation',description='A small optional profession specialization.',position={'x':320,'y':45},cap=2,cost=1,level=1,rank=1,requires=[],effects=[talent_effect(stat,.009)],icon_prompt=art(n)),
 dict(id=tid+'_reserve',name=n+' Reserve',description='Advanced bounded pool development.',position={'x':320,'y':240},cap=1,cost=2,level=20,rank=2,requires=[{'id':root,'ranks':2}],effects=[talent_effect('resource_max:'+resource,1)],icon_prompt=art(n))]
 trees.append(dict(id=tid,name=n,description='A universal bureaucratic discipline.',classes=[],groups=[],cap=3,nodes=nodes,icon_prompt=art(n),background_prompt='Subtle dark parchment and brass line texture, no writing'))
save('content/talents.json',{'format':'graph','enabled':True,'points':orig('content/talents.json')['points'],'trees':trees})
TRAITS=[
('Punctual','Pünktlich','positive',{'initiative':.025,'accuracy':.012}),('Rule-Following','Vorschriftentreu','positive',{'status_resistance':.025,'defense':.016}),
('Coffee Enthusiast','Kaffee-Enthusiast','mixed',{'initiative':.026,'status_resistance':-.012}),('Helpful','Hilfsbereit','positive',{'team_support':.027,'xp':.015}),
('Pedantic','Pedantisch','mixed',{'accuracy':.026,'team_support':-.012}),('Resourceful','Improvisationstalent','positive',{'status_accuracy':.022,'defense':.018}),
('Overqualified','Überqualifiziert','mixed',{'attack':.025,'team_support':-.012}),('Overworked','Chronisch überarbeitet','mixed',{'status_accuracy':.024,'initiative':-.014}),
('Union Active','Gewerkschaftlich engagiert','positive',{'team_support':.025,'defense':.014}),('Tidy','Ordentlich','positive',{'team_support':.022,'status_resistance':.017}),
('Long-Winded','Langatmig','mixed',{'accuracy':.024,'initiative':-.018}),('Efficient','Effizient','positive',{'team_support':.022,'initiative':.018}),
('Overmotivated','Übermotiviert','mixed',{'initiative':.025,'defense':-.014}),('Meeting Enthusiast','Meeting-Enthusiast','mixed',{'team_support':.03,'initiative':-.018}),
('Remote Work Advocate','Homeoffice-Befürworter','positive',{'status_resistance':.026,'accuracy':.014}),('Jurisdiction Aware','Zuständigkeitsbewusst','positive',{'status_accuracy':.021,'defense':.015}),
('Conflict Averse','Konfliktscheu','mixed',{'evasion':.025,'attack':-.015}),('Friendly','Freundlich','positive',{'team_support':.025,'xp':.018}),
('Sarcastic','Sarkastisch','mixed',{'status_accuracy':.023,'team_support':-.012}),('Incorruptible','Unbestechlich','positive',{'team_support':.026,'status_resistance':.015}),
('Organized','Organisiert','positive',{'defense':.022,'expedition_reward':.015}),('Frequently Promoted','Ständig befördert','positive',{'xp':.028,'evasion':.011}),
('Awaiting Promotion','Seit Jahrtausenden auf Beförderung wartend','mixed',{'status_resistance':.028,'team_support':-.012}),('Quietly Rebellious','Still rebellisch','mixed',{'accuracy':.026,'status_resistance':-.012})]
traits=[]
for n,g,kind,mods in TRAITS:
 desc=n+' — fictional character personality characteristic; not determined by species or appearance.'
 traits.append(dict(id='celestial_trait_'+slug(n),name=tr(n,g),name_de=g,description=desc,description_de=g+' — fiktionales Charaktermerkmal.',kind=kind,weight=1,classes=[],species=[],subtypes=[],factions=[],excludes=[],groups={},effects=mods))
save('content/individualization.json',{'traits_enabled':True,'potential_enabled':True,'include_biography':True,'traits':traits})
# The existing specimen compendium records original species and forms.
ach=[]
for i,(metric,target,n) in enumerate([('compendium_taxa',1,'First Personnel Entry'),('compendium_taxa',4,'Four Existence Forms'),('compendium_taxa',8,'Approved Diversity'),('compendium_taxa',14,'All Existence Forms'),('compendium_variants',10,'Ten Personnel Records'),('compendium_variants',25,'Archive Clerk'),('compendium_variants',50,'Senior Archivist'),('compendium_variants',84,'Complete Personnel Index'),('compendium_groups',4,'Four Personnel Groups'),('compendium_groups',14,'Complete Regulatory Handbook')]):
 ach.append({'id':'compendium_celestial_'+str(i),'name':n,'metric':metric,'target':target,'label':'Personnel records','category':'Regulatory Handbook','reward':{'training':20+i*10,'promotion':10+i*5,'tokens':{'standard':1+i//6},'materials':{},'gear_specs':[],'farm_marks':2}})
save('content/compendium.json',{'enabled':True,'name':tr('The Complete Regulatory Handbook','Das vollständige Vorschriftenhandbuch'),'description':'Record original fictional administrative entities and their forms.','achievements':ach})
# Theme and five-language navigation.
theme=copy.deepcopy(orig('config/theme.json')['theme'])
theme.update(stylePreset='themed',background='#211b20',text='#f2e9db',accent='#c7aa75',secondary='#8eb1a0',panel='#332a2d',border='#6b5652',sidebar='#242026',header='#44323b',buttonStart='#c8ad79',buttonEnd='#aa905e',buttonText='#20272a',muted='#c5b9ab',font='Inter, system-ui, sans-serif',headingFont='Inter, system-ui, sans-serif',rarityColors=['#babfc5','#9dba95','#80afcb','#b4a1c4','#d9ba78','#be7c86'],vfxPalette={k:[motion,col] for k,motion,col in [('administrative','sparks','#c7bca6'),('judgment','rays','#dac69c'),('miracle','rays','#e1d3b8'),('ink','vortex','#a295b7'),('procedural','arcane','#90b7bb'),('karma','rays','#d2ad97'),('physical','slash','#bfc4cc'),('spectral','shadow','#899eab'),('healing','heal','#a9c7aa'),('barrier','guard','#9db8d3'),('summon','portal','#b9accc')]})
arttheme=OUT/'.art-theme.json'
if arttheme.exists():theme.update(json.loads(arttheme.read_text()))
elif (OUT/'config/theme.json').exists():
 oldtheme=json.loads((OUT/'config/theme.json').read_text())['theme'];theme.update({k:v for k,v in oldtheme.items() if k in ('scenes','sceneImages','heroImage','defaultScene')})
terms=[
('WORLD','CELESTIAL BUREAUCRACY','CELESTIAL BUREAUCRACY','CELESTIAL BUREAUCRACY','CELESTIAL BUREAUCRACY','CELESTIAL BUREAUCRACY'),
('Headquarters','Department Headquarters','Abteilungshauptsitz','Siège du département','Sede del departamento','Sede del dipartimento'),
('Recruit','Human Resources','Personalabteilung','Ressources humaines','Recursos humanos','Risorse umane'),
('Recruitment','Human Resources','Personalabteilung','Ressources humaines','Recursos humanos','Risorse umane'),
('Roster','Personnel Records','Personalakten','Dossiers du personnel','Expedientes de personal','Fascicoli del personale'),
('Factions','Departments','Abteilungen','Départements','Departamentos','Dipartimenti'),
('Faction','Existence Form','Existenzform','Forme d’existence','Forma de existencia','Forma di esistenza'),
('Campaign','Administrative Crisis','Verwaltungskrise','Crise administrative','Crisis administrativa','Crisi amministrativa'),
('Arena','Interdepartmental Disputes','Abteilungsstreitigkeiten','Litiges interdépartementaux','Disputas interdepartamentales','Controversie interdipartimentali'),
('Workshop','Office Supply Department','Büromaterialabteilung','Fournitures de bureau','Departamento de suministros','Reparto forniture d’ufficio'),
('Inventory','Approved Equipment','Genehmigte Ausrüstung','Équipement approuvé','Equipo aprobado','Equipaggiamento approvato'),
('Training','Employee Development','Mitarbeiterentwicklung','Développement du personnel','Desarrollo del personal','Sviluppo dei dipendenti'),
('Dungeons','Administrative Incidents','Verwaltungsvorfälle','Incidents administratifs','Incidentes administrativos','Incidenti amministrativi'),
('Raids','Critical Audits','Kritische Prüfungen','Audits critiques','Auditorías críticas','Revisioni critiche'),
('Tower','The Infinite Inbox','Der unendliche Posteingang','La boîte infinie','La bandeja infinita','La posta in arrivo infinita'),
('Endgame Tower','The Infinite Inbox','Der unendliche Posteingang','La boîte infinie','La bandeja infinita','La posta in arrivo infinita'),
('Expeditions','Official Business Trips','Dienstreisen','Déplacements professionnels','Viajes oficiales','Viaggi di servizio'),
('Contracts','Work Orders','Arbeitsaufträge','Ordres de travail','Órdenes de trabajo','Ordini di lavoro'),
('Relationships','Professional Relations','Berufliche Beziehungen','Relations professionnelles','Relaciones profesionales','Relazioni professionali'),
('Collection','Regulatory Handbook','Vorschriftenhandbuch','Manuel réglementaire','Manual reglamentario','Manuale normativo'),
('Bestiary','The Complete Regulatory Handbook','Das vollständige Vorschriftenhandbuch','Le manuel complet','El manual reglamentario completo','Il manuale normativo completo'),
('Achievements','Outstanding Service','Herausragender Dienst','Service exceptionnel','Servicio destacado','Servizio eccezionale'),
('Mastery','Professional Qualifications','Berufliche Qualifikationen','Qualifications professionnelles','Cualificaciones profesionales','Qualifiche professionali'),
('Agent Operations','Administrative Challenges','Verwaltungsherausforderungen','Défis administratifs','Desafíos administrativos','Sfide amministrative'),
('Settlement','Department Headquarters','Abteilungshauptsitz','Siège du département','Sede del departamento','Sede del dipartimento'),
('Team Intel','Team Documentation','Teamdokumentation','Documentation d’équipe','Documentación de equipo','Documentazione di squadra'),
('Team Influence','Team Consensus','Teamkonsens','Consensus d’équipe','Consenso de equipo','Consenso di squadra'),
('Exposure','Administrative Attention','Verwaltungsaufmerksamkeit','Attention administrative','Atención administrativa','Attenzione amministrativa')]
terminology={lang:{row[0]:row[i] for row in terms} for lang,i in [('en',1),('de',2),('fr',3),('es',4),('it',5)]}
for k,n,g,f,s,ii in terms:tr(n,g,f,s,ii)
save('config/theme.json',{'theme':theme,'terminology':terminology})
manifest=orig('manifest.json');manifest.update(id='celestial-bureaucracy',name='Celestial Bureaucracy',version='1.0.0',engine_versions=['1.13.x'],description='Eternity requires proper documentation. Original fictional afterlife administration satire.',long_description='14 existence forms, 84 subtypes, 30 classes, 540 skills, 12 departments and finite application, approval and workload mechanics.',genre='Supernatural Bureaucracy / Dark Comedy')
manifest['content'].update(anatomy='content/anatomy.json',career_identity='content/career_identity.json',operations='content/operations.json',department_bureau='content/department_bureau.json',settlement='content/settlement.json',encounter_layers='content/encounter_layers.json')
manifest['mechanics']=list(dict.fromkeys([x for x in manifest['mechanics'] if x not in ('expedition_vehicles',)]+['anatomy','career_identity','operations','department_bureau','settlement','encounter_layers','processes']))
save('manifest.json',manifest)
locs={'de':de,'fr':fr,'es':es,'it':it}
for lang,d in locs.items():
 p=OUT/'locales'/f'{lang}.json';existing=json.loads(p.read_text()) if p.exists() else {}
 existing.update(d)
 for loc in (OUT/'.world-locales.json',OUT/'.identity-locales.json',OUT/'locales/.identity-locales.json'):
  if loc.exists():existing.update(json.loads(loc.read_text()).get(lang,{}))
 save('locales/'+lang+'.json',existing)
english={k:k for d in locs.values() for k in d};p=OUT/'locales/en.json'
if p.exists():english={**json.loads(p.read_text()),**english}
for loc in (OUT/'.world-locales.json',OUT/'.identity-locales.json',OUT/'locales/.identity-locales.json'):
 if loc.exists():english.update(json.loads(loc.read_text()).get('en',{}))
save('locales/en.json',english)
(OUT/'README.md').write_text('# Celestial Bureaucracy · 1.0.0\n\nEternity requires proper documentation. Original fictional supernatural administrative satire for Worldbound v1.13.x. Its invented afterlife, karma and bureaucratic organizations are not statements about real religions or morality.\n\n14 existence forms, 84 subtypes, 168 visual manifestations, 30 professions, 540 abilities, 12 departments, 12 equipment slots, 96 original items, 43 talent trees, 12 predefined application types and finite approval/workload mechanics.\n')
print(f'Celestial Bureaucracy: {len(classes)} classes, {len(skills)} skills, {len(equipment)} items, {len(trees)} talent trees.')
if __name__=='__main__':
 import runpy
 runpy.run_path(str(ROOT/'scripts/localize_celestial_core.py'))
