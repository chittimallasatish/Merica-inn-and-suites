const P=(img,h,pos,extra)=>`<div class="panel ln" style="height:${h}px;background-image:url(photos/${img}.jpg);background-position:${pos||'center'};${extra||''}"></div>`;
const ELF=(x,y,rot)=>`<svg class="elf" style="left:${x}px;top:${y}px;transform:rotate(${rot}deg)" viewBox="0 0 200 200"><path d="M58 92 L112 10 L150 96 Z" fill="#c8262c"/><circle cx="112" cy="12" r="13" fill="#fff"/><rect x="48" y="86" width="108" height="22" rx="11" fill="#fff"/><circle cx="102" cy="132" r="44" fill="#f4c9a0"/><ellipse cx="56" cy="126" rx="12" ry="18" fill="#f4c9a0"/><ellipse cx="148" cy="126" rx="12" ry="18" fill="#f4c9a0"/><circle cx="86" cy="126" r="6" fill="#012A4D"/><circle cx="118" cy="126" r="6" fill="#012A4D"/><circle cx="74" cy="142" r="8" fill="#ef8f8f" opacity=".6"/><circle cx="130" cy="142" r="8" fill="#ef8f8f" opacity=".6"/><path d="M88 150 Q102 162 116 150" stroke="#012A4D" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M62 172 L102 196 L142 172 L130 168 L116 182 L102 170 L88 182 L74 168 Z" fill="#2f7a4a"/></svg>`;
const CLOSER=(head,sub,img)=>({d:6.2,step:0.35,lead:0.1,style:'padding:0 66px',html:`<div class="card" style="padding:44px 52px 50px">
  ${P(img||'building',520,'center 55%','box-shadow:none')}
  <h3 class="ln" style="margin-top:46px">${head}</h3>
  ${sub?`<p class="ln card-p" style="font:400 38px/1.4 Rubik;margin-top:16px">${sub}</p>`:''}
  <div class="rows" style="margin-top:30px">
    <div class="r ln"><span>Call now</span><b>(903) 873-7500</b></div>
    <div class="r ln"><span>Book now</span><b>mericainnandsuites.com</b></div>
    <div class="r ln"><span>Find us</span><b>3135 Goodnight Blvd,<br>Wills Point, TX 75169</b></div>
  </div>
  <img class="logo ln" src="photos/logo.png" style="width:400px;margin-top:36px">
</div>`});
const HAT=`<svg class="ln" viewBox="0 0 200 170" style="width:260px;margin:70px auto 0;display:block;filter:drop-shadow(0 10px 30px rgba(0,0,0,.6))"><path d="M30 128 C40 60 90 20 150 30 C175 34 186 60 176 92 C168 70 150 62 140 70 C150 90 152 112 150 128 Z" fill="#c8262c"/><circle cx="178" cy="98" r="17" fill="#fff"/><rect x="18" y="122" width="150" height="34" rx="17" fill="#fff"/></svg>`;
const REELS={
/* 1 */ notreally:{theme:'cine',fx:'cine',flares:[[7.9,1000]],scenes:[
 {d:3.6,lead:0,step:0,html:`<div class="small ln">Told my family the plan…</div><h1 class="ln">"We're getting hotel rooms for Christmas this year."</h1>`},
 {d:3.2,html:`<h2 class="ln">Mom:</h2><h1 class="ln" style="margin-top:20px">"Hotel rooms?<br>You like that?"</h1>`},
 {d:3.4,step:0.9,html:`<div class="ctr"><div class="big ln"><span class="steel">Not really.</span></div><h2 class="ln" style="margin-top:60px;color:#c9d6e3">Okay.</h2></div>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:230px',html:`${P('king',900)}<h2 class="ln" style="margin-top:70px">Day 1:</h2><p class="s ln">"I'm just checking it out."</p>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:230px',html:`${P('breakfast',900)}<h2 class="ln" style="margin-top:70px">Day 2:</h2><p class="s ln">Back for seconds at the free hot breakfast.</p>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:230px',html:`${P('lobby',900,'center 60%')}<h2 class="ln" style="margin-top:70px">Day 3:</h2><p class="s ln">"Can we stay one more night?"</p>`},
 CLOSER('"Not really"? Really.','Give the family their own rooms this Christmas.','building')]},
/* 2 */ firstmonday:{theme:'navy',scenes:[
 {d:4.0,lead:0,step:0,style:'justify-content:flex-start;padding-top:150px',html:`${P('building',880,'center 55%')}<h1 class="ln" style="margin-top:70px">Ring in 2027 at First Monday.</h1><p class="s ln">Canton Trade Days, <span class="red">December 31</span> to <span class="red">January 3</span></p>`},
 {d:3.4,html:`<div class="small ln">Vendors and buyers</div><h1 class="ln">Selling or shopping?</h1><p class="s ln">Trade Days all day. Count down to 2027 at night.</p>`},
 {d:5.8,step:0.6,html:`<h2 class="ln">Your Trade Days base camp</h2><div class="rows bare">
   <div class="r ln"><span>Canton grounds</span><b><span class="red">15</span> minutes away</b></div>
   <div class="r ln"><span>Truck and trailer parking</span><b>Free</b></div>
   <div class="r ln"><span>Hot breakfast</span><b>6 AM to 9 AM</b></div>
   <div class="r ln"><span>Microwave and fridge</span><b>Every room</b></div>
   <div class="r ln"><span>Front desk</span><b>Open 24 hours</b></div></div>`},
 {d:3.8,style:'justify-content:flex-start;padding-top:230px',html:`${P('king',860)}<h2 class="ln" style="margin-top:70px">Rooms near the grounds sell out fast.</h2><p class="s ln">New Year's plus Trade Days is the busiest weekend in town.</p>`},
 CLOSER('Book your New Year\'s weekend now.','Book direct and save 10%.','building')]},
/* 3 */ randomday:{theme:'white',scenes:[
 {d:3.4,lead:0,step:0,html:`<div class="small ln">2026 at Merica Inn & Suites</div><h1 class="ln">A random day in…</h1><p class="s ln">2026, one guest at a time</p>`},
 {d:2.8,style:'justify-content:flex-start;padding-top:200px',html:`${P('building',1000,'center 55%')}<h2 class="ln" style="margin-top:70px">A random day in January</h2><p class="s ln">Road trippers off I-20, checking in after dark.</p>`},
 {d:2.8,style:'justify-content:flex-start;padding-top:200px',html:`${P('breakfast',1000)}<h2 class="ln" style="margin-top:70px">A random day in April</h2><p class="s ln">A work crew fueling up at 6 AM before the job site.</p>`},
 {d:2.8,style:'justify-content:flex-start;padding-top:200px',html:`${P('king',1000)}<h2 class="ln" style="margin-top:70px">A random day in July</h2><p class="s ln">Lake Tawakoni anglers and young fishing champs, sleeping in.</p>`},
 {d:2.8,style:'justify-content:flex-start;padding-top:200px',html:`${P('room',1000)}<h2 class="ln" style="margin-top:70px">A random day in September</h2><p class="s ln">A business trip: fast Wi-Fi and a real desk.</p>`},
 {d:2.8,style:'justify-content:flex-start;padding-top:200px',html:`${P('lobby',1000,'center 60%')}<h2 class="ln" style="margin-top:70px">A random day in December</h2><p class="s ln">Family in town for the holidays, and Trade Days vendors back from Canton.</p>`},
 {d:3.2,html:`<h1 class="ln">A random day in 2027…</h1><h1 class="ln" style="margin-top:30px">could be yours.</h1>`},
 CLOSER('Make 2027 your year to visit.','Book direct and save 10%.','building')]},
/* 4 */ dontshow:{theme:'white',scenes:[
 {d:3.4,lead:0,step:0,html:`<h1 class="ln">Don't show this to your in-laws.</h1><p class="s ln">Seriously. Scroll past.</p>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:200px',html:`${P('king',1000)}<h2 class="ln" style="margin-top:70px">Because once they see their own king bed…</h2>`},
 {d:3.4,style:'justify-content:flex-start;padding-top:200px',html:`${P('breakfast',1000)}<h2 class="ln" style="margin-top:70px">…and free hot breakfast at 6 AM…</h2>`},
 {d:3.4,html:`<h1 class="ln">they'll never sleep on your air mattress again.</h1>`},
 {d:4.6,step:0.6,html:`<h2 class="ln">Hosting the family?</h2><div class="rows">
   <div class="r ln"><span>Their own room</span><b>Their own TV too</b></div>
   <div class="r ln"><span>Their own fridge</span><b>Microwave too</b></div>
   <div class="r ln"><span>Your house back</span><b>Priceless</b></div></div>`},
 CLOSER('Book the in-laws a room.','Book direct and save 10%.','building')]},
/* 5 */ fullprice:{theme:'white',scenes:[
 {d:3.6,lead:0,step:0,style:'justify-content:flex-start;padding-top:170px',html:`${P('building',820,'center 55%')}<div class="small ln" style="margin-top:60px">Work crews and contractors</div><h1 class="ln">POV: your crew just landed a job near Wills Point.</h1>`},
 {d:3.6,step:0.7,html:`<h2 class="ln">Your crew needs</h2><div class="rows">
   <div class="r ln"><span>1</span><b>Breakfast before the shift</b></div>
   <div class="r ln"><span>2</span><b>Room for the work trucks</b></div>
   <div class="r ln"><span>3</span><b>A quiet bed by 9 PM</b></div></div><p class="s ln">We've got all three.</p>`},
 {d:5.6,step:0.6,html:`<h2 class="ln">Built for crews</h2><div class="rows">
   <div class="r ln"><span>Hot breakfast</span><b>From 6 AM</b></div>
   <div class="r ln"><span>Truck and trailer parking</span><b>Free</b></div>
   <div class="r ln"><span>Microwave and fridge</span><b>Every room</b></div>
   <div class="r ln"><span>Wi-Fi</span><b>Fast and free</b></div>
   <div class="r ln"><span>Front desk</span><b>Open 24 hours</b></div></div>`},
 {d:4.0,html:`<div class="small ln">On a long job?</div><h1 class="ln">Stay <span class="red">30</span> nights or more and Texas hotel tax doesn't apply.</h1>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:200px',html:`${P('king',1000)}<h2 class="ln" style="margin-top:70px">Why pay full price?</h2><p class="s ln">Book the whole crew direct and save 10%.</p>`},
 CLOSER('Book your crew today.','Call the front desk for crew and long stays.','building')]},
/* 6 */ elf:{theme:'white',scenes:[
 {d:3.4,lead:0,step:0,html:`<div class="small ln">Merica Inn & Suites, Wills Point</div><h1 class="ln">Our lobby elf can't sit still.</h1><p class="s ln">Every day it lands somewhere new.</p><div style="position:relative;height:320px">${ELF(380,40,-8)}</div>`},
 {d:3.2,style:'justify-content:flex-start;padding-top:200px',html:`<div style="position:relative">${P('breakfast',1000)}${ELF(640,720,10)}</div><h2 class="ln" style="margin-top:70px">Day 1: breakfast duty</h2><p class="s ln">6 AM to 9 AM, no excuses.</p>`},
 {d:3.2,style:'justify-content:flex-start;padding-top:200px',html:`<div style="position:relative">${P('king',1000)}${ELF(420,430,-14)}</div><h2 class="ln" style="margin-top:70px">Day 2: testing the king bed</h2><p class="s ln">Results: very comfy.</p>`},
 {d:3.2,style:'justify-content:flex-start;padding-top:200px',html:`<div style="position:relative">${P('room',1000)}${ELF(120,520,6)}</div><h2 class="ln" style="margin-top:70px">Day 3: working from the desk</h2><p class="s ln">Fast Wi-Fi, zero productivity.</p>`},
 {d:3.2,style:'justify-content:flex-start;padding-top:200px',html:`<div style="position:relative">${P('lobby',1000,'center 60%')}${ELF(560,600,-4)}</div><h2 class="ln" style="margin-top:70px">Day 4: guarding the lobby</h2><p class="s ln">Front desk is open 24 hours anyway.</p>`},
 {d:3.0,html:`<h1 class="ln">Where will it land next?</h1><p class="s ln">Come stay and find out.</p>`},
 CLOSER('Bring the family. The elf is already here.','Book direct and save 10%.','building')]},
/* 7 */ checkout:{theme:'desert',fx:'desert',flares:[[11.9,1060]],scenes:[
 {d:3.8,lead:0,step:0,html:`<div class="small ln">This December</div><h1 class="ln">an epic desert saga comes to an end.</h1>`},
 {d:3.4,step:0.8,html:`<h2 class="ln">Endless sand.</h2><h2 class="ln" style="margin-top:30px">Empires at war.</h2><h2 class="ln" style="margin-top:30px">Three hours<br>in a theater seat.</h2>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:230px',html:`${P('building',900,'center 55%')}<h2 class="ln" style="margin-top:70px">But every hero needs a place to rest.</h2>`},
 {d:4.0,html:`<div class="ctr"><div class="small ln">Part three:</div><div class="big ln"><span class="steel">The<br>Checkout.</span></div><p class="s ln" style="margin-top:60px">Now showing in Wills Point, Texas.</p></div>`},
 {d:5.0,step:0.6,html:`<h2 class="ln">Your fortress awaits</h2><div class="rows bare">
   <div class="r ln"><span>The feast</span><b>Free hot breakfast</b></div>
   <div class="r ln"><span>The war room</span><b>Fast free Wi-Fi</b></div>
   <div class="r ln"><span>The caravan</span><b>Free truck and<br>trailer parking</b></div>
   <div class="r ln"><span>The throne</span><b>A king bed</b></div></div>`},
 CLOSER('See the epic. Sleep like an emperor.','Book direct and save 10%.','building')]},
/* 8 */ january:{theme:'white',scenes:[
 {d:3.8,lead:0,step:0,style:'justify-content:flex-start;padding-top:170px',html:`${P('building',820,'center 55%')}<div class="small ln" style="margin-top:60px">Minutes from Lake Tawakoni</div><h1 class="ln">January is fishing season.</h1><p class="s ln">Cold mornings, quiet water, and the crowds are gone.</p>`},
 {d:3.6,html:`<h2 class="ln">Fishing tournaments, kids' fishing events and race weekends.</h2><p class="s ln">Winter crappie and striper are on the move. Launch early, come back to a warm room.</p>`},
 {d:5.0,step:0.6,html:`<h2 class="ln">Plan a long weekend</h2><div class="rows">
   <div class="r ln"><span>MLK weekend</span><b><span class="red">January 16</span> to <span class="red">18</span></b></div>
   <div class="r ln"><span>Truck and boat trailer parking</span><b>Free</b></div>
   <div class="r ln"><span>Hot breakfast</span><b>From 6 AM</b></div>
   <div class="r ln"><span>Mini-fridge and microwave</span><b>Every room</b></div></div>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:200px',html:`${P('king',1000)}<h2 class="ln" style="margin-top:70px">Fish all day.</h2><p class="s ln">Sleep warm all night.</p>`},
 CLOSER('Your January lake weekend starts here.','Book direct and save 10%.','building')]},
/* 9 */ roomkey:{theme:'xmas',fx:'snow',flares:[[27.25,1000]],cover:28.6,scenes:[
 {d:3.6,lead:0,step:0,html:`<div class="small ln">Three days before Christmas Eve…</div><h1 class="ln">Santa walks into a hotel in Wills Point.</h1>${HAT}`},
 {d:3.0,html:`<div class="who ln">Santa</div><h1 class="ln">"I need a room. I've been flying all night."</h1>`},
 {d:2.6,html:`<div class="who ln">Front desk</div><h1 class="ln">"Okay. Let's talk terms."</h1>`},
 {d:3.6,step:1.3,html:`<div class="who ln">Santa</div><h1 class="ln">"I can pay you in candy canes."</h1><div class="who ln" style="margin-top:80px" data-t="1.5">Front desk</div><h1 class="ln" data-t="1.7">"…We take cards."</h1>`},
 {d:3.0,step:1.0,html:`<div class="who ln">Front desk</div><h1 class="ln">"And I want two things."</h1><div class="ctr"><div class="big ln" style="margin-top:70px" data-t="1.5"><span class="steel">Two?!</span></div></div>`},
 {d:4.0,step:0.7,style:'justify-content:flex-start;padding-top:200px',html:`${P('building',820,'center 55%')}<div class="who ln" style="margin-top:60px">Front desk</div><h2 class="ln">"Hot breakfast at 6 AM. And parking for the sleigh."</h2><p class="s ln" data-t="2.2"><b class="gold">Santa:</b> "Those are already free."</p>`},
 {d:3.4,step:1.2,html:`<div class="who ln">Front desk</div><h1 class="ln">"Book direct. Save 10%."</h1><div class="who ln" style="margin-top:80px" data-t="1.4">Santa</div><h1 class="ln" data-t="1.6">"Welcome to the nice list."</h1>`},
 {d:3.6,style:'justify-content:flex-start;padding-top:230px',html:`${P('breakfast',900)}<div class="who ln" style="margin-top:70px">Santa</div><h2 class="ln">"But first… I need to eat."</h2><p class="s ln">Free hot breakfast, every morning from 6 AM.</p>`},
 {d:4.0,lead:0.15,step:0.5,html:`<div class="ctr"><div class="small ln">This Christmas</div><div class="big ln"><span class="steel">The Man<br>with the<br>Room Key</span></div><p class="s ln" style="margin-top:60px">Now checking in. Wills Point, Texas.</p></div>`},
 {d:5.0,step:0.55,html:`<h2 class="ln">Santa's checklist</h2><div class="rows bare">
   <div class="r ln"><span>The sleigh</span><b>Free truck and<br>trailer parking</b></div>
   <div class="r ln"><span>The cookies</span><b>Free hot breakfast</b></div>
   <div class="r ln"><span>The workshop</span><b>Fast free Wi-Fi</b></div>
   <div class="r ln"><span>The nap</span><b>A king bed</b></div></div>`},
 CLOSER('Even Santa books direct.','Book direct and save 10%.','building')]},
};