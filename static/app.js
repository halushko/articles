let lang = localStorage.getItem('language') || 'en';
let view = 'subscriber';
const own = new Set(JSON.parse(localStorage.getItem('scopusApplications') || '[]'));
const words = {
 en: ['Subscriber account','Operator workspace','Documentation','Connect your home','100 Mbps · Connection fee UAH 300','Full name','Service address','Submit application','My applications','Service desk · Connection orders','Refresh','No applications','Confirm signature','Reject signature','Confirm payment','Simulate bank decline','Simulate signing provider failure','Activate service','Event journal','Reset test data','Type RESET to delete all test data','Agreement','Invoice','Application'],
 uk: ['Кабінет абонента','Робоче місце оператора','Документація','Підключіть домашній інтернет','100 Мбіт/с · Підключення 300 ₴','Повне ім’я','Адреса підключення','Подати заявку','Мої заявки','Служба підтримки · Заявки на підключення','Оновити','Заявок немає','Підтвердити підпис','Відхилити підпис','Підтвердити оплату','Імітувати відмову банку','Імітувати збій сервісу підпису','Активувати послугу','Журнал подій','Скинути тестові дані','Введіть RESET для видалення всіх тестових даних','Договір','Рахунок','Заявка']
};
const states = {
 en: ['Awaiting signature','Awaiting payment','Ready for activation','Active','Signature refused','Payment declined'],
 uk: ['Очікує підпису','Очікує оплати','Готова до активації','Активна','Підпис відхилено','Оплату відхилено']
};
const keys = ['awaiting_signature','awaiting_payment','ready_to_activate','active','signature_refused','payment_declined'];
const t = i => words[lang][i];
function node(tag,text,cls) { const n=document.createElement(tag); n.textContent=text || ''; if(cls)n.className=cls; return n; }
async function request(path,data) {
 const r=await fetch('/api'+path,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 const result=await r.json(); if(!r.ok)throw Error(result.error); return result;
}
function button(label,action,cls) {
 const b=node('button',label,cls); b.onclick=async()=>{b.disabled=true;try{await action();await render();}catch(e){document.querySelector('#message').textContent=e.message;}finally{b.disabled=false;}}; return b;
}
async function render() {
 document.documentElement.lang=lang;
 document.querySelector('#language').value=lang;
 const tabs=document.querySelector('#tabs'); tabs.replaceChildren();
 ['subscriber','operator','docs'].forEach((v,i)=>{const b=button(t(i),()=>{view=v;});b.setAttribute('aria-pressed',view===v);tabs.append(b);});
 const content=document.querySelector('#content');content.replaceChildren();
 if(view==='docs'){
 const section=node('section');section.append(node('h1',t(2)));
 const text=lang==='en'
 ? 'Baseline v2. Submit application → sign agreement → pay invoice → operator activates service. Signature refusal and bank decline are terminal outcomes. Start a new application to retry. Provider failure is recorded as an external signing factor. Every accepted transition is atomic and recorded with a UTC timestamp, application ID and reason. HTTP 409 prevents invalid or duplicate transitions. HTTP 400 indicates invalid input. Historical records created before v2 remain readable. Reset removes applications and events and creates a reset event. Roles are simulated without authentication. UI and Postman use the same REST endpoints.'
 : 'Еталон v2. Заявка → підписання договору → оплата рахунку → активація оператором. Відмова від підпису та відмова банку завершують заявку. Для повторної спроби створіть нову заявку. Збій сервісу підпису фіксується як зовнішній чинник. Кожний прийнятий перехід атомарно записується з часом UTC, ID заявки та причиною. HTTP 409 забороняє некоректні та повторні переходи. HTTP 400 означає некоректні дані. Попередні записи залишаються доступними. Скидання видаляє заявки й події та створює подію скидання. Ролі імітуються без автентифікації. Інтерфейс і Postman використовують однакові REST API.';
 section.append(node('p',text),node('pre','POST /api/applications\nGET /api/applications\nPOST /api/applications/{id}/signature\nPOST /api/applications/{id}/payment\nPOST /api/applications/{id}/activate\nGET /api/events\nPOST /api/reset {"confirm":"RESET"}'));content.append(section);return;
 }
 if(view==='subscriber'){
 const section=node('section');section.append(node('h1',t(3)),node('p',t(4)));
 const form=node('form');
 ['name','address'].forEach((key,i)=>{const label=node('label',t(5+i));const input=node('input');input.name=key;input.required=true;input.maxLength=200;label.append(input);form.append(label);});
 const submit=node('button',t(7));form.append(submit);
 form.onsubmit=async e=>{e.preventDefault();submit.disabled=true;try{const r=await request('/applications',Object.fromEntries(new FormData(form)));own.add(r.id);localStorage.setItem('scopusApplications',JSON.stringify([...own]));await render();}catch(error){document.querySelector('#message').textContent=error.message;}finally{submit.disabled=false;}};
 section.append(form);content.append(section);
 }
 const section=node('section','','queue');section.append(node('h2',t(view==='operator'?9:8)),button(t(10),async()=>{}));
 const records=await request('/applications');
 const visible=records.filter(r=>view==='operator'||own.has(r.id));
 if(!visible.length)section.append(node('p',t(11)));
 for(const r of visible){
 const article=node('article');article.append(node('h3',r.name),node('p',r.address),node('span',states[lang][keys.indexOf(r.status)],'status'),node('p',t(23)+' '+r.id),node('p',t(21)+' '+r.contract.id));
 if(r.payment)article.append(node('p',t(22)+' '+r.payment.id+' · UAH '+r.payment.amount_minor/100));
 if(r.reason)article.append(node('code',r.reason));
 const actions=node('div','','actions');
 const act=(label,operation,decision,reason)=>actions.append(button(label,()=>request('/applications/'+r.id+'/'+operation,{decision,reason})));
 if(view==='subscriber'&&r.status==='awaiting_signature'){act(t(12),'signature','approve','confirmed');act(t(13),'signature','reject','subscriber_refused');act(t(16),'signature','reject','provider_unavailable');}
 if(view==='subscriber'&&r.status==='awaiting_payment'){act(t(14),'payment','approve','confirmed');act(t(15),'payment','reject','bank_declined');}
 if(view==='operator'&&r.status==='ready_to_activate')act(t(17),'activate','approve','confirmed');
 article.append(actions);section.append(article);
 }
 content.append(section);
 if(view==='operator'){
 const journal=node('section','','queue');journal.append(node('h2',t(18)));
 journal.append(button(t(19),async()=>{if(prompt(t(20))==='RESET'){await request('/reset',{confirm:'RESET'});own.clear();localStorage.removeItem('scopusApplications');}},'reject'));
 for(const e of await request('/events'))journal.append(node('p',e.created_at+' · '+e.action+' · '+(e.application_id||'—')+' · '+e.state+' · '+e.reason));
 content.append(journal);
 }
}
document.querySelector('#language').onchange=async e=>{lang=e.target.value;localStorage.setItem('language',lang);await render();};
render().catch(e=>{document.querySelector('#message').textContent=e.message;});
