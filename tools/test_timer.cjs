const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const script = fs.readFileSync('web/index.html','utf8').split('<script>')[1].split('</script>')[0];
new vm.Script(script);
const data = new Map();
const elements = new Map();
function element(id){
  if(!elements.has(id)){
    const classes = new Set();
    elements.set(id,{value:'',style:{setProperty(){}},dataset:{},setAttribute(){},
      classList:{contains:k=>classes.has(k),remove:k=>classes.delete(k),
        toggle:(k,on)=>on?classes.add(k):classes.delete(k)}});
  }
  return elements.get(id);
}
let now = 10000000;
const context = vm.createContext({Date:{now:()=>now},assert,
  localStorage:{getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v),removeItem:k=>data.delete(k)},
  document:{body:element('body'),getElementById:element},window:{scrollTo(){}}});
const run = code=>vm.runInContext(code,context);
run(script.slice(0,script.indexOf('function fmtDate'))+
    script.slice(script.indexOf('function rewardRangeText'),script.indexOf('setInterval(tick'))+
    'function toast(){} function ensureAudio(){} function playChime(){}');
run('renderTodayStrip=()=>{}; function renderStats(){}; startSession()');
now+=750000;
run("tick(); assert.equal($('power').dataset.power,'50%'); setZen(true); assert(document.body.classList.contains('zen'))");
now+=750000;
run("tick(); assert(document.body.classList.contains('awake')); rewardPrefs.enabled=true; running.rewardAt=Date.now()+60000");
now+=120000;
run("tick(); assert.equal(loadSessions()[0].dur,1560); assert.equal($('clock').textContent,'04:00')");
now+=3600000;
run("normalizeRunning(); tick(); tick(); assert.equal(running.phase,'rest'); assert.equal(loadSessions().length,1); endRewardRest(); assert.equal(running.start,Date.now())");
now+=7200000;
run("const deadline=running.rewardAt; tick(); assert.equal(loadSessions()[1].end,deadline); assert.equal(running.phase,'rest'); assert.equal($('clock').textContent,'00:00')");
console.log('Timer checks passed');
