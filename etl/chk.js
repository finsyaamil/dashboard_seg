const fs=require('fs'),cp=require('child_process');
const h=fs.readFileSync(process.argv[2],'utf8');
const re=/<script([^>]*)>([\s\S]*?)<\/script>/g;let m,n=0,bad=0;
while((m=re.exec(h))){const a=m[1];if(/type\s*=\s*["'](text\/plain|application\/json)/.test(a)||/src=/.test(a))continue;
 fs.writeFileSync('/tmp/_s.js',m[2]);try{cp.execSync('node --check /tmp/_s.js',{stdio:'pipe'});n++}catch(e){bad++;console.log('BAD block',m.index,String(e.stderr).slice(0,300))}}
console.log('checked',n,'bad',bad);
