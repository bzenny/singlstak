"""Independent browser acceptance. Run from repo root: PYTHONPATH=. python verification/browser_zero.py chromium (or firefox).
Requires Playwright and its browser installed by an authorized reviewer. No policy bypass flags.
"""
import json, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

def main():
    engine=sys.argv[1] if len(sys.argv)>1 else "chromium"
    assert engine in ("chromium","firefox")
    root=Path.cwd()
    with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
        b=getattr(p,engine).launch()
        ctx=b.new_context(offline=True,accept_downloads=True)
        page=ctx.new_page()
        errors=[]; network=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda r:network.append(r.url) if r.url.startswith(("http:","https:")) else None)
        page.goto((root/"studio-zero.html").as_uri())
        page.fill("#brief","Synthetic task tracker")
        page.click("#handoff");expect(page.locator("#out")).to_contain_text("Synthetic task tracker")
        page.fill("#intent",(root/"examples/intent.json").read_text())
        page.click("#compile");expect(page.locator("#out")).to_contain_text("E-R1")
        page.click('[data-tab="bridge"]');page.select_option("#provider","codex")
        page.click("#dispatch");expect(page.locator("#out")).to_contain_text("awaiting-host-verification")
        task=json.loads(page.locator("#out").inner_text())
        with page.expect_download() as dl:page.click("#download")
        dl.value.save_as(str(Path(d)/"contract.json"))
        page.fill("#result",json.dumps({"task_id":"wrong","status":"partial"}));page.click("#receive");expect(page.locator("#status")).to_contain_text("Task mismatch")
        page.click('[data-tab="exchange"]');page.fill("#publisher","test");page.fill("#title","Synthetic");page.fill("#description","Test")
        page.click("#export-pack");expect(page.locator("#status")).to_contain_text("Confirm rights")
        page.check("#license-consent")
        with page.expect_download() as dl:page.click("#export-pack")
        z=Path(d)/"test.stak.zip";dl.value.save_as(str(z))
        page.locator("#archive").set_input_files(str(z));page.click("#inspect-pack");expect(page.locator("#out")).to_contain_text("task-tracker")
        page.locator("#archive").set_input_files(str(root/"exchange/packages/task-tracker-0.1.0.stak.zip"))
        idx=json.loads((root/"registry.json").read_text());page.fill("#expected",idx["entries"][0]["sha256"]);page.click("#inspect-pack");expect(page.locator("#out")).to_contain_text(idx["entries"][0]["sha256"])
        page.locator("#indexes").set_input_files(str(root/"registry.json"));page.click("#import");expect(page.locator("#catalog")).to_contain_text("Task Tracker")
        page.fill("#search","not-a-match");expect(page.locator("#catalog")).to_be_empty()
        page.fill("#search","")
        page.click('[data-tab="evolve"]');page.fill("#genome",(root/"genome/example.json").read_text())
        page.click("#validate");expect(page.locator("#out")).to_contain_text('"valid": true')
        page.fill("#change","Change colors only");page.click("#reorient");expect(page.locator("#out")).to_contain_text("Change colors only")
        page.click("#save-workspace")
        expect(page.locator("#status")).to_contain_text("Workspace saved")
        page.reload();page.click("#load-workspace");expect(page.locator("#status")).to_contain_text("Workspace restored")
        page.click('[data-tab="create"]');expect(page.locator("#brief")).to_have_value("Synthetic task tracker")
        with page.expect_download() as dl:page.click("#export-workspace")
        w=Path(d)/"workspace.json";dl.value.save_as(str(w));page.fill("#brief","changed")
        page.locator("#workspace-file").set_input_files(str(w));page.click("#import-workspace");expect(page.locator("#brief")).to_have_value("Synthetic task tracker")
        assert not errors,errors
        assert not network,network
        print("PASS",engine,b.version,"offline workflow; task",task["task_id"])
        ctx.close();b.close()
if __name__=="__main__":main()
