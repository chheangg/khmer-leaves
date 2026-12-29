// node test/rule.mjs   unchecked text must not be in the published file, and its title must still be found
import fs from 'fs'; import vm from 'vm';
for (const f of ['engine', 'search', 'leaves']) vm.runInThisContext(fs.readFileSync(new URL(`../site/${f}.js`, import.meta.url), 'utf8'));
JSON.parse(fs.readFileSync(new URL('../site/text/all.json', import.meta.url))).forEach((t, i) => LEAVES[i].lines = t.map(x => x.split('|').map(t => ({t}))));
const S = new Leaves(LEAVES), bad = LEAVES.filter(l => l.draft).length;
console.log('leaves', LEAVES.length, 'with text', LEAVES.filter(l => l.lines).length, '| title', S.named('តម្រាថ្នាំ').length, S.named('តំរាថ្នាំ').length, '| text យក', S.search('យក').length, '| other title', S.named('រាមកេរ្តិ៍').length);
if (bad) { console.error('draft text published'); process.exit(1); }
