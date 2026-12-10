"""Exercise the built UI against a local mock-mode FastAPI instance."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:8000"
OUT = Path("browser-artifacts")
OUT.mkdir(exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height, label in [(1440, 900, "desktop"), (390, 844, "mobile")]:
        page = browser.new_page(viewport={"width": width, "height": height})
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        for path, name in [("/", "review"), ("/queue", "queue"), ("/how", "how")]:
            response = page.goto(BASE + path, wait_until="domcontentloaded")
            assert response and response.ok, path
            expect(page.locator("main h1").first).to_be_visible()
            expect(page.locator("footer")).to_contain_text("Brajesh Kumar")
            assert "CodeVerity AI" in page.title()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (label, path)
            page.screenshot(path=str(OUT / f"{label}-{name}.png"), full_page=True)
        assert not errors, errors
        if label == "mobile":
            page.get_by_role("button", name="Open menu").click()
            expect(page.get_by_role("navigation", name="Mobile")).to_be_visible()
            page.get_by_role("navigation", name="Mobile").get_by_role("link", name="Review", exact=True).click()
            expect(page).to_have_url(BASE + "/")
        page.close()
    browser.close()
print("CodeVerity AI desktop and mobile smoke checks passed")
