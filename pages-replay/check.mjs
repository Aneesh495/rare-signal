import { chromium } from "playwright";
import { readFile } from "node:fs/promises";
import assert from "node:assert/strict";
const path=process.argv[2], url=process.argv[3];
const expected=JSON.parse(await readFile(path,"utf8"));
const browser=await chromium.launch({headless:true});
try{
  for(const width of [1280,375]){
    const page=await browser.newPage({viewport:{width,height:800}});
    const errors=[];page.on("pageerror",e=>errors.push(String(e)));
    await page.goto(url);await page.locator("#prompt").waitFor();
    await page.waitForFunction(p=>document.querySelector("#prompt").textContent===p,expected.prompt);
    for(const [id,mode] of [["top","top_tier"],["expected","expected_points"]]){
      await page.locator("#"+id).click(); const rows=await page.locator(".candidate").allTextContents();
      assert.equal(rows.length,expected.rankings[mode].rows.length);
      for(let i=0;i<rows.length;i++){const e=expected.rankings[mode].rows[i];assert.ok(rows[i].includes("#"+e.rank+" "+e.name));assert.ok(rows[i].includes(e.expected_points.toFixed(3)));}
    }
    assert.ok((await page.locator("#stage").innerText()).includes("No grade"));
    await page.locator("#reveal").click();const stage=await page.locator("#stage").innerText();
    assert.ok(stage.includes(expected.round.submitted));assert.ok(stage.includes("tier "+expected.round.before_tier+" to "+expected.round.after_tier));
    await page.locator("#seal").click();assert.ok((await page.locator("#stage").innerText()).includes("No grade"));
    assert.equal(await page.locator("#digest").textContent(),expected.native_output_sha256);
    assert.equal(await page.locator("#commit").textContent(),expected.source_commit);
    const actual=await page.request.get(new URL("./capture.json",url).href);assert.equal(await actual.text(),await readFile(path,"utf8"));
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    assert.deepEqual(errors,[]);await page.close();
  }
  console.log("Native rank ordering, numerical receipt, sealed and adjudicated stages, exact public JSON and mobile verified.");
}finally{await browser.close();}