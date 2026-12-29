"""Run the supplied HTML in local Chromium with a recording substitute for Android."""
from pathlib import Path
import mimetypes,zipfile
from playwright.sync_api import sync_playwright
base=Path('app-linux/app/src/main')
a=base/'assets'
for z in Path('inputs').glob('*.zip'):
 with zipfile.ZipFile(z) as f:
  for name in f.namelist():
   if 'Icons/' in name:
    if 'android/res/' not in name:continue
    dest=base/name.split('android/')[1]
   else:dest=a/'home'/name.split('/',1)[1]
   original=f.read(name)
   if dest.name in ('index.html','manifest.webmanifest'):
    original=original.decode().replace('One Elementary','OneLinux-FE').replace('OneOS 0.11','OneLinux-FE 0.18 • Mayo').replace('OneOS logs','OneLinux-FE logs').replace('bundled desktop','desktop image').encode()
   assert dest.read_bytes()==original,name
 print('PASS supplied layout and icons with label substitutions',z.name)
origin="https://appassets.androidplatform.net/"
def intercept(r):
 url=r.request.url
 if not url.startswith(origin):r.abort();return
 name=url[len(origin):]
 f=a/'home'/name
 if not f.is_file():r.abort();return
 data=f.read_bytes()
 if name=='switcher.js':data=(a/'native.js').read_bytes()+data
 r.fulfill(body=data,content_type=mimetypes.guess_type(name)[0] or 'application/octet-stream',
  headers={'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; manifest-src 'self'; frame-src 'none'; base-uri 'none'; form-action 'none'"})
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for w,h in [(800,1280),(1280,800)]:
  p=b.new_page(viewport={'width':w,'height':h},has_touch=True)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.route('**/*',intercept)
  p.add_init_script('window.calls=[];window.AndroidPort={tablet:()=>JSON.stringify({model:"SM-X520",build:"X520XXUBDZJA",hz:60}),open:s=>{calls.push(s);return true}}')
  p.goto(origin+'index.html')
  p.set_default_timeout(4000)
  assert not errors,errors
  p.wait_for_timeout(650)
  p.screenshot(path='out/home%d.png'%w)
  def tap(id):p.locator('label[for="'+id+'"]:visible').first.tap()
  tap('settings')
  p.wait_for_timeout(440)
  assert p.locator('.tabletCard').is_visible()
  assert p.locator('.tabletLabel small').inner_text()=='SM-X520 • X520XXUBDZJA'
  assert p.locator('.hz60').is_visible()
  p.evaluate("androidRate(90)")
  assert p.locator('.hz90').is_visible() and not p.locator('.hz60').is_visible()
  assert p.locator('.systemList h3').inner_text().lower()=='system'
  p.screenshot(path='out/settings%d.png'%w)
  r=p.locator('label[for="feRadeon"]')
  assert r.is_visible() and r.get_attribute('aria-checked')=='false'
  tap('feRadeon')
  assert p.evaluate("calls.pop()")=='radeon'
  p.evaluate("feRenderer(true)")
  assert 'next desktop start' in r.inner_text() and r.get_attribute('aria-checked')=='true'
  tap('prefAbout')
  assert '0.20 α3' in p.locator('.paneAbout').inner_text()
  assert p.evaluate('androidBack()')
  p.wait_for_timeout(350)
  for key in ['prefDevice','prefSetup','prefCleanup','prefSession','prefRate','prefReturn']:tap(key)
  assert p.evaluate('calls')==['hardware','setup','cleanup','logs','rate','return']
  tap('prefPreview');tap('prefDemoE')
  p.wait_for_timeout(3200);assert p.evaluate("calls.includes('pictures')")
  p.wait_for_timeout(450)
  assert p.evaluate("!calls.includes('elementary')")
  assert p.evaluate('androidBack()')
  p.wait_for_timeout(400)
  assert p.evaluate('androidBack()')
  p.wait_for_timeout(300)
  tap('askE')
  tap('startE')
  p.wait_for_timeout(300);assert p.evaluate("calls.includes('elementary')")
  assert p.evaluate('calls.filter(x=>x==="elementary").length')==1
  assert p.evaluate("OneOSHost.requestSwitch({from:'one',to:'x400',picture:'dome'})") is False
  p.evaluate('androidReturn()')
  p.wait_for_timeout(300);assert p.evaluate('document.getElementById("homeOne").checked && !document.querySelector(".app").inert')
  assert not errors,errors
  print('PASS',w,h,'native routing, invalid target refusal, cancellation to One UI')
  p.close()
 b.close()
