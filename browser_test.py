"""Build deterministic real MP4s, exercise the offline UI, verify exported artifacts."""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent

def encode(path, *args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-nostdin", *args,
                    "-an", "-pix_fmt", "yuv420p", "-c:v", "libx264",
                    "-preset", "fast", "-g", "24", str(path)], check=True)

def exercise(browser, d):
    original, revised = d / "original.mp4", d / "revised.mp4"
    encode(original, "-f", "lavfi", "-i", "testsrc2=duration=10:size=480x270:rate=24")
    encode(revised, "-ss", "2", "-i", str(original))
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors, network = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: network.append(r.url) if r.url.startswith("http") else None)
    page.set_default_timeout(10000)
    def wait_until(expression):
        for _ in range(100):
            if page.evaluate(expression):
                return
            page.wait_for_timeout(50)
        raise AssertionError(expression)

    page.set_content((ROOT / "index.html").read_text())
    def el(name):
        return page.locator("#ct" + name)
    def download(name):
        with page.expect_download() as event:
            el(name).click()
        out = d / event.value.suggested_filename
        event.value.save_as(out)
        return out
    expect(el("review")).to_be_visible()
    expect(el("time1")).to_have_text("00:02")
    print("Sample loaded. Browser", browser.version)
    el("new").click()
    el("go").click()
    expect(el("err")).to_contain_text("Choose")
    el("file0").set_input_files(original)
    el("file1").set_input_files(revised)
    el("notes").fill("00:12 Out of bounds")
    el("go").click()
    expect(el("err")).to_contain_text("outside")
    el("import").set_input_files({"name":"notes.csv","mimeType":"text/csv",
        "buffer":b'Timecode,Comment\n00:03,"Text, <script>bad()</script>"\n00:06,Midpoint\n00:08.5,Closing\n'})
    expect(el("notes")).to_have_value('Timecode,Comment\n00:03,"Text, <script>bad()</script>"\n00:06,Midpoint\n00:08.5,Closing\n')
    el("go").click()
    expect(el("review")).to_be_visible(timeout=35000)
    expect(page.locator("video")).to_have_count(2)
    print(el("list").inner_text())
    for i, target in enumerate([1,4,6.5]):
        if i:
            el("next").click()
        expect(el("time1")).to_have_text("00:0"+str(target))
        wait_until("Array.from(document.querySelectorAll('video')).every(v => v.readyState>=2 && !v.seeking)")
        assert abs(page.locator("video").nth(1).evaluate("v=>v.currentTime")-target)<0.08
    page.locator("video").nth(1).evaluate("v=>v.play()")
    wait_until("document.querySelectorAll('video')[1].currentTime>6.6")
    page.locator("video").nth(1).evaluate("v=>v.pause()")
    el("clear").click()
    expect(el("score")).to_contain_text("No frame")
    el("seek1").evaluate("e=>{e.value=5.25;e.dispatchEvent(new Event('input'))}")
    wait_until("!document.querySelectorAll('video')[1].seeking")
    el("pin").click()
    expect(el("score")).to_contain_text("Manual match")
    el("state").select_option("Addressed")
    el("reply").fill('=unsafe()')
    rows = list(csv.DictReader(download("csv").read_text(encoding="utf-8-sig").splitlines()))
    assert rows[2]["Revised"]=="00:05.25" and rows[2]["Response"]=="'=unsafe()" and rows[2]["Review"]=="Addressed"
    report = download("export")
    assert "<script>" not in report.read_text()
    preview=browser.new_page()
    preview.set_content(report.read_text())
    expect(preview.locator("img")).to_have_count(6)
    assert preview.locator("img").evaluate_all("imgs=>imgs.every(i=>i.naturalWidth>0)")
    preview.close()
    saved = download("save")
    assert "unsafe()" not in saved.read_text()
    with ZipFile(download("zip")) as z:
        assert z.testzip() is None
        assert z.read("index.html")==saved.read_bytes()
        z.extractall(d / "project")
        subprocess.run(["node", "test.cjs"], cwd=d/"project",check=True,stdout=subprocess.DEVNULL)
    for width in (375, 768, 1280):
        page.set_viewport_size({"width":width,"height":870})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), width
    el("new").click()
    el("go").click()
    el("stop").click()
    expect(el("setup")).to_be_visible()
    el("back").click()
    expect(el("summary")).to_contain_text("1 / 3")
    page.set_content(saved.read_text())
    expect(el("review")).to_be_visible()
    assert not errors,errors
    assert not network,network
    print("Passed MP4 playback, matching, manual review, CSV, HTML, ZIP, layout, cancellation and offline reload")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"))
        try:
            exercise(browser,Path(d))
        finally:
            browser.close()
