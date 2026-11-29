"""Browser regression checks for an isolated, key-free FinMate demo."""
import os
from pathlib import Path

import requests
from playwright.sync_api import expect, sync_playwright


def check_key_free_backend(origin):
    health = requests.get(origin + "/api/health", timeout=10).json()
    assert health["storage"] == "mongodb" and not health["gemini_configured"]


def verify_journey(base):
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--disable-gpu"])
        page=b.new_page(viewport={"width":1440,"height":1000})
        errors=[]
        page.on("pageerror",lambda exc:errors.append(str(exc)))
        page.goto(base+"/apply")
        for ix,decision in enumerate(["approved","declined"]):
            if ix: page.locator("label.profile",has_text="Tara").click()
            page.get_by_role("button",name="Continue with profile").click()
            page.get_by_label("Loan amount").fill("100000")
            page.get_by_label("Repayment term").fill("12")
            page.get_by_role("button",name="Confirm terms").click()
            expect(page.get_by_role("button",name="Verify documents")).to_be_disabled()
            page.get_by_role("checkbox").check()
            page.get_by_role("button",name="Verify documents").click()
            page.reload()
            page.get_by_role("button",name="Request decision").click()
            expect(page.get_by_role("heading",name="Demo application "+decision)).to_be_visible()
            if ix==0:
                with page.expect_download() as download:
                    page.get_by_role("link",name="Download demo sanction letter").click()
                assert Path(download.value.path()).read_bytes().startswith(b"%PDF-")
                page.get_by_role("link",name="Open assistant").click()
                page.get_by_role("textbox",name="Message").fill("What is my EMI?")
                page.get_by_role("button",name="Send message").click()
                expect(page.get_by_text("Local assistant",exact=False)).to_be_visible()
                expect(page.get_by_text("Your simulated monthly EMI",exact=False)).to_be_visible()
                page.get_by_role("button",name="Reset").click()
                expect(page.locator(".msg.user")).to_have_count(0)
                page.goto(base+"/apply")
                page.get_by_role("button",name="Start another application").click()
            else:
                expect(page.get_by_role("link",name="Download demo sanction letter")).to_have_count(0)
        assert not errors,errors
        print("Desktop approval, refresh/resume, PDF download, contextual chat, reset, decline: passed")
        b.close()

def verify_dashboard(base):
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--disable-gpu"])
        page=b.new_page(viewport={"width":1440,"height":1000})
        page.goto(base+"/dashboard")
        page.get_by_role("heading",name="Application funnel").wait_for()
        for days in [7,90,30]:
            with page.expect_response(lambda r:f"analytics?days={days}" in r.url) as data:
                page.get_by_label("Reporting window").select_option(str(days))
            report=data.value.json()
            assert report["days"]==days
            expect(page.locator(".fm-stat strong").first).to_have_text(f"{report['applications']:,}")
            expect(page.locator(".fm-chart > div")).to_have_count(days)
        page.get_by_text("View daily counts").click()
        assert page.locator("table tbody tr").count()==30
        page.get_by_text("View daily counts").click()
        with page.expect_response(lambda r:r.url.endswith("/api/insights")) as response:
            page.get_by_role("button",name="Generate insights").click()
        brief=response.value.json()
        assert brief["mode"]=="local" and brief["insights"]
        expect(page.get_by_text(brief["insights"][0],exact=True)).to_be_visible()
        print("Dashboard 7/90/30-day filters, funnel, trend, daily counts, and grounded briefing passed")
        b.close()


def verify_mobile(base):
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--disable-gpu"])
        page=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
        page.goto(base)
        page.get_by_role("slider").focus()
        page.get_by_role("slider").press("Home")
        page.get_by_role("button",name="12 mo").click()
        monthly=round(10000*(.1099/12)/(1-(1+.1099/12)**-12))
        expect(page.locator(".estimate-result strong")).to_contain_text(str(monthly))
        for link,path in [("Analytics","dashboard"),("Application","apply"),("Assistant","chat")]:
            page.get_by_role("navigation").get_by_role("link",name=link).click()
            expect(page).to_have_url(base+"/"+path)
        print("Mobile navigation and keyboard-operated calculator reconcile to independent EMI calculation.")
        b.close()


if __name__ == "__main__":
    origin = os.environ["FINMATE_TEST_WEB"].rstrip("/")
    check_key_free_backend(origin)
    verify_journey(origin)
    verify_dashboard(origin)
    verify_mobile(origin)
