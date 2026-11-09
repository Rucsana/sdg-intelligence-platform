r"""
Seed script to add Ace, Ryle, Azazel, Perseus, Jing Han, Yin Yue,
Shen Qingqiao, Lan Wangji, Wei Wuxian, Hua Cheng, Xie Lian,
along with comprehensive sustainability proposals and comments.
"""

import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdg_platform.db")

NEW_USERS = [
    {"username": "Ace", "email": "ace@sustainability.org", "password": "Password123"},
    {"username": "Ryle", "email": "ryle@sustainability.org", "password": "Password123"},
    {"username": "Azazel", "email": "azazel@sustainability.org", "password": "Password123"},
    {"username": "Perseus", "email": "perseus@sustainability.org", "password": "Password123"},
    {"username": "Jing Han", "email": "jinghan@sustainability.org", "password": "Password123"},
    {"username": "Yin Yue", "email": "yinyue@sustainability.org", "password": "Password123"},
    {"username": "Shen Qingqiao", "email": "shenqingqiao@sustainability.org", "password": "Password123"},
    {"username": "Lan Wangji", "email": "lanwangji@sustainability.org", "password": "Password123"},
    {"username": "Wei Wuxian", "email": "weiwuxian@sustainability.org", "password": "Password123"},
    {"username": "Hua Cheng", "email": "huacheng@sustainability.org", "password": "Password123"},
    {"username": "Xie Lian", "email": "xielian@sustainability.org", "password": "Password123"},
]

NEW_POSTS = [
    {
        "author": "Wei Wuxian",
        "sdg_id": 7,
        "title": "Decentralized Bamboo-Biomass Gasification for Off-Grid Rural Communities",
        "content": (
            "In many rural areas, high-cost grid expansion leaves farming households dependent on kerosene "
            "and dirty fuels. We developed an open-source, small-scale bamboo and agricultural residue "
            "gasifier. It produces clean syngas for domestic cooking and electricity microgrids, while producing "
            "high-grade biochar that smallholders can return to soil for moisture and carbon retention. "
            "Initial trials show a 65% reduction in household fuel expenses and zero net carbon emissions."
        ),
        "tags": "clean-energy,biomass,rural-electrification,biochar,renewable",
        "comments": [
            ("Lan Wangji", "The technical architecture is sound. Have you calculated particulate emissions during start-up cycles? Integrating a secondary cyclone filter would maintain compliance with clean air standards."),
            ("Wei Wuxian", "Lan Zhan always notices the details! Yes, adding a compact cyclonic wet scrubber took our PM2.5 levels down by another 85%."),
            ("Jing Han", "Could the heat exhaust from the gasifier be used to pre-heat distillation units for water purification? That would create a wonderful multi-utility node.")
        ]
    },
    {
        "author": "Lan Wangji",
        "sdg_id": 16,
        "title": "Open-Source Transparency & Civic Rights Audit Toolkit for Student Governance",
        "content": (
            "Accountability and institutional trust must begin within our academic and civic communities. "
            "We have constructed a decentralized ledger and auditable budget-tracking dashboard for student "
            "organizations. Every expense, student fee allocation, and committee resolution is digitally signed "
            "and published with public verification logs. By eliminating opaque financial practices, we cultivate "
            "civic trust, legal awareness, and principled governance from the grassroots level up."
        ),
        "tags": "transparency,strong-institutions,governance,accountability,civic-rights",
        "comments": [
            ("Wei Wuxian", "No one writes governance rules as immaculately as you, Lan Zhan! This will definitely stop committee funds from vanishing."),
            ("Shen Qingqiao", "Integrity in institutions starts with education. I would love to adapt this audit framework into high school civic learning curricula."),
            ("Hua Cheng", "Financial transparency works best when power dynamics are equalized. Excellent work.")
        ]
    },
    {
        "author": "Xie Lian",
        "sdg_id": 2,
        "title": "Zero-Waste Community Kitchen & Surplus Bread Distribution Network",
        "content": (
            "Every evening, local bakeries and grocery stores discard edible bread and produce simply due to cosmetic "
            "imperfections or next-day shelf rotation. Our initiative partners with 14 neighborhood vendors to collect "
            "unsold, wholesome food and redistribute it through voluntary community pantries and hot meal kitchens. "
            "In the past two months alone, we diverted 1,800 kilograms of food from local landfills while providing warm, "
            "nutritious meals to over 400 vulnerable families."
        ),
        "tags": "zero-hunger,food-waste,community-kitchen,food-security,mutual-aid",
        "comments": [
            ("Hua Cheng", "A noble endeavor. Whatever logistical resources, refrigerated storage, or transport vehicles Gege needs, consider them provided immediately."),
            ("Xie Lian", "San Lang, thank you as always for your constant support! Volunteers are really the heart of this."),
            ("Ace", "Food waste in landfills produces huge amounts of methane. So this project is simultaneously Zero Hunger (SDG 2) and Climate Action (SDG 13). Great synergy!")
        ]
    },
    {
        "author": "Hua Cheng",
        "sdg_id": 1,
        "title": "Zero-Interest Micro-Grant & Mutual Aid Trust for Underprivileged Artisans",
        "content": (
            "Traditional banking institutions systematically marginalize informal sector workers, street vendors, and "
            "traditional artisans due to lack of credit history and collateral. We formed an interest-free community revolving "
            "trust fund. Small grants ($100–$500) are disbursed with zero collateral, paired with basic digital literacy training "
            "so artisans can sell products online. To date, 98% of recipients have reached self-sufficiency within six months, "
            "breaking generational poverty loops."
        ),
        "tags": "no-poverty,microfinance,financial-inclusion,equity,economic-empowerment",
        "comments": [
            ("Xie Lian", "Giving people the dignity of honest livelihoods and independence is the greatest gift. Beautifully executed, San Lang."),
            ("Azazel", "Disrupting predatory payday lenders with autonomous community capital is exactly how systemic poverty should be addressed.")
        ]
    },
    {
        "author": "Shen Qingqiao",
        "sdg_id": 4,
        "title": "Solar-Powered Digital Knowledge Pods for Remote Rural Classrooms",
        "content": (
            "Internet access and textbook shortages remain severe barriers for children in remote mountain hamlets. "
            "We assembled rugged, weather-proof Raspberry Pi offline knowledge pods powered by a single 50W solar panel. "
            "Each pod broadcasts a local Wi-Fi intranet containing thousands of open-source textbooks, Khan Academy lessons, "
            "interactive science simulations, and language primers. Over 300 students can connect simultaneously on old tablets "
            "without needing cellular data or a grid connection."
        ),
        "tags": "quality-education,digital-literacy,open-education,solar-power,stem",
        "comments": [
            ("Jing Han", "Offline mesh intranets are incredible for bridging the digital divide. Have you localized the learning material into regional dialects?"),
            ("Shen Qingqiao", "Yes, we translated the primary grade math and environmental science modules into two local dialects with audio voiceovers for young learners!"),
            ("Lan Wangji", "Praiseworthy initiative. Knowledge must be accessible to all regardless of geographic isolation.")
        ]
    },
    {
        "author": "Perseus",
        "sdg_id": 14,
        "title": "Autonomous Solar Catamaran Booms for Harbor Macro-Plastic Interception",
        "content": (
            "Over 80% of marine plastic reaches the ocean through urban river mouths and harbor drainage outlets. "
            "Our engineering team built an autonomous, solar-propelled catamaran equipped with floating deflection booms "
            "and a slow-moving conveyor belt. It patrols harbor bottlenecks and gathers floating bottles, styrofoam, and "
            "packaging before they break down into hazardous microplastics. It captures up to 250 kilograms of waste daily "
            "using only solar power."
        ),
        "tags": "life-below-water,ocean-cleanup,plastic-pollution,marine-biodiversity,clean-tech",
        "comments": [
            ("Ace", "Brilliant engineering. What happens to the collected plastic? If you separate PET and HDPE, our recycling facility could turn them into structural construction pavers!"),
            ("Perseus", "That would be an ideal partnership, Ace! We currently bundle it for recycling, but turning it into local building materials closes the loop completely."),
            ("Azazel", "River interception is 10 times more cost-effective than trying to clean ocean gyres after the fact. Highly strategic.")
        ]
    },
    {
        "author": "Azazel",
        "sdg_id": 13,
        "title": "Compact Urban Algae Photobioreactors for Localized Carbon and Smog Sequestration",
        "content": (
            "Dense urban traffic corridors have high CO2 and NOx concentrations, with very little ground area available "
            "for traditional tree planting. We designed modular vertical photobioreactors using resilient Chlorella algae strains. "
            "Mounted on highway sound barriers and bus terminals, each vertical panel absorbs carbon dioxide at the rate of 15 mature "
            "trees while occupying less than one square meter of footprint. Harvested biomass is safely spun into green fertilizer."
        ),
        "tags": "climate-action,carbon-sequestration,urban-resilience,bioreactor,green-tech",
        "comments": [
            ("Ryle", "Integrating these into bus stops and cycling corridors would also create natural shade barriers for pedestrians!"),
            ("Wei Wuxian", "Algae is remarkably resilient. Could we harvest the dry algal biomass as supplementary feedstock for gasifiers or compost?"),
            ("Azazel", "Exactly, Wei Wuxian. Once dewatered, the biomass is rich in nitrogen and organic matter, making it great for compost or bio-energy.")
        ]
    },
    {
        "author": "Ace",
        "sdg_id": 12,
        "title": "Student-Run Campus E-Waste Refurbishment & Battery Diagnostics Lab",
        "content": (
            "Universities generate tons of discarded electronics annually—laptops, power banks, monitors, and cables. "
            "We launched a student-operated hardware repair cooperative. We test 18650 lithium cells from dead battery packs, "
            "re-balance viable cells into solar energy storage packs, and repair laptops to donate to incoming freshmen on financial aid. "
            "In our first semester, we kept 3.4 tons of toxic e-waste out of landfills and restored 110 working computers."
        ),
        "tags": "circular-economy,e-waste,battery-recycling,responsible-consumption,upcycling",
        "comments": [
            ("Ryle", "Those refurbished battery packs could power electric cargo bikes for campus mail delivery!"),
            ("Shen Qingqiao", "We used five of Ace's refurbished laptops for our remote digital classroom pod—they are running perfectly!"),
            ("Hua Cheng", "A sustainable enterprise that cuts waste while supporting low-income students. Well done.")
        ]
    },
    {
        "author": "Ryle",
        "sdg_id": 11,
        "title": "Solar-Canopied Green Cycling Highways to Alleviate Urban Congestion",
        "content": (
            "Urban commuters often avoid cycling because of intense summer heat, rain, and dangerous proximity to heavy vehicles. "
            "We presented a design proposal for elevated and grade-separated bicycle corridors covered by bifacial solar canopies. "
            "The canopies produce clean energy that powers LED trail illumination, emergency call boxes, and e-bike charging hubs, "
            "while keeping cyclists completely protected from weather. Our simulation models a 22% reduction in downtown vehicular traffic."
        ),
        "tags": "sustainable-cities,urban-mobility,clean-transit,solar-energy,smart-cities",
        "comments": [
            ("Ace", "The microgrid generated along the corridor could also feed excess power back to neighboring residential blocks!"),
            ("Lan Wangji", "Protected transit corridors have been proven to decrease traffic fatalities by over 40% in peer-reviewed urban studies. Commendable proposal."),
            ("Yin Yue", "If we plant native climbing vines along the structural columns, it creates a vertical green belt for urban birds and pollinators too.")
        ]
    },
    {
        "author": "Jing Han",
        "sdg_id": 6,
        "title": "Low-Cost Solar Atmospheric Water Harvesters for Semi-Arid Community Centers",
        "content": (
            "In regions where groundwater is contaminated with fluoride or arsenic, piping clean water is often cost-prohibitive. "
            "We prototyped a passive solar atmospheric water generator using food-grade metal-organic frameworks (MOFs) and silica gel. "
            "During cool nights, the adsorbent absorbs ambient humidity; during daytime sunshine, solar heat releases the moisture, "
            "which condenses into ultra-pure drinking water. The system requires zero electrical grid power and produces 12 liters of "
            "pure drinking water daily per square meter."
        ),
        "tags": "clean-water,water-scarcity,sanitation,solar-harvesting,appropriate-technology",
        "comments": [
            ("Perseus", "Arsenic in groundwater is a silent crisis in so many agricultural basins. Passive condensation is brilliant because it avoids membrane clogging!"),
            ("Xie Lian", "Clean water is truly the foundation of all health and life. This technology will prevent so much illness for children."),
            ("Wei Wuxian", "Could we use local ceramic pottery as the condensation housing? That would make construction even cheaper for rural craftsmen!")
        ]
    },
    {
        "author": "Yin Yue",
        "sdg_id": 15,
        "title": "Autonomous Native Seed Drone Reforestation and Wildlife Corridor Restoration",
        "content": (
            "Fragmented forests disrupt wildlife migration and accelerate biodiversity collapse. However, replanting steep hillsides "
            "manually is perilous and labor-intensive. We programmed autonomous mapping drones equipped with compressed-air seed pellet launchers. "
            "The seed pellets contain native tree seeds encased in compost, mycorrhizal fungi, and natural pest repellents. "
            "A single drone operator can plant up to 25,000 native sapling spots per day with an 82% germination success rate."
        ),
        "tags": "life-on-land,reforestation,biodiversity,wildlife-corridors,drone-tech",
        "comments": [
            ("Lan Wangji", "Preserving biodiversity and protecting mountain watersheds is vital. Monitoring the multi-year survival rate of the saplings will provide valuable ecological research data."),
            ("Shen Qingqiao", "We would love to partner with your team to bring drone planting demonstrations to school students on World Environment Day!"),
            ("Hua Cheng", "Efficient, scalable, and respects natural topography. An outstanding project.")
        ]
    }
]

def seed_custom():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("=" * 65)
    print("🌟 SEEDING NEW COMMUNITY USERS & RICH SUSTAINABILITY POSTS")
    print("=" * 65)

    # 1. Insert Users
    user_map = {}
    for u in NEW_USERS:
        cursor.execute("SELECT id FROM users WHERE username = ?", (u["username"],))
        row = cursor.fetchone()
        if row:
            user_map[u["username"]] = row[0]
            print(f"  ✓ User '{u['username']}' exists (ID: {row[0]})")
        else:
            p_hash = generate_password_hash(u["password"])
            cursor.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (u["username"], u["email"], p_hash)
            )
            uid = cursor.lastrowid
            user_map[u["username"]] = uid
            print(f"  + Added User: {u['username']} (ID: {uid})")

    # 2. Insert Posts & Comments
    for p in NEW_POSTS:
        author_id = user_map.get(p["author"])
        if not author_id:
            continue

        cursor.execute("SELECT id FROM posts WHERE title = ?", (p["title"],))
        existing = cursor.fetchone()
        if existing:
            post_id = existing[0]
            print(f"  ✓ Post already exists: '{p['title'][:35]}...'")
        else:
            cursor.execute(
                "INSERT INTO posts (user_id, sdg_id, title, content, tags) VALUES (?, ?, ?, ?, ?)",
                (author_id, p["sdg_id"], p["title"], p["content"], p["tags"])
            )
            post_id = cursor.lastrowid
            print(f"  + Added Post [SDG {p['sdg_id']}] by {p['author']}: '{p['title'][:35]}...'")

        # Comments
        for commenter_name, c_text in p.get("comments", []):
            c_uid = user_map.get(commenter_name)
            if not c_uid:
                continue

            cursor.execute(
                "SELECT id FROM comments WHERE post_id = ? AND user_id = ? AND content = ?",
                (post_id, c_uid, c_text)
            )
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)",
                    (post_id, c_uid, c_text)
                )

    conn.commit()
    conn.close()
    print("=" * 65)
    print("🎉 ALL USERS, PROPOSALS & DISCUSSIONS SEEDED SUCCESSFULLY!")
    print("=" * 65)

if __name__ == "__main__":
    seed_custom()
