/** Convert a Europe/Kyiv wall time. For ambiguous slots choose the earlier instant. */
export function kyivISO(value) {
 if(!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(value))throw new Error('invalid_local_time');
 const nominal=Date.parse(value+'Z');
 if(!Number.isFinite(nominal))throw new Error('invalid_local_time');
 const formatter=new Intl.DateTimeFormat('sv-SE',{
  timeZone:'Europe/Kyiv',year:'numeric',month:'2-digit',day:'2-digit',
  hour:'2-digit',minute:'2-digit',hourCycle:'h23'
 });
 const wall=instant=>formatter.format(new Date(instant)).replace(' ','T');
 const offsets=new Set();
 for(const hours of [-36,0,36]) {
  const sample=nominal+hours*3600000;
  offsets.add(Date.parse(wall(sample)+'Z')-sample);
 }
 const candidates=[...offsets].map(offset=>nominal-offset)
  .filter(instant=>wall(instant)===value).sort((left,right)=>left-right);
 if(!candidates.length)throw new Error('invalid_local_time');
 return new Date(candidates[0]).toISOString();
}
