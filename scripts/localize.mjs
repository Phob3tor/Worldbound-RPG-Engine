import ts from '../frontend/node_modules/typescript/lib/typescript.js';
import fs from 'fs';
const path='frontend/src/';
const dict=new Set(fs.readFileSync(path+'translations.tsv','utf8').split('\n').map(l=>l.split('\t')[0]));
for(const f of fs.readdirSync(path).filter(x=>x.endsWith('.tsx'))){
 let txt=fs.readFileSync(path+f,'utf8');const source=ts.createSourceFile(f,txt,ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX);
 const edits=[];
 function visit(n){
  if(ts.isJsxText(n)){const raw=n.getText(source),k=raw.trim();if(dict.has(k)){const start=n.getStart(source),end=n.getEnd();edits.push([start,end,'{t('+JSON.stringify(k)+')}']);}}
  if(ts.isJsxAttribute(n)&&['label','placeholder','title'].includes(n.name.getText(source))&&n.initializer&&ts.isStringLiteral(n.initializer)&&dict.has(n.initializer.text))edits.push([n.initializer.getStart(source),n.initializer.getEnd(),'{t('+JSON.stringify(n.initializer.text)+')}']);
  ts.forEachChild(n,visit);
 }
 visit(source);if(edits.length){for(const [a,b,v] of edits.sort((a,b)=>b[0]-a[0]))txt=txt.slice(0,a)+v+txt.slice(b);txt="import {t,abilityName} from './i18n';\n"+txt;fs.writeFileSync(path+f,txt)}
}
