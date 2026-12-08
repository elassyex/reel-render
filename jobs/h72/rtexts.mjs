import { chromium } from 'playwright'; import fs from 'fs';
const T=JSON.parse(fs.readFileSync('texts.json','utf8'));
const font='file://'+process.cwd()+'/../h28/web/fonts/SFArabic.ttf';
const css=`@font-face{font-family:SFA;src:url('${font}')}body{margin:0;background:transparent}
.w{display:inline-block;padding:24px;direction:rtl;font-family:SFA;text-align:center}
.cap{font-weight:900;font-size:96px;color:#fff;-webkit-text-stroke:16px #120c14;paint-order:stroke fill;line-height:1.15;max-width:980px}
.badge{font-weight:900;font-size:78px;color:#111;background:#ffd400;padding:8px 30px;border-radius:16px;border:6px solid #120c14;box-shadow:0 8px 0 #120c14}
.tag{font-size:28px;color:#fff;background:rgba(0,0,0,.45);padding:6px 16px;border-radius:10px}
.paper{font-weight:900;font-size:70px;color:#3a2410;background:#f3e3b8;padding:14px 34px;border:6px solid #241726;transform:rotate(-3deg);box-shadow:8px 8px 0 #241726}
.label{font-weight:900;font-size:58px;color:#fff;background:#e0262f;padding:8px 26px;border-radius:12px;border:6px solid #120c14}
.name{font-weight:900;font-size:52px;color:#120c14;background:#fff;padding:8px 24px;border-radius:12px;border:6px solid #120c14;box-shadow:0 7px 0 #120c14}
.stamp{font-weight:900;font-size:120px;color:#d11f2a;border:12px solid #d11f2a;padding:4px 40px;border-radius:18px;transform:rotate(-12deg);opacity:.92}
.stamp2{font-weight:900;font-size:70px;color:#d11f2a;border:9px solid #d11f2a;padding:4px 30px;border-radius:14px;transform:rotate(-6deg);background:rgba(255,255,255,.75)}
.tele{font-weight:900;font-size:60px;color:#2a1a0c;background:#f6ecc8;padding:30px 40px;border:6px solid #241726;line-height:1.4;box-shadow:10px 10px 0 #241726}
.boom{font-weight:900;font-size:190px;color:#ffd400;-webkit-text-stroke:22px #120c14;paint-order:stroke fill;transform:rotate(-8deg)}
.big{font-weight:900;font-size:170px;color:#fff;-webkit-text-stroke:20px #b3121c;paint-order:stroke fill}`;
fs.mkdirSync('txt',{recursive:true});
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:900}});
const shot=async(cls,html,name)=>{await p.setContent(`<style>${css}</style><div class="w"><div class="${cls}">${html}</div></div>`);await p.evaluate(()=>document.fonts.ready);await (await p.$('.w')).screenshot({path:`txt/${name}.png`,omitBackground:true});};
for(let i=0;i<T.caps.length;i++) await shot('cap',T.caps[i],'c'+String(i).padStart(3,'0'));
for(const [k,[c,h]] of Object.entries(T.x)) await shot(c,h,k);
await b.close(); console.log('ok');
