r"""
Seed 12 high-impact joint collaborative proposals co-authored by
Hua Cheng and Xie Lian, covering cross-SDG synergies.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdg_platform.db")

JOINT_12_POSTS = [
    {
        "sdg_id": 2,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Community Grain Silos & Dignified Food Security Pantries",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. We combined grassroots food recovery networks with deep geothermal "
            "cold-storage engineering. Hua Cheng funded the construction of hermetically sealed subterranean silos, while "
            "Xie Lian coordinated 16 neighborhood bakeries and farms to rescue surplus harvest. Together, the initiative "
            "provides 500 hot meals daily and holds a 5-year grain reserve for regional famine protection."
        ),
        "tags": "joint-collaboration,zero-hunger,no-poverty,food-security,mutual-aid",
        "comments": [
            ("Hua Cheng", "Every grain gathered by Gege is preserved in optimal temperature vaults. This partnership ensures no child or elder in our region will ever go hungry."),
            ("Xie Lian", "San Lang's engineering made what seemed like an impossible dream into an enduring reality. May all who enter find nourishment and warmth.")
        ]
    },
    {
        "sdg_id": 6,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Solar-Powered Deep Aquifer Well Network & Gravity Biofilters",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. In dry drought basins where shallow wells are contaminated with arsenic, "
            "Hua Cheng drilled deep solar-thermal distillation wells, and Xie Lian engineered gravity-fed sand and biochar "
            "filtration conduits. The hybrid system delivers 180,000 liters of pure, mineralized drinking water daily across "
            "five village squares with zero electrical grid dependence."
        ),
        "tags": "joint-collaboration,clean-water,solar-energy,clean-power,sanitation",
        "comments": [
            ("Xie Lian", "The water flows crystal-clear from the stone fountains. The children drink freely without fear of illness."),
            ("Hua Cheng", "As long as Gege smiles, the wells will flow without end. Full maintenance and testing are permanently sponsored.")
        ]
    },
    {
        "sdg_id": 3,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: All-Weather Air Ambulance Drones & Mountain Health Clinic Network",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Rural mountain clinics often lose patients due to delayed antivenom and "
            "blood delivery. Hua Cheng deployed autonomous, weather-resistant electric transport drones, while Xie Lian organized "
            "volunteer nurses and herbal check-up rotations. Emergency response times dropped from 6 hours to 18 minutes, "
            "safeguarding over 30 remote mountain hamlets."
        ),
        "tags": "joint-collaboration,good-health,emergency-medicine,innovation,healthcare",
        "comments": [
            ("Hua Cheng", "Every medical drone carries highest priority clearance. Life-saving medicine reaches the farthest cabin within minutes."),
            ("Xie Lian", "Last night, an elder suffering an acute viper bite received antivenom in 14 minutes and is recovering peacefully. Thank you, San Lang.")
        ]
    },
    {
        "sdg_id": 4,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Solar Lantern Classrooms & Open Digital Engineering Libraries",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Combining evening lantern study circles with vocational engineering "
            "scholarships. Xie Lian teaches foundational literacy and history by warm lantern light, while Hua Cheng's Silver Butterfly "
            "endowment provides offline digital tablets and fully paid apprenticeships in solar engineering, robotics, and masonry."
        ),
        "tags": "joint-collaboration,quality-education,solar-power,digital-literacy,stem",
        "comments": [
            ("Xie Lian", "Watching our village students progress from basic reading to assembling solar circuits fills my heart with joy."),
            ("Hua Cheng", "These students will lead the renewable industries of tomorrow with heads held high. Gege's faith in them is their greatest strength.")
        ]
    },
    {
        "sdg_id": 5,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Women's Textile Co-operative & Fair-Trade Commercial Guild",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Designed to dismantle economic and legal barriers for vulnerable women. "
            "Xie Lian established a safe transitional residence and weaving co-op, while Hua Cheng enforced legal land-title "
            "guarantees and prime marketplace stalls. Over 650 women-led enterprises now operate with complete financial autonomy."
        ),
        "tags": "joint-collaboration,gender-equality,decent-work,fair-trade,economic-empowerment",
        "comments": [
            ("Hua Cheng", "Any merchant attempting to undercut or harass our women's cooperative will face total commercial boycott. Equality is non-negotiable."),
            ("Xie Lian", "The weavers earned record profits at the annual trade fair. Their confidence and joy are radiant, San Lang.")
        ]
    },
    {
        "sdg_id": 9,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Earthquake-Resilient Stone Arch Bridges & Shaded Transit Corridors",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Connecting isolated rural valleys with disaster-resilient infrastructure. "
            "Hua Cheng deployed precision high-tensile steel engineering and rockfall catchment canopies, while Xie Lian and "
            "local masons built timeless interlocking limestone arch bridges and communal tool-sharing libraries."
        ),
        "tags": "joint-collaboration,infrastructure,sustainable-cities,resilient-transit,smart-cities",
        "comments": [
            ("Xie Lian", "The stone arch bridge withstood the mountain flash floods without a single crack. The children walked safely to school."),
            ("Hua Cheng", "Every arch was stress-tested to endure 500 years of nature's forces. Gege's path will always be secure.")
        ]
    },
    {
        "sdg_id": 11,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Zero-Emission Marketplace & Closed-Loop Community Repair Foundries",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Transforming the commercial district into an eco-friendly oasis. "
            "Hua Cheng instituted subterranean electric cargo freight that eliminates diesel smog, while Xie Lian organized "
            "shaded willow courtyards and community visible mending workshops where tools and clothes are lovingly restored."
        ),
        "tags": "joint-collaboration,sustainable-cities,circular-economy,zero-waste,responsible-consumption",
        "comments": [
            ("Hua Cheng", "A prosperous marketplace should breathe clean air and offer cool shade. Gege's courtyard gardens have made it a paradise."),
            ("Xie Lian", "Neighbors linger after shopping to drink green tea under the willow trees. The air smells of rain and fresh wood.")
        ]
    },
    {
        "sdg_id": 13,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Mountain Terraced Windbreaks & Native Vegetative Sand Barriers",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Climate adaptation at scale. Hua Cheng funded heavy drip infrastructure "
            "across 40 kilometers of sand frontier, while Xie Lian mobilized voluntary planting teams intercropping vetiver grass, "
            "native bamboo, and drought-hardy halophytes. Dust storms dropped 74% and fertile valleys were permanently protected."
        ),
        "tags": "joint-collaboration,climate-action,life-on-land,soil-conservation,reforestation",
        "comments": [
            ("Xie Lian", "The green vegetative roots hold the shifting earth firmly. What was once desolate sand is now alive with birds and green shoots, San Lang."),
            ("Hua Cheng", "Nature responds to those who treat her with true care. The frontier line is permanently secured.")
        ]
    },
    {
        "sdg_id": 14,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: River Estuary Trash Harvesters & Sacred Stream Wetland Sanctuary",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Protecting aquatic and marine ecosystems from headwaters to ocean bays. "
            "Xie Lian established natural wetland reed beds that absorb agricultural runoff upstream, while Hua Cheng deployed "
            "solar-hybrid patrol catamarans with automated booms retrieving 140 tons of marine plastic and ghost nets downstream."
        ),
        "tags": "joint-collaboration,clean-water,life-below-water,river-cleanup,marine-conservation",
        "comments": [
            ("Hua Cheng", "The rivers are cleansed at both ends—from the highest mountain spring to the harbor estuary. The waters are clear once more."),
            ("Xie Lian", "River otters and silver minnows returned to the shrine stream today! When humans step back and restore balance, life flourishes.")
        ]
    },
    {
        "sdg_id": 15,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Old-Growth Forest Sanctuaries & Anti-Poaching Whistleblower Ledgers",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Complete terrestrial ecosystem preservation. Hua Cheng acquired logging "
            "concessions across 120,000 acres to protect them forever in a perpetual ecological trust, while Xie Lian manages "
            "the Puqi wildlife infirmary and wildlife corridor monitoring for snow leopards, foxes, and mountain deer."
        ),
        "tags": "joint-collaboration,life-on-land,peace-justice,biodiversity,wildlife-protection",
        "comments": [
            ("Xie Lian", "A family of mountain deer crossed the meadow safely at dawn. They no longer fear hunters or logging saws."),
            ("Hua Cheng", "This sacred forest belongs to the ancient trees and the wild creatures. No one will ever violate Gege's sanctuary.")
        ]
    },
    {
        "sdg_id": 10,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Universal Dignity Basic Needs Trust & Refugee Rehabilitation Hub",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Dismantling systemic inequality and marginalization. Hua Cheng endowed "
            "an unconditional monthly living stipend and full legal representation for displaced families, while Xie Lian built "
            "barrier-free accessibility ramps and community gathering spaces welcoming all people equally."
        ),
        "tags": "joint-collaboration,no-poverty,reduced-inequalities,equity,social-justice",
        "comments": [
            ("Hua Cheng", "Every human being who walks through our doors is treated with honor and equal dignity. No one is left behind."),
            ("Xie Lian", "Seeing displaced families rebuild their homes and hear children laughing freely is the greatest reward.")
        ]
    },
    {
        "sdg_id": 17,
        "title": "Joint Initiative [Xie Lian × Hua Cheng]: Grassroots Sustainability Alliance & Sovereign Infrastructure Matching Trust",
        "content": (
            "Co-authored by Xie Lian and Hua Cheng. Multi-stakeholder global partnership in action. Hua Cheng established an "
            "unconditional 2-to-1 sovereign matching fund for community projects, while Xie Lian coordinates regional student aid "
            "teams, agricultural cooperatives, and universities to ensure all 17 Sustainable Development Goals are realized."
        ),
        "tags": "joint-collaboration,peace-justice,partnerships,capacity-building,global-goals",
        "comments": [
            ("Xie Lian", "When community leadership is paired with generous, unconditional partnership, what was once a dream becomes our reality."),
            ("Hua Cheng", "To walk beside Gege and see all 17 goals flourishing across the land is my greatest privilege. The future is bright.")
        ]
    }
]

def seed_collaborations():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT id, username FROM users")
    user_map = {row[1]: row[0] for row in cursor.fetchall()}

    xielian_id = user_map.get("Xie Lian")
    huacheng_id = user_map.get("Hua Cheng")

    if not xielian_id or not huacheng_id:
        print("ERROR: Users not found!")
        return

    print("=" * 65)
    print("🤝 SEEDING 12 JOINT COLLABORATIVE POSTS (HUA CHENG × XIE LIAN)")
    print("=" * 65)

    for item in JOINT_12_POSTS:
        cursor.execute("SELECT id FROM posts WHERE title = ?", (item["title"],))
        existing = cursor.fetchone()

        if existing:
            post_id = existing[0]
            print(f"  ✓ Collab post already exists (ID: {post_id})")
        else:
            # Alternating author or primary Xie Lian
            cursor.execute(
                "INSERT INTO posts (user_id, sdg_id, title, content, tags) VALUES (?, ?, ?, ?, ?)",
                (xielian_id, item["sdg_id"], item["title"], item["content"], item["tags"])
            )
            post_id = cursor.lastrowid
            print(f"  + Added Collab Post: '{item['title'][:42]}...' (ID: {post_id})")

        # Comments
        for commenter_name, comment_text in item.get("comments", []):
            commenter_id = user_map.get(commenter_name)
            if not commenter_id:
                continue

            cursor.execute(
                "SELECT id FROM comments WHERE post_id = ? AND user_id = ? AND content = ?",
                (post_id, commenter_id, comment_text)
            )
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)",
                    (post_id, commenter_id, comment_text)
                )

    conn.commit()
    conn.close()
    print("=" * 65)
    print("🎉 COMPLETED: 12 Joint Collaboration posts successfully added!")
    print("=" * 65)

if __name__ == "__main__":
    seed_collaborations()
