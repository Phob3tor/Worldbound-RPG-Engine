import assert from 'node:assert/strict';
import fs from 'node:fs';
import ts from '../frontend/node_modules/typescript/lib/typescript.js';
const code=ts.transpileModule(fs.readFileSync(new URL('../frontend/src/battleVfx.ts',import.meta.url),'utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ES2022}}).outputText;
const {planEffects,recipe}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));
const defs=JSON.parse(fs.readFileSync(new URL('../modules/underworld-dynasty/content/abilities.json',import.meta.url)));
const kinds=new Set();
for(const a of defs.filter(a=>a.category!=='passive')){
 const theme=a.effects.find(e=>e.op==='damage')?.type??a.tags[0];
 const events=[{kind:'ability',actor:'A0',ability:a.id,category:a.category,theme,targets:['B0','B1'],name:a.name}];
 const cues=planEffects(events,s=>s);
 assert.deepEqual(cues.map(c=>c.to),['B0','B1']);
 assert.equal(cues.every(c=>c.end>c.start&&c.primary&&c.color.startsWith('#')),true);
 assert.deepEqual(cues,planEffects(events,s=>s));
 kinds.add(cues[0].kind);
}
assert.ok(kinds.size>=9);
const events=[{kind:'ability',actor:'A0',ability:'test',targets:['B0'],theme:'fire',category:'direct'},
 {kind:'miss',actor:'A0',target:'B0'},
 {kind:'heal',actor:'A1',target:'A1',amount:23},
 {kind:'damage',actor:'B0',target:'A0',amount:0,absorbed:11,damage_type:'melee',counter:true},
 {kind:'revive',actor:'A1',target:'A2',amount:45},
 {kind:'status',actor:'A1',target:'A2',status:'custom',status_kind:'positive'},
 {kind:'ap',actor:'A0',target:'B0',amount:2,delta:-2}];
const cues=planEffects(events,s=>s);
assert.equal(cues.filter(c=>c.primary).length,1);
assert.ok(cues.find(c=>c.label==='Miss'));
assert.ok(cues.find(c=>c.label==='+23'&&c.to==='A1'));
assert.ok(cues.find(c=>c.label==='Counter ◆ 11'&&c.kind==='guard'));
assert.ok(cues.find(c=>c.label==='Revived +45'&&c.kind==='revive'));
assert.ok(cues.find(c=>c.label==='↑ custom'&&c.kind==='focus'));
assert.ok(cues.find(c=>c.label==='-2 AP'&&c.kind==='drain'));
assert.equal(planEffects([],s=>s).length,0);
const extra=planEffects([{kind:'boss_phase',target:'B0',name:'Reckoning',phase:3},{kind:'boss_mechanic',actor:'B0',target:'A0',targets:['A0','A1'],theme:'fire',name:'Pulse'},{kind:'synergy',actor:'A0',target:'B0',name:'Digital precision',bonus:.12}],s=>s);
assert.ok(extra.find(c=>c.label==='Phase 3 · Reckoning'));
assert.deepEqual(extra.filter(c=>c.primary).map(c=>c.to),['A0','A1']);
assert.ok(extra.find(c=>c.label==='Digital precision'));
console.log('PASS boss phases, telegraphed boss moves and synergy cues');
console.log('PASS 175 ability visual profiles and confirmed hit, miss, shield, heal, revive, status, AP and empty-event cues');
const horror=JSON.parse(fs.readFileSync(new URL('../modules/modern-horror/content/abilities.json',import.meta.url)));
const palette=JSON.parse(fs.readFileSync(new URL('../modules/modern-horror/config/theme.json',import.meta.url))).theme.vfxPalette;
const hKinds=new Set();
for(const a of horror.filter(x=>x.category!=='passive')){
 const events=[{kind:'ability',actor:'A0',ability:a.id,category:a.category,theme:a.animation??a.effects.find(e=>e.op==='damage')?.type,targets:['B0'],name:a.name}];
 const cues=planEffects(events,s=>s,palette);hKinds.add(cues[0].kind);
 assert.equal(cues.length,1);assert.match(cues[0].color,/^#[0-9a-f]{6}$/i);
}
for(const kind of ['blood','shadow','wraith','sigil','rays'])assert.ok(hKinds.has(kind),kind);
assert.deepEqual(recipe('holy','area',{holy:['unknown','url(evil)']}),['rays','#f2ddbd']);
console.log('PASS Modern Horror ability visual profiles and declarative palette validation');
const arena=JSON.parse(fs.readFileSync(new URL('../modules/arena-of-empires/content/abilities.json',import.meta.url)));
const arenaPalette=JSON.parse(fs.readFileSync(new URL('../modules/arena-of-empires/config/theme.json',import.meta.url))).theme.vfxPalette;
const arenaKinds=new Set();
for(const a of arena.filter(a=>a.category!=='passive')){
 const theme=a.animation||a.effects.find(e=>e.op==='damage')?.type;
 const cues=planEffects([{kind:'ability',actor:'A0',ability:a.id,theme,targets:['B0'],category:a.category}],s=>s,arenaPalette);
 assert.ok(cues[0]?.primary);
 assert.notEqual(cues[0].kind,'tracer','historical abilities should not use gunshot effects');
 arenaKinds.add(cues[0].kind);
}
for(const kind of ['slash','thrust','arrow','sparks','net','dust'])assert.ok(arenaKinds.has(kind),kind);
console.log('PASS Arena historical damage/ability VFX: '+[...arenaKinds].join(', '));
const arcane=JSON.parse(fs.readFileSync(new URL('../modules/arcane-realms/content/abilities.json',import.meta.url)));
const arcanePalette=JSON.parse(fs.readFileSync(new URL('../modules/arcane-realms/config/theme.json',import.meta.url))).theme.vfxPalette;
const fantasyKinds=new Set();
for(const a of arcane.filter(a=>a.category!=='passive')){
 const theme=a.animation||a.effects.find(e=>e.op==='damage')?.type;
 const cues=planEffects([{kind:'ability',actor:'A0',ability:a.id,theme,targets:['B0'],category:a.category}],s=>s,arcanePalette);
 assert.ok(cues[0]?.primary);
 assert.notEqual(cues[0].kind,'tracer','fantasy module should not use firearm effects');
 cues.forEach(c=>fantasyKinds.add(c.kind));
}
const layered=planEffects([{kind:'ability',actor:'A0',ability:'ice',theme:'frost',targets:['B0']}],s=>s,arcanePalette);
assert.ok(layered.find(c=>c.kind==='ice')&&layered.find(c=>c.kind==='wave'));
const newEvents=planEffects([{kind:'summon',actor:'A0',target:'AS1',name:'Fire Elemental'},{kind:'resource',actor:'A0',target:'A0',resource:'mana',delta:-3}],s=>s,arcanePalette);
assert.ok(newEvents.find(c=>c.kind==='portal'&&c.to==='AS1'));assert.ok(newEvents.find(c=>c.kind==='drain'&&c.label==='-3 mana'));
console.log('PASS Arcane fantasy effects, layered magic, summon and resource cues: '+[...fantasyKinds].join(', '));
