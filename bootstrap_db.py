"""
Idempotent database bootstrap for Render / fresh deployments.

1. Calls app.init_db() to ensure all tables + the dedicated Moderator account exist.
2. If the posts table is completely empty, seeds the community demo data and
   collaboration pairs using username lookups (never hardcoded IDs).
"""

import os
import random
import sqlite3
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash


def seed_joint_pairs(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    def get_uid(username):
        row = c.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
        return row[0] if row else None

    def ensure_user(username, email, password="Password123"):
        uid = get_uid(username)
        if uid is not None:
            return uid
        c.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, generate_password_hash(password)),
        )
        return c.lastrowid

    # 1. Mirror Xie Lian's 12 joint-collaboration posts onto Hua Cheng so both counts match
    xie_id = get_uid("Xie Lian")
    hua_id = get_uid("Hua Cheng")
    if xie_id and hua_id:
        collab_posts = c.execute(
            """
            SELECT id, sdg_id, title, content, tags, created_at
            FROM posts
            WHERE tags LIKE '%joint-collaboration%' AND user_id = ?
            """,
            (xie_id,),
        ).fetchall()
        for orig_id, sdg_id, title, content, tags, created_at in collab_posts:
            exists = c.execute(
                "SELECT id FROM posts WHERE title = ? AND user_id = ?",
                (title, hua_id),
            ).fetchone()
            if not exists:
                c.execute(
                    "INSERT INTO posts (user_id, sdg_id, title, content, tags, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (hua_id, sdg_id, title, content, tags, created_at),
                )
                new_id = c.lastrowid
                for uid, ctext, cat in c.execute(
                    "SELECT user_id, content, created_at FROM comments WHERE post_id = ?",
                    (orig_id,),
                ).fetchall():
                    c.execute(
                        "INSERT INTO comments (post_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
                        (new_id, uid, ctext, cat),
                    )

    # 2. Luo Binghe x Shen Qingqiao (9 joint posts)
    luo_id = ensure_user("Luo Binghe", "luobinghe@sustainability.org")
    shen_id = ensure_user("Shen Qingqiao", "shenqingqiao@sustainability.org")
    ls_posts = [
        (2, "Luo-Shen Initiative: Zero Hunger Urban Farms",
         "Luo Binghe and Shen Qingqiao propose vertical urban farms combining hydroponics, AI allocation, and community volunteers to tackle urban food insecurity.",
         "sdg2,vertical-farming,food-security,joint-collaboration,luo-shen-collab"),
        (3, "Luo-Shen Health Bridges for Remote Communities",
         "A telemedicine and mobile clinic program bringing quality healthcare to rural and underserved populations using low-bandwidth consultations.",
         "sdg3,telemedicine,rural-health,joint-collaboration,luo-shen-collab"),
        (4, "Equitable Learning Hubs: A Luo-Shen Blueprint",
         "Solar-powered learning hubs built from recycled containers with accessible digital tutors for underserved students.",
         "sdg4,education,learning-hubs,joint-collaboration,luo-shen-collab"),
        (7, "Clean Energy Microgrids for Informal Settlements",
         "Deploying solar-powered microgrids in informal settlements to reduce reliance on diesel generators and energy poverty.",
         "sdg7,microgrid,solar,joint-collaboration,luo-shen-collab"),
        (8, "Green Jobs Pipeline: Luo-Shen Economic Model",
         "Linking vocational training centers directly to green industry employers to reduce youth unemployment.",
         "sdg8,green-jobs,youth-employment,joint-collaboration,luo-shen-collab"),
        (11, "Resilient Neighborhoods: Smart Urban Planning",
         "Participatory GIS mapping, climate-resilient design, and smart waste management for inclusive cities.",
         "sdg11,urban-planning,smart-city,joint-collaboration,luo-shen-collab"),
        (13, "Carbon Drawdown Cooperative: Luo-Shen Strategy",
         "A regional cooperative combining reforestation, biochar soil amendment, and transparent community carbon credits.",
         "sdg13,carbon,climate-action,joint-collaboration,luo-shen-collab"),
        (15, "Watershed Restoration & Biodiversity Index",
         "Local watershed committees using AI biodiversity monitoring to protect and restore rivers and forests.",
         "sdg15,biodiversity,watershed,joint-collaboration,luo-shen-collab"),
        (17, "Cross-Sector SDG Financing Framework",
         "Blended finance combining public grants, impact investors, and community bonds to fund multi-SDG projects.",
         "sdg17,finance,partnerships,joint-collaboration,luo-shen-collab"),
    ]
    base_ls = datetime(2025, 8, 1)
    for i, (sdg_id, title, content, tags) in enumerate(ls_posts):
        post_time = base_ls + timedelta(days=i * 4)
        for author_id in (luo_id, shen_id):
            if c.execute("SELECT id FROM posts WHERE title = ? AND user_id = ?", (title, author_id)).fetchone():
                continue
            c.execute(
                "INSERT INTO posts (user_id, sdg_id, title, content, tags, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (author_id, sdg_id, title, content, tags, post_time.isoformat()),
            )
            pid = c.lastrowid
            c.execute(
                "INSERT INTO comments (post_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
                (pid, shen_id if author_id == luo_id else luo_id,
                 f"Strong framework for SDG {sdg_id} — ready to collaborate on the pilot!",
                 (post_time + timedelta(hours=random.randint(1, 12))).isoformat()),
            )

    # 3. Lan Wangji x Wei Wuxian (9 joint posts)
    lan_id = ensure_user("Lan Wangji", "lanwangji@sustainability.org")
    wei_id = ensure_user("Wei Wuxian", "weiwuxian@sustainability.org")
    lw_posts = [
        (7, "Lan-Wei Clean Energy Revolution: Community Solar Co-ops",
         "Neighborhood-owned solar cooperatives that share clean power savings and reinvest profits into local renewable projects.",
         "sdg7,solar,community,joint-collaboration,lan-wei-collab"),
        (9, "Open-Source Infrastructure for Sustainable Industry",
         "Open-source blueprints allowing small communities to build green infrastructure from recycled materials.",
         "sdg9,open-source,infrastructure,joint-collaboration,lan-wei-collab"),
        (13, "Youth Climate Action Networks: Lan-Wei Framework",
         "Structured district youth climate chapters pairing systematic planning with grassroots mobilization.",
         "sdg13,youth,climate,joint-collaboration,lan-wei-collab"),
        (16, "Transparent Governance via Civic Tech Platforms",
         "Open-data civic portals publishing local budgets, decisions, and outcomes in real time.",
         "sdg16,governance,civic-tech,joint-collaboration,lan-wei-collab"),
        (15, "Rewilding Urban Spaces: Lan-Wei Green Corridors",
         "Converting underused urban lots into native biodiversity corridors connecting city parks.",
         "sdg15,rewilding,biodiversity,joint-collaboration,lan-wei-collab"),
        (4, "Peer Learning Academies for Climate Literacy",
         "Peer-to-peer school academies where older students mentor younger learners with hands-on climate projects.",
         "sdg4,climate-literacy,peer-learning,joint-collaboration,lan-wei-collab"),
        (6, "Smart Water Monitoring Network: Lan-Wei Blueprint",
         "Low-cost IoT sensors tracking river and reservoir water quality with open community dashboards.",
         "sdg6,water-quality,iot,joint-collaboration,lan-wei-collab"),
        (1, "Zero-Poverty Digital Safety Nets",
         "Mobile-based benefit delivery and transparent tracking so vulnerable households receive timely support.",
         "sdg1,poverty,digital,joint-collaboration,lan-wei-collab"),
        (17, "Lan-Wei Global Innovation Exchange Network",
         "Connecting student innovators across countries to co-develop open SDG solutions.",
         "sdg17,innovation,global,joint-collaboration,lan-wei-collab"),
    ]
    base_lw = datetime(2025, 9, 1)
    for i, (sdg_id, title, content, tags) in enumerate(lw_posts):
        post_time = base_lw + timedelta(days=i * 4)
        for author_id in (lan_id, wei_id):
            if c.execute("SELECT id FROM posts WHERE title = ? AND user_id = ?", (title, author_id)).fetchone():
                continue
            c.execute(
                "INSERT INTO posts (user_id, sdg_id, title, content, tags, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (author_id, sdg_id, title, content, tags, post_time.isoformat()),
            )
            pid = c.lastrowid
            c.execute(
                "INSERT INTO comments (post_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
                (pid, lan_id,
                 "Well-structured plan. I will prepare the technical documentation and monitoring metrics.",
                 (post_time + timedelta(hours=2)).isoformat()),
            )
            c.execute(
                "INSERT INTO comments (post_id, user_id, content, created_at) VALUES (?, ?, ?, ?)",
                (pid, wei_id,
                 "Let's rally student teams and build the prototype right away!",
                 (post_time + timedelta(hours=5)).isoformat()),
            )

    conn.commit()
    conn.close()


def main():
    import app as sdg_app

    db_path = sdg_app.DATABASE
    sdg_app.init_db()

    conn = sqlite3.connect(db_path)
    post_count = conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
    conn.close()

    if post_count > 0:
        print(f"[bootstrap_db] Database already has {post_count} posts. Skipping demo seed.")
        return

    print(f"[bootstrap_db] Empty database detected at {db_path}. Seeding demo community...")
    import seed_demo_data
    import add_custom_users
    import seed_xielian_17_sdgs
    import seed_huacheng_17_sdgs
    import seed_12_collaborations

    for mod, fn_name in [
        (seed_demo_data, "seed"),
        (add_custom_users, "seed_custom"),
        (seed_xielian_17_sdgs, "seed_xielian_goals"),
        (seed_huacheng_17_sdgs, "seed_huacheng_goals"),
        (seed_12_collaborations, "seed_collaborations"),
    ]:
        mod.DB_PATH = db_path
        getattr(mod, fn_name)()

    seed_joint_pairs(db_path)
    sdg_app.init_db()
    print("[bootstrap_db] Demo community + Moderator account ready!")


if __name__ == "__main__":
    main()
