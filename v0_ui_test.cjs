/* Requires Playwright 1.65.1. BASE_URL selects the disposable target. */
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const output = process.env.UI_OUTPUT || '/tmp';
(async () => {
 const browser = await chromium.launch({headless:true});
 const page = await browser.newPage({viewport:{width:1500,height:1100}});
 const errors = [];
 page.on('pageerror',error => errors.push(error.message));
 const base = process.env.BASE_URL || 'http://localhost:8081';
 const subscriberName = 'Browser '+Date.now();
 try {
  await page.goto(base);
  await page.getByRole('button',{name:'Submit application',exact:true}).click();
  await page.getByText('Choose a base plan',{exact:true}).waitFor();
  for(const [label,value] of [['City / town','Kyiv'],['Street','Svitla'],['Building','12'],
   ['Full name',subscriberName],['Phone number','+380501234567']]) {
   await page.getByLabel(label,{exact:true}).fill(value);
  }
  await page.getByRole('radio').nth(1).check();
  await page.getByRole('checkbox').filter({visible:true}).first().check();
  await page.getByRole('button',{name:'Submit application',exact:true}).click();
  await page.getByText('We are checking your connection. Your operator will update this application.',{exact:true}).waitFor();
  const number = await page.locator('.detail-stack h2').first().textContent();
  await page.screenshot({path:output+'/linea-subscriber.png',fullPage:true});
  await page.getByRole('button',{name:'Operator portal',exact:true}).click();
  await page.getByLabel('Search number, phone or address',{exact:true}).fill(number);
  await page.getByRole('button',{name:number,exact:true}).click();
  await page.getByRole('button',{name:'Take ownership',exact:true}).click();
  await page.getByRole('button',{name:'Check availability',exact:true}).click();
  await page.getByLabel('Internal note',{exact:true}).fill('Private browser note');
  await page.getByRole('button',{name:'Add note',exact:true}).click();
  await page.screenshot({path:output+'/linea-operator.png',fullPage:true});
  await page.getByRole('button',{name:'Subscriber account',exact:true}).click();
  const card = page.locator('section').filter({has:page.getByRole('heading',{name:number,exact:true})});
  await card.getByRole('button',{name:'Application details',exact:true}).click();
  assert.equal(await page.getByText('Private browser note',{exact:true}).count(),0);
  await page.getByRole('button',{name:'Confirm terms',exact:true}).click();
  await page.getByRole('button',{name:'Sign agreement',exact:true}).click();
  await page.getByRole('button',{name:'Decline payment',exact:true}).click();
  await page.getByText('The last payment did not succeed. You can try again.',{exact:true}).waitFor();
  await page.getByRole('button',{name:'Confirm payment',exact:true}).click();
  await page.getByRole('button',{name:'Operator portal',exact:true}).click();
  await page.getByRole('button',{name:number,exact:true}).click();
  await page.getByLabel('Interval start',{exact:true}).fill('2026-12-10T09:00');
  await page.getByLabel('Interval end',{exact:true}).fill('2026-12-10T12:00');
  await page.getByLabel('Reason for scheduling or rescheduling',{exact:true}).fill('Agreed by phone');
  await page.getByRole('button',{name:'Agree / reschedule',exact:true}).click();
  await page.getByRole('button',{name:'Mark work ready',exact:true}).click();
  await page.getByText('Simulation · Demo',{exact:true}).click();
  await page.getByLabel('Activation outcome',{exact:true}).selectOption('ipv4_failed');
  await page.getByRole('button',{name:'Activate services',exact:true}).click();
  await page.locator('.detail-stack .status.partial').waitFor();
  await page.getByLabel('Activation outcome',{exact:true}).selectOption('confirmed');
  await page.getByRole('button',{name:'Activate services',exact:true}).click();
  await page.locator('.detail-stack .status.completed').waitFor();
  await page.getByRole('button',{name:'Documentation',exact:true}).click();
  await page.getByRole('heading',{name:'Лінія · Working documents',exact:true}).waitFor();
  assert.equal(await page.locator('.source-document').count(),9);
  await page.locator('.source-document').first().getByRole('cell',{name:'UAH 250',exact:true}).waitFor();
  await page.getByText('Зміна, вечір',{exact:true}).click();
  await page.getByText('Повідомлення для наступної зміни, 30 листопада. Внутрішнє листування.',{exact:true}).waitFor();
  await page.getByLabel('Language',{exact:true}).selectOption('uk');
  await page.getByRole('heading',{name:'Лінія · Робочі документи',exact:true}).waitFor();
  await page.getByRole('button',{name:'Портал оператора',exact:true}).click();
  await page.getByRole('heading',{name:'Заявки на підключення',exact:true}).waitFor();
  await page.setViewportSize({width:390,height:844});
  await page.screenshot({path:output+'/linea-mobile.png',fullPage:true});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  // Previous-model records remain accessible and can seed a new v0 request.
  const legacyResponse=await page.request.post(base+'/api/applications',{
   data:{name:'Legacy Browser Fixture',address:'Historical Street 8'}
  });
  assert.equal(legacyResponse.status(),201);
  const legacy=await legacyResponse.json();
  await page.evaluate(id=>localStorage.setItem('scopusApplications',JSON.stringify([id])),legacy.id);
  await page.reload();
  await page.getByLabel('Language',{exact:true}).selectOption('en');
  await page.getByRole('button',{name:'Archive',exact:true}).click();
  await page.getByLabel('Search number, phone or address',{exact:true}).fill(legacy.id.slice(0,8));
  await page.getByRole('button',{name:'Application details',exact:true}).click();
  await page.getByText('Historical Street 8',{exact:true}).first().waitFor();
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'Export JSON',exact:true}).click();
  assert.match((await download).suggestedFilename(),/^legacy-/);
  await page.getByRole('button',{name:'Start a new application from this',exact:true}).click();

  assert.equal(await page.getByLabel('Full name',{exact:true}).inputValue(),'Legacy Browser Fixture');
  assert.equal(await page.getByRole('radio',{checked:true}).count(),0);
  await page.screenshot({path:output+'/linea-mobile-subscriber.png',fullPage:true});
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  const original=await page.request.get(base+'/api/applications/'+legacy.id);
  assert.deepEqual(await original.json(),legacy);
  assert.deepEqual(errors,[]);
  console.log('PASS browser: form validation, catalog, qualification, terms, signing, payment retry, scheduling, private notes, partial activation/retry, documentation, Ukrainian, mobile.');
 } catch(error) {
  await page.screenshot({path:output+'/linea-failure.png',fullPage:true});
  console.error(error.message);
  if(await page.locator('#message').count())console.error(await page.locator('#message').textContent());
  throw error;
 } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exit(1);});
