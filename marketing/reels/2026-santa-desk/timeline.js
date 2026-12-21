const TL={
"intro":[0,3.8],
"lines":[
 {"who":"santa","t":"I need a room. I've been flying all night.","a":3.8,"d":2.9,"shot":"santa"},
 {"who":"clerk","t":"Okay. Let's talk terms.","a":6.7,"d":2.2,"shot":"clerk","act":"steeple"},
 {"who":"santa","t":"I can pay you in candy canes.","a":8.9,"d":2.6,"shot":"wide","act":"cane"},
 {"who":"clerk","t":"…We take cards.","a":11.5,"d":2.0,"shot":"clerk","act":"card"},
 {"who":"clerk","t":"And I want two things.","a":13.5,"d":2.1,"shot":"clerk","act":"two"},
 {"who":"santa","t":"TWO?!","a":15.6,"d":1.5,"shot":"two","act":"shock"},
 {"who":"clerk","t":"Hot breakfast at 6 AM. And parking for the sleigh.","a":17.1,"d":3.5,"shot":"pan"},
 {"who":"santa","t":"Those are already free.","a":20.6,"d":2.2,"shot":"santa","act":"shrug"},
 {"who":"clerk","t":"Book direct and you save 10%.","a":22.8,"d":2.4,"shot":"clerk","act":"point"},
 {"who":"santa","t":"Welcome to the nice list.","a":25.2,"d":2.5,"shot":"wide","act":"thumbs"},
 {"who":"santa","t":"But first… I need to eat.","a":27.7,"d":2.6,"shot":"santa","act":"belly"},
 {"who":"clerk","t":"Here's your key, Mr. Claus.","a":30.3,"d":2.5,"shot":"wide","act":"key"}
],
"title":[32.8,4.2],"list":[37.0,4.6],"closer":[41.6,6.2],"dur":48.2
};
function speakWin(L){const n=L.t.length;return [L.a+0.15, L.a+0.15+Math.min(L.d-0.4, 0.062*n+0.2)];}
if(typeof module!=='undefined')module.exports={TL,speakWin};
