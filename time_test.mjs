import assert from 'node:assert/strict';
import {kyivISO} from '../portal/static/time.js';
const shown = instant => new Intl.DateTimeFormat('sv-SE', {
 timeZone:'Europe/Kyiv',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'
}).format(new Date(instant)).replace(' ','T');
for(const input of ['2027-03-28T02:30','2027-10-31T02:30','2026-12-10T09:00']) {
 assert.equal(shown(kyivISO(input)),input);
}
assert.throws(()=>kyivISO('2027-03-28T03:30'));
assert.equal(kyivISO('2027-10-31T03:30'),'2027-10-31T00:30:00.000Z');
console.log('PASS Kyiv wall-time conversion, DST gap and earliest ambiguous instant.');
