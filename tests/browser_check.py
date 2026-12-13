"""Run with the project Python on Windows; uses an installed Chromium browser."""
from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).resolve().parents[1]
report=root/"reports"/"dashboard.html"
html=report.read_text(encoding="utf-8")
browsers=[Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")]
browser=next((p for p in browsers if p.is_file()),None)
if browser is None:
    raise SystemExit("Chrome or Edge not found")
probe=r"""
<script>
(()=>{const result=document.createElement('output');result.id='test-result';document.body.append(result);
try{
const get=x=>document.getElementById(x), count=()=>document.querySelector('[data-kpi=bookings]').textContent;
const check=(x,m)=>{if(!x)throw Error(m)};
const set=(key,value)=>{get(key).value=value;get(key).dispatchEvent(new Event('change'))};
check(count()==='119,210','All booking count');
check(document.querySelector('[data-kpi=rate]').textContent==='37.1%','Overall cancellation rate');
set('hotel','City Hotel');check(count()!=='119,210'&&count()!=='0','Property filter');
set('year','2017');set('segment','Direct');
const expected=data.month.filter(r=>r[0]==='City Hotel'&&r[1].startsWith('2017-')&&r[2]==='Direct').reduce((n,r)=>n+r[4],0);
check(expected>0&&count()===expected.toLocaleString('en-US'),'Combined filters');
document.querySelector('[data-view=Cancellations]').click();
check(document.querySelector('[data-view=Cancellations]').getAttribute('aria-pressed')==='true','Tab state');
check(document.querySelector('#panels').textContent.includes('lead time'),'Cancellations tab');
document.querySelector('[data-view=Guests]').click();
check(document.querySelector('#panels').textContent.includes('guest countries'),'Guest mix tab');
const unknown=new Option('Test empty','__no_data__');get('hotel').append(unknown);
set('hotel','__no_data__');check(count()==='0'&&get('finding').textContent.includes('No bookings'),'Empty state');
get('reset').click();check(count()==='119,210'&&get('hotel').value==='','Reset filters');
document.querySelector('[data-view=Overview]').click();
document.querySelector('details summary').click();check(document.querySelector('details').open,'Exact numbers disclosure');
check(document.documentElement.scrollWidth<=window.innerWidth+1,'Horizontal overflow at '+window.innerWidth);
result.textContent='BROWSER-TEST-PASS viewport='+window.innerWidth;
}catch(e){result.textContent='BROWSER-TEST-FAIL '+e.message;}})();
</script>
"""
runtime=root/".runtime"
runtime.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=runtime) as folder:
    d=Path(folder)
    page=d/"test.html"
    page.write_text(html.replace("</body>",probe+"</body>"),encoding="utf-8")
    for size in ("390,900","1280,900"):
        cmd=[str(browser),"--headless=new","--disable-gpu","--no-first-run","--disable-extensions",
             "--user-data-dir="+str(d/"browser"),"--window-size="+size,"--dump-dom",page.as_uri()]
        done=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=25)
        lines=[s.split("</output>")[0] for s in done.stdout.split('<output id="test-result">')[1:]]
        assert done.returncode==0 and lines and lines[0].startswith("BROWSER-TEST-PASS"),(done.returncode,lines,done.stderr[-700:])
        if size.startswith("390"):
            width=int(lines[0].split("viewport=")[1])
            assert width<=520,width
        print(lines[0])
