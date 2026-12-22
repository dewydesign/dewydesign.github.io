// ../game.html 을 인터넷 없이 켜지는 앱용 www/ 폴더로 바꾼다
import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';import {build} from 'esbuild';
const src=fs.readFileSync('../game.html','utf8'),W='www';
fs.rmSync(W,{recursive:true,force:true});fs.mkdirSync(W+'/fonts',{recursive:true});
const m=src.match(/<script type="module">([\s\S]*?)<\/script>/);if(!m)throw Error('게임 코드를 찾지 못했어요');
fs.mkdirSync('.tmp',{recursive:true});fs.writeFileSync('.tmp/game.js',m[1]);
fs.copyFileSync('src/main.js','.tmp/main.js');
await build({entryPoints:['.tmp/main.js'],outdir:W,bundle:true,splitting:true,format:'esm',target:'es2022',minify:true,legalComments:'linked',alias:{'three/addons':'three/examples/jsm'},nodePaths:['node_modules']});
fs.rmSync('.tmp',{recursive:true});
// 글꼴: 구글에 접속하지 않도록 파일로 넣는다
const F='node_modules/@fontsource/jua/',css=fs.readFileSync(F+'400.css','utf8').replace(/,\s*url\([^)]*\.woff\)\s*format\('woff'\)/g,'').replace(/url\(\.\/files\/([^)]+)\)/g,(_,f)=>{fs.copyFileSync(F+'files/'+f,W+'/fonts/'+f);return `url(fonts/${f})`});
fs.writeFileSync(W+'/fonts.css',css);
let html=src.replace(m[0],'<script type="module" src="main.js"></script>').replace(/<script type="importmap">[\s\S]*?<\/script>\n?/,'').replace(/<link rel="stylesheet" href="https:\/\/fonts[^>]*>/,'<link rel="stylesheet" href="fonts.css">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-192.png">\n<meta name="theme-color" content="#8fd8e6">\n<meta name="description" content="바다거북을 알에서 어른까지 키우는 3D 게임">').replace(/<meta name="claude:search"[^>]*>\n?/,'');
if(/https?:\/\/(cdn|fonts)/.test(html))throw Error('바깥 주소가 남아 있어요');
fs.writeFileSync(W+'/index.html',html);
for(const n of[192,512])if(fs.existsSync(`assets/icon-${n}.png`))fs.copyFileSync(`assets/icon-${n}.png`,`${W}/icon-${n}.png`);
fs.copyFileSync('store/privacy.html',W+'/privacy.html');
fs.writeFileSync(W+'/manifest.webmanifest',JSON.stringify({name:'터틀 어게인',short_name:'터틀 어게인',start_url:'./',display:'fullscreen',orientation:'portrait',background_color:'#8fd8e6',theme_color:'#8fd8e6',icons:[192,512].map(n=>({src:`icon-${n}.png`,sizes:`${n}x${n}`,type:'image/png',purpose:'any maskable'}))}));
fs.writeFileSync(W+'/sw.js',fs.readFileSync('src/sw.js','utf8').replace('__V__',createHash('sha1').update(src).digest('hex').slice(0,8)));
const size=d=>fs.readdirSync(d,{withFileTypes:true}).reduce((a,f)=>a+(f.isDirectory()?size(path.join(d,f.name)):fs.statSync(path.join(d,f.name)).size),0);
console.log('www/ 완성',(size(W)/1048576).toFixed(1)+'MB');
