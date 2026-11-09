r"""
Seed 17 comprehensive sustainability proposals by Xie Lian,
covering every single United Nations Sustainable Development Goal (SDG 1 to 17),
complete with supportive comments from Hua Cheng (San Lang), Wei Wuxian, and Lan Wangji.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdg_platform.db")

XIELIAN_ALL_SDGS = [
    {
        "sdg_id": 1,
        "title": "Community Warming Centers & Dignity Kits for Homeless Individuals",
        "content": (
            "No human being should have to sleep unprotected in freezing weather without basic dignity. "
            "We established community warming hubs in renovated communal halls. Beyond providing safe, "
            "warm sleeping spaces, we distribute Dignity Kits containing clean socks, thermal blankets, "
            "sanitary products, and warm ginger tea. We also connect guests with local caseworkers for "
            "housing and livelihood reintegration."
        ),
        "tags": "no-poverty,homelessness,dignity,social-protection,community-aid",
        "comments": [
            ("Hua Cheng", "Gege's compassion always reaches those the world forgets. I have sent two warm transport vans and unlimited thermal blankets for the warming centers."),
            ("Xie Lian", "San Lang, thank you so much! Having reliable transport to bring elderly people out of the cold tonight will save lives."),
            ("Wei Wuxian", "This is truly touching, Your Highness. We can also set up a small tea boiler using our clean biomass stove so hot water is always ready!")
        ]
    },
    {
        "sdg_id": 2,
        "title": "Community Grain Preservation & Zero-Waste Surplus Kitchen Network",
        "content": (
            "Food insecurity and food waste can solve each other if logistics are organized with care. "
            "We partner with 16 neighborhood bakeries, farming co-ops, and local markets to collect unsold "
            "surplus grains and vegetables. Our community kitchen turns these into 500 nutritious, steaming "
            "meals every day for low-income seniors and children, keeping tons of edible produce out of landfills."
        ),
        "tags": "zero-hunger,food-rescue,community-kitchen,food-security,mutual-aid",
        "comments": [
            ("Hua Cheng", "Whatever kitchen supplies, storage, or fresh grain Gege requires, the warehouse is yours. The food you serve brings real warmth."),
            ("Xie Lian", "Thank you, San Lang. When everyone sits together at the table, no one feels alone."),
            ("Lan Wangji", "Feeding the hungry without discrimination is the highest form of service. Well organized.")
        ]
    },
    {
        "sdg_id": 3,
        "title": "Mobile Herbal & Preventive Health Check-Up Clinics for Mountain Villages",
        "content": (
            "Elderly villagers living far from district hospitals often delay seeking care until treatable "
            "ailments become severe. We organized a monthly mobile health van staffed by volunteer nurses "
            "and traditional herbalists. We offer free blood pressure checks, diabetes screening, acupuncture, "
            "and clean wound dressing. Prevention and regular check-ups bring health security to remote elders."
        ),
        "tags": "good-health,preventive-healthcare,rural-medicine,well-being,elderly-care",
        "comments": [
            ("Hua Cheng", "I have arranged for the rarest medicinal herbs and sterile bandages to be delivered every month without interruption."),
            ("Xie Lian", "San Lang is always so dependable! Simple herbal compresses have brought so much relief to the elderly villagers' joint pain."),
            ("Lan Wangji", "Preventive medicine preserves life. Gusu Medical disciples are ready to volunteer for the upcoming clinical rotation.")
        ]
    },
    {
        "sdg_id": 4,
        "title": "Evening Lantern Reading Circles & Open Storybook Libraries for Rural Children",
        "content": (
            "Every child deserves the joy of reading and the wonder of learning. For children whose parents work "
            "long hours in the fields, we opened an evening lantern reading hall at the Puqi Shrine. Volunteers read "
            "stories, assist with homework, and teach basic literacy and numeracy. We have collected over 1,200 children's "
            "books and textbooks that students can borrow freely."
        ),
        "tags": "quality-education,literacy,children-education,open-library,community-learning",
        "comments": [
            ("Hua Cheng", "Gege reading stories by lantern light is a sight of pure serenity. I have commissioned 500 illustrated classical history books for the children."),
            ("Xie Lian", "The children were overjoyed to see the beautiful illustrations, San Lang! They spent hours reading today."),
            ("Shen Qingqiao", "We can pair your lantern library with our offline digital knowledge tablets so students can also learn science and mathematics!")
        ]
    },
    {
        "sdg_id": 5,
        "title": "Safe Shelter & Cooperative Weaving Workshops for Women's Economic Independence",
        "content": (
            "True empowerment requires both physical safety and financial independence. We renovated a quiet cottage "
            "into a transitional sanctuary for women and girls facing domestic distress or destitution. We established "
            "a cooperative textile and herbal soap workshop where residents earn fair wages, master financial literacy, "
            "and regain their self-worth in a nurturing, sisterly environment."
        ),
        "tags": "gender-equality,female-empowerment,economic-independence,safe-shelter,vocational-training",
        "comments": [
            ("Hua Cheng", "A safe haven where no one can ever threaten them. Any merchant attempting to buy their textiles below fair market value will answer to me."),
            ("Xie Lian", "Haha, San Lang, let us conduct business with fairness and kindness. The women's handwoven scarves sold out completely at the town fair!"),
            ("Ace", "Economic autonomy is the single biggest factor in breaking cycles of domestic vulnerability. Truly inspiring work.")
        ]
    },
    {
        "sdg_id": 6,
        "title": "Natural Bamboo-Gravity Sand Biofilters for Community Drinking Wells",
        "content": (
            "Clean drinking water is the source of all life. During the monsoon season, surface runoff contaminates "
            "shallow village wells, causing gastrointestinal illnesses. We built low-cost, multi-stage bio-sand and "
            "activated biochar filters housed in bamboo piping. Gravity does all the work—no electricity is required. "
            "Water testing confirmed 99.4% removal of suspended bacteria and turbidity."
        ),
        "tags": "clean-water,sanitation,sand-filter,gravity-filtration,water-purification",
        "comments": [
            ("Jing Han", "The layered bio-sand with biochar is mathematically optimal for pathogen adsorption! Excellent, accessible engineering."),
            ("Hua Cheng", "Simple, elegant, and entirely non-reliant on brittle infrastructure. Exactly like Gege."),
            ("Wei Wuxian", "Your Highness, if we add a small pre-settling sedimentation tank, the sand filters will last twice as long before needing cleaning!")
        ]
    },
    {
        "sdg_id": 7,
        "title": "Solar Lantern Cooperative & Battery Sharing Hub for Forest Dwellers",
        "content": (
            "Living deep in the forested foothills, many craftspeople and gathering families rely on dangerous kerosene "
            "torches that emit harmful smoke. We installed a central solar charging pavilion in the village square with "
            "30 portable solar lanterns. Residents borrow charged lanterns for evening studies, weaving, and night travel, "
            "returning depleted batteries to recharge under the morning sun."
        ),
        "tags": "clean-energy,solar-power,off-grid,solar-lanterns,rural-energy",
        "comments": [
            ("Hua Cheng", "Silver lanterns under the night sky. The forest trails are bright and safe now because of you, Gege."),
            ("Wei Wuxian", "Kerosene soot causes so much lung damage. Switching to solar lanterns immediately improves both Clean Energy (SDG 7) and Good Health (SDG 3)!"),
            ("Xie Lian", "Yes! Seeing the children walking safely home from evening classes with their little solar lights made my heart so full.")
        ]
    },
    {
        "sdg_id": 8,
        "title": "Traditional Craft Fair-Wage Guild & Sustainable Bamboo Worker Cooperatives",
        "content": (
            "Middlemen frequently exploit rural bamboo carvers and straw weavers, paying pennies while reselling in cities "
            "at massive markups. We organized a cooperative guild that directly links 45 artisanal families with ethical buyers. "
            "We instituted safety protocols for harvesting, guaranteed minimum living wages, and an emergency healthcare fund. "
            "Workers now earn 300% more while preserving centuries-old cultural craftsmanship."
        ),
        "tags": "decent-work,fair-trade,economic-growth,craft-guild,living-wage",
        "comments": [
            ("Hua Cheng", "Any marketplace that exploits honest labor has no place standing. Gege's fair guild model should be expanded to all regional trading routes."),
            ("Lan Wangji", "Fair wages and safe labor practices bring stability and harmony to society. Fully supportive."),
            ("Xie Lian", "The craftspeople take such deep pride in their work when they know their families are secure and respected.")
        ]
    },
    {
        "sdg_id": 9,
        "title": "Resilient Stone Arch Footbridges and Communal Tool Repair Libraries",
        "content": (
            "During seasonal floods, wooden footbridges wash away, cutting off students from schools and farmers from markets. "
            "We collaborated with local masons to build durable, interlocking stone arch bridges using native limestone. "
            "Next to the crossing, we opened a communal 'Tool Library' where anyone can borrow shovels, masonry trowels, "
            "and wheelbarrows, emphasizing maintenance and community infrastructure resilience."
        ),
        "tags": "infrastructure,resilient-bridges,tool-library,rural-access,innovation",
        "comments": [
            ("Hua Cheng", "The bridge was built with care and precision; it will stand strong for centuries. I have inspected every arch stone myself."),
            ("Perseus", "Interlocking stone arches withstand hydrodynamic flood pressure far better than concrete beams. Brilliant choice of traditional engineering!"),
            ("Xie Lian", "San Lang, the children crossed the stream safely this morning even after heavy rains! The masons were so proud.")
        ]
    },
    {
        "sdg_id": 10,
        "title": "Universal Accessibility Ramps and Tactile Pathways for Community Shrines & Halls",
        "content": (
            "Public places, town squares, and shrines should welcome every individual regardless of mobility or physical ability. "
            "We rebuilt the steep staircases of Puqi Shrine and the village community center, adding gentle earthen ramps with "
            "sturdy bamboo handrails and textured stone guide strips for visually impaired visitors. Equality means ensuring no "
            "door is closed to anyone."
        ),
        "tags": "reduced-inequalities,accessibility,universal-design,disability-inclusion,equity",
        "comments": [
            ("Hua Cheng", "Gege has always welcomed everyone, high or low, whole or injured. The threshold belongs to all."),
            ("Lan Wangji", "Inclusive public infrastructure embodies the virtue of universal benevolence. Truly exemplary."),
            ("Xie Lian", "An elderly grandmother in a wooden wheelchair was able to visit our courtyard for the first time in ten years. Her smile was unforgettable.")
        ]
    },
    {
        "sdg_id": 11,
        "title": "Communal Courtyard Green Spaces and Traditional Earthen Heritage Restoration",
        "content": (
            "As towns expand, historic earthen homes and open public squares are often neglected or paved over with heat-retaining "
            "asphalt. We launched a neighborhood restoration initiative to re-plaster traditional clay and straw dwellings, plant "
            "shady persimmon and willow trees in shared courtyards, and install community benches. These green courtyards reduce "
            "summer heat while fostering vibrant neighborly connection."
        ),
        "tags": "sustainable-cities,urban-greening,cultural-heritage,community-spaces,cooling",
        "comments": [
            ("Ryle", "Urban green spaces and tree canopy coverage are the best natural defense against the urban heat island effect!"),
            ("Hua Cheng", "Puqi Shrine's courtyard has always been the most tranquil place in the three realms. The persimmon trees are blooming beautifully."),
            ("Xie Lian", "Neighbors now gather every evening under the willows to drink tea and share news. The air is so much cooler.")
        ]
    },
    {
        "sdg_id": 12,
        "title": "Mending & Upcycling Cloth Exchange: The Art of Making What Is Worn Beautiful Again",
        "content": (
            "In a world increasingly driven by throwaway consumerism, we celebrate the virtue of repairing and mending. "
            "Our weekly workshop teaches sashiko visible mending, natural indigo dyeing for stained garments, and upcycling "
            "worn fabric remnants into patchwork quilts and sturdy market bags. Nothing that can be repaired or repurposed "
            "should ever be discarded into a trash heap."
        ),
        "tags": "responsible-consumption,textile-upcycling,repair-culture,zero-waste,circular-economy",
        "comments": [
            ("Ace", "Visible mending turns a repair into a work of art! This is the cultural foundation of the circular economy."),
            ("Hua Cheng", "Gege's white cultivation robes mended with careful needlework have always held more dignity than silk brocade in a royal court."),
            ("Xie Lian", "Haha, thank you San Lang! A patched robe carries memories and history. The children loved stitching colorful butterflies over their torn knees.")
        ]
    },
    {
        "sdg_id": 13,
        "title": "Terraced Mountain Windbreaks & Native Vegetative Riparian Buffers for Climate Resilience",
        "content": (
            "Extreme weather and sudden downpours trigger devastating landslides on deforested hillsides. We organized "
            "community planting along vulnerable slope contours. By intercropping deep-rooted vetiver grass, native bamboo, "
            "and mulberry trees, we stabilized 12 hectares of mountainside. The root systems absorb heavy rainfall, prevent soil "
            "loss, and store carbon naturally."
        ),
        "tags": "climate-action,landslide-prevention,climate-adaptation,soil-conservation,ecosystem-resilience",
        "comments": [
            ("Azazel", "Nature-based solutions for slope stability are far superior to concrete retaining walls in terms of long-term lifecycle emissions."),
            ("Hua Cheng", "The roots have locked the soil firmly. Even in the worst storm, Gege's hill will not slide an inch."),
            ("Wei Wuxian", "Vetiver grass roots go down 3 meters deep! That forms an underground web that holds the entire slope together.")
        ]
    },
    {
        "sdg_id": 14,
        "title": "Sacred Stream Restoration: Banning Harmful Chemical Runoff & Protecting River Otters",
        "content": (
            "Freshwater streams flow directly into the sea, carrying whatever pollution we introduce. When local dyeing "
            "workshops released harsh chemical effluents into the creek, the fish died and the river otters disappeared. "
            "We worked with the village elders to establish an ecological stream charter, created wetland reed beds that absorb "
            "excess nutrients, and restored clean riverbanks where freshwater life can thrive again."
        ),
        "tags": "life-below-water,river-restoration,wetland-filtration,aquatic-life,waterways",
        "comments": [
            ("Perseus", "Stream health directly determines ocean health. Protecting upstream rivers stops downstream dead zones before they start!"),
            ("Hua Cheng", "The creek water is clear enough to see the river pebbles now. Small silver minnows were swimming near the shrine bridge today."),
            ("Xie Lian", "Yes! Two young river otters were playing near the willow tree this morning. Nature returns when we give it room to heal.")
        ]
    },
    {
        "sdg_id": 15,
        "title": "Puqi Forest Grove Sanctuary & Injured Wildlife Rehabilitation Haven",
        "content": (
            "All creatures that share the land deserve compassion and shelter. We designated the 30-acre forest grove "
            "surrounding the shrine as a protected natural refuge. We banned bird-trapping and poaching, built roosting "
            "boxes for barn owls to naturally control agricultural rodents, and established an infirmary for injured foxes, "
            "swallows, and stray animals. Living in harmony with land means defending every living voice."
        ),
        "tags": "life-on-land,wildlife-sanctuary,biodiversity,animal-welfare,forest-conservation",
        "comments": [
            ("Yin Yue", "Using barn owls for biological rodent control protects crops without any toxic chemical rodenticides. A model ecological sanctuary!"),
            ("Hua Cheng", "Whatever creatures Gege takes under his care are under my protection as well. No poacher will ever dare set foot there."),
            ("Lan Wangji", "Compassion extending to all sentient life on land is righteous and noble. Gusu Lan stands in solidarity.")
        ]
    },
    {
        "sdg_id": 16,
        "title": "Restorative Community Mediation Circles & Peaceful Dispute Resolution",
        "content": (
            "Courts and punishments often deepen hatred, leaving bitter wounds that tear neighborhoods apart. We founded a "
            "Peace Pavilion where neighbors in conflict—over water rights, land borders, or broken debts—sit together with "
            "trusted community elders. Through patient listening, respectful restitution, and mutual forgiveness, 94 disputes "
            "have been resolved peacefully this year without a single lawsuit or act of violence."
        ),
        "tags": "peace-justice,conflict-resolution,restorative-justice,peaceful-communities,strong-institutions",
        "comments": [
            ("Hua Cheng", "People who were once ready to duel left the pavilion sharing a pot of tea. Gege's patience can calm the fiercest hatred."),
            ("Lan Wangji", "Restorative justice repairs the fabric of human trust rather than merely administering punitive force. Truly profound."),
            ("Xie Lian", "When you give people space to be heard without fear, they almost always choose reconciliation over conflict.")
        ]
    },
    {
        "sdg_id": 17,
        "title": "Cross-Sector Regional Alliance for Grassroots Sustainable Development",
        "content": (
            "No single village, scholar, or organization can achieve the 17 Sustainable Development Goals alone. We formed "
            "an open cooperative network linking universities, craft cooperatives, agricultural associations, and voluntary "
            "student aid teams across five regions. By freely sharing open blueprints, volunteer networks, and resource registries, "
            "we ensure that successful sustainability models multiply rapidly across communities."
        ),
        "tags": "partnerships,collaboration,multistakeholder,capacity-building,open-knowledge",
        "comments": [
            ("Hua Cheng", "Gege has united scholars, craftsmen, merchants, and common people under one banner of peace. All 17 goals are within reach."),
            ("Wei Wuxian", "Count our engineering team in for all future regional technology transfer and solar workshops!"),
            ("Lan Wangji", "Gusu Lan will contribute educational literature and institutional governance frameworks. United for the common good."),
            ("Xie Lian", "With everyone working hand in hand, what seems impossible becomes a reality. Thank you all from the bottom of my heart.")
        ]
    }
]

def seed_xielian_goals():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Get User IDs
    cursor.execute("SELECT id, username FROM users")
    user_map = {row[1]: row[0] for row in cursor.fetchall()}

    xielian_id = user_map.get("Xie Lian")
    if not xielian_id:
        print("ERROR: Xie Lian user not found!")
        return

    print("=" * 65)
    print("🌸 SEEDING 17 PROPOSALS BY XIE LIAN (SDG 1 TO 17)")
    print("=" * 65)

    for item in XIELIAN_ALL_SDGS:
        sdg_id = item["sdg_id"]
        title = item["title"]

        # Check if this exact post already exists
        cursor.execute("SELECT id FROM posts WHERE title = ?", (title,))
        existing = cursor.fetchone()

        if existing:
            post_id = existing[0]
            print(f"  ✓ Post for SDG {sdg_id} already exists (ID: {post_id})")
        else:
            cursor.execute(
                "INSERT INTO posts (user_id, sdg_id, title, content, tags) VALUES (?, ?, ?, ?, ?)",
                (xielian_id, sdg_id, title, item["content"], item["tags"])
            )
            post_id = cursor.lastrowid
            print(f"  + Added Post [SDG {sdg_id:02d}]: '{title[:40]}...' (ID: {post_id})")

        # Add supportive comments from Hua Cheng and others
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
    print("🎉 COMPLETED: Xie Lian has now posted for all 17 Sustainable Development Goals!")
    print("=" * 65)

if __name__ == "__main__":
    seed_xielian_goals()
