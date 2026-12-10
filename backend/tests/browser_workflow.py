from pathlib import Path
from datetime import date, timedelta
from os import environ
from uuid import uuid4

from playwright.sync_api import Page, expect, sync_playwright

from app.database import SessionLocal
from app.models import User


BASE_URL = environ.get("LOADORA_BROWSER_URL", "http://127.0.0.1:8000")
PASSWORD = "browser-workflow-test-password"
LEAFLET = Path(__file__).resolve().parents[1] / "browser-assets/package/dist"


def open_workspace(page: Page, errors: list[str]) -> None:
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://**/*", lambda route: route.abort())
    for asset in ("leaflet.js", "leaflet.css"):
        page.route(
            f"https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/{asset}",
            lambda route: route.fulfill(
                path=LEAFLET / route.request.url.rsplit("/", 1)[-1],
                headers={"Access-Control-Allow-Origin": "*"},
            ),
        )
    page.goto(f"{BASE_URL}/app/", wait_until="domcontentloaded")
    expect(page.locator("#accountButton")).to_be_visible()


def register(page: Page, username: str, company_name: str | None = None) -> None:
    page.locator("#accountButton").click()
    page.locator("#accountMode").click()
    page.locator("#accountEmail").fill(f"{username}@example.org")
    page.locator("#accountPassword").fill(PASSWORD)
    page.locator("#accountUsername").fill(username)
    if company_name:
        page.locator("#accountRole").select_option("company")
        expect(page.locator("#accountCompanyName")).to_be_visible()
        page.locator("#accountCompanyName").fill(company_name)
    page.locator("#accountSubmit").click()
    expect(page.locator("#accountDialog")).not_to_be_visible()
    expect(page.locator("#accountButton")).to_have_text("Çıkış yap")


def open_load(page: Page, weight: str) -> None:
    page.locator('nav [data-view="loads"]').click()
    row = page.locator("#loadsTableBody tr").filter(has_text=weight)
    expect(row).to_have_count(1)
    row.click()
    expect(page.locator("#modalOverlay")).to_have_class("modal-overlay active")


def publish_sample_load(page, *, origin, destination, cargo, vehicle, weight, price, loading, delivery, note):
    page.locator('nav [data-view="addload"]').click()
    page.locator("#loadFrom").select_option(origin)
    page.locator("#loadTo").select_option(destination)
    page.locator("#loadType").select_option(cargo)
    page.locator("#loadVehicle").select_option(vehicle)
    page.locator("#loadWeight").fill(str(weight))
    page.locator("#loadPrice").fill(str(price))
    page.locator("#loadDate").fill(loading.isoformat())
    page.locator("#loadDeliveryDate").fill(delivery.isoformat())
    page.locator("#loadDescription").fill(f"TEST VERİSİ — {note}")
    page.locator('#addLoadForm [type="submit"]').click()
    expect(page.locator("#loadsTableBody")).to_contain_text(f"{weight} ton")


def main() -> None:
    suffix = uuid4().hex[:12]
    owner_name = f"sahip-{suffix}"
    carrier_name = f"tasiyici-{suffix}"
    errors: list[str] = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        owner = browser.new_page()
        carrier = browser.new_page()
        try:
            open_workspace(owner, errors)
            register(owner, owner_name, "Tarayıcı Test Nakliyat")
            owner.locator('nav [data-view="addload"]').click()
            owner.locator("#loadFrom").select_option("Ankara")
            owner.locator("#loadTo").select_option("İstanbul")
            owner.locator("#loadFromDistrict").select_option("Çankaya")
            owner.locator("#loadToDistrict").select_option("Kadıköy")
            owner.locator("#loadType").select_option("Gıda")
            owner.locator("#loadVehicle").select_option("Kamyon")
            owner.locator("#loadWeight").fill("16.73")
            loading_day = date.today() + timedelta(days=7)
            owner.locator("#loadDate").fill(loading_day.isoformat())
            owner.locator("#loadDeliveryDate").fill((loading_day + timedelta(days=1)).isoformat())
            owner.locator("#loadPrice").fill("29500")
            owner.locator("#loadDescription").fill(
                f"TEST VERİSİ — 24 palet ambalajlı kuru gıda. Rampa yüklemesi. {suffix}"
            )
            owner.locator('#addLoadForm [type="submit"]').click()

            open_load(owner, "16.73 ton")
            owner.get_by_role("button", name="Düzenle", exact=True).click()
            expect(owner.locator("#loadFormTitle")).to_have_text("İlanı Düzenle")
            expect(owner.locator("#loadFrom")).to_have_value("Ankara")
            expect(owner.locator("#loadFromDistrict")).to_have_value("Çankaya")
            owner.locator("#loadWeight").fill("17.37")
            owner.locator('#addLoadForm [type="submit"]').click()
            expect(owner.locator("#loadsTableBody")).to_contain_text("17.37 ton")

            open_workspace(carrier, errors)
            register(carrier, carrier_name)
            publish_sample_load(
                carrier, origin="İstanbul", destination="Ankara", cargo="Tekstil", vehicle="Kamyon",
                weight=12.4, price=23900, loading=loading_day + timedelta(days=2),
                delivery=loading_day + timedelta(days=3), note="Tekstil kolileri, dönüş yükü.",
            )
            publish_sample_load(
                carrier, origin="İstanbul", destination="Ankara", cargo="Genel Kargo", vehicle="Kamyon",
                weight=9.7, price=18800, loading=loading_day,
                delivery=loading_day + timedelta(days=1), note="Ambalaj malzemesi, erken yükleme.",
            )
            publish_sample_load(
                carrier, origin="Bursa", destination="İzmir", cargo="Otomotiv", vehicle="Tır",
                weight=18.8, price=31800, loading=loading_day + timedelta(days=1),
                delivery=loading_day + timedelta(days=2), note="Metal kasalarda otomotiv parçaları.",
            )
            carrier.locator("#filterFrom").select_option("Bursa")
            carrier.locator("#applyFilters").click()
            expect(carrier.locator("#loadsTableBody")).to_contain_text("18.8 ton")
            expect(carrier.locator("#loadsTableBody")).not_to_contain_text("17.37 ton")
            carrier.locator("#clearFilters").click()
            carrier.locator("#vehiclesNav").click()
            carrier.locator("#vehiclePlate").fill("06 TEST 159")
            carrier.locator("#vehicleType").select_option("Kamyon")
            carrier.locator("#vehicleCity").select_option("Ankara")
            carrier.locator("#vehicleDistrict").select_option("Çankaya")
            carrier.locator("#vehicleCapacity").fill("23.56")
            carrier.locator('#vehicleForm [type="submit"]').click()
            expect(carrier.locator("#vehicleResults")).to_contain_text("Ankara / Çankaya · 23.56 ton")
            expect(carrier.locator("#vehicleResults")).not_to_contain_text("06 TEST 159")
            expect(carrier.locator("#myVehicleResults")).to_contain_text("06 TEST 159")

            open_load(carrier, "17.37 ton")
            expect(carrier.get_by_role("button", name="Düzenle", exact=True)).to_have_count(0)
            carrier.get_by_role("button", name="İlan sahibine mesaj gönder").click()
            carrier.locator("#messageContent").fill(f"Bu yük müsait mi? {suffix}")
            carrier.locator('#messageForm [type="submit"]').click()
            expect(carrier.locator("#messageDialog")).not_to_be_visible()
            carrier.locator("#messagesNav").click()
            expect(carrier.locator("#messageList")).to_contain_text(owner_name)

            owner.reload(wait_until="domcontentloaded")
            expect(owner.locator("#messageCount")).to_have_text("1")
            expect(owner.locator("#notifCount")).to_have_text("1")
            owner.locator('nav [data-view="notifications"]').click()
            expect(owner.locator("#notifList")).to_contain_text(carrier_name)
            owner.get_by_role("button", name="Mesajlara git").click()
            expect(owner.locator("#messageList")).to_contain_text(f"Bu yük müsait mi? {suffix}")
            owner.get_by_role("button", name="Okundu işaretle", exact=True).click()
            expect(owner.locator("#messageCount")).to_have_text("0")

            open_load(owner, "17.37 ton")
            owner.get_by_role("button", name="Uygun araçları ve dönüş yüklerini göster").click()
            expect(owner.locator("#modalBody")).to_contain_text("23.56 ton")
            expect(owner.locator("#modalBody")).to_contain_text("29.500")
            expect(owner.get_by_role("button", name="İstanbul – Ankara · Tekstil", exact=False)).to_be_visible()
            expect(owner.get_by_role("button", name="İstanbul – Ankara · Genel Kargo", exact=False)).to_have_count(0)
            owner.get_by_role("button", name="Favorilere Ekle", exact=True).click()
            owner.locator("#modalClose").click()
            owner.locator('nav [data-view="favorites"]').click()
            expect(owner.locator("#favoritesGrid")).to_contain_text("17.37 ton")

            owner.locator('nav [data-view="routes"]').click()
            owner.locator("#routeFromCity").select_option("Ankara")
            owner.locator("#routeFromDistrict").select_option("Çankaya")
            owner.locator("#routeToCity").select_option("İstanbul")
            owner.locator("#routeToDistrict").select_option("Kadıköy")
            owner.locator('#routeAnalysisForm [type="submit"]').click()
            expect(owner.locator("#routeAnalysisFeedback")).to_contain_text("Kuş uçuşu")
            expect(owner.locator("#routeMap .leaflet-overlay-pane canvas")).to_be_visible()
            expect(owner.locator("#routeMap .leaflet-control-attribution")).to_contain_text("OpenStreetMap")

            owner.locator('nav [data-view="sources"]').click()
            expect(owner.locator("#sourcesGrid")).to_contain_text("Manuel ekleme")
            owner.locator("#facebookLabel").fill("TEST — Ankara nakliye grubu")
            owner.locator("#facebookUrl").fill("https://example.org/groups/ankara")
            owner.locator('#facebookBookmark [type="submit"]').click()
            expect(owner.locator("#facebookFeedback")).to_contain_text("doğrudan Facebook")
            owner.locator("#facebookUrl").fill("https://m.facebook.com/groups/123/posts/456/?ref=share")
            owner.locator('#facebookBookmark [type="submit"]').click()
            facebook_link = owner.get_by_role("link", name="TEST — Ankara nakliye grubu")
            expect(facebook_link).to_have_attribute("href", "https://www.facebook.com/groups/123/posts/456/")
            owner.evaluate("window.open = url => { window.testFacebookDestination = url; }")
            owner.locator("#facebookQuery").fill("Ankara İstanbul dönüş yükü")
            owner.locator("#facebookResultType").select_option("posts")
            owner.locator('#facebookSearch [type="submit"]').click()
            assert owner.evaluate(
                'new URL(window.testFacebookDestination).searchParams.get("q")'
            ) == "Ankara İstanbul dönüş yükü"
            assert owner.evaluate(
                'new URL(window.testFacebookDestination).pathname'
            ) == "/search/posts/"
            owner.reload(wait_until="domcontentloaded")
            owner.locator('nav [data-view="sources"]').click()
            expect(facebook_link).to_be_visible()

            with SessionLocal.begin() as db:
                db.query(User).filter_by(username=owner_name).one().role = "admin"
            owner.reload(wait_until="domcontentloaded")
            expect(owner.locator("#adminNav")).to_be_visible()
            expect(carrier.locator("#adminNav")).not_to_be_visible()
            owner.locator("#adminNav").click()
            expect(owner.locator("#adminStats")).to_contain_text("Aktif yük ilanı")
            expect(owner.locator("#adminRecords")).to_contain_text(owner_name)
            mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            open_workspace(mobile, errors)
            mobile.locator("#mobileMenu").click()
            expect(mobile.locator("#mobileMenu")).to_have_attribute("aria-expanded", "true")
            mobile.locator('nav [data-view="settings"]').click()
            expect(mobile.locator("#mobileMenu")).to_have_attribute("aria-expanded", "false")
            mobile.locator("#settingTheme").select_option("light")
            expect(mobile.locator("html")).to_have_attribute("data-theme", "light")
            mobile.reload(wait_until="domcontentloaded")
            expect(mobile.locator("html")).to_have_attribute("data-theme", "light")
            assert not errors, errors
            print("Chromium workflow passed: company and carrier registration, listing edit, vehicle publication, private messaging, notifications, matching, route map, sources, and administrator access.")
        except Exception:
            owner.screenshot(path="browser-owner.png", full_page=True)
            carrier.screenshot(path="browser-carrier.png", full_page=True)
            print("Browser page errors:", errors)
            raise
        finally:
            browser.close()


if __name__ == "__main__":
    main()
