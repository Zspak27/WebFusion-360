from playwright.sync_api import sync_playwright
from pathlib import Path
import json,datetime,time
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(accept_downloads=True); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 t=time.perf_counter();page.goto('http://127.0.0.1:8765/index.html');
 def check(name,fn):
  try: assert fn();results.append({'test':name,'pass':True})
  except Exception as e:results.append({'test':name,'pass':False,'detail':str(e)})
 def nav(k):page.locator(f'nav [data-page={k}]').click()
 check('Demo organisations',lambda:page.locator('#org option').count()==3)
 page.select_option('#mode','user');check('User mode initially empty',lambda:page.locator('#org').input_value()=='');nav('organisations');page.fill('[name=Name]','Test organisation');page.locator('#record button').click();check('Organisation created',lambda:'Test organisation' in page.locator('#org').inner_text());nav('content');page.fill('[name=Title]','Test heading');page.fill('[name=Body]','Test body');page.locator('#record button').click();check('Content saved',lambda:'Test heading' in page.locator('tbody').inner_text());page.reload();page.select_option('#mode','user');nav('content');check('Persistence',lambda:'Test heading' in page.locator('tbody').inner_text());nav('builder');page.fill('[name=title]','Test website');page.locator('#site button').click();check('Website preview',lambda:'Test heading' in page.locator('#preview').get_attribute('srcdoc'));page.locator('[data-width="375px"]').click();check('Mobile preview',lambda:'375px' in page.locator('#preview').get_attribute('style'))
 with page.expect_download() as d:page.click('#html')
 check('HTML download',lambda:d.value.suggested_filename=='website.html');nav('tests');page.click('#run');check('Built-in checks',lambda:all(x['pass'] for x in json.loads(page.locator('#result').inner_text())['checks']));page.select_option('#lang','ur');check('Urdu navigation',lambda:'جائزہ' in page.locator('nav').inner_text());check('No page errors',lambda:not errors);b.close()
Path(__file__).with_name('TEST_RESULTS.json').write_text(json.dumps({'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'environment':'Headless Chromium, local HTTP, automated assistant-run checks','elapsed_seconds':time.perf_counter()-t,'results':results},indent=2));print(results)
