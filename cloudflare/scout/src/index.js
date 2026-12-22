import { DurableObject } from 'cloudflare:workers';
export class Scout extends DurableObject {
  async arm() {
    if (await this.ctx.storage.getAlarm() === null)
      await this.ctx.storage.setAlarm(Date.now()+100);
  }
  async alarm() {
    const delay=Math.max(2000,Number(this.env.INTERVAL_MS)||10000);
    let backoff=delay;
    try {
      const url=new URL('/wp-json/jarvis/v1/heartbeat',this.env.WP_ORIGIN);
      if(url.protocol!=='https:')throw Error('HTTPS required');
      const r=await fetch(url,{method:'POST',redirect:'error',
        headers:{'Authorization':'Basic '+this.env.WP_BASIC,'Content-Type':'application/json'},
        body:JSON.stringify({observedAtMs:Date.now()}),signal:AbortSignal.timeout(5000)});
      if(!r.ok){if([401,403,429].includes(r.status))backoff=Math.max(delay,120000);throw Error('receipt not accepted '+r.status);}
      const j=await r.json();if(j.accepted!==true)throw Error('unverified');
      console.log('Accepted Scout pulse');
    } catch(e) {console.log('Scout receipt failed');}
    finally {await this.ctx.storage.setAlarm(Date.now()+backoff);}
  }
}
export default {async scheduled(_controller,env,ctx){
  ctx.waitUntil(env.SCOUT.get(env.SCOUT.idFromName('singleton')).arm());
}};
