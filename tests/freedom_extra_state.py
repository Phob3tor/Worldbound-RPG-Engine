"""Additional v1.19 actual-team/relationship/campaign/implant and custom LLM fixture state."""
from freedom_migration import *
from ud.auth import attempts
from ud.db import Account,Entry,Session
from ud.content import module_scope

def relation_core(r):return {k:r[k] for k in ('affinity','together','wins','losses','draws','history','lore','generated_story','training','context','type','bonus') if k in r}
def snapshot(c):
    s=request(c,'GET','statistics').json();return {k:v for k,v in s.items() if k not in ('today','daily','week','weekly','recent','history','time','now','generated_at','timestamp')}
def prepare_extra(c):
    stores=json.loads((DATA/'before.json').read_text())
    for i,(module,old) in enumerate(stores.items()):
        attempts.clear();auth(c,module,old);main=old['character']['id'];members=[]
        for j in range(2):
            x=request(c,'POST','characters',json={'seed':120070+i*7+j,'overrides':{'rank':6}}).json();members.append(x['id'])
            request(c,'PATCH','characters/'+x['id'],json={'level':60})
        team=request(c,'POST','teams',json={'name':'Legacy migration team','members':[main,*members],'formation':{main:'front',members[0]:'mid',members[1]:'back'},'description':'A preserved team from the old version.'}).json()
        relation=request(c,'POST','relationships',json={'members':members}).json()
        lore='We met during a long journey; each remembers the other’s kindness and unusual courage.'
        relation=request(c,'PATCH','relationships/'+relation['id'],json={'lore':lore}).json()
        campaign=request(c,'GET','campaign').json();mission=next(m for ch in campaign['chapters'] for m in ch['missions'] if m.get('unlocked'))
        # Seed genuine prior campaign state using actual API when possible; for
        # authored puzzles that reject auto, seed a synthetic old completion
        # via the same progress entry format and read back with public API.
        try:
            battle=request(c,'POST','battles',json={'mode':'campaign','mission':mission['id'],'members':members[:1] if mission.get('duel') else members,'control':'auto','max_rounds':45}).json()
            for _ in range(4):
                if battle['status']=='complete':break
                battle=request(c,'POST','battles/'+battle['id']+'/move',json={'auto':True,'steps':1000}).json()
            assert battle['status']=='complete'
        except AssertionError:pass
        done=request(c,'GET','campaign').json()['completed'];actual=mission['id'] in done
        if not actual:
            with Session() as db,module_scope(module):
                e=db.query(Entry).filter_by(owner=old['account'],kind='progress').one_or_none()
                values=list(e.data.get('completed',[])) if e else []
                if mission['id'] not in values:values.append(mission['id'])
                if e:e.data={**e.data,'completed':values}
                else:db.add(Entry(owner=old['account'],kind='progress',name='Campaign',data={'completed':values}))
                db.commit()
        done=request(c,'GET','campaign').json()['completed'];assert mission['id'] in done,module
        # User-authored biography field instruction and LLM sampling remain
        # saved without replacing automatically generated facts.
        custom={'parameters':{'temperature':.45,'top_p':.8},'templates':{'personality':{'system':'Original fixture direction: preserve supplied facts and write quietly.','user':'Describe a personal quirk of $name.'},'relationship':{'system':'Keep existing history factual.','user':'Two companions recall $facts.'}}}
        request(c,'PUT','llm',json=custom)
        assert request(c,'GET','llm').json()['preferences']['templates']==custom['templates']
        old['extra']={'team':team,'relation_id':relation['id'],'relation_members':members,'relation':relation_core(next(x for x in request(c,'GET','relationships?character='+members[0]).json() if x['id']==relation['id'])),'campaign':done,'actual_campaign_win':actual,'characters':{x:request(c,'GET','characters/'+x).json() for x in members}}
        old['prefs']=request(c,'GET','auth/me').json()['settings'];old['character']=request(c,'GET','characters/'+main).json()
        if module=='neon_divide':
            # Genuine old implanted and customized character, kept distinct
            # from the saved original arena participant.
            h=request(c,'POST','characters',json={'seed':11980,'overrides':{'rank':5,'archetype':'implant_engineer','faction_id':'humans'}}).json();cid=h['id']
            optic=request(c,'POST','implants/acquire',json={'category':'optical_implants'}).json();limb=request(c,'POST','implants/acquire',json={'category':'cybernetic_limbs'}).json();req={'character':cid,'items':{'left_eye':optic['id'],'left_arm':limb['id']}}
            after=request(c,'POST','implants/apply',json=req).json();preset=request(c,'POST','implants/presets',json={'name':'Legacy cyberware build',**req}).json()
            old['neon']={'character':request(c,'GET','characters/'+cid).json(),'effects':after,'items':req['items'],'preset':preset}
        (DATA/(module+'.zip')).write_bytes(request(c,'POST','portable/export',json={'kind':'profile'}).content);logout(c)
        print('PASS old team, relationship, campaign progress',module,'actual campaign win' if actual else 'synthetic prior completion',flush=True)
    (DATA/'before.json').write_text(json.dumps(stores));(DATA/'generation-before.json').write_text(json.dumps(generation_snapshot()))
    print('PASS 21 prior teams, relationship stories, campaign records and Neon installed implants/preset',flush=True)

def verify_original(c,module,old):
    x=old['extra'];team=next(t for t in request(c,'GET','teams').json() if t['id']==x['team']['id']);assert team['data']==x['team']['data'],module
    references=DATA/'statistics-before.json'
    if references.is_file():assert_preserved(json.loads(references.read_text())[module],request(c,'GET','statistics').json(),module+' old statistics')
    for id,character in x['characters'].items():
        actual=request(c,'GET','characters/'+id).json();assert actual['state']==character['state'] and actual['stats']==character['stats'],module+' old companion mutated'
    relation=next(r for r in request(c,'GET','relationships?character='+x['relation_members'][0]).json() if r['id']==x['relation_id']);assert relation_core(relation)==x['relation'],module
    assert request(c,'GET','campaign').json()['completed']==x['campaign'],module
    if old.get('neon'):
        q=old['neon'];h=request(c,'GET','characters/'+q['character']['id']).json();assert h['state']==q['character']['state'] and h['implant_effects']==q['effects'];assert any(p['items']==q['items'] and p['name']==q['preset']['name'] for p in request(c,'GET','implants').json()['presets'])

def verify_import(c,module,old):
    x=old['extra'];team=next(t for t in request(c,'GET','teams').json() if t['name']==x['team']['name']);assert team['id']!=x['team']['id'];assert set(team['data']['members']).isdisjoint(x['team']['data']['members']);assert team['data']['description']==x['team']['data']['description']
    remap=dict(zip(x['team']['data']['members'],team['data']['members']));assert team['data']['formation']=={remap[k]:v for k,v in x['team']['data']['formation'].items()}
    rows=request(c,'GET','characters').json()['characters'];oldnames={q['name'] for q in x['characters'].values()};relid=next(r['id'] for r in rows if r['name'] in oldnames)
    rels=request(c,'GET','relationships?character='+relid).json();relation=next(r for r in rels if r['lore']==x['relation']['lore']);assert relation['id']!=x['relation_id'] and set(relation['members']).isdisjoint(x['relation_members']);new_core=relation_core(relation);old_core=x['relation'];assert {k:v for k,v in new_core.items() if k!='history'}=={k:v for k,v in old_core.items() if k!='history'},module
    assert len(new_core['history'])==len(old_core['history'])
    for a,b in zip(old_core['history'],new_core['history']):
        assert {k:v for k,v in a.items() if k!='battle'}=={k:v for k,v in b.items() if k!='battle'},module
        if a.get('battle'):assert b.get('battle') and b['battle']!=a['battle']
    assert request(c,'GET','campaign').json()['completed']==x['campaign'],module
    references=DATA/'statistics-before.json'
    if references.is_file():
        reference=json.loads(references.read_text())[module];actual=request(c,'GET','statistics').json()
        for k in ('points','training'):assert actual[k]==reference[k],module
        for k in ('total','ranks','original_ranks','classes','levels','genders','promoted','average_power','abilities','groups'):assert actual['roster'][k]==reference['roster'][k],(module,k)
        for k in ('total','wins','win_rate','mean_rounds','mean_damage','mean_healing','damage_types','abilities'):assert actual['combat'][k]==reference['combat'][k],(module,k)
    if old.get('neon'):
        q=old['neon'];restored=request(c,'GET','implants').json();p=next(t for t in restored['presets'] if t['name']==q['preset']['name']);assert p['character']!=q['character']['id'] and set(p['items'])==set(q['items']) and set(p['items'].values()).isdisjoint(q['items'].values())
        h=request(c,'GET','characters/'+p['character']).json();assert h['implant_effects']['abilities']==q['effects']['abilities']
