import {dictionary} from './i18n.js';
import {kyivISO} from './time.js';

function stored(key, fallback) {
 try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; }
}
let language = localStorage.getItem('language') === 'uk' ? 'uk' : 'en';
let role = 'subscriber';
let operator = 'operator-1';
let page = 'workspace';
let selected = null;
let archiveMode = false;
let archiveSelection = null;
let busy = false;
let formErrors = {};
let archiveSource = null;
const filters = {search:'', state:'', owner:'', due:''};
const simulation = stored('lineaSimulation', {
 network:'gigabit', ipv4:'available', visit:true, estimateDays:3,
 signature:'confirmed', payment:'confirmed', activation:'confirmed'
});
const legacyIds = stored('scopusApplications', []);
const draft = {name:'', phone:'', email:'', city:'', street:'', building:'', apartment:'',
 offeringId:'', ipv4:false, desiredDate:''};
let productCatalog=null;
const pendingKeys = new Map();
const revisions = new Map();
const t = key => dictionary[language][key] || key;
const money = value => new Intl.NumberFormat(language === 'uk' ? 'uk-UA' : 'en-GB', {
 style:'currency', currency:'UAH', maximumFractionDigits:0
}).format(value / 100);
const datetime = value => value ? new Intl.DateTimeFormat(language === 'uk' ? 'uk-UA' : 'en-GB', {
 dateStyle:'medium', timeStyle:'short', timeZone:'Europe/Kyiv'
}).format(new Date(value)) : t('unknown');
const address = value => typeof value === 'string' ? value : [value.city,value.street,value.building,value.apartment].filter(Boolean).join(', ');
const terminal = snapshot => ['cancelled','unavailable'].includes(snapshot.application.state) ||
 ['cancelled','completed'].includes(snapshot.order?.state);
const effectiveState = snapshot => snapshot.order?.state || snapshot.application.state;
const offerName = offer => offer ? t(offer.speed === 1000 ? 'internet1000' : 'internet100') + (offer.ipv4 ? ' + IPv4' : '') : '—';

function node(tag, text='', className='') {
 const element = document.createElement(tag);
 element.textContent = text;
 element.className = className;
 return element;
}
function badge(value) { return node('span', t(value), 'status ' + value); }
function section(title, description) {
 const box = node('section');
 if(title) box.append(node('h2', title));
 if(description) box.append(node('p', description, 'muted'));
 return box;
}
function pair(label, value) {
 const row = node('div', '', 'pair');
 row.append(node('span', label, 'muted'), node('strong', value ?? '—'));
 return row;
}
function button(text, action, className='') {
 const element = node('button', text, className);
 element.type = 'button';
 element.onclick = () => run(action);
 return element;
}
function field(key, label, type='text', value='', options={}) {
 const wrapper = node('label', label, 'field');
 const input = node('input');
 input.type = type;
 input.name = key;
 input.value = value;
 if(options.required) input.required = true;
 if(options.maxLength) input.maxLength = options.maxLength;
 if(options.autocomplete) input.autocomplete = options.autocomplete;
 input.setAttribute('aria-label', label);
 if(formErrors[key]) {
  input.setAttribute('aria-invalid', 'true');
  const error = node('small', t(formErrors[key] === 'required' ? 'fieldRequired' : 'invalidField'), 'field-error');
  error.id = 'error-' + key;
  input.setAttribute('aria-describedby', error.id);
  wrapper.append(input, error);
 } else wrapper.append(input);
 return {wrapper,input};
}
function select(label, options, value, change) {
 const wrapper = node('label',label,'field');
 const input = node('select');
 input.setAttribute('aria-label',label);
 options.forEach(([key,text]) => { const option=node('option',text);option.value=key;input.append(option); });
 input.value = value;
 input.onchange = () => change(input.value);
 wrapper.append(input);
 return wrapper;
}
async function request(path, data) {
 const method = data === undefined ? 'GET' : 'POST';
 const entityPath = path.split('/').slice(0,3).join('/');
 if(data !== undefined && revisions.has(entityPath)) data={...data,expectedRevision:revisions.get(entityPath)};
 const fingerprint = path + JSON.stringify(data);
 if(method === 'POST' && !pendingKeys.has(fingerprint)) pendingKeys.set(fingerprint, crypto.randomUUID());
 const response = await fetch('/api/v0' + path, {
  method, headers:{'Content-Type':'application/json', 'X-Demo-Role':role,
   'X-Demo-Actor':role === 'operator' ? operator : 'demo-subscriber',
   'X-Client-Source':'UI', 'X-Legacy-Ids':legacyIds.join(','),
   ...(method === 'POST' ? {'Idempotency-Key':pendingKeys.get(fingerprint)} : {})
  }, ...(method === 'POST' ? {body:JSON.stringify(data)} : {})
 });
 const result = await response.json();
 if(!response.ok) {
  if(result.fields) formErrors = result.fields;
  const error = new Error(language === 'uk' ? (dictionary.uk[result.code] || t('operationFailed')) : result.error);
  error.fields = result.fields;
  if(response.status < 500) pendingKeys.delete(fingerprint);
  throw error;
 }
 pendingKeys.delete(fingerprint);
 return result;
}
async function run(action) {
 if(busy) return;
 busy = true;
 document.querySelector('main').inert = true;
 document.querySelectorAll('header button, header select').forEach(element => {element.disabled=true;});
 document.querySelector('#message').textContent = '';
 try {
  await action();
  await render();
 } catch(error) {
  if(error.fields) await render();
  document.querySelector('#message').textContent = dictionary[language][error.message] || error.message || t('operationFailed');
 } finally {
  busy=false;
  document.querySelector('main').inert=false;
  document.querySelectorAll('header button, header select').forEach(element => {element.disabled=false;});
 }
}
function submitForm(form, label, action) {
 const submit = node('button',label);
 submit.type = 'submit';
 form.append(submit);
 form.onsubmit = event => { event.preventDefault(); run(() => action(Object.fromEntries(new FormData(form)))); };
}
function progress(snapshot) {
 const order = snapshot.order;
 const current = order ? (order.state === 'completed' ? 4 : snapshot.invoice?.state === 'paid' ? 3 : 2) :
 ['awaiting_acceptance','awaiting_clarification','in_review','unavailable'].includes(snapshot.application.state) ? 1 : 0;
 const list = node('ol','','process');
 ['stageApplication','stageCheck','stageAgreement','stageConnection'].forEach((key,index) => {
  const item = node('li','','step ' + (index < current ? 'complete' : index === current ? 'current' : ''));
  item.append(node('span',String(index+1),'step-number'), node('strong',t(key)));
  const time = index === 0 ? snapshot.application.createdAt : index === 1 ? snapshot.qualification?.checkedAt :
   index === 2 ? snapshot.agreement?.signedAt : snapshot.inventory?.internet?.activatedAt;
  if(time) item.append(node('small',datetime(time)));
  list.append(item);
 });
 return list;
}
function download(value, name) {
 const url = URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}));
 const link = document.createElement('a');link.href=url;link.download=name+'.json';link.click();
 setTimeout(() => URL.revokeObjectURL(url),1000);
}
function buildHeader() {
 const tabs = document.querySelector('#tabs');
 tabs.replaceChildren();
 for(const key of ['subscriber','operator']) {
  const tab = button(t(key), async () => { role=key;page='workspace';selected=null;archiveSelection=null; });
  tab.setAttribute('aria-current', role === key && page === 'workspace' ? 'page' : 'false');
  tabs.append(tab);
 }
 const identity = document.querySelector('#identity');
 identity.replaceChildren();
 if(role === 'operator') {
  identity.append(select(t('identity'),[['operator-1',t('operator1')],['operator-2',t('operator2')]],operator,value => run(async()=>{operator=value;})));
 } else identity.append(node('span',t('subscriberIdentity'),'identity-label'));
 const auxiliary = document.querySelector('#auxiliary');
 auxiliary.replaceChildren(button(t('docs'),async()=>{page=page==='docs'?'workspace':'docs';},'text-button'));
 document.querySelector('#language').value=language;
 document.documentElement.lang=language;
}
function newApplication(content) {
 const hero=node('div','','hero');
 hero.append(node('div','ЛІНІЯ · '+t('newRequest'),'eyebrow'),node('h1',t('heading')),node('p',t('intro')));
 content.append(hero);
 const form=node('form','','application-form');
 form.noValidate=true;
 const columns=node('div','','application-layout');
 const fields=node('div','','form-sections');
 const addressBox=section(t('address'));
 addressBox.append(select(t('sample'),[['',t('custom')],['gigabit',t('gigabit')],['hundred',t('hundred')],['none',t('noCoverage')]],'',value => {
  if(!value)return;
  Object.assign(draft,{city:'Kyiv',street:value==='gigabit'?'Svitla':value==='hundred'?'Sadova':'Lisova',building:'12',apartment:''});
  simulation.network=value;saveSimulation();run(async()=>{});
 }));
 const addressGrid=node('div','','fields-grid');
 for(const key of ['city','street','building','apartment']) {
  const {wrapper,input}=field('address.'+key,t(key),'text',draft[key],{required:key!=='apartment',maxLength:200});
  input.oninput=()=>{draft[key]=input.value;};
  addressGrid.append(wrapper);
 }
 addressBox.append(addressGrid);fields.append(addressBox);
 const tariffs=section(t('tariff'));
 const tariffGrid=node('div','','tariff-grid');
 for(const offering of productCatalog.base) {
  const speed=offering.speed;
  const choice=node('label','','tariff '+(draft.offeringId==='internet-'+speed?'chosen':''));
  const radio=node('input');radio.type='radio';radio.name='offeringId';radio.value='internet-'+speed;radio.checked=draft.offeringId===radio.value;
  radio.onchange=()=>{draft.offeringId=radio.value;run(async()=>{});};
  choice.append(radio,node('strong',t('internet'+speed)),node('p',t('upTo')+' '+speed+' '+t('mbps')),node('b',money(offering.monthlyMinor)+' '+t('month')));
  tariffGrid.append(choice);
 }
 tariffs.append(tariffGrid);
 if(formErrors.offeringId)tariffs.append(node('small',t('choosePlan'),'field-error'));
 tariffs.append(node('h3',t('extras')));
 const option=node('label','','option-row');
 const checkbox=node('input');checkbox.type='checkbox';checkbox.name='ipv4';checkbox.checked=draft.ipv4;
 checkbox.onchange=()=>{draft.ipv4=checkbox.checked;run(async()=>{});};
 const info=node('span');info.append(node('strong',t('ipv4')),node('small',t('ipv4Description')));
 option.append(checkbox,info,node('b','+'+money(productCatalog.options[0].monthlyMinor)+' '+t('month')));tariffs.append(option);fields.append(tariffs);
 const contactBox=section(t('contacts'));
 const grid=node('div','','fields-grid');
 for(const [key,type] of [['name','text'],['phone','tel'],['email','email']]) {
  const {wrapper,input}=field(key,t(key),type,draft[key],{required:key!=='email',maxLength:200,autocomplete:key});
  input.oninput=()=>{draft[key]=input.value;};grid.append(wrapper);
 }
 contactBox.append(grid);
 const dateField=field('desiredDate',t('desiredDate'),'date',draft.desiredDate);
 dateField.input.oninput=()=>{draft.desiredDate=dateField.input.value;};
 contactBox.append(dateField.wrapper,node('small',t('dateHint')));fields.append(contactBox);
 const summary=section(t('summary'));summary.classList.add('summary');
 const total=draft.offeringId ? productCatalog.base.find(offering=>offering.id===draft.offeringId).monthlyMinor+(draft.ipv4?productCatalog.options[0].monthlyMinor:0) : null;
 summary.append(pair(t('plan'),draft.offeringId?t(draft.offeringId==='internet-100'?'internet100':'internet1000'):'—'),
 pair(t('ipv4'),draft.ipv4?'+'+money(productCatalog.options[0].monthlyMinor):t('notRequested')),pair(t('connection'),t('free')));
 const totalRow=pair(t('monthly'),total===null?'—':money(total));totalRow.classList.add('total');summary.append(totalRow,node('p',t('firstMonth'),'muted'));
 if(archiveSource)summary.append(node('small',t('source')+' #'+archiveSource.slice(0,8)));
 submitForm(form,t('submit'),async()=>{
  formErrors={};
  for(const key of ['name','phone','city','street','building']) {
   if(!draft[key].trim())formErrors[['city','street','building'].includes(key)?'address.'+key:key]='required';
  }
  if(!draft.offeringId)formErrors.offeringId='required';
  if(Object.keys(formErrors).length) {
   const error=new Error(t('validation'));error.fields=formErrors;throw error;
  }
  const created=await request('/applications',{
   name:draft.name,phone:draft.phone,email:draft.email,desiredDate:draft.desiredDate,
   address:Object.fromEntries(['city','street','building','apartment'].map(key=>[key,draft[key]])),
   offeringId:draft.offeringId,ipv4:draft.ipv4,sourceLegacyId:archiveSource
  });
  selected=created.id;archiveMode=false;archiveSource=null;
 });
 const submit=form.lastElementChild;summary.append(submit);
 columns.append(fields,summary);form.append(columns);content.append(form);
}
function tabsForArchive(content) {
 const bar=node('div','','section-heading');
 bar.append(button(t('current'),async()=>{archiveMode=false;selected=null;},archiveMode?'secondary':''),
  button(t('archive'),async()=>{archiveMode=true;selected=null;},archiveMode?'':'secondary'),
  button(t('refresh'),async()=>{},'secondary'));
 content.append(bar);
}
function notesAndHistory(snapshot,box) {
 const history=section(t('publicHistory'));
 if(!snapshot.events.length)history.append(node('p',t('noEvents'),'muted'));
 const labels={submitted:'submitted_event',ready:'ready_event',activate:'activate_event',cancel:'cancel_event',clarification:'clarification_event','clarification-response':'clarification_response','accept-terms':'accept_terms'};
 for(const event of snapshot.events) {
  const row=node('div','','event');
  row.append(node('strong',t(labels[event.action]||event.action)),node('small',datetime(event.createdAt)+' · '+event.actorId),
   node('p',t(event.reason)));
  if(event.simulation)row.append(node('small',t('network')+' · '+t(event.simulation.network)+' · IPv4 '+t(event.simulation.ipv4)));
  history.append(row);
 }
 box.append(history);
 if(role==='operator') {
  const notes=section(t('internalNotes'));
  for(const note of snapshot.notes||[])notes.append(node('p',note.text),node('small',datetime(note.createdAt)+' · '+note.actorId));
  if(!snapshot.notes?.length)notes.append(node('p',t('noNotes'),'muted'));
  const form=node('form');
  const {wrapper,input}=field('text',t('note'),'text','',{required:true,maxLength:2000});
  notes.append(form);form.append(wrapper);
  submitForm(form,t('addNote'),data=>request('/applications/'+snapshot.application.id+'/notes',data));
  box.append(notes);
 }
}
function timing(snapshot) {
 const box=section(t('schedule'));
 box.append(pair(t('desired'),snapshot.application.desiredDate || '—'),
  pair(t('estimate'),snapshot.qualification?.technical.estimatedDate || '—'),
  pair(t('agreed'),snapshot.appointment?datetime(snapshot.appointment.start)+' – '+datetime(snapshot.appointment.end):t('notAgreed')));
 if(snapshot.appointment?.overdue)box.append(node('p',t('overdue'),'warning-text'));
 for(const previous of snapshot.appointment?.history||[])box.append(node('small',datetime(previous.start)+' → '+datetime(previous.end)+' · '+previous.reason));
 if(role==='operator' && snapshot.order && !terminal(snapshot)) {
  box.append(node('small',t('scheduleHint')));
  const form=node('form','','fields-grid');
  for(const [key,label] of [['start','start'],['end','end']])form.append(field(key,t(label),'datetime-local','',{required:true}).wrapper);
  form.append(field('reason',t('changeReason'),'text','',{required:true,maxLength:1000}).wrapper);
  submitForm(form,t('saveSchedule'),data=>request('/orders/'+snapshot.order.id+'/appointment',{
   ...data,start:kyivISO(data.start),end:kyivISO(data.end)
  }));
  box.append(form);
 }
 return box;
}
function paperwork(snapshot) {
 const box=section(t('paperwork'));
 const grid=node('div','','document-grid');
 const agreement=section(t('agreement'));
 agreement.append(badge(snapshot.agreement?.state||'pending'));
 if(snapshot.agreement)agreement.append(node('small','#'+snapshot.agreement.id.slice(0,8)));
 const invoice=section(t('invoice'));
 invoice.append(badge(snapshot.invoice?.state||'pending'),node('p',snapshot.invoice?money(snapshot.invoice.amountMinor):'—','price'));
 if(snapshot.invoice)invoice.append(node('small','#'+snapshot.invoice.id.slice(0,8)));
 if(role==='subscriber' && !terminal(snapshot)) {
  if(snapshot.agreement?.state==='pending') {
   agreement.append(node('small',t('demo'),'demo-label'),button(t('sign'),()=>request('/agreements/'+snapshot.agreement.id+'/signature',{outcome:simulation.signature})),
    button(t('refuse'),()=>request('/agreements/'+snapshot.agreement.id+'/signature',{outcome:'refused'}),'secondary'));
  }
  if(snapshot.invoice?.state==='unpaid') {
   invoice.append(node('small',t('demo'),'demo-label'),button(t('pay'),()=>request('/invoices/'+snapshot.invoice.id+'/payment-attempts',{outcome:simulation.payment})),
    button(t('declinePayment'),()=>request('/invoices/'+snapshot.invoice.id+'/payment-attempts',{outcome:'bank_declined'}),'secondary'));
  }
 }
 grid.append(agreement,invoice);box.append(grid);
 const lastPayment=snapshot.attempts.find(attempt=>attempt.kind==='paymentAttempt');
 const lastSignature=snapshot.attempts.find(attempt=>attempt.kind==='signingAttempt');
 if(lastPayment && lastPayment.state!=='succeeded')box.append(node('p',t('paymentFailed'),'notice warning'));
 if(lastSignature?.state==='failed')box.append(node('p',t('signatureFailed'),'notice warning'));
 for(const attempt of snapshot.attempts)box.append(node('small',datetime(attempt.createdAt)+' · '+t(attempt.kind==='paymentAttempt'?'payment':'signature')+' · '+t(attempt.state)+' · '+t(attempt.reason)));
 return box;
}
function execution(snapshot) {
 const box=section(t(role==='subscriber' && snapshot.inventory?.internet?.state==='active'?'activeService':'work'));
 const order=snapshot.order;
 box.append(pair(t('plan'),offerName(order)),pair(t('monthly'),money(order.monthlyMinor)),pair(t('ipv4'),t(order.ipv4?(snapshot.inventory?.ipv4?.state||'pending'):'notRequested')));
 box.append(pair(t('readiness'),t(order.workReady?'ready':'planned')));
 if(snapshot.inventory) {
  box.append(pair(t('activationResult'),t(snapshot.inventory.state)),
   pair(t('technical'),t(snapshot.inventory.internet?.state||'pending')),
   pair(t('actualDate'),datetime(snapshot.inventory.internet?.activatedAt)));
  if(order.ipv4)box.append(pair(t('ipv4'),t(snapshot.inventory.ipv4?.state||'pending')),
   pair(t('allocated'),snapshot.inventory.ipv4?.address||t('notAllocated')));
  if(snapshot.inventory.state!=='active')box.append(node('p',t(snapshot.inventory.reason),'notice warning'));
 }
 if(role==='operator' && !terminal(snapshot)) {
  const actions=node('div','','actions');
  if(!order.workReady && snapshot.appointment)actions.append(button(t('markReady'),()=>request('/orders/'+order.id+'/ready',{})));
  if(order.workReady && snapshot.agreement?.state==='signed' && snapshot.invoice?.state==='paid')actions.append(button(t('activate'),()=>request('/orders/'+order.id+'/activate',{outcome:simulation.activation})));
  box.append(actions);
 }
 return box;
}
function applicationDetail(snapshot) {
 const app=snapshot.application;
 const wrapper=node('div','','detail-stack');
 if(role==='operator')wrapper.append(button('← '+t('back'),async()=>{selected=null;},'text-button mobile-back'));
 const heading=section();
 const header=node('div','','section-heading');
 header.append(node('h2',app.number),badge(effectiveState(snapshot)));
 heading.append(header,node('h3',app.name),node('p',address(app.address)),node('small',app.phone+(app.email?' · '+app.email:'')));
 if(role==='operator')heading.append(pair(t('assigned'),app.assignedTo?t(app.assignedTo==='operator-1'?'operator1':'operator2'):t('unassigned')));
 heading.append(progress(snapshot));
 const actions=node('div','','actions');
 if(role==='operator' && !snapshot.order && !terminal(snapshot)) {
  actions.append(button(t('take'),()=>request('/applications/'+app.id+'/claim',{}),'secondary'));
  if(['in_review','awaiting_acceptance'].includes(app.state)) {
   actions.append(button(t('check'),()=>request('/applications/'+app.id+'/qualifications',{simulation:{
    network:simulation.network,ipv4:simulation.ipv4,visit:simulation.visit,estimateDays:Number(simulation.estimateDays)
   }})));
   actions.append(button(t('requestClarification'),async()=>{
    const message=prompt(t('message'));if(message?.trim())await request('/applications/'+app.id+'/clarification',{message});
   },'secondary'));
  }
 }
 if(!terminal(snapshot) && (!snapshot.order || snapshot.invoice?.state!=='paid'))actions.append(button(t('cancel'),async()=>{
  const reason=prompt(t('cancelReason'));if(reason?.trim())await request(snapshot.order?'/orders/'+snapshot.order.id+'/cancel':'/applications/'+app.id+'/cancel',{reason});
 },'text-button danger'));
 heading.append(actions);wrapper.append(heading);
 if(app.state==='submitted'||app.state==='in_review')wrapper.append(section(t('next'),t('waitingOperator')));
 if(app.state==='awaiting_clarification') {
  const clarify=section(t('clarification'),app.clarification);
  if(role==='subscriber') {
   const form=node('form');
   form.append(field('message',t('response'),'text','',{required:true}).wrapper);
   for(const key of ['city','street','building','apartment'])form.append(field(key,t(key),'text',app.address[key]||'',{required:key!=='apartment',maxLength:200}).wrapper);
   submitForm(form,t('clarify'),data=>request('/applications/'+app.id+'/clarification-response',{
    message:data.message,address:Object.fromEntries(['city','street','building','apartment'].map(key=>[key,data[key]]))
   }));
   clarify.append(form);
  }
  wrapper.append(clarify);
 }
 if(snapshot.qualification) {
  const q=snapshot.qualification;
  const box=section(t('qualification'));
  box.append(badge(q.state),pair(t('commercial'),t(q.commercial.state)),
   pair(t('address'),t(q.technical.address==='found'?'addressFound':'needs_clarification')),
   pair(t('technical'),q.technical.maxSpeed?q.technical.maxSpeed+' '+t('mbps'):'—'),
   pair(t('pool'),t(q.technical.ipv4)),pair(t('visit'),t(q.technical.visitRequired?'yes':'no')),
   pair(t('requested'),offerName(app.requested)));
  if(q.proposal)box.append(pair(t('proposed'),offerName(q.proposal)+' · '+money(q.proposal.monthlyMinor)+t('month')));
  if(['unqualified','error'].includes(q.state))box.append(node('p',t(q.reason),'notice warning'));
  if(app.state==='awaiting_acceptance' && role==='subscriber')box.append(node('p',t('reviewTerms')),
   button(t('confirmTerms'),()=>request('/applications/'+app.id+'/accept-terms',{offerRevision:app.offerRevision})));
  wrapper.append(box);
 }
 wrapper.append(timing(snapshot));
 if(snapshot.order)wrapper.append(paperwork(snapshot),execution(snapshot));
 notesAndHistory(snapshot,wrapper);
 return wrapper;
}
function subscriber(records,content) {
 tabsForArchive(content);
 if(archiveMode)return;
 if(!selected)newApplication(content);
 const title=node('div','','section-heading');title.append(node('h2',t('myRequests')));
 if(selected)title.append(button(t('newRequest'),async()=>{selected=null;},'secondary'));
 content.append(title);
 if(selected) {
  const snapshot=records.find(record=>record.application.id===selected);
  if(snapshot)content.append(applicationDetail(snapshot));
 } else {
  if(!records.length)content.append(node('p',t('emptyHint'),'empty'));
  for(const snapshot of records) {
   const item=section();
   const head=node('div','','section-heading');
   head.append(node('h3',snapshot.application.number),badge(effectiveState(snapshot)));
   item.append(head,node('p',offerName(snapshot.order||snapshot.application.requested)),node('p',address(snapshot.application.address),'muted'),
    button(t('details'),async()=>{selected=snapshot.application.id;},'secondary'));
   content.append(item);
  }
 }
}
function matches(snapshot) {
 const app=snapshot.application;
 const state=effectiveState(snapshot);
 const haystack=(app.number+' '+app.phone+' '+address(app.address)+' '+app.name).toLowerCase();
 return haystack.includes(filters.search.toLowerCase()) && (!filters.state||state===filters.state) &&
 (!filters.owner||(filters.owner==='unassigned'?!app.assignedTo:app.assignedTo===filters.owner)) &&
 (!filters.due||(filters.due==='overdue'?snapshot.appointment?.overdue:!snapshot.appointment));
}
function operatorView(records,content) {
 content.append(node('h1',t('queueTitle')),node('p',t('queueIntro'),'muted'));
 tabsForArchive(content);
 if(archiveMode)return;
 const layout=node('div','','operator-layout '+(selected?'has-selection':''));
 const queue=section();
 const toolbar=node('div','','queue-filters');
 const search=field('search',t('search'),'search',filters.search);
 search.input.oninput=()=>{filters.search=search.input.value;drawRows();};
 toolbar.append(search.wrapper);
 toolbar.append(select(t('status'),[['',t('allStates')],...['submitted','in_review','awaiting_clarification','awaiting_acceptance','acknowledged','in_progress','partial','blocked','completed','cancelled','unavailable'].map(key=>[key,t(key)])],filters.state,value=>{filters.state=value;drawRows();}),
 select(t('assigned'),[['',t('allOwners')],['unassigned',t('unassigned')],['operator-1',t('operator1')],['operator-2',t('operator2')]],filters.owner,value=>{filters.owner=value;drawRows();}),
 select(t('due'),[['',t('allDates')],['overdue',t('overdue')],['unagreed',t('notAgreed')]],filters.due,value=>{filters.due=value;drawRows();}));
 queue.append(toolbar);
 const scroll=node('div','','table-scroll');
 const table=node('table','','queue-table');
 const thead=node('thead');const head=node('tr');
 ['orderNumber','customer','services','status','due','assigned'].forEach(key=>head.append(node('th',t(key))));
 thead.append(head);table.append(thead);
 const body=node('tbody');table.append(body);scroll.append(table);queue.append(scroll);
 function drawRows() {
  body.replaceChildren();
  for(const snapshot of records.filter(matches)) {
   const app=snapshot.application;
   const row=node('tr','','queue-row '+(selected===app.id?'selected':''));
   const first=node('td');first.append(button(app.number,async()=>{selected=app.id;},'text-button'));
   const subscriber=node('td');subscriber.append(node('strong',app.name),node('small',address(app.address)),node('small',app.phone));
   const state=node('td');state.append(badge(effectiveState(snapshot)));
   const due=node('td',snapshot.appointment?datetime(snapshot.appointment.end):t('notAgreed'));
   if(snapshot.appointment?.overdue)due.append(node('strong',t('overdue'),'warning-text'));
   row.append(first,subscriber,node('td',offerName(snapshot.order||app.requested)),state,due,
    node('td',app.assignedTo?t(app.assignedTo==='operator-1'?'operator1':'operator2'):t('unassigned')));
   body.append(row);
  }
  if(!body.childElementCount) { const row=node('tr');const cell=node('td',t('empty'),'empty');cell.colSpan=6;row.append(cell);body.append(row); }
 }
 drawRows();
 if(selected) {
  queue.classList.add('compact-queue');
  const detail=records.find(record=>record.application.id===selected);
  layout.append(queue,detail?applicationDetail(detail):section(t('selectOrder'),t('selectHint')));
 } else layout.append(queue);
 content.append(layout);
}
function archiveView(records,content) {
 const box=section(t('archive'),t('legacyHint'));
 const search=field('archive-search',t('search'),'search','');
 const stateFilter=select(t('status'),[['',t('allStates')],...new Set(records.map(record=>record.record.status))].map((item,index)=>index===0?item:[item,t(item)]),'',()=>draw());
 const list=node('div');
 let query='';
 search.input.oninput=()=>{query=search.input.value;draw();};
 box.append(search.wrapper,stateFilter,list);
 function draw() {
  list.replaceChildren();
  const selectedState=stateFilter.querySelector('select').value;
  for(const item of records.filter(item=>(!selectedState||item.record.status===selectedState) &&
   (item.record.id+' '+item.record.name+' '+item.record.address).toLowerCase().includes(query.toLowerCase()))) {
   const record=item.record;
   const row=node('article','','archive-row');
   row.append(node('strong','#'+record.id.slice(0,8)+' · '+record.name),node('p',record.address),badge(record.status),
    node('small',t('legacy')+' · '+item.modelVersion));
   const actions=node('div','','actions');
   actions.append(button(t('details'),async()=>{archiveSelection=record.id;},'secondary'),button(t('export'),async()=>download(item,'legacy-'+record.id),'secondary'));
   if(role==='subscriber')actions.append(button(t('useLegacy'),async()=>{
    archiveSource=record.id;draft.name=record.name;draft.street=record.address;draft.city='';draft.building='';
    draft.phone='';draft.email='';draft.offeringId='';draft.ipv4=false;draft.desiredDate='';
    selected=null;archiveMode=false;formErrors={};
   }));
   row.append(actions);list.append(row);
   if(archiveSelection===record.id) {
    const details=section(t('details'));
    details.append(pair(t('agreement'),t(record.contract?.status||'unknown')),
     pair(t('invoice'),record.payment?money(record.payment.amount_minor)+' · '+t(record.payment.status):'—'),
     pair(t('phone'),t('unknown')),pair(t('desired'),t('unknown')));
    for(const event of item.events)details.append(node('p',datetime(event.createdAt)+' · '+t(event.action)+' · '+t(event.reason)));
    row.append(details);
   }
  }
  if(!list.childElementCount)list.append(node('p',t('empty'),'empty'));
 }
 draw();content.append(box);
}
function saveSimulation() { localStorage.setItem('lineaSimulation',JSON.stringify(simulation)); }
function simulationPanel() {
 const details=node('details','','simulation-panel');
 details.open=stored('lineaSimulationOpen',false);
 details.ontoggle=()=>localStorage.setItem('lineaSimulationOpen',JSON.stringify(details.open));
 details.append(node('summary',t('simulation')+' · '+t('demo')),node('p',t('simulationHint'),'muted'));
 const grid=node('div','','simulation-grid');
 const config=[
 ['network','network',[['gigabit','gigabit'],['hundred','hundred'],['none','noCoverage'],['clarify','clarifyAddress'],['unavailable','providerDown']]],
 ['ipv4','ipv4Pool',[['available','available'],['exhausted','exhausted']]],
 ['signature','signingOutcome',[['confirmed','confirmed'],['provider_unavailable','providerDown']]],
 ['payment','paymentOutcome',[['confirmed','confirmed'],['bank_declined','bank_declined'],['provider_unavailable','providerDown']]],
 ['activation','activationOutcome',[['confirmed','confirmed'],['network_failed','network_failed'],['ipv4_failed','ipv4_failed'],['pool_exhausted','pool_exhausted']]],
 ];
 for(const [key,label,options] of config)grid.append(select(t(label),options.map(([value,text])=>[value,t(text)]),simulation[key],value=>{simulation[key]=value;saveSimulation();}));
 const days=field('estimateDays',t('estimateDays'),'number',simulation.estimateDays);days.input.min='1';days.input.max='60';
 days.input.onchange=()=>{simulation.estimateDays=Number(days.input.value);saveSimulation();};grid.append(days.wrapper);
 const visit=node('label','','checkbox-label');const check=node('input');check.type='checkbox';check.checked=simulation.visit;
 check.onchange=()=>{simulation.visit=check.checked;saveSimulation();};visit.append(check,node('span',t('visitRequired')));grid.append(visit);
 details.append(grid);
 if(role==='operator') {
  const reset=section(t('reset'),t('resetHint'));
  const archive=node('label','','checkbox-label');const box=node('input');box.type='checkbox';archive.append(box,node('span',t('includeArchive')));
  reset.append(archive,button(t('reset'),async()=>{
   if(prompt(t('resetConfirm'))!=='RESET')return;
   let archiveConfirm;
   if(box.checked){archiveConfirm=prompt(t('archiveConfirm'));if(archiveConfirm!=='DELETE ARCHIVE')return;}
   await request('/reset',{scope:box.checked?'all':'v0',confirm:'RESET',archiveConfirm});
   selected=null;archiveSelection=null;
  },'danger secondary'));
  details.append(reset);
 }
 return details;
}
function documentBody(source) {
 const body=node('article','','working-document');
 for(const block of source.trim().split(/\n\s*\n/)) {
  if(block.startsWith('# ')) continue;
  if(/^#{2,3} /.test(block)) {
   body.append(node('h3',block.replace(/^#+ /,'')));
  } else if(block.startsWith('|')) {
   const table=node('table');
   const rows=block.split('\n').filter(line=>!/^\|[\s:|\-]+\|$/.test(line));
   rows.forEach((line,index)=>{
    const row=node('tr');
    line.split('|').slice(1,-1).forEach(cell=>row.append(node(index===0?'th':'td',cell.trim())));
    table.append(row);
   });
   body.append(table);
  } else {
   body.append(node('p',block.split('\n').join(' ')));
  }
 }
 return body;
}
async function docs(content) {
 content.append(node('h1',t('docsTitle')));
 const response=await fetch('/api/documentation');
 if(!response.ok) throw new Error(t('operationFailed'));
 const workingSet=await response.json();
 content.append(node('p',language==='uk'
  ? 'Матеріали продажів, операторів і технічної команди. Документи зберігають мову та статус джерела.'
  : 'Materials shared by sales, operations and network. Documents retain their source language and status.','muted'));
 workingSet.documents.forEach((document,index)=>{
  const entry=node('details','','source-document');
  entry.open=index===0;
  entry.append(node('summary',document.title),node('small',document.kind+' · '+document.path,'muted'),documentBody(document.content));
  content.append(entry);
 });
 const api=section(t('api'));
 const link=node('a','OpenAPI JSON');link.href='/api/openapi-v0.json';link.target='_blank';api.append(link);
 content.append(api);
 const version=await fetch('/api/version').then(response=>response.json());
 const baseline=section(t('pinned'));baseline.append(node('p',version.baseline));
 for(const [component,sha] of Object.entries(version.components))baseline.append(node('p',component+' · '+sha,'commit'));
 content.append(baseline);
}
async function render() {
 const content=node('div');
 if(page==='docs')await docs(content);
 else {
  productCatalog=await request('/catalog');
  const records=await request('/applications');
  revisions.clear();
  for(const snapshot of records) {
   for(const [name, entity] of [['applications',snapshot.application],['orders',snapshot.order],['agreements',snapshot.agreement],['invoices',snapshot.invoice]]) {
    if(entity)revisions.set('/'+name+'/'+entity.id,entity.revision);
   }
  }
  if(role==='subscriber')subscriber(records,content);else operatorView(records,content);
  if(archiveMode)archiveView(await request('/archive'),content);
  content.append(simulationPanel());
 }
 buildHeader();
 document.querySelector('#content').replaceChildren(content);
}
document.querySelector('#language').onchange=event=>{
 const value=event.target.value;
 run(async()=>{language=value;localStorage.setItem('language',language);});
};
run(async()=>{});

