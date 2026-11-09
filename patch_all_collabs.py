import sqlite3
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

DB_PATH = "sdg_platform.db"
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

print("=" * 60)
print("STEP 1: Fix Hua Cheng joint post count")
print("=" * 60)

# Get all joint-collab posts under Xie Lian (user_id=17)
c.execute("""
    SELECT id, sdg_id, title, content, tags, created_at
    FROM posts
    WHERE tags LIKE '%joint-collaboration%' AND user_id=17
""")
collab_posts = c.fetchall()
print(f"Found {len(collab_posts)} joint-collab posts under Xie Lian")

added = 0
for (orig_id, sdg_id, title, content, tags, created_at) in collab_posts:
    c.execute("SELECT id FROM posts WHERE title=? AND user_id=16", (title,))
    if not c.fetchone():
        c.execute(
            "INSERT INTO posts (user_id, sdg_id, title, content, tags, created_at) VALUES (16, ?, ?, ?, ?, ?)",
            (sdg_id, title, content, tags, created_at)
        )
        new_id = c.lastrowid
        added += 1
        print(f"  + Added post #{new_id} for Hua Cheng: {title[:50]}")

        # Copy comments
        c.execute("SELECT user_id, content, created_at FROM comments WHERE post_id=?", (orig_id,))
        for (uid, ctext, cat) in c.fetchall():
            c.execute(
                "INSERT INTO comments (post_id, user_id, content, created_at) VALUES (?,?,?,?)",
                (new_id, uid, ctext, cat)
            )
    else:
        print(f"  ~ Skipped (already exists): {title[:50]}")

conn.commit()
print(f"Done! Added {added} posts for Hua Cheng.")

# --- Verify ---
c.execute("SELECT COUNT(*) FROM posts WHERE user_id=16")
print(f"Hua Cheng total posts now: {c.fetchone()[0]}")
c.execute("SELECT COUNT(*) FROM posts WHERE user_id=17")
print(f"Xie Lian total posts now: {c.fetchone()[0]}")

print()
print("=" * 60)
print("STEP 2: Add Luo Binghe + Shen Qingqiao (9 joint posts each)")
print("=" * 60)

# Check/create Luo Binghe
c.execute("SELECT id FROM users WHERE username='Luo Binghe'")
row = c.fetchone()
if row:
    luobinghe_id = row[0]
    print(f"Luo Binghe already exists, id={luobinghe_id}")
else:
    pw = generate_password_hash("Password123")
    c.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        ("Luo Binghe", "luobinghe@sustainability.org", pw)
    )
    luobinghe_id = c.lastrowid
    conn.commit()
    print(f"Created Luo Binghe, id={luobinghe_id}")

shenqingqiao_id = 13  # already exists

LS_POSTS = [
    (1,  "Luo-Shen Initiative: Zero Hunger Urban Farms",
     "Luo Binghe and Shen Qingqiao propose a network of vertical urban farms to eliminate food insecurity in dense city districts. By combining hydroponics, AI-driven resource allocation, and community volunteer programs, the initiative targets SDG 2 head-on.",
     "sdg2,vertical-farming,food-security,joint-collaboration,luo-shen-collab"),
    (3,  "Luo-Shen Health Bridges for Remote Communities",
     "A telemedicine and mobile clinic program designed by Luo Binghe and Shen Qingqiao to bring quality healthcare to rural and underserved populations. The system uses low-bandwidth video consultations and community health workers.",
     "sdg3,telemedicine,rural-health,joint-collaboration,luo-shen-collab"),
    (4,  "Equitable Learning Hubs: A Luo-Shen Blueprint",
     "Luo Binghe and Shen Qingqiao outline a learning hub model using recycled shipping containers as classrooms, solar-powered devices, and AI tutors — ensuring quality education regardless of geography or income.",
     "sdg4,education,learning-hubs,joint-collaboration,luo-shen-collab"),
    (7,  "Clean Energy Microgrids for Informal Settlements",
     "This joint proposal by Luo Binghe and Shen Qingqiao details the deployment of solar-powered microgrids in informal settlements, cutting reliance on diesel generators and reducing energy poverty.",
     "sdg7,microgrid,solar,joint-collaboration,luo-shen-collab"),
    (8,  "Green Jobs Pipeline: Luo-Shen Economic Model",
     "Luo Binghe and Shen Qingqiao propose a structured pipeline linking vocational training centers to green industry employers, targeting youth unemployment and sustainable economic growth simultaneously.",
     "sdg8,green-jobs,youth-employment,joint-collaboration,luo-shen-collab"),
    (11, "Resilient Neighborhoods: Smart Urban Planning",
     "A community-driven urban planning framework co-authored by Luo Binghe and Shen Qingqiao that uses participatory GIS mapping, climate-resilient architecture, and smart waste management to build inclusive cities.",
     "sdg11,urban-planning,smart-city,joint-collaboration,luo-shen-collab"),
    (13, "Carbon Drawdown Cooperative: Luo-Shen Strategy",
     "Luo Binghe and Shen Qingqiao propose a regional cooperative for carbon drawdown — reforestation drives, biochar soil amendment, and community carbon credits that incentivize rural farmers to adopt climate-friendly practices.",
     "sdg13,carbon,climate-action,joint-collaboration,luo-shen-collab"),
    (15, "Watershed Restoration & Biodiversity Index",
     "This collaborative idea from Luo Binghe and Shen Qingqiao establishes local watershed restoration committees with AI-driven biodiversity monitoring, ensuring rivers and forests are protected and restored sustainably.",
     "sdg15,biodiversity,watershed,joint-collaboration,luo-shen-collab"),
    (17, "Cross-Sector SDG Financing Framework",
     "Luo Binghe and Shen Qingqiao propose a blended-finance model that pairs government grants, impact investors, and community bonds to fund multi-SDG projects — a replicable template for global partnership.",
     "sdg17,finance,partnerships,joint-collaboration,luo-shen-collab"),
]

# Alternate: 5 posts under Luo Binghe, 4 under Shen Qingqiao (then mirror)
ls_added = 0
base_time = datetime(2025, 8, 1)

for i, (sdg_id, title, content, tags) in enumerate(LS_POSTS):
    # Decide primary author — alternate
    primary = luobinghe_id if i % 2 == 0 else shenqingqiao_id
    secondary = shenqingqiao_id if i % 2 == 0 else luobinghe_id
    pname = "Luo Binghe" if primary == luobinghe_id else "Shen Qingqiao"
    sname = "Shen Qingqiao" if primary == luobinghe_id else "Luo Binghe"

    post_time = base_time + timedelta(days=i*4)

    for author_id in [primary, secondary]:
        c.execute("SELECT id FROM posts WHERE title=? AND user_id=?", (title, author_id))
        if c.fetchone():
            print(f"  ~ Skipped (exists): {title[:45]} for user {author_id}")
            continue
        c.execute(
            "INSERT INTO posts (user_id, sdg_id, title, content, tags, created_at) VALUES (?,?,?,?,?,?)",
            (author_id, sdg_id, title, content, tags, post_time.isoformat())
        )
        pid = c.lastrowid
        ls_added += 1

        # Add cross-comments
        comments = [
            (secondary, f"This is an amazing idea! I fully support this initiative on SDG {sdg_id}. - {sname}"),
            (secondary, f"Let's move forward together on this. I can contribute my expertise in sustainability frameworks!"),
            (primary,  f"Exactly! This joint effort between us can truly make a difference at the community level."),
        ]
        for (uid, ctext) in comments:
            c.execute(
                "INSERT INTO comments (post_id, user_id, content, created_at) VALUES (?,?,?,?)",
                (pid, uid, ctext, (post_time + timedelta(hours=random.randint(1,12))).isoformat())
            )

conn.commit()
print(f"Added {ls_added} posts for Luo Binghe + Shen Qingqiao collaboration")

c.execute("SELECT COUNT(*) FROM posts WHERE user_id=?", (luobinghe_id,))
print(f"Luo Binghe total posts: {c.fetchone()[0]}")
c.execute("SELECT COUNT(*) FROM posts WHERE user_id=?", (shenqingqiao_id,))
print(f"Shen Qingqiao total posts: {c.fetchone()[0]}")

print()
print("=" * 60)
print("STEP 3: Add Lan Wangji + Wei Wuxian (9 joint posts each)")
print("=" * 60)

lanwangji_id = 14
weiwuxian_id = 15

LW_POSTS = [
    (7,  "Lan-Wei Clean Energy Revolution: Community Solar Co-ops",
     "Lan Wangji and Wei Wuxian propose community-owned solar cooperatives where neighborhoods collectively own solar arrays, share energy profits, and reinvest in local clean energy projects. A bottom-up approach to SDG 7.",
     "sdg7,solar,community,joint-collaboration,lan-wei-collab"),
    (9,  "Open-Source Infrastructure for Sustainable Industry",
     "Wei Wuxian and Lan Wangji co-propose open-source blueprints for small-scale sustainable manufacturing — shared toolkits for communities to build green infrastructure locally using recycled materials.",
     "sdg9,open-source,infrastructure,joint-collaboration,lan-wei-collab"),
    (13, "Youth Climate Action Networks: Lan-Wei Framework",
     "Lan Wangji and Wei Wuxian outline a structured framework to organize youth-led climate action chapters in every district, combining Lan Wangji's systematic planning and Wei Wuxian's creative grassroots mobilization.",
     "sdg13,youth,climate,joint-collaboration,lan-wei-collab"),
    (16, "Transparent Governance via Civic Tech Platforms",
     "This joint initiative by Lan Wangji and Wei Wuxian proposes open-data civic platforms where local governments publish decisions, budgets, and outcomes in real time — strengthening institutions and public trust.",
     "sdg16,governance,civic-tech,joint-collaboration,lan-wei-collab"),
    (15, "Rewilding Urban Spaces: Lan-Wei Green Corridors",
     "Lan Wangji and Wei Wuxian propose converting underused urban land into biodiversity corridors — planting native species, restoring wetlands, and linking parks to form ecological networks within cities.",
     "sdg15,rewilding,biodiversity,joint-collaboration,lan-wei-collab"),
    (4,  "Peer Learning Academies for Climate Literacy",
     "Wei Wuxian and Lan Wangji co-design a peer-to-peer teaching model for climate literacy in secondary schools — older students mentor younger ones using gamified sustainability modules and real-world projects.",
     "sdg4,climate-literacy,peer-learning,joint-collaboration,lan-wei-collab"),
    (6,  "Smart Water Monitoring Network: Lan-Wei Blueprint",
     "Lan Wangji and Wei Wuxian design a low-cost IoT sensor network for monitoring water quality in rivers and reservoirs, with real-time dashboards accessible to communities and regulators alike.",
     "sdg6,water-quality,IoT,joint-collaboration,lan-wei-collab"),
    (1,  "Zero-Poverty Digital Safety Nets",
     "A digital-first poverty safety net designed by Lan Wangji and Wei Wuxian — mobile-based benefit delivery, AI-driven eligibility checks, and transparent fund tracking to ensure no one falls through the cracks.",
     "sdg1,poverty,digital,joint-collaboration,lan-wei-collab"),
    (17, "Lan-Wei Global Innovation Exchange Network",
     "Lan Wangji and Wei Wuxian propose a global network connecting student innovators across countries to co-develop SDG solutions, share resources, and showcase impact through an open online platform.",
     "sdg17,innovation,global,joint-collaboration,lan-wei-collab"),
]

lw_added = 0
base_time_lw = datetime(2025, 9, 1)

lw_comments_a = [
    "An excellent framework. I'll contribute the technical documentation and systematic implementation plan.",
    "Precisely. We should also integrate monitoring metrics from the UN SDG indicator framework.",
    "I concur. Let us proceed with the pilot design phase without delay.",
]
lw_comments_b = [
    "YESSS!! This is exactly what we need! Lan Zhan, you're a genius for thinking of this!",
    "Okay okay hear me out — what if we also add a fun leaderboard to track community participation? Make it exciting!",
    "Let's GO! I'll rally all the student groups I know. This is going to be legendary!!",
]

for i, (sdg_id, title, content, tags) in enumerate(LW_POSTS):
    primary = lanwangji_id if i % 2 == 0 else weiwuxian_id
    secondary = weiwuxian_id if i % 2 == 0 else lanwangji_id

    post_time = base_time_lw + timedelta(days=i*4)

    for author_id in [primary, secondary]:
        c.execute("SELECT id FROM posts WHERE title=? AND user_id=?", (title, author_id))
        if c.fetchone():
            print(f"  ~ Skipped (exists): {title[:45]}")
            continue
        c.execute(
            "INSERT INTO posts (user_id, sdg_id, title, content, tags, created_at) VALUES (?,?,?,?,?,?)",
            (author_id, sdg_id, title, content, tags, post_time.isoformat())
        )
        pid = c.lastrowid
        lw_added += 1

        # Lan Wangji = formal, Wei Wuxian = energetic
        lan_comm = lw_comments_a[i % 3]
        wei_comm = lw_comments_b[i % 3]
        for (uid, ctext) in [(lanwangji_id, lan_comm), (weiwuxian_id, wei_comm)]:
            c.execute(
                "INSERT INTO comments (post_id, user_id, content, created_at) VALUES (?,?,?,?)",
                (pid, uid, ctext, (post_time + timedelta(hours=random.randint(1,10))).isoformat())
            )

conn.commit()
print(f"Added {lw_added} posts for Lan Wangji + Wei Wuxian collaboration")

c.execute("SELECT COUNT(*) FROM posts WHERE user_id=?", (lanwangji_id,))
print(f"Lan Wangji total posts: {c.fetchone()[0]}")
c.execute("SELECT COUNT(*) FROM posts WHERE user_id=?", (weiwuxian_id,))
print(f"Wei Wuxian total posts: {c.fetchone()[0]}")

print()
print("=" * 60)
print("FINAL LEADERBOARD CHECK")
print("=" * 60)
c.execute("""
    SELECT u.username, COUNT(p.id) as cnt
    FROM users u
    LEFT JOIN posts p ON p.user_id = u.id
    GROUP BY u.id, u.username
    ORDER BY cnt DESC
    LIMIT 15
""")
for row in c.fetchall():
    print(f"  {row[0]}: {row[1]} posts")

conn.close()
print("\nAll done! Patch complete.")
