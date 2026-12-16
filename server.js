// Node 18+. Переменные окружения: BOT_TOKEN, SECRET, ORIGIN (адрес сайта игры)
const http=require('http'),crypto=require('crypto');
const {BOT_TOKEN,SECRET,ORIGIN,PORT=3000}=process.env;
const api=(method,body)=>fetch(`https://api.telegram.org/bot${BOT_TOKEN}/${method}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}).then(r=>r.json());

// Проверка, что запрос действительно пришёл из Telegram
function user(initData){
  const p=new URLSearchParams(initData),hash=p.get('hash');p.delete('hash');
  const data=[...p].sort(([a],[b])=>a<b?-1:1).map(([k,v])=>k+'='+v).join('\n');
  const key=crypto.createHmac('sha256','WebAppData').update(BOT_TOKEN).digest();
  return crypto.createHmac('sha256',key).update(data).digest('hex')===hash?JSON.parse(p.get('user')):null;
}
const paid=new Set(); // в рабочей версии храните платежи и балансы в базе

http.createServer((req,res)=>{
  res.setHeader('Access-Control-Allow-Origin',ORIGIN);
  res.setHeader('Access-Control-Allow-Headers','Content-Type');
  if(req.method==='OPTIONS')return res.end();
  let raw='';req.on('data',c=>{raw+=c;if(raw.length>1e5)req.destroy()});
  req.on('end',async()=>{
    try{
      const body=JSON.parse(raw||'{}');
      if(req.url==='/invoice'){
        const u=user(body.initData);if(!u){res.statusCode=403;return res.end()}
        const r=await api('createInvoiceLink',{title:'1000 монет',description:'Игровые монеты, без вывода',payload:`coins:${u.id}`,provider_token:'',currency:'XTR',prices:[{label:'1000 монет',amount:50}]});
        return res.end(JSON.stringify({link:r.result}));
      }
      if(req.url==='/webhook'&&req.headers['x-telegram-bot-api-secret-token']===SECRET){
        if(body.pre_checkout_query)await api('answerPreCheckoutQuery',{pre_checkout_query_id:body.pre_checkout_query.id,ok:true});
        const pay=body.message?.successful_payment;
        if(pay&&!paid.has(pay.telegram_payment_charge_id)){paid.add(pay.telegram_payment_charge_id);console.log('Оплачено',pay.invoice_payload,pay.total_amount)}
        return res.end('ok');
      }
      res.statusCode=404;res.end();
    }catch(e){res.statusCode=400;res.end()}
  });
}).listen(PORT);
        
