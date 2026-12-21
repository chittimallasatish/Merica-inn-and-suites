const TL={
"intro":[0,3.8],
"lines":[
 {"who":"santa","t":"I need a room. I've been flying all night.","a":3.8,"d":2.8,"shot":"santa","act":"tired"},
 {"who":"clerk","t":"Welcome to Merica Inn! Do you have a reservation?","a":6.6,"d":3.0,"shot":"clerk","act":"welcome"},
 {"who":"santa","t":"I have a list. I checked it twice.","a":9.6,"d":3.0,"shot":"wide","act":"scroll"},
 {"who":"clerk","t":"…That's not a reservation.","a":12.6,"d":2.2,"shot":"clerk","act":"deadpan"},
 {"who":"santa","t":"Can I pay in candy canes?","a":14.8,"d":2.4,"shot":"santa","act":"cane"},
 {"who":"clerk","t":"We take cards. Book direct and you save 10%.","a":17.2,"d":3.0,"shot":"clerk","act":"card"},
 {"who":"santa","t":"Do you have parking for my sleigh?","a":20.2,"d":2.6,"shot":"santa","act":"thumbBack"},
 {"who":"clerk","t":"Free truck and trailer parking. Sleighs too.","a":22.8,"d":3.2,"shot":"pan"},
 {"who":"santa","t":"And cookies?","a":26.0,"d":1.8,"shot":"santa","act":"hopeful"},
 {"who":"clerk","t":"Even better. Free hot breakfast from 6 AM.","a":27.8,"d":2.8,"shot":"clerk","act":"welcome"},
 {"who":"santa","t":"You're on the nice list.","a":30.6,"d":2.3,"shot":"wide","act":"thumbs"},
 {"who":"clerk","t":"Here's your key, Mr. Claus.","a":32.9,"d":2.4,"shot":"wide","act":"key"}
],
"title":[35.3,4.2],"list":[39.5,4.6],"closer":[44.1,6.2],"dur":50.7
};
function speakWin(L){const n=L.t.length;return [L.a+0.15, L.a+0.15+Math.min(L.d-0.4, 0.058*n+0.2)];}
if(typeof module!=='undefined')module.exports={TL,speakWin};
