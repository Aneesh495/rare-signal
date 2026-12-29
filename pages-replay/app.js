"use strict";
const $ = id => document.getElementById(id);
const percent = n => (n * 100).toFixed(1) + "%";
const create = (tag, value, cls) => {const e=document.createElement(tag); if(value!=null)e.textContent=value;if(cls)e.className=cls;return e;};
let data;
function rank(mode) {
  const results=data.rankings[mode];
  $("top").setAttribute("aria-pressed",String(mode==="top_tier"));
  $("expected").setAttribute("aria-pressed",String(mode==="expected_points"));
  $("rec").textContent="Native model: "+results.model+" · Recommendation: "+(results.recommendation??"not present in this allowlisted subset")+(results.unknown_prediction?" · unknown prediction":"");
  $("ranking").replaceChildren();
  for(const row of results.rows){
    const card=create("article",null,"candidate"); card.dataset.rank=String(row.rank);
    const summary=create("div");summary.append(create("h3","#"+row.rank+" "+row.name),create("p","Accept "+percent(row.p_accepted)+" · Top if accepted "+percent(row.p_top)),create("small","Expected points: "+row.expected_points.toFixed(3)));
    const bars=create("div",null,"bars");bars.setAttribute("aria-label","Conditional tier distribution");
    row.tiers.forEach((p,i)=>{const cell=create("div",null,"tier");const block=create("span",null,"bar");block.style.height=Math.max(1,p*54)+"px";cell.append(create("span",percent(p)),block,create("span","T"+(i+1)));bars.append(cell);});
    card.append(summary,bars);$("ranking").append(card);
  }
}
function stage(reveal){
  $("seal").setAttribute("aria-pressed",String(!reveal));$("reveal").setAttribute("aria-pressed",String(reveal));
  const r=data.round;const box=$("stage");box.replaceChildren();
  box.append(create("h3",reveal?"Captured result & review":"Recorded sealed decision"),create("p","Decision: "+r.decision),create("p","Commitment: "+r.commitment));
  if(reveal)box.append(create("p","Reveal: "+r.reveal),create("p","Submitted "+r.submitted+" in "+r.elapsed_seconds+" seconds."),create("p","Recorded reviewer adjustment: tier "+r.before_tier+" to "+r.after_tier+"; final "+r.after_points+" points / "+r.after_depth_metres+" metres."),create("p","Adjudication: "+r.adjudication));
  else box.append(create("p","No grade was returned by the native pre-reveal call."));
}
async function start(){
  try{
    const response=await fetch("./capture.json");if(!response.ok)throw Error("Capture failed");
    data=await response.json();$("prompt").textContent=data.prompt;$("digest").textContent=data.native_output_sha256;$("commit").textContent=data.source_commit;
    $("top").onclick=()=>rank("top_tier");$("expected").onclick=()=>rank("expected_points");$("seal").onclick=()=>stage(false);$("reveal").onclick=()=>stage(true);
    rank("top_tier");stage(false);
  }catch(e){$("error").hidden=false;$("error").textContent="The native replay could not load. No fallback data is displayed.";for(const id of ["top","expected","seal","reveal"]){$(id).disabled=true;}}
}
start();