#!/usr/bin/env python3
"""Fetch real Play Store data (description, rating, screenshots) for each app -> tools/apps_data.json
Run occasionally: python3 tools/scrape_play.py"""
import re, json, html, urllib.request, os, sys, time
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS = [  # id, slug, short name, home-page short description, category, badge
 ("com.milktracker","milk-tracker","Milk Tracker: Dudh Hisab Diary","Daily milk delivery & payment diary for dairy customers and vendors.","Dairy & Farm","1K+ installs"),
 ("com.axebelk.milkcalculator","milk-calculator-fat-snf","Milk Calculator: Fat SNF Rate","Instant milk price by Fat & SNF for collection centres and farmers.","Dairy & Farm","1K+ installs"),
 ("com.axebelk.chitfund","chit-fund-calculator","Chit Fund Calculator & Tracker","Calculate dividends and track every chit, auction and payment.","Finance",""),
 ("com.axebelk.goldcalculator","gold-rate-calculator-pavan","Gold Rate Calculator: Pavan","Gold price by pavan/gram with making charges, wastage & GST.","Finance",""),
 ("com.axebelk.nilamalavu","land-area-converter-cent-acre","Land Area Converter: Cent Acre","Convert cent, acre, ground, sq.ft & hectare in one tap.","Dairy & Farm",""),
 ("com.docureminder","vehicle-document-reminder","Vehicle Doc Reminder: PUC, RC","Never miss insurance, PUC, RC or licence renewals again.","Utilities",""),
 ("com.axebelk.photokb","photo-size-reducer-kb","Photo KB: Photo Size Reducer","Resize photos to exact KB for govt & job application forms.","Utilities",""),
 ("com.axebelk.fueltracker","mileage-calculator-fuel-log","Mileage Calculator & Fuel Log","Track fuel spend and real mileage of your bike or car.","Utilities",""),
 ("com.axebelk.waterreminder","water-reminder-drink-tracker","Water Reminder: Drink Tracker","Smart hydration reminders and daily water intake tracking.","Lifestyle",""),
 ("com.axebelk.maligailist","maligai-list-grocery","Maligai List: Grocery & Share","Make grocery lists and share them with family or the shop.","Lifestyle",""),
 ("com.axebelk.taskplanner","day-planner-to-do-list","Day Planner - Daily To Do List","Plan your day with simple tasks, reminders and checklists.","Lifestyle",""),
 ("com.axebelk.thinamorusol","thinam-oru-sol-tamil-puzzle","Thinam Oru Sol: Tamil Puzzle","A fresh Tamil word puzzle every day — fun for all ages.","Games",""),
 ("com.tmsoffice.app","loaddesk-transport-booking","LoadDesk: Transport Booking","Bookings, trips and billing for transport & logistics offices.","Business",""),
 ("com.driveoffice.app","driving-school-crm","Driving School CRM Pro","Students, classes, fees & LLR tracking for driving schools.","Business",""),
]
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read()
out = []
os.makedirs(f"{ROOT}/assets/shots", exist_ok=True)
for pid, slug, name, short, cat, hot in APPS:
    s = get(f"https://play.google.com/store/apps/details?id={pid}&hl=en_IN&gl=IN").decode("utf8", "ignore")
    m = re.search(r'data-g-id="description"[^>]*>(.*?)</div>', s, re.S)
    desc = ""
    if m:
        t = re.sub(r"<br\s*/?>", "\n", m.group(1)); t = html.unescape(re.sub(r"<[^>]+>", "", t)); desc = re.sub(r"\n{3,}", "\n\n", t).strip()
    rv = re.search(r'"ratingValue":"([\d.]+)"', s); rc = re.search(r'"ratingCount":"?(\d+)', s)
    cat_play = (re.search(r'"applicationCategory":"([A-Z_]+)"', s) or [None, ""])[1]
    shots = []
    for u in re.findall(r'https://play-lh\.googleusercontent\.com/[A-Za-z0-9_\-]+=w\d+-h\d+(?:-[a-z]+)*', s):
        base = u.split("=")[0]
        if base not in shots and "/a/" not in u: shots.append(base)
    local = []
    import subprocess
    for base in shots[:12]:
        if len(local) >= 3: break
        fn = f"{slug}-{len(local)+1}.webp"
        path = f"{ROOT}/assets/shots/{fn}"
        try:
            open(path, "wb").write(get(base + "=w360-h640-rw"))
            dims = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
            w = int(re.search(r"pixelWidth: (\d+)", dims).group(1)); h = int(re.search(r"pixelHeight: (\d+)", dims).group(1))
            if h < w * 1.3:   # square = app icon / not a phone screenshot
                os.remove(path); continue
            local.append(fn)
        except Exception as e:
            print("shot fail", pid, e)
            if os.path.exists(path): os.remove(path)
    out.append(dict(id=pid, slug=slug, name=name, short=short, cat=cat, hot=hot, playCategory=cat_play,
                    rating=float(rv.group(1)) if rv else None, ratingCount=int(rc.group(1)) if rc else None,
                    description=desc, shots=local))
    print(f"{slug:36} desc={len(desc):5} rating={rv.group(1)[:3] if rv else '-':>4} shots={len(local)}")
    time.sleep(1)
json.dump(out, open(f"{ROOT}/tools/apps_data.json", "w"), ensure_ascii=False, indent=1)
