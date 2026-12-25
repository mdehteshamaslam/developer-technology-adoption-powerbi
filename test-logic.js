/* Independent embedded dashboard logic tests in a minimal DOM stub. */
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),elements={};
const $=id=>elements[id]||=({value:id==='rank'?'used':'',textContent:'',innerHTML:'',disabled:false,add(){},querySelectorAll(){return []},addEventListener(k,f){this[k]=f}});
const ctx=vm.createContext({document:{getElementById:$},Option:function(label,value){this.label=label;this.value=value},console,Map,Set,Math,Number,String,Object,Array});
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const expect=(id,val)=>assert.equal($(id).textContent,val);
expect('base','27,079');expect('used','JavaScript');expect('wanted','Python');expect('new','Rust');
assert.ok($('newNote').textContent.includes('5,839'));
$('category').value='Databases';$('category').change();expect('base','19,733');expect('used','PostgreSQL');expect('wanted','PostgreSQL');expect('new','PostgreSQL');
$('cohort').value='Data & AI professionals';$('cohort').change();expect('base','1,037');expect('new','DuckDB');
$('focus').value='DuckDB';$('focus').change();expect('focusTitle','DuckDB');
$('reset').onclick();$('category').value='Cloud & infrastructure';$('category').change();expect('base','19,415');expect('used','Docker');expect('new','Kubernetes');
$('cohort').value='Platform & DevOps professionals';$('cohort').change();expect('base','658');expect('wanted','Docker');
$('rank').value='continue';$('rank').change();assert.ok($('tableNote').textContent.includes('100'));
$('search').value='no-such-tool-9921';$('search').input();assert.equal($('export').disabled,true);assert.ok($('table').innerHTML.includes('No matching'));
$('reset').onclick();expect('base','27,079');assert.equal($('export').disabled,false);
console.log('PASS: baseline, domain filter, cohort filter, focus, ranking, empty search and reset.');
