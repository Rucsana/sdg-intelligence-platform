r"""
=============================================================================
🌱 SDG Intelligence Platform — Demo Data Seed Script
=============================================================================
Populates the database with realistic student sustainability proposals,
diverse tags, peer review comments, and user personas.

Safe & idempotent: will not create duplicate entries if run multiple times.
Run with:
    .venv\Scripts\python.exe seed_demo_data.py
    or:
    python seed_demo_data.py
=============================================================================
"""

import sqlite3
import os
import secrets
import hashlib

try:
    from werkzeug.security import generate_password_hash
except ImportError:
    # Standard library fallback producing Werkzeug-compatible pbkdf2:sha256 hash
    def generate_password_hash(password):
        salt = secrets.token_hex(8)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 600000)
        return f"pbkdf2:sha256:600000${salt}${dk.hex()}"

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdg_platform.db")

DEMO_USERS = [
    {
        "username": "arun_tech",
        "email": "arun.tech@college.edu",
        "password": "Password123"
    },
    {
        "username": "maya_eco",
        "email": "maya.eco@college.edu",
        "password": "Password123"
    },
    {
        "username": "priya_health",
        "email": "priya.health@college.edu",
        "password": "Password123"
    },
    {
        "username": "dev_agro",
        "email": "dev.agro@college.edu",
        "password": "Password123"
    },
    {
        "username": "ananya_edu",
        "email": "ananya.edu@college.edu",
        "password": "Password123"
    }
]

DEMO_POSTS = [
    {
        "author": "arun_tech",
        "sdg_id": 7,  # Affordable and Clean Energy
        "title": "Decentralized Rooftop Solar Microgrids for College Hostels",
        "tags": "solar,cleanenergy,microgrid,campus,iot",
        "content": (
            "We propose installing a 25 kW grid-tied solar photovoltaic array across the roofs of hostel blocks A and B. "
            "Using smart IoT bidirectional meters, the system will monitor real-time consumption and feed excess power into "
            "the campus laboratory grid. Based on our preliminary solar irradiance survey, this setup can offset approximately "
            "32 metric tons of CO2 annually while cutting hostel electricity utility costs by 28%."
        ),
        "comments": [
            ("maya_eco", "Excellent initiative Arun! Have you considered coupling this with a small battery storage bank for emergency lighting during power cuts?"),
            ("dev_agro", "This could also power the solar water pumps in the nearby campus agricultural nursery!")
        ]
    },
    {
        "author": "maya_eco",
        "sdg_id": 13,  # Climate Action
        "title": "Campus Carbon Neutrality Initiative: Urban Micro-Forest and Thermal Mapping",
        "tags": "climateaction,urbanforest,carbonfootprint,resilience",
        "content": (
            "Our team mapped urban heat islands across campus using thermal satellite imagery, finding that unshaded parking "
            "zones reach 44 degrees Celsius in summer. We plan to plant 250 native drought-tolerant saplings using the Miyawaki "
            "dense planting technique. This creates a natural cooling corridor, enhances local biodiversity, and sequesters carbon."
        ),
        "comments": [
            ("arun_tech", "We can install solar-powered soil moisture sensors to ensure the saplings get automated drip irrigation without water waste."),
            ("ananya_edu", "We should get local school students involved in the planting weekend as an educational field trip!")
        ]
    },
    {
        "author": "dev_agro",
        "sdg_id": 2,  # Zero Hunger
        "title": "Campus Food Recovery Network and Aerated Composting System",
        "tags": "zerohunger,foodwaste,composting,organic,sustainability",
        "content": (
            "Every day, campus dining halls discard unconsumed prepared meals while many local families face food insecurity. "
            "Our project establishes a certified food-safe cold-chain recovery pipeline to deliver unserved dining meals to local "
            "shelters within 90 minutes. Unavoidable food preparation scraps will be fed into dual-chamber aerated compost tumblers "
            "to produce organic fertilizer for campus gardens."
        ),
        "comments": [
            ("priya_health", "Strict temperature logging and insulated food-grade containers are essential. Happy to help draft the hygiene protocols!"),
            ("maya_eco", "The organic compost will also help nourish the Miyawaki native tree saplings from our Climate Action project.")
        ]
    },
    {
        "author": "priya_health",
        "sdg_id": 6,  # Clean Water and Sanitation
        "title": "Low-Cost Gravity-Fed Sand and Biochar Water Purification Filters",
        "tags": "cleanwater,sanitation,biochar,publichealth,filtration",
        "content": (
            "Many rural outreach schools lack reliable access to safe drinking water. We engineered a multi-stage gravity filter "
            "using locally sourced silica sand, activated biochar, and gravel that removes 98% of suspended solids, turbidity, and "
            "bacterial pathogens without needing electricity. Each filter unit costs under $15 to construct and provides clean water "
            "for up to 50 children daily."
        ),
        "comments": [
            ("arun_tech", "This is brilliant! We can easily open-source the CAD schematics and instructions on the platform so anyone can replicate it."),
            ("dev_agro", "Spent biochar from the filter can eventually be composted into soil, completing a circular zero-waste loop.")
        ]
    },
    {
        "author": "maya_eco",
        "sdg_id": 12,  # Responsible Consumption and Production
        "title": "Single-Use Plastic Phaseout: QR-Code Reusable Container Deposit System",
        "tags": "zerowaste,circularity,plasticfree,reuse,recycling",
        "content": (
            "Single-use plastic cups and food takeaway clamshells account for over 40% of our campus waste stream. "
            "We are piloting a circular deposit-return system where students scan a QR code to borrow stainless steel food containers "
            "and thermal mugs from cafeterias, returning them to automated drop-off wash stations around campus."
        ),
        "comments": [
            ("arun_tech", "The QR scanning workflow can easily be integrated into existing student ID card portals!"),
            ("ananya_edu", "Students will love this! Maybe we can offer a 10% discount on coffee when using the reusable mugs.")
        ]
    },
    {
        "author": "ananya_edu",
        "sdg_id": 4,  # Quality Education
        "title": "Refurbished Digital Device Libraries and STEM Mentorship for Underprivileged Schools",
        "tags": "education,digitaldivide,stem,youth,mentorship",
        "content": (
            "To bridge the persistent digital divide, we collect decommissioned laptops and tablets from companies, refurbish them "
            "with lightweight open-source educational software (Kiwix offline encyclopedias and Scratch programming), and gift them "
            "to rural community classrooms. Student volunteers conduct weekend peer mentoring sessions teaching digital literacy."
        ),
        "comments": [
            ("arun_tech", "Our engineering student club has 15 older working laptops ready for donation and battery refurbishment!"),
            ("priya_health", "We can also bundle offline health education and first-aid guidebooks onto the tablets.")
        ]
    },
    {
        "author": "maya_eco",
        "sdg_id": 14,  # Life Below Water
        "title": "Stormwater Drain Trash Booms to Prevent Microplastic River Pollution",
        "tags": "oceancleanup,microplastics,waterquality,conservation",
        "content": (
            "Over 80% of ocean plastic enters via urban stormwater canals and rivers. We designed a floating modular trash boom "
            "constructed from recycled plastic barrels and durable wire mesh that traps floating debris at river outfalls before "
            "it reaches coastal marine estuaries. A pilot boom in our local canal trapped 350 kg of plastic in its first month."
        ),
        "comments": [
            ("dev_agro", "Trapping plastic at the river level is 10 times more cost-effective than trying to clean it from open oceans!"),
            ("maya_eco", "Exactly! And the collected plastics are sent to our student recycling hub to be pressed into construction pavers.")
        ]
    },
    {
        "author": "priya_health",
        "sdg_id": 3,  # Good Health and Well-being
        "title": "Peer-Led Mental Health First Aid and Campus Wellness Support Network",
        "tags": "mentalhealth,wellbeing,publichealth,studentcare",
        "content": (
            "Academic stress and isolation significantly impact student mental health, yet clinical appointments often have weeks of waiting lists. "
            "We are establishing a trained student peer support network certified in psychological first aid to provide confidential "
            "drop-in listening sessions, stress relief workshops, and emergency referrals to licensed professionals."
        ),
        "comments": [
            ("ananya_edu", "De-stigmatizing mental health support on campus is so important. Count me in for the peer counselor training workshop!"),
            ("arun_tech", "We can also add an anonymous digital self-assessment portal for students to find immediate wellness resources.")
        ]
    }
]

def seed():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("=" * 65)
    print("🌱 SEEDING DEMO DATA FOR SDG INTELLIGENCE PLATFORM")
    print("=" * 65)

    # 1. Create Demo Users
    user_id_map = {}
    for u in DEMO_USERS:
        cursor.execute("SELECT id FROM users WHERE username = ?", (u["username"],))
        row = cursor.fetchone()
        if row:
            user_id_map[u["username"]] = row[0]
            print(f"  ✓ User '{u['username']}' already exists (ID: {row[0]})")
        else:
            p_hash = generate_password_hash(u["password"])
            cursor.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (u["username"], u["email"], p_hash)
            )
            uid = cursor.lastrowid
            user_id_map[u["username"]] = uid
            print(f"  + Created User '{u['username']}' (ID: {uid}) [Password: {u['password']}]")

    # 2. Create Demo Posts & Comments
    posts_added = 0
    comments_added = 0

    for p in DEMO_POSTS:
        author_id = user_id_map.get(p["author"])
        if not author_id:
            continue

        cursor.execute("SELECT id FROM posts WHERE title = ?", (p["title"],))
        existing_post = cursor.fetchone()

        if existing_post:
            post_id = existing_post[0]
            print(f"  ✓ Post '{p['title'][:35]}...' already exists (ID: {post_id})")
        else:
            cursor.execute(
                """
                INSERT INTO posts (user_id, sdg_id, title, content, tags)
                VALUES (?, ?, ?, ?, ?)
                """,
                (author_id, p["sdg_id"], p["title"], p["content"], p["tags"])
            )
            post_id = cursor.lastrowid
            posts_added += 1
            print(f"  + Added Post SDG {p['sdg_id']}: '{p['title'][:38]}...' (ID: {post_id})")

        # Add comments if not already present
        for c_author, c_text in p.get("comments", []):
            c_uid = user_id_map.get(c_author)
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
                comments_added += 1

    conn.commit()
    conn.close()

    print("=" * 65)
    print("🎉 SEED COMPLETE!")
    print(f"   • Posts added: {posts_added}")
    print(f"   • Comments added: {comments_added}")
    print("   • All demo users have password: 'Password123'")
    print("=" * 65)

if __name__ == "__main__":
    seed()
