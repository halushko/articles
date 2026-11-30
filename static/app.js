const saved = key => { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } };
let lang = localStorage.getItem('language') === 'uk' ? 'uk' : 'en';
let view = 'subscriber';
let selected = null;
let filter = '';
let busy = false;
const own = new Set(saved('scopusApplications') || []);
const settings = saved('scopusSimulation') || {signature:'confirmed', payment:'confirmed'};
const copy = {
 en: {
 subscriber:'Subscriber', operator:'Operator', docs:'Documentation', lab:'Research Lab',
 title:'Your home, connected.', subtitle:'Home internet with a clear path from application to activation.',
 plan:'Home 100', speed:'100 Mbps', fee:'UAH 300 connection fee', name:'Full name', address:'Service address',
 submit:'Request connection', orders:'Your connections', empty:'No connection requests yet.',
 operatorTitle:'Connection desk', operatorIntro:'Review subscriber requests, check agreements and payments, and activate ready connections.',
 search:'Search subscriber, address or order', all:'All orders', ready:'Ready to activate', active:'Active services',
 attention:'Needs attention', customer:'Subscriber', status:'Status', order:'Order', details:'Connection details',
 select:'Select an order to review its details.', agreement:'Service agreement', invoice:'Connection invoice',
 sign:'Sign agreement', refuse:'Decline agreement', pay:'Pay UAH 300', activate:'Activate connection',
 refresh:'Refresh', pending:'Pending', signed:'Signed', refused:'Refused', paid:'Paid', declined:'Declined',
 waiting:'Waiting for the next step', done:'Your connection is active.', stopped:'This request has ended. Create a new request to try again.',
 labTitle:'Experiment controls', labIntro:'Choose an external outcome, then perform the corresponding action in the subscriber account. The outcome is sent with that REST request.',
 signature:'Signing outcome', payment:'Payment outcome', success:'Successful response', bank:'Bank declines payment',
 provider:'Signing provider unavailable', applied:'Simulation settings apply to the next matching action in this browser.',
 events:'Event evidence', noEvents:'No recorded events.', time:'Time (UTC)', action:'Action', reason:'Reason',
 reset:'Reset test data', confirm:'Type RESET to remove all applications and event evidence', resetHint:'Removes all requests and starts a new event journal.',
 version:'Pinned baseline', source:'Component commits', docsTitle:'Baseline specification', docsIntro:'Rules link the connection process to implementation and repeatable REST checks.',
 flow:'Connection process', application:'Application', signatureStep:'Signature', paymentStep:'Payment', activation:'Activation',
 rule:'Requirement', behavior:'Expected behavior', evidence:'Implementation / verification',
 req1:'A valid name and service address create an application and a pending agreement.',
 req2:'A confirmed signature creates one invoice. Refusal ends the request.',
 req3:'A successful payment makes the connection ready. Bank decline ends the request.',
 req4:'Only a paid connection can be activated by the operator.',
 req5:'Accepted transitions and their event evidence are saved atomically.',
 req6:'External signing failure records provider_unavailable and ends the request.',
 req7:'Reset requires explicit confirmation and records a new reset event.',
 scope:'Current research scope', scopeText:'This baseline provides a reproducible object for documentation experiments. Impact analysis, version comparison and automatic failure explanation are planned research capabilities.',
 awaiting_signature:'Awaiting signature', awaiting_payment:'Awaiting payment', ready_to_activate:'Ready for activation',
 activeState:'Active', signature_refused:'Signature refused', payment_declined:'Payment declined',
 confirmed:'Confirmed', subscriber_refused:'Subscriber refused', bank_declined:'Bank declined', provider_unavailable:'Provider unavailable',
 subscriber_request:'Subscriber request', researcher_reset:'Researcher reset', application_created:'Application created', resetAction:'Data reset',
 },
 uk: {
 subscriber:'Абонент',operator:'Оператор',docs:'Документація',lab:'Дослідницька лабораторія',
 title:'Ваш дім на зв’язку.',subtitle:'Домашній інтернет від заявки до активації.',
 plan:'Домашній 100',speed:'100 Мбіт/с',fee:'Підключення 300 ₴',name:'Повне ім’я',address:'Адреса підключення',
 submit:'Замовити підключення',orders:'Ваші підключення',empty:'Заявок на підключення ще немає.',
 operatorTitle:'Центр підключень',operatorIntro:'Переглядайте заявки, перевіряйте договори й оплату та активуйте готові підключення.',
 search:'Пошук за абонентом, адресою або заявкою',all:'Усі заявки',ready:'Готові до активації',active:'Активні послуги',
 attention:'Потребують уваги',customer:'Абонент',status:'Стан',order:'Заявка',details:'Деталі підключення',
 select:'Оберіть заявку для перегляду.',agreement:'Договір на послугу',invoice:'Рахунок за підключення',
 sign:'Підписати договір',refuse:'Відмовитися від договору',pay:'Сплатити 300 ₴',activate:'Активувати підключення',
 refresh:'Оновити',pending:'Очікується',signed:'Підписано',refused:'Відхилено',paid:'Сплачено',declined:'Відхилено',
 waiting:'Очікується наступний крок',done:'Ваше підключення активне.',stopped:'Цю заявку завершено. Для повторної спроби створіть нову.',
 labTitle:'Керування експериментом',labIntro:'Оберіть зовнішній результат, а потім виконайте відповідну дію в кабінеті абонента. Результат передається з REST-запитом.',
 signature:'Результат підписання',payment:'Результат оплати',success:'Успішна відповідь',bank:'Банк відхиляє оплату',
 provider:'Сервіс підпису недоступний',applied:'Налаштування застосовуються до наступної відповідної дії в цьому браузері.',
 events:'Свідчення подій',noEvents:'Подій ще немає.',time:'Час (UTC)',action:'Дія',reason:'Причина',
 reset:'Скинути тестові дані',confirm:'Введіть RESET для видалення всіх заявок і подій',resetHint:'Видаляє всі заявки та починає новий журнал.',
 version:'Зафіксований еталон',source:'Коміти компонентів',docsTitle:'Специфікація еталона',docsIntro:'Правила пов’язують процес підключення з реалізацією та REST-перевірками.',
 flow:'Процес підключення',application:'Заявка',signatureStep:'Підпис',paymentStep:'Оплата',activation:'Активація',
 rule:'Вимога',behavior:'Очікувана поведінка',evidence:'Реалізація / перевірка',
 req1:'Коректні ім’я та адреса створюють заявку й договір для підписання.',
 req2:'Підтвердження підпису створює один рахунок. Відмова завершує заявку.',
 req3:'Успішна оплата готує підключення до активації. Відмова банку завершує заявку.',
 req4:'Оператор може активувати лише оплачене підключення.',
 req5:'Прийняті переходи та події зберігаються атомарно.',
 req6:'Збій сервісу підпису фіксує provider_unavailable і завершує заявку.',
 req7:'Скидання вимагає підтвердження та створює нову подію.',
 scope:'Поточний обсяг дослідження',scopeText:'Еталон є відтворюваним об’єктом експериментів із документацією. Аналіз впливу, порівняння версій і автоматичне пояснення збоїв заплановано.',
 awaiting_signature:'Очікує підпису',awaiting_payment:'Очікує оплати',ready_to_activate:'Готова до активації',
 activeState:'Активна',signature_refused:'Підпис відхилено',payment_declined:'Оплату відхилено',
 confirmed:'Підтверджено',subscriber_refused:'Абонент відмовився',bank_declined:'Банк відмовив',provider_unavailable:'Сервіс недоступний',
 subscriber_request:'Запит абонента',researcher_reset:'Скидання дослідником',application_created:'Заявку створено',resetAction:'Дані скинуто',
 }
};
const t = key => copy[lang][key] || key;
function node(tag,text='',className='') {
 const element=document.createElement(tag);
 element.textContent=text;
 element.className=className;
 return element;
}
async function request(path,data) {
 const response=await fetch('/api'+path,data===undefined?{}:{
  method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)
 });
 const result=await response.json();
 if(!response.ok) throw Error(result.error);
 return result;
}
async function run(action) {
 if(busy) return;
 busy=true;
 document.querySelector('main').inert=true;
 document.querySelector('#language').disabled=true;
 document.querySelector('#message').textContent='';
 document.querySelector('main').setAttribute('aria-busy','true');
 try { await action(); await render(); }
 catch(error) { document.querySelector('#message').textContent=error.message; }
 finally { document.querySelector('main').inert=false; document.querySelector('#language').disabled=false; busy=false; document.querySelector('main').removeAttribute('aria-busy'); }
}
function button(label,action,className='') {
 const element=node('button',label,className);
 element.type='button';
 element.onclick=()=>run(action);
 return element;
}
function section(title,description) {
 const element=node('section');
 element.append(node('h2',title));
 if(description) element.append(node('p',description,'muted'));
 return element;
}
function badge(status) {
 return node('span',t(status==='active'?'activeState':status),'status '+status);
}
function process(record) {
 const flow=node('ol','','process');
 const positions={awaiting_signature:1,awaiting_payment:2,ready_to_activate:3,active:4,signature_refused:1,payment_declined:2};
 ['application','signatureStep','paymentStep','activation'].forEach((step,index)=>{
  const item=node('li',t(step));
  if(record && index<positions[record.status]) item.className='complete';
  flow.append(item);
 });
 return flow;
}
async function operate(record,action,decision='approve') {
 let reason=decision==='reject'?'subscriber_refused':'confirmed';
 if(decision==='approve' && action!=='activate') reason=settings[action];
 if(reason!=='confirmed') decision='reject';
 await request('/applications/'+record.id+'/'+action,{decision,reason});
}
function detail(record,isOperator=false) {
 const box=section(t('details'));
 if(!record) { box.append(node('p',t('select'),'muted'));return box; }
 box.append(badge(record.status),node('h3',record.name),node('p',record.address),node('small',t('order')+' #'+record.id.slice(0,8)),process(record));
 const docs=node('div','','document-grid');
 const agreement=node('div','','document');
 agreement.append(node('strong',t('agreement')),node('small','#'+record.contract.id.slice(0,8)),node('p',t(record.contract.status)));
 const invoice=node('div','','document');
 invoice.append(node('strong',t('invoice')),node('p',record.payment?'UAH '+record.payment.amount_minor/100:'—'),node('small',t(record.payment?.status||'pending')));
 docs.append(agreement,invoice);box.append(docs);
 const actions=node('div','','actions');
 if(!isOperator && record.status==='awaiting_signature') {
  actions.append(button(t('sign'),()=>operate(record,'signature')),button(t('refuse'),()=>operate(record,'signature','reject'),'secondary'));
 }
 if(!isOperator && record.status==='awaiting_payment') actions.append(button(t('pay'),()=>operate(record,'payment')));
 if(isOperator && record.status==='ready_to_activate') actions.append(button(t('activate'),()=>operate(record,'activate')));
 box.append(actions);
 if(record.status==='active') box.append(node('p',t('done'),'notice'));
 else if(['signature_refused','payment_declined'].includes(record.status)) box.append(node('p',t('stopped'),'notice warning'));
 else if(!actions.childElementCount) box.append(node('p',t('waiting'),'muted'));
 return box;
}
function subscriber(records,content) {
 const hero=node('div','','hero');
 hero.append(node('div','SCOPUS · HOME INTERNET','eyebrow'),node('h1',t('title')),node('p',t('subtitle')));
 content.append(hero);
 const formBox=section(t('plan'),t('speed')+' · '+t('fee'));
 const form=node('form');
 ['name','address'].forEach(key=>{
  const label=node('label',t(key));
  const input=node('input');input.name=key;input.required=true;input.maxLength=200;
  input.autocomplete=key==='name'?'name':'street-address';
  label.append(input);form.append(label);
 });
 const submit=node('button',t('submit'));submit.type='submit';form.append(submit);
 form.onsubmit=event=>{event.preventDefault();const data=Object.fromEntries(new FormData(form));run(async()=>{
  const record=await request('/applications',data);own.add(record.id);
  localStorage.setItem('scopusApplications',JSON.stringify([...own]));
 });};
 formBox.append(form);content.append(formBox);
 const title=node('div','','section-heading');title.append(node('h2',t('orders')),button(t('refresh'),async()=>{},'secondary'));content.append(title);
 const visible=records.filter(record=>own.has(record.id));
 if(!visible.length)content.append(node('p',t('empty'),'empty'));
 visible.forEach(record=>content.append(detail(record)));
}
function operator(records,content) {
 content.append(node('h1',t('operatorTitle')),node('p',t('operatorIntro'),'muted'));
 const metrics=node('div','','metrics');
 for(const [label,count] of [
  ['all',records.length],['ready',records.filter(r=>r.status==='ready_to_activate').length],
  ['active',records.filter(r=>r.status==='active').length],
  ['attention',records.filter(r=>['signature_refused','payment_declined'].includes(r.status)).length]
 ]) { const metric=node('div','','metric');metric.append(node('strong',String(count)),node('span',t(label)));metrics.append(metric); }
 content.append(metrics);
 const layout=node('div','','workspace');
 const queue=section(t('all'));
 const search=node('input');search.type='search';search.placeholder=t('search');search.value=filter;search.setAttribute('aria-label',t('search'));
 const list=node('div','','order-list');
 const draw=()=>{
  list.replaceChildren();
  const visible=records.filter(r=>(r.name+' '+r.address+' '+r.id).toLowerCase().includes(filter.toLowerCase()));
  if(!visible.length)list.append(node('p',t('empty'),'empty'));
  visible.forEach(record=>{
   const item=button('',async()=>{selected=record.id;},'order-row '+(selected===record.id?'selected':''));
   item.append(node('strong',record.name),node('span',record.address,'muted'),badge(record.status),node('small','#'+record.id.slice(0,8)));
   list.append(item);
  });
 };
 search.oninput=()=>{filter=search.value;draw();};
 draw();queue.append(search,list,button(t('refresh'),async()=>{},'secondary'));
 layout.append(queue,detail(records.find(r=>r.id===selected),true));content.append(layout);
}
function documentation(content) {
 content.append(node('h1',t('docsTitle')),node('p',t('docsIntro'),'muted'));
 const model=section(t('flow'));model.append(process());content.append(model);
 const rules=section(t('rule'));
 const table=node('table');const head=node('tr');
 ['rule','behavior','evidence'].forEach(key=>head.append(node('th',t(key))));table.append(head);
 const links=[
 'portal/app.py:create · contracts.issue · test_invalid_input_and_list',
 'portal/app.py:transition · signing.resolve · test_signature_refused',
 'billing.resolve · test_payment_declined',
 'portal/app.py:transition · test_activation',
 'portal/app.py:event · test_external_failure_and_events',
 'signing.resolve · test_external_failure_and_events',
 'portal/app.py:route · reset Postman folder'
 ];
 links.forEach((link,i)=>{const row=node('tr');row.append(node('td','REQ-00'+(i+1)),node('td',t('req'+(i+1))),node('td',link));table.append(row);});
 const scroll=node('div','','table-scroll');scroll.append(table);rules.append(scroll);content.append(rules);
}
function simulationSelect(key,options) {
 const label=node('label',t(key));
 const select=node('select');
 select.setAttribute('aria-label',t(key));
 options.forEach(([value,text])=>{const option=node('option',t(text));option.value=value;select.append(option);});
 select.value=settings[key];
 select.onchange=()=>{settings[key]=select.value;localStorage.setItem('scopusSimulation',JSON.stringify(settings));};
 label.append(select);return label;
}
async function laboratory(content) {
 content.append(node('h1',t('labTitle')),node('p',t('labIntro'),'muted'));
 const controls=section(t('lab'));const fields=node('div','','document-grid');
 fields.append(simulationSelect('signature',[['confirmed','success'],['provider_unavailable','provider']]),
  simulationSelect('payment',[['confirmed','success'],['bank_declined','bank']]));
 controls.append(fields,node('p',t('applied'),'notice'));content.append(controls);
 const version=await request('/version');
 const baseline=section(t('version'));baseline.append(node('p',version.baseline),node('h3',t('source')));
 for(const [component,sha] of Object.entries(version.components)) baseline.append(node('p',component+' · '+sha,'commit'));
 content.append(baseline);
 const journal=section(t('events'));journal.append(button(t('refresh'),async()=>{},'secondary'));
 const events=await request('/events');
 const scroll=node('div','','table-scroll');const table=node('table');const head=node('tr');
 ['time','order','action','status','reason'].forEach(key=>head.append(node('th',t(key))));table.append(head);
 events.forEach(event=>{
  const row=node('tr');
  const action=event.action==='signature'?'signatureStep':event.action==='payment'?'paymentStep':event.action==='activate'?'activation':event.action==='reset'?'resetAction':event.action;
  [event.created_at,event.application_id?.slice(0,8)||'—',t(action),t(event.state==='active'?'activeState':event.state),t(event.reason)].forEach(value=>row.append(node('td',value)));
  table.append(row);
 });
 scroll.append(table);journal.append(events.length?scroll:node('p',t('noEvents')));content.append(journal);
 const scope=section(t('scope'),t('scopeText'));content.append(scope);
 const reset=section(t('reset'),t('resetHint'));
 reset.append(button(t('reset'),async()=>{
  if(prompt(t('confirm'))!=='RESET')return;
  await request('/reset',{confirm:'RESET'});own.clear();selected=null;localStorage.removeItem('scopusApplications');
 },'reject'));content.append(reset);
}
async function render() {
 document.documentElement.lang=lang;
 document.querySelector('#language').value=lang;
 const content=node('div');
 if(view==='docs') documentation(content);
 else if(view==='lab') await laboratory(content);
 else {
  const records=await request('/applications');
  if(view==='subscriber')subscriber(records,content);else operator(records,content);
 }
 const tabs=document.querySelector('#tabs');tabs.replaceChildren();
 ['subscriber','operator','docs','lab'].forEach(key=>{
  const tab=button(t(key),async()=>{view=key;});
  tab.setAttribute('aria-current',view===key?'page':'false');tabs.append(tab);
 });
 document.querySelector('#content').replaceChildren(content);
}
document.querySelector('#language').onchange=event=>run(async()=>{
 lang=event.target.value;localStorage.setItem('language',lang);
});
run(async()=>{});
