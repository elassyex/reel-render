import { chromium } from 'playwright';
import fs from 'fs'; const bg='data:image/jpeg;base64,'+fs.readFileSync('cov_bg.jpg').toString('base64');
const html=`<html><body style="margin:0;width:1080px;height:1920px;background:#0a0a0a;overflow:hidden;font-family:'Cairo','Tajawal','Geeza Pro',sans-serif">
<div style="position:absolute;left:0;right:0;top:640px;bottom:0;background:url('${bg}') center top/cover"></div>
<div style="position:absolute;left:0;right:0;top:560px;height:180px;background:linear-gradient(#0a0a0a,rgba(10,10,10,0))"></div>
<div dir="rtl" style="position:absolute;top:170px;width:100%;text-align:center;color:#ffd400;font-weight:900;font-size:120px;line-height:1.15;text-shadow:0 6px 0 #000">كلب شال قنبلة<br>في بُقّه!</div>
<div dir="rtl" style="position:absolute;top:520px;left:50%;transform:translateX(-50%);background:#ffd400;color:#111;font-weight:900;font-size:44px;padding:8px 38px;border-radius:40px;white-space:nowrap">التاريخ والكلاب - الحلقة ٧٤</div>
</body></html>`;
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(html); await p.waitForTimeout(400); await p.screenshot({path:'../../covers/history/ep74-gander.jpg',type:'jpeg',quality:90}); await b.close();
