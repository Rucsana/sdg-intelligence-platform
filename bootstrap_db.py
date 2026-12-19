"""
Idempotent database bootstrap for Render (Neon PostgreSQL) and local SQLite.

1. Calls app.init_db() to ensure all tables + the dedicated Moderator account exist.
2. If the posts table is empty, seeds the full demo community and all three
   collaboration pairs using app.open_db_connection() (works identically on
   both PostgreSQL and SQLite, with zero hardcoded user IDs).
3. On subsequent restarts/redeploys, once posts exist, it skips seeding so
   real user posts, comments, and reports are NEVER overwritten.
"""

import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash


def main():
    import app as sdg_app
    import seed_demo_data
    import add_custom_users
    import seed_xielian_17_sdgs
    import seed_huacheng_17_sdgs
    import seed_12_collaborations

    sdg_app.init_db()
    db = sdg_app.open_db_connection()
    backend = "PostgreSQL" if sdg_app.USE_POSTGRES else "SQLite"

    try:
        post_count = db.execute("SELECT COUNT(*) AS cnt FROM posts").fetchone()["cnt"]
        if post_count > 0:
            print(f"[bootstrap_db] ({backend}) Database already has {post_count} posts. Skipping demo seed.")
            return

        print(f"[bootstrap_db] ({backend}) Empty database detected. Seeding demo community...")

        def get_uid(username):
            row = db.execute(
                "SELECT id FROM users WHERE LOWER(username) = LOWER(?)",
                (username,),
            ).fetchone()
            return row["id"] if row else None

        def ensure_user(username, email, password="Password123"):
            uid = get_uid(username)
            if uid is not None:
                return uid
            return sdg_app.insert_returning_id(
                db,
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email.lower(), generate_password_hash(password)),
            )

        def ensure_post(author_username, sdg_id, title, content, tags, comments=(), created_at=None):
            author_id = get_uid(author_username)
            if author_id is None:
                return None
            existing = db.execute(
                "SELECT id FROM posts WHERE title = ? AND user_id = ?",
                (title, author_id),
            ).fetchone()
            if existing is not None:
                return existing["id"]

            if created_at is not None:
                pid = sdg_app.insert_returning_id(
                    db,
                    "INSERT INTO posts (user_id, sdg_id, title, content, tags, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (author_id, sdg_id, title, content, tags, created_at),
                )
            else:
                pid = sdg_app.insert_returning_id(
                    db,
                    "INSERT INTO posts (user_id, sdg_id, title, content, tags) VALUES (?, ?, ?, ?, ?)",
                    (author_id, sdg_id, title, content, tags),
                )

            for commenter_name, comment_text in comments:
                cid = get_uid(commenter_name)
                if cid is not None:
                    db.execute(
                        "INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)",
                        (pid, cid, comment_text),
                    )
            return pid

        # 1. Demo users & custom character users
        for u in seed_demo_data.DEMO_USERS:
            ensure_user(u["username"], u["email"], u.get("password", "Password123"))
        for u in add_custom_users.NEW_USERS:
            ensure_user(u["username"], u["email"], u.get("password", "Password123"))

        # 2. Demo & custom posts
        for p in seed_demo_data.DEMO_POSTS:
            ensure_post(p["author"], p["sdg_id"], p["title"], p["content"], p.get("tags", ""), p.get("comments", ()))
        for p in add_custom_users.NEW_POSTS:
            ensure_post(p["author"], p["sdg_id"], p["title"], p["content"], p.get("tags", ""), p.get("comments", ()))

        # 3. Xie Lian & Hua Cheng 17 SDG proposals
        for p in seed_xielian_17_sdgs.XIELIAN_ALL_SDGS:
            ensure_post("Xie Lian", p["sdg_id"], p["title"], p["content"], p.get("tags", ""), p.get("comments", ()))
        for p in seed_huacheng_17_sdgs.HUACHENG_ALL_SDGS:
            ensure_post("Hua Cheng", p["sdg_id"], p["title"], p["content"], p.get("tags", ""), p.get("comments", ()))

        # 4. 12 Joint collaborations attributed to BOTH Xie Lian and Hua Cheng
        for p in seed_12_collaborations.JOINT_12_POSTS:
            for author in ("Xie Lian", "Hua Cheng"):
                ensure_post(author, p["sdg_id"], p["title"], p["content"], p.get("tags", ""), p.get("comments", ()))

        # 5. Luo Binghe x Shen Qingqiao (9 joint posts each)
        ensure_user("Luo Binghe", "luobinghe@sustainability.org")
        ensure_user("Shen Qingqiao", "shenqingqiao@sustainability.org")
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
            ts = (base_ls + timedelta(days=i * 4)).isoformat()
            ensure_post("Luo Binghe", sdg_id, title, content, tags,
                        [("Shen Qingqiao", f"Strong framework for SDG {sdg_id} — ready to collaborate on the pilot!")],
                        created_at=ts)
            ensure_post("Shen Qingqiao", sdg_id, title, content, tags,
                        [("Luo Binghe", f"Strong framework for SDG {sdg_id} — ready to collaborate on the pilot!")],
                        created_at=ts)

        # 6. Lan Wangji x Wei Wuxian (9 joint posts each)
        ensure_user("Lan Wangji", "lanwangji@sustainability.org")
        ensure_user("Wei Wuxian", "weiwuxian@sustainability.org")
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
            ts = (base_lw + timedelta(days=i * 4)).isoformat()
            comments = [
                ("Lan Wangji", "Well-structured plan. I will prepare the technical documentation and monitoring metrics."),
                ("Wei Wuxian", "Let's rally student teams and build the prototype right away!"),
            ]
            ensure_post("Lan Wangji", sdg_id, title, content, tags, comments, created_at=ts)
            ensure_post("Wei Wuxian", sdg_id, title, content, tags, comments, created_at=ts)

        db.commit()
        total_users = db.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
        total_posts = db.execute("SELECT COUNT(*) AS cnt FROM posts").fetchone()["cnt"]
        total_comments = db.execute("SELECT COUNT(*) AS cnt FROM comments").fetchone()["cnt"]
        print(f"[bootstrap_db] ({backend}) Seed complete: {total_users} users, {total_posts} posts, {total_comments} comments.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
