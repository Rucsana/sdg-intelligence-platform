r"""
Seed 17 comprehensive sustainability proposals by Hua Cheng,
covering every single United Nations Sustainable Development Goal (SDG 1 to 17),
collaborating closely with Xie Lian with mutual comments and high engagement.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdg_platform.db")

HUACHENG_ALL_SDGS = [
    {
        "sdg_id": 1,
        "title": "Ghost City Sovereign Mutual Aid Endowment & Predatory Debt Relief Trust",
        "content": (
            "Poverty is frequently engineered by predatory money lenders charging exorbitant interest rates to desperate "
            "families during medical crises or crop failures. We established an unconditional, interest-free debt-relief fund. "
            "We systematically buy out predatory debts, cancel compound interest obligations, and provide financial literacy "
            "and legal defense. To date, 320 families have been completely liberated from generational bondage and restored to "
            "economic autonomy."
        ),
        "tags": "no-poverty,debt-relief,mutual-aid,financial-justice,equity",
        "comments": [
            ("Xie Lian", "Lifting the crushing weight of debt gives families the breathing room to hope and build a future again. Thank you, San Lang."),
            ("Hua Cheng", "Anything that eases Gege's concerns will always be my highest priority. No family will ever be exploited on our watch."),
            ("Lan Wangji", "Eliminating usurious exploitation establishes genuine societal justice. Well executed.")
        ]
    },
    {
        "sdg_id": 2,
        "title": "Geothermal & Solar-Cooled Granary Vaults for Multi-Year Grain Reserves",
        "content": (
            "Seasonal droughts and pest infestations frequently trigger localized famines even when regional harvests "
            "were plentiful months prior. We constructed deep geothermal, hermetically sealed underground grain vaults "
            "powered by rooftop solar collectors. The low-oxygen, naturally cool subterranean environment preserves wheat, "
            "rice, and legumes for up to five years without chemical fumigants. This strategic food reserve guarantees food security "
            "for 50,000 residents through any climatic crisis."
        ),
        "tags": "zero-hunger,food-security,grain-storage,geothermal,famine-prevention",
        "comments": [
            ("Xie Lian", "These cool subterranean vaults prevent grain spoilage during sweltering summers. Truly a blessing for farmers, San Lang!"),
            ("Hua Cheng", "With Gege guiding the distribution, not a single grain will ever be wasted."),
            ("Wei Wuxian", "Zero chemical pesticides in the storage silos means healthier food and clean soil! Brilliant engineering.")
        ]
    },
    {
        "sdg_id": 3,
        "title": "High-Speed Emergency Medical Supply Drones for Remote Mountain Clinics",
        "content": (
            "When a patient suffers snakebite envenomation, severe hemorrhage, or acute trauma in remote mountainous valleys, "
            "the 6-hour ambulance drive over unpaved switchbacks is often fatal. We deployed a fleet of autonomous, all-weather "
            "electric delivery drones stationed across regional hubs. They transport temperature-controlled antivenom, blood units, "
            "and automated external defibrillators (AEDs) to remote health posts in under 18 minutes, saving hundreds of lives."
        ),
        "tags": "good-health,emergency-medicine,drone-logistics,telemedicine,rural-healthcare",
        "comments": [
            ("Xie Lian", "Delivering life-saving antivenom in 18 minutes instead of hours over rocky terrain has saved so many children and elders already!"),
            ("Hua Cheng", "Every medical drone carries priority clearance. As long as Gege's clinics need supplies, the skies will carry them."),
            ("Azazel", "Battery-powered air transit for emergency medical payloads reduces carbon footprint compared to heavy diesel vans too.")
        ]
    },
    {
        "sdg_id": 4,
        "title": "Silver Butterfly Advanced Technical Apprenticeships & Engineering Endowments",
        "content": (
            "Equitable education requires opening elite master-level technological, architectural, and ecological disciplines "
            "to students from humble origins. We created a fully funded vocational and engineering endowment. Underprivileged youth "
            "receive free tuition, housing, tools, and mentorship in renewable energy engineering, precision masonry, and "
            "software systems. Every graduate transitions directly into well-paying sustainability careers with zero student debt."
        ),
        "tags": "quality-education,technical-skills,scholarships,stem,vocational-training",
        "comments": [
            ("Xie Lian", "Empowering youth with lifelong technical masteries ensures generations of independence and self-worth. Beautifully done, San Lang!"),
            ("Hua Cheng", "True nobility lies in knowledge and skill, not in aristocratic lineage. Gege's faith in these students inspires them daily."),
            ("Shen Qingqiao", "Three of our top village scholars just joined Hua Cheng's renewable engineering apprentice cohort. They are thriving!")
        ]
    },
    {
        "sdg_id": 5,
        "title": "Autonomous Women's Commercial Incubator & Independent Land-Title Guild",
        "content": (
            "Gender inequality is deeply entrenched in property ownership and commercial barriers. We launched a commercial "
            "enterprise hub and legal defense initiative specifically funding women-owned farms, tech startups, and artisan "
            "guilds. We provide direct equity-free grants and legal advocacy ensuring women hold legal title deeds to agricultural "
            "land. Over 650 women-led enterprises now operate independently across regional markets."
        ),
        "tags": "gender-equality,female-leadership,land-rights,economic-empowerment,equity",
        "comments": [
            ("Xie Lian", "Securing legal land titles gives women complete autonomy over their homes and harvests. A momentous step for justice, San Lang."),
            ("Hua Cheng", "No patriarchal restriction will stand in the way of capable women leading their own enterprises. Full institutional backing is guaranteed."),
            ("Ace", "Equal property rights and venture funding accelerate community economic resilience faster than almost any other intervention.")
        ]
    },
    {
        "sdg_id": 6,
        "title": "Solar-Thermal Multistage Desalination & Deep Mineral Spring Water Networks",
        "content": (
            "Water scarcity in arid trading basins limits regional survival. We engineered industrial-scale solar thermal "
            "desalination towers utilizing parabolic concentrating mirrors. The system purifies brackish groundwater and saline "
            "run-off without high-pressure membranes that wear out. It delivers 180,000 liters of pure, drinking-quality mineral "
            "water daily to public distribution fountains, free of charge to all citizens and travelers."
        ),
        "tags": "clean-water,desalination,solar-thermal,water-security,sanitation",
        "comments": [
            ("Xie Lian", "San Lang, seeing clear, cool drinking water flowing freely in the desert square brought tears to the merchants' eyes."),
            ("Hua Cheng", "Water belongs to the earth and the people, never to monopolies. The fountains will flow uninterrupted forever."),
            ("Jing Han", "Parabolic solar thermal concentration achieves exceptional thermodynamic efficiency for high-volume saline distillation!")
        ]
    },
    {
        "sdg_id": 7,
        "title": "High-Capacity Iron-Phosphate Battery Storage Banks & Distributed Microgrids",
        "content": (
            "Renewable energy generation requires robust, non-toxic energy storage to bridge intermittent weather and night cycles. "
            "We financed and installed heavy-duty Lithium Iron Phosphate (LiFePO4) storage banks across five municipal districts. "
            "They store surplus midday rooftop solar power and discharge it steadily throughout the evening peak, powering schools, "
            "streetlights, and refrigeration with 100% clean, non-polluting energy."
        ),
        "tags": "clean-energy,energy-storage,microgrids,solar-power,renewable-electricity",
        "comments": [
            ("Xie Lian", "Having reliable stored solar power all through the night has transformed our community evening study circles, San Lang!"),
            ("Hua Cheng", "Stable energy infrastructure is the foundation of community self-reliance. Whatever power Gege needs, it will never fail."),
            ("Wei Wuxian", "LiFePO4 chemistry has zero thermal runaway risk compared to cobalt batteries, making it the safest choice for dense neighborhoods!")
        ]
    },
    {
        "sdg_id": 8,
        "title": "Ethical Merchant Charter & Guaranteed Safe Living-Wage Supply Chains",
        "content": (
            "We instituted an uncompromising Fair Trade and Labor Charter across all commercial corridors. Every participating "
            "merchant, supplier, and manufacturer must provide transparent minimum living wages, universal accident insurance, "
            "maximum 40-hour workweeks, and comprehensive safety gear. Businesses that comply receive prime marketplace locations "
            "and low-interest financing; exploiters are permanently banned."
        ),
        "tags": "decent-work,fair-trade,worker-rights,living-wage,economic-growth",
        "comments": [
            ("Xie Lian", "Setting high ethical standards for merchant routes proves that commerce and compassion can thrive together harmoniously."),
            ("Hua Cheng", "Greed and worker exploitation rot an economy from within. Fair trade is the only system worth defending."),
            ("Lan Wangji", "Strict institutional standards paired with equitable enforcement maintain justice and dignity for the working class.")
        ]
    },
    {
        "sdg_id": 9,
        "title": "Earthquake-Resilient Steel-Arch Infrastructure & Resilient Transit Corridors",
        "content": (
            "Mountain roads and transport arteries are constantly threatened by seismic tremors and rockfalls. We engineered "
            "flexible, high-tensile steel arch tunnels and rockfall catchment canopies along high-risk transport corridors. "
            "The infrastructure incorporates embedded strain-gauge sensors that broadcast real-time telemetry to prevent disasters "
            "before they occur, keeping remote communities continuously connected to regional lifelines."
        ),
        "tags": "infrastructure,resilient-transit,innovation,smart-sensors,engineering",
        "comments": [
            ("Xie Lian", "The protective rockfall canopies kept the mountain pass completely open during last week's tremors! Outstanding engineering, San Lang."),
            ("Hua Cheng", "Every bolt and arch was engineered to withstand the strongest quakes. Gege and the people can travel safely without worry."),
            ("Perseus", "Smart sensor telemetry on structural arches is the gold standard for predictive disaster maintenance.")
        ]
    },
    {
        "sdg_id": 10,
        "title": "Universal Dignity Stipend & Equal Legal Representation for Displaced Peoples",
        "content": (
            "Systemic inequality forces migrant workers, refugees, and displaced communities to the fringes of society without "
            "legal recourse or economic footing. We established the Universal Dignity Trust: an unconditional monthly stipend "
            "paired with full pro-bono legal advocacy in employment disputes, housing rights, and citizenship recognition. "
            "Over 1,200 displaced families now live with legal protections, dignified housing, and thriving livelihoods."
        ),
        "tags": "reduced-inequalities,social-justice,refugee-support,equal-rights,dignity",
        "comments": [
            ("Xie Lian", "Treating every displaced traveler with honor and legal equality heals wounds that wars and poverty left behind. Thank you, San Lang."),
            ("Hua Cheng", "No one who seeks shelter in our lands will ever be second-class. Everyone stands under the same sky of dignity."),
            ("Lan Wangji", "Protecting the vulnerable and upholding universal legal rights fulfills the highest calling of righteous governance.")
        ]
    },
    {
        "sdg_id": 11,
        "title": "Zero-Emission Autonomous District Logistics & Passive Thermal Shaded Arcades",
        "content": (
            "Urban vehicle congestion poisons air quality and creates dangerous pedestrian corridors. We redesigned the central "
            "marketplace into a fully pedestrianized, passive-air-cooled district. All commercial freight is handled by subterranean "
            "electric cargo shuttles, while above-ground pedestrian arcades feature shaded colonnades, misting fountains, and "
            "permeable stone pavers that absorb heavy rainwater run-off."
        ),
        "tags": "sustainable-cities,urban-design,clean-transit,air-quality,pedestrian-safety",
        "comments": [
            ("Ryle", "Subterranean freight shuttles completely eliminate diesel delivery trucks from pedestrian walking zones! A masterclass in urban planning."),
            ("Hua Cheng", "A great marketplace should feel like a serene festival, not a noisy traffic jam. The air is fresh and peaceful now."),
            ("Xie Lian", "Families and elderly people walk freely through the arcades now without fear of speeding carts. It is wonderful, San Lang!")
        ]
    },
    {
        "sdg_id": 12,
        "title": "Zero-Landfill Circular Foundry & High-Value Industrial Scrap Reclamation",
        "content": (
            "Industrial manufacturing too often operates on a destructive linear model: extract, produce, discard. We redesigned "
            "our manufacturing and metalworks into a 100% closed-loop circular facility. Every scrap of copper, iron slag, "
            "ceramic mold, and industrial oil is recaptured, refined, and reintroduced into production. We have achieved zero waste "
            "sent to landfill for sixteen consecutive months, proving heavy industry can operate with zero environmental destruction."
        ),
        "tags": "responsible-consumption,circular-economy,zero-waste,industrial-ecology,recycling",
        "comments": [
            ("Ace", "Zero landfill for 16 consecutive months in heavy metallurgy is unprecedented! That saves immense raw mining extraction."),
            ("Hua Cheng", "Wasting resources is simply sloppy craft. True mastery extracts maximum value while leaving zero scars upon the earth."),
            ("Xie Lian", "Showing that heavy industry can honor the environment will inspire manufacturers across the realm to follow suit.")
        ]
    },
    {
        "sdg_id": 13,
        "title": "Deep-Desert Green Sand Stabilization Belt & Halophyte Drought Barrier",
        "content": (
            "Desertification threatens to swallow fertile river valleys and displace farming communities. We mobilized heavy "
            "irrigation engineering to establish a 40-kilometer green vegetative defense wall. Using deep drip networks fed by "
            "treated water and salt-tolerant halophyte shrubbery, we anchored shifting sand dunes, reduced dust storms by 74%, "
            "and reclaimed 8,000 hectares of arable frontier."
        ),
        "tags": "climate-action,desertification,sand-stabilization,climate-resilience,afforestation",
        "comments": [
            ("Azazel", "Halophyte dune stabilization creates a living biological shield against desert encroachment. Outstanding climate adaptation."),
            ("Hua Cheng", "The sands have halted. The frontier farming villages are safe from sandstorms permanently."),
            ("Xie Lian", "Seeing green shoots thriving where there was once only barren sand is a miracle of perseverance and care, San Lang!")
        ]
    },
    {
        "sdg_id": 14,
        "title": "High-Speed Ecological Patrol Fleet & Ocean Ghost Net Reclamation Taskforce",
        "content": (
            "Abandoned nylon fishing nets ('ghost nets') drift through marine reserves for decades, suffocating coral reefs, "
            "sea turtles, dolphins, and fish stocks. We funded and deployed three solar-hybrid rapid intervention vessels equipped "
            "with sonar and hydraulic net retrieval arms. To date, our maritime crews have removed 140 tons of submerged ghost nets, "
            "clearing critical marine breeding sanctuaries and recycling the retrieved nylon into durable industrial textiles."
        ),
        "tags": "life-below-water,marine-conservation,ghost-nets,ocean-cleanup,biodiversity",
        "comments": [
            ("Perseus", "Ghost nets are the deadliest silent killers in marine ecosystems. Removing 140 tons restores breeding grounds for hundreds of species!"),
            ("Hua Cheng", "The seas will not be treated as a dumping ground. Any vessel abandoning gear in protected waters will be held strictly accountable."),
            ("Xie Lian", "The sea turtles and dolphins are swimming safely through the reef channels again. A glorious achievement, San Lang.")
        ]
    },
    {
        "sdg_id": 15,
        "title": "Perpetual Old-Growth Forest Trust & Keystone Wildlife Migration Sanctuaries",
        "content": (
            "Centuries-old ancient forests cannot be replaced by commercial monoculture plantations. We acquired logging "
            "concessions across 120,000 acres of prime virgin forest and placed them into a perpetual, unalterable ecological trust. "
            "We established protected wildlife corridors connecting isolated mountain ranges, allowing endangered snow leopards, "
            "black bears, and mountain deer to migrate and breed without human conflict."
        ),
        "tags": "life-on-land,forest-conservation,old-growth,wildlife-corridors,biodiversity",
        "comments": [
            ("Yin Yue", "Perpetual ecological trusts permanently safeguard virgin biodiversity from short-sighted logging cycles. Exemplary!"),
            ("Hua Cheng", "These ancient trees have witnessed centuries. They will stand unmolested for centuries more under our protection."),
            ("Xie Lian", "Walking beneath those towering ancient pines fills the soul with reverence. Thank you for protecting them forever, San Lang.")
        ]
    },
    {
        "sdg_id": 16,
        "title": "Decentralized Public Ledger & Whistleblower Sanctuary for Institutional Integrity",
        "content": (
            "Corruption and bribery thrive in the dark corners of bureaucratic secrecy. We constructed an immutable, "
            "cryptographically audited public ledger where public contracts, municipal budgets, and judicial rulings are permanently "
            "recorded. We also established a fortified Whistleblower Sanctuary offering total physical protection and legal sanctuary "
            "to any brave citizen who exposes graft or abuse of power."
        ),
        "tags": "peace-justice,anti-corruption,transparency,whistleblower-protection,rule-of-law",
        "comments": [
            ("Lan Wangji", "An immutable public ledger combined with absolute sanctuary for truth-tellers upholds the highest virtue of justice. Profoundly respected."),
            ("Hua Cheng", "Corrupt officials rely on fear and leverage. When both are broken by unshakeable protection, the truth stands undefeated."),
            ("Xie Lian", "San Lang has given courage to honest people everywhere. When truth is protected, peace naturally blossoms.")
        ]
    },
    {
        "sdg_id": 17,
        "title": "Global Sustainable Development Sovereign Infrastructure Matching Fund",
        "content": (
            "Grassroots sustainability projects too often collapse because institutional financing is bogged down in bureaucratic "
            "red tape and exploitative conditionalities. We created an open sovereign matching fund: whenever a community, university, "
            "or village co-op develops a validated project addressing any of the 17 SDGs, our fund matches their resources 2-to-1 "
            "with zero debt and zero political interference. True partnership means empowering communities to lead."
        ),
        "tags": "partnerships,development-finance,multistakeholder,capacity-building,global-goals",
        "comments": [
            ("Xie Lian", "When resources are placed unconditionally into the hands of community leaders, what seemed impossible becomes reality. Thank you, San Lang!"),
            ("Hua Cheng", "Whatever Gege builds, the resources will always follow. Together, all 17 Sustainable Development Goals will be achieved."),
            ("Wei Wuxian", "This matching fund supercharges student and grassroots innovation! We can build clean tech across every village now!")
        ]
    }
]

def seed_huacheng_goals():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT id, username FROM users")
    user_map = {row[1]: row[0] for row in cursor.fetchall()}

    huacheng_id = user_map.get("Hua Cheng")
    if not huacheng_id:
        print("ERROR: Hua Cheng user not found!")
        return

    print("=" * 65)
    print("🔴 SEEDING 17 PROPOSALS BY HUA CHENG (SDG 1 TO 17)")
    print("=" * 65)

    for item in HUACHENG_ALL_SDGS:
        sdg_id = item["sdg_id"]
        title = item["title"]

        cursor.execute("SELECT id FROM posts WHERE title = ?", (title,))
        existing = cursor.fetchone()

        if existing:
            post_id = existing[0]
            print(f"  ✓ Post for SDG {sdg_id} already exists (ID: {post_id})")
        else:
            cursor.execute(
                "INSERT INTO posts (user_id, sdg_id, title, content, tags) VALUES (?, ?, ?, ?, ?)",
                (huacheng_id, sdg_id, title, item["content"], item["tags"])
            )
            post_id = cursor.lastrowid
            print(f"  + Added Post [SDG {sdg_id:02d}]: '{title[:40]}...' (ID: {post_id})")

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
    print("🎉 COMPLETED: Hua Cheng has now posted for all 17 Sustainable Development Goals!")
    print("=" * 65)

if __name__ == "__main__":
    seed_huacheng_goals()
