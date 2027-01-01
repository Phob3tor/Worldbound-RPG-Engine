"""Small, read-only narrative context and validation helpers.

Only fictional presentation leaves these functions. No text output is used as
an authority for character fields, relationships, outcomes or game numbers.
"""
from __future__ import annotations
import copy,json,re,random,math
from .content import active_module_id
LANGS={'en':'English','de':'German','fr':'French','es':'Spanish','it':'Italian','pt':'Portuguese','pl':'Polish','nl':'Dutch'}
def lang_label(language):
    return LANGS.get(str(language).split()[0], 'English')
def language_token(language):
    code=str(language).split()[0]
    return f"{code} ({LANGS[code]})" if code in LANGS else str(language)[:48]
def safe_text(v,n=480):
    return ' '.join(str(v or '').split())[:n]
# A compact context must retain the facts of identity and the existence form;
# descriptions, decorative styling, duplicative rule text and optional history
# consume the remainder rather than the other way round.
PRIORITY=('names','relationship','relationship_label','relationship_context','participants','recorded_shared_events','shared_chronicle_events','wins','losses','draws','together','first_name','last_name','assigned_alias','name','subject_kind','species','variant','taxon_name','scientific_name','subtype','subtype_name','form','nonbiological','age_phase','identity_age','actual_age','apparent_age','age','identity_presentation','gender','class_name','archetype','origin','personality','motivation','group_labels','group_name','faction_id','visible_anatomy','visible_morphology','known_specialties','character_traits','fixed_traits','naming_convention','allowed_aliases')
DROPPED={'portrait_prompt','icon_prompt','image_prompt','prompt','system_prompt','user_prompt','fiction_rule','character_traits_rule','description_de','group_dimensions','statistics','stats','equipment_stats','skill_points','potential','private_art_history','generated_story','lore','model','seed','id','battle','character_id'}
def _clean(v,depth=0,width=18):
    if depth>7:return None
    if isinstance(v,str):return safe_text(v,520)
    if type(v) is bool:return v
    if type(v) in (float,int):return v if math.isfinite(v) else None
    if isinstance(v,list):return [_clean(x,depth+1,width) for x in v[:width]]
    if isinstance(v,dict):
        return {str(k)[:80]:_clean(x,depth+1,width) for k,x in list(v.items())[:65] if str(k) not in DROPPED and not str(k).startswith('_')}
    return None
def compact_facts(raw,budget=9500):
    """JSON-char budget independent of tokenizers; never truncates JSON syntax."""
    if not isinstance(raw,dict):return {}
    order=[k for k in PRIORITY if k in raw]
    order += [k for k in raw if k not in order and (str(k).endswith('_dossier') or str(k) in ('narrative_identity','identity_context','assigned_name','patron'))]
    order += [k for k in raw if k not in order]
    result={}
    for k in order:
        if k in DROPPED or str(k).startswith('_'):continue
        value=_clean(raw[k])
        if value is None:continue
        result[k]=value
        if len(json.dumps(result,ensure_ascii=False,separators=(',',':')))>budget:
            result.pop(k)
            # Retain short textual facts and small primary dossier fields when
            # possible; deliberately omit long decorative lists or lore.
            if isinstance(value,str):result[k]=value[:120]
            elif isinstance(value,list):result[k]=value[:3]
            elif isinstance(value,dict):result[k]={a:b for a,b in list(value.items())[:8] if not isinstance(b,(list,dict)) and len(str(b))<=180}
            if len(json.dumps(result,ensure_ascii=False,separators=(',',':')))>budget:result.pop(k,None)
    return result
def json_facts(facts,budget=9500):return json.dumps(compact_facts(facts,budget),ensure_ascii=False,separators=(',',':'))
def actual_events(state,limit=8):
    from .chronicle import KINDS
    history=state.get('history',[])
    rows=[]
    for e in history if isinstance(history,list) else []:
        if not isinstance(e,dict) or e.get('type')!='chronicle' or e.get('event') not in KINDS:continue
        # Only actual recorded milestones. No generated summaries or timestamps
        # interpreted as dates in fictional settings.
        facts={k:v for k,v in e.get('details',{}).items() if k not in ('rank','score','rating','level','xp','training','promotion','rounds','event_id') and isinstance(v,(str,bool))}
        rows.append({'event':KINDS[e['event']][0],'context':facts})
    return rows[-limit:]
def shared_events(a,b,limit=8):
    from .chronicle import KINDS
    def keys(s):
        return {(e.get('event'),e.get('key')):e for e in s.get('history',[]) if isinstance(e,dict) and e.get('type')=='chronicle' and e.get('event') in KINDS and e.get('key') and e['event'] not in ('recruited','first_victory','rank_advanced','first_mission','class_mastery','ability_mastered')}
    left=keys(a);right=keys(b);out=[]
    for key,e in left.items():
        if key not in right:continue
        # Only shared durable event keys, never 'first', generic phase names
        # or unrelated personal milestones coinciding by chance.
        if key[1] in ('first','recruitment','initial') or not re.search(r'[a-f0-9]{24,}',str(key[1]),re.I) or (key[0] not in ('expedition_completed','expedition_discovery','expedition_hazard','research_milestone','restoration_milestone','broadcast_production','broadcast_shared_airing','broadcast_archive_recovery','carnival_performance','carnival_shared_stage','carnival_tour','carnival_curiosity','international_cooperation','support_assignment','humanitarian_service')):continue
        details={k:v for k,v in e.get('details',{}).items() if k not in ('rank','rating','level','score','xp','rounds') and isinstance(v,(str,bool)) and v==right[key].get('details',{}).get(k)}
        out.append({'event':KINDS[key[0]][0],'context':details})
    return out[-limit:]
def bio_context(state,facts):
    """Preserve historical fields for existing templates while adding explicit age semantics."""
    from .rpg import _portrait_profile,_is_nonbiological
    out=dict(facts)
    # Wild Dominion and Microcosmos intentionally have no humanoid dates/roles.
    if out.get('subject_kind') in ('natural_animal','fictional_microform'):
        out.pop('background',None)
        return compact_facts(out,7200)
    profile,sub=_portrait_profile(state)
    out.setdefault('species',profile.get('name') or profile.get('species') or 'human')
    out['subject_kind']='nonbiological_identity' if _is_nonbiological(profile,sub) else 'fictional_individual'
    aged=next((v for k,v in out.items() if k in ('broadcast_dossier','carnival_dossier','neon_dossier') and isinstance(v,dict)),None)
    if aged:
        out['identity_age']={k:aged[k] for k in ('visible_age','depicted_age','actual_age','existence_years','manufacture_year','production_year','first_appearance_year','visual_stage') if aged.get(k) is not None}
        # Never mistake an authored programme/manufacture chronology for visible age.
        if aged.get('visible_age') is None:
            for k in ('age','apparent_age','height'):out.pop(k,None)
    elif _is_nonbiological(profile,sub):
        out['identity_age']={'visible_age':out.get('apparent_age')} if out.get('apparent_age') is not None else {'visible_age':'not applicable'}
        if state.get('actual_age') is not None:out['identity_age']['actual_age']=state['actual_age']
        out.pop('age',None)
    else:
        visible=state.get('age')
        try:
            from .age_distribution import visible_age
            visible=visible_age(state)
        except (ImportError,AttributeError):pass
        out['identity_age']={k:v for k,v in {'visible_age':visible,'actual_age':state.get('actual_age',state.get('age'))}.items() if v is not None}
    from .compatibility import _peek
    definitions={a['id']:a for a in _peek('abilities',[]) if isinstance(a,dict) and a.get('id')}
    learned=[definitions[k]['name'] for k in state.get('abilities',{}) if k in definitions and definitions[k].get('name')]
    if learned:out['known_specialties']=learned[:5]
    else:
        from .content import classes
        role=classes().get(state.get('archetype'),{})
        # Class concepts are role tendencies, not additional learned abilities.
        if role.get('tags'):out['class_role_tendencies']=role['tags'][:5]
    events=actual_events(state)
    if events:out['recorded_past_events']=events
    if state.get('_narrative_relationship_context'):out['existing_relationships']=state['_narrative_relationship_context'][:8]
    from .names import choose_name
    if state.get('assigned_name'):out.update(state['assigned_name'])
    elif isinstance(state.get('identity'),dict):out.update({k:state['identity'].get(k,'') for k in ('first_name','last_name')})
    else:out.update(choose_name(state))
    # Keep one explicit age contract rather than several ambiguous synonyms.
    if out.get('identity_age'):
        for k in ('age','actual_age','apparent_age'):out.pop(k,None)
    # Art-specific lighting, framing and decorative scene wording are not
    # personal backstory facts (portrait generation has its separate contract).
    for key in ('background','lighting','camera_angle','camera','portrait_style','art_style','facial_expression'):out.pop(key,None)
    if 'assigned_alias' in out:out.pop('allowed_aliases',None)
    # Context-specific narrative seed, not a fictional mechanical fact.
    direction=random.Random(int(state.get('seed',0))^0x1200).choice(['a modest everyday preference','a quiet conflict between two supplied values','a skill practiced in ordinary circumstances','a memorable observation','a small act of generosity or restraint','a habit or private aspiration','a humorous inconvenience','a surprising question'])
    out['writing_focus_not_recorded_fact']=direction
    return compact_facts(out)
def member_context(state):
    from .rpg import _fiction_facts
    facts=bio_context(state,_fiction_facts(state,include_traits=True))
    keys=('first_name','last_name','assigned_alias','subject_kind','species','variant','scientific_name','subtype','subtype_name','form','identity_age','age_phase','gender','class_name','origin','group_labels','group_name','personality','motivation','fixed_traits','character_traits','visible_anatomy','visible_morphology','known_specialties','background_traits','narrative_identity','neon_dossier','broadcast_dossier','carnival_dossier','expedition_dossier','intellectual_dossier','employee_dossier','personal_dossier')
    return compact_facts({k:facts[k] for k in keys if k in facts},3400)
def fallback_biography(state,language):
    from .rpg import local_bio,Biography,_portrait_profile,_is_nonbiological
    # Authored natural-world fallback already covers all supported languages.
    from .animal_subject import enabled as animal_enabled
    from .micro_subject import enabled as micro_enabled
    if animal_enabled() or micro_enabled():return local_bio(state,language)
    base=local_bio(state,language)
    f=member_context(state);name=(base['first_name']+' '+base['last_name']).strip()
    role=safe_text(f.get('class_name') or f.get('variant') or '—',100);origin=safe_text(f.get('origin') or '—',100)
    species=safe_text(f.get('species') or f.get('form') or '',120);group=safe_text(f.get('group_name') or '',100)
    descriptions={
        'en':(f'Fictional profile: {name} · {species} · {role} · {origin}.',f'{name} is associated with {origin} and the role of {role}. The existing identity and aspirations remain intact; future events are not yet recorded.','Follow an individual aspiration while preserving identity.','An individual outlook.'),
        'de':(f'Fiktionales Profil: {name} · {species} · {role} · {origin}.',f'{name} ist mit {origin} und der Rolle {role} verbunden. Die bisherige Identität und die persönlichen Ziele bleiben erhalten; die weitere Geschichte ist offen.','Eigene Ziele verfolgen und die eigene Identität bewahren.','Eine individuelle Persönlichkeit.'),
        'fr':(f'Profil fictif : {name} · {species} · {role} · {origin}.',f'{name} est lié à {origin} et au rôle de {role}. Son identité et ses aspirations restent intactes ; la suite du récit demeure ouverte.','Poursuivre ses aspirations tout en préservant son identité.','Une personnalité singulière.'),
        'es':(f'Perfil ficticio: {name} · {species} · {role} · {origin}.',f'{name} está vinculado a {origin} y al papel de {role}. Su identidad y aspiraciones permanecen intactas; su historia sigue abierta.','Perseguir sus aspiraciones y preservar su identidad.','Una personalidad singular.'),
        'it':(f'Profilo fittizio: {name} · {species} · {role} · {origin}.',f'{name} è legato a {origin} e al ruolo di {role}. La sua identità e le sue aspirazioni restano intatte; la storia rimane aperta.','Perseguire le proprie aspirazioni e preservare la propria identità.','Una personalità singolare.')
    }
    # Localize known immutable labels using the actual module dictionary, not
    # by fabricating translations of proper names.
    from .module_registry import get_module
    loc=(get_module(active_module_id()) or {}).get('locales',{}).get(language,{})
    desc,story,motive,personality=descriptions.get(language,(base['description'],base['biography'],base['motivation'],base['personality']))
    if group:desc+=' · '+group
    authored=f.get('personality');mot=f.get('motivation')
    if isinstance(authored,str):personality=loc.get(authored,authored if language=='en' else personality)
    if isinstance(mot,str):motive=loc.get(mot,mot if language=='en' else motive)
    return Biography.model_validate({**base,'description':desc,'biography':story,'motivation':motive,'personality':personality,'quote':'','specialization_tags':[]}).model_dump()
def fallback_description(language,label,kind='asset',other=None,observed=None):
    """Localized neutral fallback with only supplied label/event facts."""
    label=safe_text(label,200);other=safe_text(other,200);observed=safe_text(observed,500)
    pair={
        'en':f'{label} and {other} have a documented association. Their relationship can develop further.',
        'de':f'{label} und {other} verbindet die dokumentierte Beziehung. Sie kann sich weiterentwickeln.',
        'fr':f'{label} et {other} partagent une relation documentée. Elle peut encore évoluer.',
        'es':f'{label} y {other} comparten una relación registrada. Puede seguir evolucionando.',
        'it':f'{label} e {other} condividono una relazione documentata. Può ancora evolvere.'}
    asset={
        'en':f'{label}: an original fictional catalogue entry. Its documented appearance remains the source of its character.',
        'de':f'{label}: ein fiktiver Katalogeintrag. Die dokumentierte Erscheinung bleibt maßgeblich.',
        'fr':f'{label} : une entrée fictive du catalogue. Son apparence documentée reste déterminante.',
        'es':f'{label}: una entrada ficticia del catálogo. Su apariencia documentada sigue siendo la referencia.',
        'it':f'{label}: una voce fittizia del catalogo. Il suo aspetto documentato resta il riferimento.'}
    events={
        'en':f'{label}: this fictional event is part of the recorded history.',
        'de':f'{label}: dieses fiktive Ereignis gehört zur dokumentierten Geschichte.',
        'fr':f'{label} : cet événement fictif fait partie de l’histoire enregistrée.',
        'es':f'{label}: este acontecimiento ficticio forma parte de la historia registrada.',
        'it':f'{label}: questo evento fittizio fa parte della storia documentata.'}
    if kind=='relationship':return pair.get(language,pair['en'])
    if kind=='event':return (events.get(language,events['en'])+(' '+observed if observed and language in ('en','de') else ''))[:1200]
    return asset.get(language,asset['en'])
def validate_biography(state,identity,language):
    """Conservative contradictions checker; never claims full semantic or language verification."""
    from .micro_subject import enabled as micro_enabled,validate_identity as micro_validate
    from .animal_subject import enabled as animal_enabled,validate_identity as animal_validate
    if micro_enabled():return micro_validate(state,identity,language)
    if animal_enabled():return animal_validate(state,identity,language)
    from .rpg import _portrait_profile,_is_nonbiological
    from .compatibility import _peek
    profile,sub=_portrait_profile(state)
    f=member_context(state)
    prose=' '.join(str(identity.get(k,'')) for k in ('description','biography','motivation','personality'))
    # Explicit self-identification only: a human can meet an elf without
    # themselves becoming an elf. Never reject a mere word mention.
    allowed={str(x).casefold() for x in (state.get('species'),profile.get('name'),profile.get('species'),state.get('subtype_name'),state.get('form')) if x}
    dossier=f.get('neon_dossier',{})
    allowed.update(str(dossier[k]).casefold() for k in ('original_body_form','current_body_form') if dossier.get(k))
    # Localized common aliases are applied narrowly to canonical species.
    local=_peek('species',{})
    for k,p in local.items():
        candidates=[p.get('species'),p.get('name')]+[x.get('name') for x in p.get('subtypes',[])[:20]]
        for x in candidates:
            if not isinstance(x,str) or len(x)<4 or x.casefold() in allowed:continue
            if re.search(r'(?i)\b(?:is|was|am|became|ist|war|bin|wurde|est|était|es|era|è|sono)\s+(?:(?:a|an|the|ein|eine|der|die|un|une|una|el|la)\s+)?'+re.escape(x)+r'\b',prose):
                raise ValueError('Narrative contains an incompatible self-identification')
    age=f.get('identity_age',{});valid_ages={v for v in age.values() if type(v) is int and 0<=v<=10000}
    for match in re.finditer(r'(?i)\b(\d{1,4})\s*(?:years? old|jahre alt|ans|años de edad|anni di età)\b',prose):
        value=int(match.group(1))
        if (valid_ages and value not in valid_ages) or (not valid_ages and _is_nonbiological(profile,sub)):raise ValueError('Narrative age contradicts authored identity')
        visible=age.get('visible_age',age.get('depicted_age'))
        prefix=prose[max(0,match.start()-36):match.start()]
        if type(visible) is int and value!=visible and re.search(r'(?i)\b(?:looks|appears|scheint|wirkt|paraît|semble|parece|sembra)\b',prefix):raise ValueError('Narrative visible age contradicts authored appearance')
    if _is_nonbiological(profile,sub) and re.search(r'(?i)\b(?:biological childhood|human childhood|human baby|born in hospital|biologische kindheit|menschliche kindheit|menschliches baby)\b',prose):
        raise ValueError('Narrative invents biological history for a non-biological form')
    return identity


def validate_shared_story(text,context):
    for name in context.get('names',[]):
        if name and str(name).casefold() not in text.casefold():raise ValueError('Relationship story must retain both exact names')
    status=' '.join(str(context.get(k,'')) for k in ('relationship','relationship_context','relationship_label','player_lore')).casefold()
    family=r'\b(?:siblings|brother|sister|married|spouses?|marriage|father|mother|geschwister|bruder|schwester|verheiratet|ehepartner|eltern|frère|sœur|mariés|hermanos|casados|fratelli|sposati)\b'
    if not re.search(family,status,re.I) and re.search(r'(?i)\b(?:are|were|became|sind|waren|wurden|son|eran|sono|erano|sont|étaient)\s+(?:now\s+)?(?:married|siblings|spouses|verheiratet|geschwister|casados|hermanos|sposati|fratelli|mariés)',text):
        raise ValueError('Relationship story invents a binding family or marriage relationship')
    if context.get('wins',0)==0 and re.search(r'(?i)\b(?:won a battle together|shared battle victory|gemeinsam eine schlacht gewonnen|gemeinsamen sieg errungen)\b',text):raise ValueError('Relationship story invents an unrecorded victory')
    return text


def relationship_snapshot(db,account,target):
    from sqlalchemy import select
    from .db import Entry,Character
    from .relationships import KIND,relationship_context,relationship_label
    if target.owner!=account.id or target.enemy or target.deleted or target.archived:return []
    related=[]
    q=select(Entry).where(Entry.owner==account.id,Entry.kind==KIND,Entry.name.contains(target.id)).limit(50)
    for row in db.scalars(q):
        members=row.data.get('members',[])
        if target.id not in members or len(members)!=2:continue
        other=next((x for x in members if x!=target.id),None);c=db.get(Character,other) if other else None
        if not c or c.owner!=account.id or c.enemy or c.deleted or c.archived:continue
        related.append({'name':c.name[:200],'relationship':relationship_label(row.data),'context':relationship_context(row.data)})
        if len(related)>=8:break
    return related
