import hashlib
import json
import os
import re
import secrets
import smtplib
import sqlite3
import ssl
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, g, abort
)
from markupsafe import escape
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import generate_password_hash, check_password_hash

from ai_engine import ai_engine


# =========================================================
# 1. FLASK CONFIGURATION
# =========================================================

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
if os.environ.get("RENDER") or os.environ.get("SESSION_COOKIE_SECURE") == "1":
    app.config["SESSION_COOKIE_SECURE"] = True

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql://" + DATABASE_URL[len("postgres://"):]
USE_POSTGRES = DATABASE_URL.startswith("postgresql://")

if USE_POSTGRES:
    import psycopg
    from psycopg.rows import dict_row
    DB_INTEGRITY_ERRORS = (psycopg.IntegrityError,)
    DB_ERRORS = (psycopg.Error,)
else:
    DB_INTEGRITY_ERRORS = (sqlite3.IntegrityError,)
    DB_ERRORS = (sqlite3.Error,)

DATABASE = os.environ.get(
    "DATABASE_PATH",
    os.path.join(app.root_path, "sdg_platform.db")
)
if not USE_POSTGRES:
    _db_dir = os.path.dirname(os.path.abspath(DATABASE))
    if _db_dir and not os.path.exists(_db_dir):
        os.makedirs(_db_dir, exist_ok=True)

MODERATOR_USERNAME = os.environ.get("MODERATOR_USERNAME", "Moderator").strip() or "Moderator"
MODERATOR_EMAIL = os.environ.get("MODERATOR_EMAIL", "moderator@sdgplatform.org").strip().lower()
MODERATOR_PASSWORD = os.environ.get("MODERATOR_PASSWORD", "Moderator@2026")
RESET_TOKEN_EXPIRY_MINUTES = int(os.environ.get("RESET_TOKEN_EXPIRY_MINUTES", "30"))

REPORT_REASONS = [
    "Spam or self-promotion",
    "Harassment or hate speech",
    "Misinformation",
    "Off-topic / not SDG-related",
    "Inappropriate content",
    "Other",
]


# =========================================================
# 2. ALL 17 SUSTAINABLE DEVELOPMENT GOALS
# =========================================================

sdgs = [
    {"id": 1, "name": "No Poverty", "icon": "🤝", "color": "#E5243B", "description": "End poverty in all its forms everywhere."},
    {"id": 2, "name": "Zero Hunger", "icon": "🌾", "color": "#DDA63A", "description": "End hunger and improve nutrition and food security."},
    {"id": 3, "name": "Good Health and Well-being", "icon": "❤️", "color": "#4C9F38", "description": "Ensure healthy lives and promote well-being for everyone."},
    {"id": 4, "name": "Quality Education", "icon": "📚", "color": "#C5192D", "description": "Provide inclusive and equitable quality education."},
    {"id": 5, "name": "Gender Equality", "icon": "⚖️", "color": "#FF3A21", "description": "Achieve gender equality and empower women and girls."},
    {"id": 6, "name": "Clean Water and Sanitation", "icon": "💧", "color": "#26BDE2", "description": "Ensure access to clean water and sanitation for all."},
    {"id": 7, "name": "Affordable and Clean Energy", "icon": "☀️", "color": "#FCC30B", "description": "Ensure access to affordable, reliable and clean energy."},
    {"id": 8, "name": "Decent Work and Economic Growth", "icon": "💼", "color": "#A21942", "description": "Promote decent work and sustainable economic growth."},
    {"id": 9, "name": "Industry, Innovation and Infrastructure", "icon": "🏗️", "color": "#FD6925", "description": "Build resilient infrastructure and encourage innovation."},
    {"id": 10, "name": "Reduced Inequalities", "icon": "🫱🏻‍🫲🏽", "color": "#DD1367", "description": "Reduce inequality within and among countries."},
    {"id": 11, "name": "Sustainable Cities and Communities", "icon": "🏙️", "color": "#FD9D24", "description": "Make cities inclusive, safe, resilient and sustainable."},
    {"id": 12, "name": "Responsible Consumption and Production", "icon": "♻️", "color": "#BF8B2E", "description": "Promote sustainable consumption and production."},
    {"id": 13, "name": "Climate Action", "icon": "🌍", "color": "#3F7E44", "description": "Take urgent action to combat climate change."},
    {"id": 14, "name": "Life Below Water", "icon": "🐟", "color": "#0A97D9", "description": "Protect oceans and marine resources."},
    {"id": 15, "name": "Life on Land", "icon": "🌳", "color": "#56C02B", "description": "Protect forests, biodiversity and terrestrial ecosystems."},
    {"id": 16, "name": "Peace, Justice and Strong Institutions", "icon": "🕊️", "color": "#00689D", "description": "Promote peace, justice and accountable institutions."},
    {"id": 17, "name": "Partnerships for the Goals", "icon": "🌐", "color": "#19486A", "description": "Strengthen global partnerships for sustainable development."},
]


# =========================================================
# 3. DETAILS FOR EACH SDG
# =========================================================

sdg_details = {
    1: {
        "challenges": ["Lack of access to basic needs", "Unemployment and low income", "Limited access to social support"],
        "solutions": ["Create employment and skill-training opportunities", "Improve access to essential services", "Support vulnerable communities"],
        "actions": ["Support community assistance programmes", "Share useful educational resources", "Volunteer with local social organisations"],
    },
    2: {
        "challenges": ["Food insecurity and malnutrition", "Food waste", "Limited access to sustainable farming methods"],
        "solutions": ["Support sustainable agriculture", "Improve food distribution systems", "Reduce food loss and waste"],
        "actions": ["Avoid wasting food", "Support local farmers", "Donate suitable surplus food through safe channels"],
    },
    3: {
        "challenges": ["Unequal access to healthcare", "Limited health awareness", "Mental health support gaps"],
        "solutions": ["Improve affordable healthcare access", "Promote preventive healthcare education", "Strengthen community health services"],
        "actions": ["Learn about preventive health", "Share reliable health information", "Support community health awareness campaigns"],
    },
    4: {
        "challenges": ["Unequal access to education", "Shortage of learning resources", "Digital learning barriers"],
        "solutions": ["Expand access to quality learning materials", "Support teachers and learners", "Improve access to digital education"],
        "actions": ["Share educational resources", "Help classmates understand difficult topics", "Support inclusive learning initiatives"],
    },
    5: {
        "challenges": ["Gender-based discrimination", "Unequal opportunities", "Barriers to safety and participation"],
        "solutions": ["Promote equal opportunities", "Improve access to education and leadership", "Strengthen protections against discrimination"],
        "actions": ["Challenge unfair stereotypes respectfully", "Encourage equal participation", "Support respectful and inclusive environments"],
    },
    6: {
        "challenges": ["Limited access to safe drinking water", "Water pollution", "Inadequate sanitation"],
        "solutions": ["Improve water treatment and sanitation", "Protect rivers and groundwater", "Encourage efficient water use"],
        "actions": ["Avoid wasting water", "Keep waterways free from litter", "Report leaking taps to the responsible authority"],
    },
    7: {
        "challenges": ["Unequal access to reliable energy", "Dependence on polluting energy sources", "Energy waste"],
        "solutions": ["Expand renewable energy", "Improve energy efficiency", "Support affordable clean-energy systems"],
        "actions": ["Switch off unused electrical devices", "Learn about solar and wind energy", "Promote energy-saving practices"],
    },
    8: {
        "challenges": ["Unemployment and insecure work", "Unsafe working conditions", "Limited access to job skills"],
        "solutions": ["Provide skill development and training", "Promote fair working conditions", "Support sustainable businesses"],
        "actions": ["Develop useful career skills", "Support responsible local businesses", "Share legitimate training opportunities"],
    },
    9: {
        "challenges": ["Unequal access to infrastructure", "Limited research and innovation resources", "Industrial pollution"],
        "solutions": ["Invest in resilient infrastructure", "Support research and development", "Encourage cleaner industrial processes"],
        "actions": ["Develop practical solutions to community problems", "Explore sustainable technologies", "Share ideas for improving local infrastructure"],
    },
    10: {
        "challenges": ["Unequal access to opportunities", "Social exclusion", "Economic and digital divides"],
        "solutions": ["Improve access to essential services", "Design inclusive public spaces and services", "Promote fair opportunities"],
        "actions": ["Treat people fairly and respectfully", "Support accessible learning resources", "Include diverse perspectives in group projects"],
    },
    11: {
        "challenges": ["Traffic congestion and air pollution", "Housing and infrastructure pressures", "Limited accessible public spaces"],
        "solutions": ["Improve public transport", "Develop greener and safer public spaces", "Encourage sustainable urban planning"],
        "actions": ["Use public transport when practical", "Participate in community clean-ups", "Suggest safer and greener neighbourhood improvements"],
    },
    12: {
        "challenges": ["Excessive waste generation", "Unsustainable production", "Overuse of natural resources"],
        "solutions": ["Encourage reuse and recycling", "Reduce unnecessary packaging", "Improve sustainable product design"],
        "actions": ["Reuse items when possible", "Separate waste according to local rules", "Choose durable products over disposable alternatives"],
    },
    13: {
        "challenges": ["Rising greenhouse gas emissions", "Extreme weather events", "Climate-related ecosystem damage"],
        "solutions": ["Reduce greenhouse gas emissions", "Improve climate adaptation planning", "Protect and restore natural ecosystems"],
        "actions": ["Reduce avoidable energy use", "Learn about local climate risks", "Support evidence-based climate initiatives"],
    },
    14: {
        "challenges": ["Plastic and chemical pollution", "Overfishing", "Damage to marine habitats"],
        "solutions": ["Reduce plastic pollution", "Support sustainable fishing practices", "Protect marine ecosystems"],
        "actions": ["Avoid unnecessary single-use plastics", "Dispose of waste responsibly", "Participate in organised coastal clean-ups"],
    },
    15: {
        "challenges": ["Deforestation and habitat loss", "Declining biodiversity", "Land degradation"],
        "solutions": ["Restore degraded ecosystems", "Protect forests and wildlife habitats", "Promote sustainable land management"],
        "actions": ["Join responsible tree-planting programmes", "Avoid disturbing wildlife", "Keep parks and natural areas free of litter"],
    },
    16: {
        "challenges": ["Unequal access to justice", "Corruption and lack of transparency", "Violence and discrimination"],
        "solutions": ["Strengthen accountable institutions", "Improve access to justice", "Promote peaceful and inclusive communities"],
        "actions": ["Resolve disagreements respectfully", "Learn about civic rights and responsibilities", "Report serious concerns through appropriate channels"],
    },
    17: {
        "challenges": ["Limited funding for development", "Gaps in knowledge sharing", "Difficulty coordinating organisations"],
        "solutions": ["Build partnerships across sectors", "Share technology and knowledge", "Strengthen international cooperation"],
        "actions": ["Collaborate with people from different backgrounds", "Share useful project resources", "Partner with community groups on sustainable ideas"],
    },
}


# =========================================================
# 3b. SDG KEYWORD SETS FOR THE PROBLEM DETECTOR
#     Each entry is a list of (phrase, weight) tuples.
#     Multi-word phrases score higher to reduce false positives.
# =========================================================

SDG_KEYWORDS = {
    1: [
        ("no poverty", 3), ("extreme poverty", 3), ("poverty line", 3),
        ("poverty", 2), ("poor", 1), ("homeless", 2), ("homelessness", 2),
        ("basic needs", 2), ("affordable housing", 2), ("social protection", 2),
        ("welfare", 1), ("financial hardship", 2), ("low income", 2),
        ("minimum wage", 2), ("food bank", 2), ("destitution", 2),
        ("deprivation", 2), ("income inequality", 2), ("financial aid", 2),
        ("struggling to afford", 3), ("cannot afford", 2), ("lack of money", 2),
        ("economic hardship", 2), ("relief", 1),
    ],
    2: [
        ("zero hunger", 3), ("food insecurity", 3), ("food security", 3),
        ("hunger", 2), ("malnutrition", 2), ("starvation", 2), ("famine", 2),
        ("food waste", 2), ("sustainable farming", 3), ("sustainable agriculture", 3),
        ("food access", 2), ("nutrition", 2), ("crops", 1),
        ("harvest", 1), ("farming", 1), ("agriculture", 1), ("smallholder", 2),
        ("food distribution", 2), ("food supply", 2), ("school meals", 2),
        ("undernourished", 2), ("diet", 1),
    ],
    3: [
        ("good health", 2), ("well-being", 2), ("wellbeing", 2),
        ("mental health", 3), ("healthcare", 2), ("health care", 2),
        ("hospital", 1), ("doctor", 1), ("medicine", 1), ("vaccination", 2),
        ("disease", 1), ("illness", 1), ("epidemic", 2), ("pandemic", 2),
        ("mortality", 2), ("maternal health", 3), ("child mortality", 3),
        ("access to healthcare", 3), ("public health", 2), ("hygiene", 1),
        ("cancer", 1), ("diabetes", 1), ("substance abuse", 2),
        ("mental illness", 2), ("universal health", 2),
    ],
    4: [
        ("quality education", 3), ("access to education", 3),
        ("school", 1), ("education", 1), ("learning", 1), ("literacy", 2),
        ("teacher", 1), ("student", 1), ("university", 1), ("college", 1),
        ("classroom", 1), ("dropout", 2), ("school dropout", 3),
        ("digital literacy", 3), ("online learning", 2), ("e-learning", 2),
        ("scholarship", 2), ("tuition", 1), ("curriculum", 1), ("skills training", 2),
        ("illiteracy", 2), ("inclusive education", 3), ("early childhood", 2),
        ("vocational training", 2),
    ],
    5: [
        ("gender equality", 3), ("gender discrimination", 3), ("gender gap", 3),
        ("women", 1), ("girls", 1), ("gender", 1), ("sexism", 2),
        ("equal rights", 2), ("equal pay", 2), ("gender pay gap", 3),
        ("harassment", 2), ("sexual harassment", 3), ("domestic violence", 3),
        ("gender-based violence", 3), ("empowerment of women", 3),
        ("reproductive rights", 2), ("women in leadership", 2),
        ("patriarchy", 2), ("female education", 2), ("child marriage", 3),
    ],
    6: [
        ("clean water", 3), ("safe water", 3), ("drinking water", 3),
        ("water sanitation", 3), ("sanitation", 2), ("water access", 3),
        ("water scarcity", 3), ("water shortage", 3), ("water pollution", 3),
        ("water quality", 2), ("sewage", 2), ("wastewater", 2),
        ("toilet", 1), ("open defecation", 3), ("water treatment", 2),
        ("groundwater", 2), ("water supply", 2), ("contaminated water", 3),
        ("river pollution", 2), ("drought", 1), ("water conservation", 2),
        ("irrigation", 1),
    ],
    7: [
        ("clean energy", 3), ("renewable energy", 3), ("affordable energy", 3),
        ("solar energy", 3), ("solar panel", 3), ("wind energy", 3),
        ("wind turbine", 3), ("energy access", 3), ("electricity access", 3),
        ("fossil fuels", 2), ("coal", 1), ("oil", 1),
        ("energy poverty", 3), ("power outage", 2), ("energy efficiency", 2),
        ("hydropower", 2), ("biomass", 1), ("geothermal", 1),
        ("carbon emission", 2), ("energy storage", 2),
        ("off-grid", 2), ("rural electrification", 3),
    ],
    8: [
        ("decent work", 3), ("economic growth", 3), ("unemployment", 2),
        ("jobs", 1), ("employment", 1), ("workers", 1), ("wages", 1),
        ("labour rights", 2), ("labor rights", 2), ("fair pay", 2),
        ("working conditions", 2), ("child labour", 3), ("child labor", 3),
        ("forced labour", 3), ("forced labor", 3), ("entrepreneurship", 2),
        ("small business", 2), ("economic opportunity", 2),
        ("gig economy", 2), ("worker exploitation", 2),
        ("job creation", 2), ("skills development", 2),
        ("youth unemployment", 3), ("livelihood", 2),
    ],
    9: [
        ("infrastructure", 2), ("innovation", 1), ("industry", 1),
        ("technology", 1), ("manufacturing", 1), ("roads", 1), ("bridges", 1),
        ("internet access", 3), ("digital divide", 3), ("connectivity", 2),
        ("research and development", 3), ("automation", 2),
        ("industrialization", 2), ("sustainable industry", 3),
        ("transport network", 2), ("supply chain", 2), ("logistics", 1),
        ("smart technology", 2), ("artificial intelligence", 2),
        ("engineering", 1), ("broadband", 2),
    ],
    10: [
        ("reduced inequality", 3), ("income inequality", 3), ("inequality", 2),
        ("discrimination", 2), ("social exclusion", 3), ("marginalized", 2),
        ("minorities", 1), ("refugees", 1), ("migration", 1), ("migrants", 1),
        ("racial discrimination", 3), ("social justice", 2), ("equal opportunity", 3),
        ("wealth gap", 3), ("disparity", 2), ("inclusion", 1),
        ("class divide", 2), ("systemic racism", 3), ("disability rights", 2),
        ("indigenous rights", 2), ("ageism", 2),
    ],
    11: [
        ("sustainable cities", 3), ("urban planning", 3), ("affordable housing", 3),
        ("housing shortage", 3), ("city", 1), ("urban", 1), ("community", 1),
        ("public transport", 3), ("public transit", 3), ("traffic", 1),
        ("air pollution", 2), ("noise pollution", 2), ("green spaces", 2),
        ("parks", 1), ("slums", 2), ("overcrowding", 2), ("smart city", 2),
        ("waste management", 2), ("flood risk", 2), ("urban heat", 2),
        ("pedestrian", 1), ("cycling", 1), ("accessibility", 1),
    ],
    12: [
        ("responsible consumption", 3), ("sustainable consumption", 3),
        ("plastic waste", 3), ("plastic pollution", 3), ("recycling", 2),
        ("waste", 1), ("food waste", 2), ("packaging", 1), ("fast fashion", 3),
        ("e-waste", 3), ("electronic waste", 3), ("circular economy", 3),
        ("upcycling", 2), ("reuse", 2), ("overconsumption", 3),
        ("carbon footprint", 2), ("single use plastic", 3),
        ("throwaway culture", 2), ("consumerism", 2), ("landfill", 2),
    ],
    13: [
        ("climate change", 3), ("climate action", 3), ("global warming", 3),
        ("greenhouse gas", 3), ("carbon emissions", 3), ("carbon dioxide", 2),
        ("net zero", 3), ("paris agreement", 3),
        ("extreme weather", 3), ("heatwave", 2), ("flooding", 2), ("flood", 1),
        ("drought", 1), ("wildfire", 2), ("sea level rise", 3),
        ("deforestation", 2), ("decarbonization", 3),
        ("climate crisis", 3), ("carbon offset", 2), ("carbon neutral", 2),
        ("melting ice", 2), ("fossil fuels", 2),
    ],
    14: [
        ("life below water", 3), ("ocean", 1), ("marine", 2),
        ("ocean pollution", 3), ("plastic in ocean", 3), ("coral reef", 3),
        ("coral bleaching", 3), ("overfishing", 3), ("fish", 1),
        ("seafood sustainability", 3), ("ocean acidification", 3),
        ("marine biodiversity", 3), ("sea", 1), ("coastal", 1),
        ("fishing", 1), ("dolphins", 1), ("whales", 1),
        ("deep sea", 2), ("ocean warming", 3), ("trawling", 2),
        ("marine protected area", 3), ("aquaculture", 2),
    ],
    15: [
        ("life on land", 3), ("biodiversity", 2), ("deforestation", 3),
        ("forests", 1), ("wildlife", 2), ("habitat loss", 3),
        ("endangered species", 3), ("extinction", 3), ("ecosystem", 2),
        ("conservation", 2), ("land degradation", 3), ("desertification", 2),
        ("soil erosion", 2), ("wetlands", 2), ("trees", 1), ("nature", 1),
        ("animals", 1), ("poaching", 2), ("illegal logging", 3),
        ("reforestation", 3), ("invasive species", 2), ("land use", 2),
    ],
    16: [
        ("peace", 1), ("justice", 1), ("strong institutions", 2),
        ("corruption", 2), ("crime", 1), ("violence", 1), ("conflict", 1),
        ("war", 1), ("human rights", 2), ("rule of law", 2),
        ("democracy", 1), ("government accountability", 2), ("transparency", 2),
        ("bribery", 2), ("access to justice", 3), ("legal system", 2),
        ("police brutality", 2), ("free speech", 2), ("press freedom", 2),
        ("child soldiers", 3), ("modern slavery", 3), ("trafficking", 2),
    ],
    17: [
        ("global partnership", 3), ("international cooperation", 3),
        ("partnerships for goals", 3), ("united nations", 2),
        ("multilateral", 2), ("foreign aid", 2), ("development finance", 2),
        ("technology transfer", 3), ("capacity building", 2),
        ("collaboration", 1), ("cooperation", 1),
        ("funding", 1), ("grant", 1), ("global goals", 2),
        ("sustainable development", 2), ("knowledge sharing", 2),
        ("trade agreement", 2), ("data sharing", 2),
    ],
}


# =========================================================
# 4. DATABASE CONNECTION AND INITIALISATION
# =========================================================

class _PgConnection:
    """Thin adapter letting psycopg behave like sqlite3.Connection for this app."""

    def __init__(self, dsn):
        self._conn = psycopg.connect(dsn, row_factory=dict_row)

    def execute(self, sql, params=()):
        pg_sql = sql.replace("?", "%s")
        cur = self._conn.cursor()
        cur.execute(pg_sql, params or None)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def open_db_connection():
    """Open a database connection (PostgreSQL when DATABASE_URL is set, else SQLite)."""
    if USE_POSTGRES:
        return _PgConnection(DATABASE_URL)
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    # Foreign key enforcement is intentionally left off for SQLite.
    # The existing local schema references sdgs(id), while SDGs live in Python.
    # All sdg_id values are validated in Python before any database write.
    return conn


def insert_returning_id(db, sql, params):
    """Execute an INSERT statement and return the newly created row id on both DBs."""
    if USE_POSTGRES:
        row = db.execute(sql.rstrip().rstrip(";") + " RETURNING id", params).fetchone()
        return row["id"]
    cur = db.execute(sql, params)
    return cur.lastrowid


def get_db():
    if "db" not in g:
        g.db = open_db_connection()
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    # Separate setup connection used during app startup / migrations.
    db = open_db_connection()

    if USE_POSTGRES:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                is_moderator INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username_lower ON users (LOWER(username))")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_lower ON users (LOWER(email))")

        db.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                sdg_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id SERIAL PRIMARY KEY,
                post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at TEXT NOT NULL,
                used INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS post_reports (
                id SERIAL PRIMARY KEY,
                post_id INTEGER REFERENCES posts(id) ON DELETE SET NULL,
                reporter_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                reason TEXT NOT NULL,
                details TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending',
                reviewed_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
                reviewed_at TEXT,
                moderator_note TEXT NOT NULL DEFAULT '',
                post_title_snapshot TEXT NOT NULL DEFAULT '',
                post_author_snapshot TEXT NOT NULL DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    else:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                sdg_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Safe SQLite migrations preserving existing local posts/users/comments.
        post_columns = db.execute("PRAGMA table_info(posts)").fetchall()
        existing_columns = [column["name"] for column in post_columns]
        if "tags" not in existing_columns:
            db.execute("ALTER TABLE posts ADD COLUMN tags TEXT NOT NULL DEFAULT ''")

        user_columns = db.execute("PRAGMA table_info(users)").fetchall()
        existing_user_columns = [column["name"] for column in user_columns]
        if "is_moderator" not in existing_user_columns:
            db.execute("ALTER TABLE users ADD COLUMN is_moderator INTEGER NOT NULL DEFAULT 0")

        db.execute("""
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at TEXT NOT NULL,
                used INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS post_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER,
                reporter_id INTEGER NOT NULL,
                reason TEXT NOT NULL,
                details TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending',
                reviewed_by INTEGER,
                reviewed_at TEXT,
                moderator_note TEXT NOT NULL DEFAULT '',
                post_title_snapshot TEXT NOT NULL DEFAULT '',
                post_author_snapshot TEXT NOT NULL DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(id),
                FOREIGN KEY (reporter_id) REFERENCES users(id),
                FOREIGN KEY (reviewed_by) REFERENCES users(id)
            )
        """)

    ensure_moderator_account(db)

    db.commit()
    db.close()


def ensure_moderator_account(db):
    """Ensure the dedicated site Moderator account exists with is_moderator = 1."""
    existing = db.execute(
        "SELECT id, email, is_moderator FROM users WHERE LOWER(username) = LOWER(?)",
        (MODERATOR_USERNAME,)
    ).fetchone()

    if existing is None:
        email_to_use = MODERATOR_EMAIL
        email_taken = db.execute(
            "SELECT id FROM users WHERE LOWER(email) = LOWER(?)",
            (email_to_use,)
        ).fetchone()
        if email_taken is not None:
            email_to_use = f"{MODERATOR_USERNAME.lower()}+mod@sdgplatform.org"
        db.execute(
            "INSERT INTO users (username, email, password_hash, is_moderator) VALUES (?, ?, ?, 1)",
            (MODERATOR_USERNAME, email_to_use, generate_password_hash(MODERATOR_PASSWORD))
        )
    else:
        if existing["is_moderator"] != 1:
            db.execute("UPDATE users SET is_moderator = 1 WHERE id = ?", (existing["id"],))


# =========================================================
# 5. HELPERS, AUTH PROTECTION, EMAIL & MODERATION
# =========================================================

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access that page.", "info")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


def is_current_user_moderator():
    user_id = session.get("user_id")
    if not user_id:
        return False
    row = get_db().execute(
        "SELECT is_moderator FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()
    return bool(row and row["is_moderator"] == 1)


def moderator_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in as the site moderator to access that page.", "info")
            return redirect(url_for("login"))
        if not is_current_user_moderator():
            abort(403)
        return view(*args, **kwargs)
    return wrapped_view


@app.context_processor
def inject_moderation_context():
    mod_flag = False
    pending_count = 0
    if "user_id" in session:
        try:
            db = get_db()
            row = db.execute(
                "SELECT is_moderator FROM users WHERE id = ?",
                (session["user_id"],)
            ).fetchone()
            if row and row["is_moderator"] == 1:
                mod_flag = True
                pending_count = db.execute(
                    "SELECT COUNT(*) AS cnt FROM post_reports WHERE status = 'pending'"
                ).fetchone()["cnt"]
        except DB_ERRORS:
            pass
    return {
        "is_moderator": mod_flag,
        "pending_report_count": pending_count,
    }


def hash_reset_token(raw_token):
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def build_reset_url(raw_token):
    base_url = os.environ.get("APP_BASE_URL", "").strip().rstrip("/")
    if base_url:
        return f"{base_url}{url_for('reset_password', token=raw_token)}"
    return url_for("reset_password", token=raw_token, _external=True)


def send_password_reset_email(to_email, username, reset_url):
    """
    Send a password reset email using:
      1) Resend HTTP API (if RESEND_API_KEY is set — recommended on Render free tier), or
      2) SMTP (e.g. Gmail App Password, if SMTP_HOST or MAIL_USERNAME/MAIL_PASSWORD are set).
    Returns (sent: bool, method_or_reason: str).
    """
    subject = "Reset Your Password — SDG Intelligence Platform"
    text_body = (
        f"Hi {username},\n\n"
        f"We received a request to reset your password on the SDG Intelligence Platform.\n"
        f"Click the link below to set a new password (valid for {RESET_TOKEN_EXPIRY_MINUTES} minutes):\n\n"
        f"{reset_url}\n\n"
        f"If you did not request a password reset, you can safely ignore this email.\n"
    )
    safe_username = escape(username)
    safe_reset_url = escape(reset_url)
    html_body = f"""
    <div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 560px; margin: 0 auto; padding: 24px; background: #f0f7f3; border-radius: 14px;">
      <div style="background: #ffffff; padding: 28px; border-radius: 12px; border: 1px solid #d1e7dc;">
        <h2 style="margin: 0 0 12px; color: #176b4d;">🌍 SDG Intelligence Platform</h2>
        <p style="color: #18352e; font-size: 15px;">Hi <strong>{safe_username}</strong>,</p>
        <p style="color: #355248; font-size: 14px; line-height: 1.6;">
          We received a request to reset your password. Click the button below to choose a new password.
          This link expires in <strong>{RESET_TOKEN_EXPIRY_MINUTES} minutes</strong> and can only be used once.
        </p>
        <p style="text-align: center; margin: 26px 0;">
          <a href="{safe_reset_url}" style="display: inline-block; background: #176b4d; color: #ffffff; padding: 12px 26px; border-radius: 8px; text-decoration: none; font-weight: 700; font-size: 15px;">
            Reset My Password
          </a>
        </p>
        <p style="color: #567066; font-size: 12px; word-break: break-all;">
          If the button doesn't work, copy and paste this link into your browser:<br>
          <a href="{safe_reset_url}" style="color: #0d9488;">{safe_reset_url}</a>
        </p>
        <hr style="border: none; border-top: 1px solid #e5efe9; margin: 20px 0;">
        <p style="color: #7a9389; font-size: 12px; margin: 0;">
          If you did not request a password reset, you can safely ignore this email.
        </p>
      </div>
    </div>
    """

    # 1. Resend HTTP API (best for Render free tier where outbound SMTP ports may be blocked)
    resend_api_key = os.environ.get("RESEND_API_KEY", "").strip()
    if resend_api_key:
        resend_from = os.environ.get("RESEND_FROM", "SDG Intelligence <onboarding@resend.dev>").strip()
        payload = json.dumps({
            "from": resend_from,
            "to": [to_email],
            "subject": subject,
            "html": html_body,
            "text": text_body,
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://api.resend.com/emails",
            data=payload,
            headers={
                "Authorization": f"Bearer {resend_api_key}",
                "Content-Type": "application/json",
                "User-Agent": "SDG-Intelligence-Platform/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                if 200 <= resp.status < 300:
                    return True, "resend"
                app.logger.error("Resend API returned status %s", resp.status)
                return False, "resend_error"
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")
            app.logger.error("Resend HTTP error %s: %s", exc.code, err_body)
            return False, "resend_error"
        except Exception as exc:
            app.logger.error("Resend request failed: %s", exc)
            return False, "resend_error"

    # 2. SMTP (Gmail App Password or custom SMTP server)
    mail_username = os.environ.get("MAIL_USERNAME", "").strip()
    mail_password = os.environ.get("MAIL_PASSWORD", "").strip()
    smtp_host = os.environ.get("SMTP_HOST", "").strip()
    if not smtp_host and mail_username and mail_password:
        smtp_host = "smtp.gmail.com"

    if smtp_host and mail_username and mail_password:
        smtp_port = int(os.environ.get("SMTP_PORT", "587"))
        use_ssl = os.environ.get("SMTP_USE_SSL", "0") == "1" or smtp_port == 465
        mail_from = os.environ.get("MAIL_FROM", mail_username).strip()

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = mail_from
        msg["To"] = to_email
        msg.set_content(text_body)
        msg.add_alternative(html_body, subtype="html")

        try:
            context = ssl.create_default_context()
            if use_ssl:
                with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context, timeout=15) as server:
                    server.login(mail_username, mail_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(mail_username, mail_password)
                    server.send_message(msg)
            return True, "smtp"
        except Exception as exc:
            app.logger.error("SMTP send failed: %s", exc)
            return False, "smtp_error"

    # 3. No email provider configured — log clearly for local development
    print(f"\n[PASSWORD RESET LINK for {username} <{to_email}>]\n{reset_url}\n", flush=True)
    return False, "not_configured"


def clean_tags(raw_tags):
    """Normalize comma-separated tags and return a comma-separated string."""
    accepted = []
    seen = set()

    for raw_tag in raw_tags.split(","):
        tag = raw_tag.strip().lstrip("#").strip().lower()
        if not tag:
            continue
        # Keep tags readable and safe for use in URLs and templates.
        tag = re.sub(r"\s+", "-", tag)
        tag = re.sub(r"[^a-z0-9_-]", "", tag)
        tag = tag.strip("-_")
        if not tag:
            continue
        if len(tag) > 30:
            tag = tag[:30].rstrip("-_")
        key = tag.casefold()
        if key not in seen:
            seen.add(key)
            accepted.append(tag)
        if len(accepted) >= 8:
            break

    return ",".join(accepted)


def tags_as_list(tag_string):
    """Convert a stored comma-separated tag string to a template-friendly list."""
    return [tag for tag in (tag_string or "").split(",") if tag]


def detect_sdg(text):
    """
    Genuine NLP & Machine Learning SDG relevance scorer.
    Powered by Scikit-Learn TF-IDF vectorization and Cosine Similarity metric.
    """
    if not text or not text.strip():
        return []

    # 1. Primary: Use Scikit-Learn NLP Machine Learning Engine
    try:
        ai_matches = ai_engine.classify_sustainability_problem(text, top_n=3)
        if ai_matches:
            return ai_matches
    except Exception as err:
        app.logger.warning(f"AI Engine fallback triggered: {err}")

    # 2. Rule-based fallback
    normalised = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    normalised = re.sub(r"\s+", " ", normalised).strip()

    results = []
    for sdg_id, keyword_list in SDG_KEYWORDS.items():
        matched_phrases = []
        raw_score = 0
        for phrase, weight in keyword_list:
            if phrase in normalised:
                matched_phrases.append(phrase)
                raw_score += weight
        if raw_score > 0:
            sdg_info = next((s for s in sdgs if s["id"] == sdg_id), None)
            results.append({
                "sdg_id": sdg_id,
                "name": sdg_info["name"],
                "icon": sdg_info["icon"],
                "color": sdg_info["color"],
                "description": sdg_info["description"],
                "raw_score": raw_score,
                "matched": matched_phrases[:5],
                "confidence_percent": min(round(raw_score * 15, 1), 95.0),
                "cosine_similarity": 0.0,
                "top_features": [],
                "sectors": []
            })
    if not results:
        return []
    max_score = max(r["raw_score"] for r in results)
    for r in results:
        r["percent"] = round((r["raw_score"] / max_score) * 100)
    results.sort(key=lambda x: x["raw_score"], reverse=True)
    return results[:3]

def _old_detect_sdg(text):
    """
    Keyword-based SDG relevance scorer.

    How it works:
    1. The input is normalised to lowercase with punctuation removed.
    2. Every SDG's (phrase, weight) pairs are checked against the text.
       Multi-word phrases receive higher weights to reduce false positives.
    3. Raw scores are normalised relative to the highest-scoring SDG.
    4. The top 3 matches are returned, each carrying the matched phrases
       so the template can explain why each SDG was selected.

    This is a transparent rule-based system, not a neural model.
    """
    if not text or not text.strip():
        return []

    # Normalise: lowercase, collapse whitespace, keep letters/digits/spaces.
    normalised = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    normalised = re.sub(r"\s+", " ", normalised).strip()

    results = []

    for sdg_id, keyword_list in SDG_KEYWORDS.items():
        matched_phrases = []
        raw_score = 0

        for phrase, weight in keyword_list:
            if phrase in normalised:
                matched_phrases.append(phrase)
                raw_score += weight

        if raw_score > 0:
            sdg_info = next((s for s in sdgs if s["id"] == sdg_id), None)
            results.append({
                "sdg_id": sdg_id,
                "name": sdg_info["name"],
                "icon": sdg_info["icon"],
                "color": sdg_info["color"],
                "description": sdg_info["description"],
                "raw_score": raw_score,
                # Show up to 5 matched phrases in the explanation.
                "matched": matched_phrases[:5],
            })

    if not results:
        return []

    # Normalise scores so the best match is always 100 %.
    max_score = max(r["raw_score"] for r in results)
    for r in results:
        r["percent"] = round((r["raw_score"] / max_score) * 100)

    results.sort(key=lambda x: x["raw_score"], reverse=True)
    return results[:3]


# =========================================================
# 5b. CROSS-SDG SYNERGIES & CONNECTION ENGINE
#     Grounded in UN sustainability science (UN DESA/ICSU).
#     Maps systemic relationships and interdependencies.
# =========================================================

SDG_SYNERGIES = {
    1: [
        {"target_sdg": 2, "rationale": "Poverty reduction enhances food access and purchasing power, while rural agricultural investments lift smallholder farmers out of poverty."},
        {"target_sdg": 8, "rationale": "Creation of decent, stable employment and fair wages provides the most durable, direct exit pathway from generational poverty."},
        {"target_sdg": 10, "rationale": "Universal social safety nets, progressive tax regimes, and public transfers dismantle structural income and wealth disparities."},
        {"target_sdg": 4, "rationale": "Affordable, inclusive education breaks intergenerational poverty traps by expanding livelihood opportunities for underprivileged youth."},
    ],
    2: [
        {"target_sdg": 1, "rationale": "Ending hunger and malnutrition boosts worker productivity and enables impoverished farming households to build economic resilience."},
        {"target_sdg": 3, "rationale": "Consistent access to diverse, nutritious food directly reduces maternal mortality, stunting, and diet-related chronic conditions."},
        {"target_sdg": 12, "rationale": "Halving post-harvest food loss and consumer food waste preserves vital food supplies without requiring additional agricultural land."},
        {"target_sdg": 15, "rationale": "Regenerative soil management, organic fertilization, and agroforestry prevent farmland desertification and biodiversity loss."},
    ],
    3: [
        {"target_sdg": 6, "rationale": "Unrestricted access to potable drinking water and modern sanitation halts lethal waterborne epidemics like cholera and dysentery."},
        {"target_sdg": 11, "rationale": "Decarbonized public transit, active urban mobility, and urban canopy cover slash respiratory disease from fine particulate pollution."},
        {"target_sdg": 13, "rationale": "Swift climate mitigation shields vulnerable populations from catastrophic heatwaves, vector-borne illnesses, and extreme storm impacts."},
    ],
    4: [
        {"target_sdg": 5, "rationale": "Universal secondary schooling for girls is internationally recognized as the single most effective catalyst for eliminating gender discrimination."},
        {"target_sdg": 8, "rationale": "Accessible digital literacy, STEM programs, and technical vocational training equip young people for high-productivity green economies."},
        {"target_sdg": 10, "rationale": "Equitable, high-quality public schooling equips underprivileged students with tools to overcome systemic socio-economic divides."},
    ],
    5: [
        {"target_sdg": 4, "rationale": "Educated women and girls participate far more prominently in community governance, technical sectors, and policy leadership."},
        {"target_sdg": 8, "rationale": "Closing gender wage gaps, granting land rights, and financing female entrepreneurs delivers substantial macroeconomic growth."},
        {"target_sdg": 10, "rationale": "Dismantling patriarchal legal and cultural barriers accelerates broad societal equity across ethnic and demographic groups."},
    ],
    6: [
        {"target_sdg": 3, "rationale": "Safe drinking water, reliable hygiene facilities, and municipal sanitation are foundational pillars for community preventative health."},
        {"target_sdg": 14, "rationale": "Rigorous tertiary wastewater treatment prevents heavy metals, municipal plastics, and agricultural runoff from destroying marine estuaries."},
        {"target_sdg": 15, "rationale": "Preserving freshwater river basins, aquifers, and wetlands sustains terrestrial wildlife corridors and fertile agricultural land."},
    ],
    7: [
        {"target_sdg": 13, "rationale": "Rapid deployment of solar, wind, and storage technologies replaces fossil combustion, serving as the central engine of climate mitigation."},
        {"target_sdg": 9, "rationale": "Smart power grids, industrial electrification, and clean microgrids spur engineering innovation and modernize resilient infrastructure."},
        {"target_sdg": 11, "rationale": "Electrifying metropolitan transit fleets and building heating systems creates cleaner, quieter, low-emission urban centers."},
        {"target_sdg": 1, "rationale": "Affordable distributed solar power in off-grid rural communities provides lighting and power to run small home businesses."},
    ],
    8: [
        {"target_sdg": 1, "rationale": "Fair compensation, workplace protections, and formal labor contracts reliably lift vulnerable households permanently out of extreme poverty."},
        {"target_sdg": 9, "rationale": "Investing in sustainable manufacturing, connectivity, and research infrastructure catalyzes high-skill, long-term employment opportunities."},
        {"target_sdg": 12, "rationale": "Embracing circular economy supply chains decouples industrial economic expansion from continuous raw resource extraction."},
    ],
    9: [
        {"target_sdg": 7, "rationale": "Resilient modern industrial parks require decentralized clean energy grids to eliminate dependence on carbon-heavy coal and diesel."},
        {"target_sdg": 8, "rationale": "Digital infrastructure expansion and equitable broadband access unleash digital entrepreneurship across previously isolated regions."},
        {"target_sdg": 11, "rationale": "Modern intermodal transit networks and flood-resilient civil engineering make urban centers safer, efficient, and climate-adapted."},
    ],
    10: [
        {"target_sdg": 1, "rationale": "Progressive fiscal policies, targeted public assistance, and anti-discrimination laws directly reduce deep structural poverty."},
        {"target_sdg": 5, "rationale": "Ensuring equal economic, political, and reproductive autonomy for women dissolves a fundamental source of global inequality."},
        {"target_sdg": 16, "rationale": "Accountable court systems and equal access to legal defense safeguard marginalized groups from exploitation and state overreach."},
    ],
    11: [
        {"target_sdg": 7, "rationale": "Passive-energy building codes and widespread rooftop photovoltaic adoption make dense cities self-sustaining clean power producers."},
        {"target_sdg": 12, "rationale": "Municipal zero-waste mandates, localized composting, and repair cafes foster sustainable consumption patterns across urban populations."},
        {"target_sdg": 13, "rationale": "Constructing permeable pavements, flood retention parks, and green corridors protects urban dwellers from escalating climate disasters."},
    ],
    12: [
        {"target_sdg": 13, "rationale": "Curtailing consumer overconsumption, reducing industrial waste, and extending product lifespans systematically curtails lifecycle greenhouse gas emissions."},
        {"target_sdg": 14, "rationale": "Phasing out single-use packaging and non-biodegradable plastics eliminates millions of metric tons of maritime plastic debris."},
        {"target_sdg": 15, "rationale": "Transitioning to sustainably sourced timber, soy, and agricultural fibers halts relentless virgin forest clearance on land."},
    ],
    13: [
        {"target_sdg": 7, "rationale": "Phasing out coal, oil, and gas by rapidly scaling wind and solar installations is the primary vehicle for reaching net-zero planetary targets."},
        {"target_sdg": 14, "rationale": "Mitigating global warming and excessive CO2 absorption curtails catastrophic ocean acidification and mass coral bleaching events."},
        {"target_sdg": 15, "rationale": "Reforestation and peatland restoration actively sequester gigatons of atmospheric carbon while restoring vital biodiversity havens."},
    ],
    14: [
        {"target_sdg": 2, "rationale": "Strictly regulated, sustainable aquaculture and marine fisheries secure vital protein reserves and coastal subsistence livelihoods."},
        {"target_sdg": 6, "rationale": "Stringent watershed stewardship and upstream industrial wastewater purification ensure clean river runoff into sensitive coastal nurseries."},
        {"target_sdg": 12, "rationale": "Eliminating non-recyclable consumer plastics and micro-beads prevents catastrophic bioaccumulation across marine food webs."},
    ],
    15: [
        {"target_sdg": 13, "rationale": "Conserving mature tropical rainforests and coastal mangroves protects the Earth's most critical natural carbon sequestration repositories."},
        {"target_sdg": 2, "rationale": "Protecting wild insect pollinator populations and soil microbial diversity is imperative for guaranteeing ongoing human food security."},
        {"target_sdg": 6, "rationale": "Forested mountainous watersheds act as natural sponges, filtering clean runoff and recharging critical municipal aquifers."},
    ],
    16: [
        {"target_sdg": 10, "rationale": "Independent judiciary institutions and robust anti-corruption oversight guarantee equal rights and protections for vulnerable minorities."},
        {"target_sdg": 1, "rationale": "Peaceful societies and accountable public administration prevent violent conflicts that abruptly destroy infrastructure and impoverish citizens."},
        {"target_sdg": 17, "rationale": "Transparent governance, civic freedom, and data integrity establish the credibility needed to sustain international aid coalitions."},
    ],
    17: [
        {"target_sdg": 1, "rationale": "Concessionary development funding, fair trade agreements, and sovereign debt forgiveness furnish developing economies with poverty-reduction capital."},
        {"target_sdg": 9, "rationale": "Multilateral intellectual property waivers and North-South technological transfer accelerate global deployment of clean industrial technology."},
        {"target_sdg": 13, "rationale": "Global climate pacts and international loss-and-damage funds enable developing countries to finance large-scale adaptation projects."},
    ],
}


def extract_post_keywords(text):
    """Extract recognized sustainability phrases and keywords from text."""
    if not text:
        return set()
    norm = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    norm = re.sub(r"\s+", " ", norm).strip()
    words = set()
    for keyword_list in SDG_KEYWORDS.values():
        for phrase, _ in keyword_list:
            if phrase in norm:
                words.add(phrase)
    return words


def find_cross_sdg_connections(target_post, all_other_posts):
    """
    Cross-SDG Connection Engine:
    Identifies related ideas across DIFFERENT SDGs using:
    1. Shared user tags (30 pts each)
    2. Overlapping sustainability keywords (15 pts each)
    3. UN-defined inter-SDG synergy alignment (25 pts)
    4. Detected secondary SDG matches (20 pts)
    """
    target_text = (target_post.get("title", "") + " " + target_post.get("content", "")).lower()
    target_tags = set(tags_as_list(target_post.get("tags", "")))
    target_keywords = extract_post_keywords(target_text)
    primary_sdg = target_post.get("sdg_id")

    # Detect secondary SDGs touched by this post
    detected = detect_sdg(target_text)
    secondary_sdgs = [d for d in detected if d["sdg_id"] != primary_sdg]

    # Synergy partner IDs for primary SDG
    synergy_data = SDG_SYNERGIES.get(primary_sdg, [])
    synergy_partners = [s["target_sdg"] for s in synergy_data]

    connections = []
    for other in all_other_posts:
        if other.get("id") == target_post.get("id"):
            continue
        if other.get("sdg_id") == primary_sdg:
            continue  # Focus strictly on CROSS-SDG connections!

        other_text = (other.get("title", "") + " " + other.get("content", "")).lower()
        other_tags = set(tags_as_list(other.get("tags", "")))
        other_keywords = extract_post_keywords(other_text)

        shared_tags = sorted(list(target_tags.intersection(other_tags)))
        shared_keywords = sorted(list(target_keywords.intersection(other_keywords)))

        score = 0
        score += len(shared_tags) * 30
        score += len(shared_keywords) * 15

        is_synergy = other.get("sdg_id") in synergy_partners
        if is_synergy:
            score += 25

        is_detected_secondary = any(d["sdg_id"] == other.get("sdg_id") for d in secondary_sdgs)
        if is_detected_secondary:
            score += 20

        if score >= 15:  # Connection threshold
            strength = min(98, 45 + score)
            reasons = []
            if shared_tags:
                reasons.append(f"shared tags (#{', #'.join(shared_tags)})")
            if shared_keywords:
                reasons.append(f"shared keywords ({', '.join(shared_keywords[:3])})")
            if is_synergy:
                reasons.append(f"recognized UN synergy between SDG {primary_sdg} and SDG {other.get('sdg_id')}")

            explanation = "Connected via " + "; ".join(reasons) + "." if reasons else "thematic sustainability overlap."
            other_sdg_info = next((s for s in sdgs if s["id"] == other.get("sdg_id")), None)

            connections.append({
                "post": other,
                "sdg": other_sdg_info,
                "score": score,
                "strength": strength,
                "shared_tags": shared_tags,
                "shared_keywords": shared_keywords[:4],
                "explanation": explanation
            })

    connections.sort(key=lambda x: x["score"], reverse=True)

    # Attach SDG metadata to synergy partners for clean template rendering
    enriched_synergies = []
    for syn in synergy_data:
        target_info = next((s for s in sdgs if s["id"] == syn["target_sdg"]), None)
        enriched_synergies.append({
            **syn,
            "target_info": target_info
        })

    return {
        "secondary_sdgs": secondary_sdgs[:3],
        "connected_posts": connections[:4],
        "synergy_partners": enriched_synergies
    }


# =========================================================
# 5c. IDEA-TO-ACTION GENERATOR KNOWLEDGE BASE & ENGINE
#     Converts conceptual problem descriptions into structured,
#     phased execution plans with stakeholders, resources & KPIs.
# =========================================================

SDG_ACTION_TEMPLATES = {
    1: {  # No Poverty
        "phases": [
            {
                "phase_num": 1,
                "title": "Needs Assessment & Community Mapping",
                "timeline": "Weeks 1–3",
                "objective": "Identify vulnerable households, local cost burdens, and existing social support gaps regarding {topic}.",
                "steps": [
                    "Conduct structured interviews with community residents and grassroots relief workers.",
                    "Map out local food banks, community centers, and subsidized welfare resources.",
                    "Define quantitative baseline metrics: average household emergency fund and essential living expenses."
                ]
            },
            {
                "phase_num": 2,
                "title": "Coalition Building & Skill Resource Mobilization",
                "timeline": "Weeks 4–7",
                "objective": "Form partnerships with vocational centers, local employers, and microfinance charities.",
                "steps": [
                    "Host a multi-stakeholder round-table to secure workshop venues and training mentors.",
                    "Design practical curriculum for financial literacy, digital gig skills, and trade apprenticeships.",
                    "Draft formal Memorandums of Understanding (MoUs) with volunteer trainers and welfare groups."
                ]
            },
            {
                "phase_num": 3,
                "title": "Pilot Community Hub & Training Deployment",
                "timeline": "Weeks 8–14",
                "objective": "Launch initial training cohort and emergency relief coordination point for {topic}.",
                "steps": [
                    "Enroll a test cohort of 25–40 participants for free skill workshops and resume clinics.",
                    "Establish a transparent direct-aid referral desk matching families with emergency supplies.",
                    "Implement a weekly attendance and feedback tracking dashboard."
                ]
            },
            {
                "phase_num": 4,
                "title": "Impact Evaluation & Micro-Grant Scaling",
                "timeline": "Weeks 15+",
                "objective": "Measure income increases, secure sustained municipal funding, and scale micro-grants.",
                "steps": [
                    "Measure employment placement rate and average household discretionary income improvement.",
                    "Publish a comprehensive case study to unlock corporate CSR grants and municipal funding.",
                    "Transition program leadership to a community-led steering committee for permanent self-reliance."
                ]
            }
        ],
        "stakeholders": [
            {"name": "Local Welfare & Social Services", "role": "Provide official demographic data and verify low-income beneficiary lists."},
            {"name": "Vocational Training Institutes & Tutors", "role": "Deliver certified technical, digital, and entrepreneurship courses."},
            {"name": "Community Microfinance / Credit Unions", "role": "Supply seed micro-loans and emergency non-predatory credit lines."},
            {"name": "Local Business Chambers / Employers", "role": "Commit to priority job interviews and paid internship slots for graduates."}
        ],
        "resources": [
            {"category": "Infrastructure", "detail": "Community center classroom space, internet-connected refurbished laptops."},
            {"category": "Human Capital", "detail": "Volunteer career advisors, social workers, and peer financial mentors."},
            {"category": "Funding Channels", "detail": "University social innovation grants, local corporate CSR sponsorship, community crowdfunding."},
            {"category": "Policy & Governance", "detail": "Data privacy protections for vulnerable beneficiaries and child protection protocols."}
        ],
        "kpis": [
            "At least 75% of enrolled participants complete the {topic} training curriculum.",
            "Minimum 40% of program graduates secure stable employment or launch a micro-venture within 90 days.",
            "100% of emergency aid allocations audited and publicly accounted for with zero administrative leakage.",
            "Establish recurring monthly support for 50+ vulnerable neighborhood families."
        ],
        "risks": [
            {"risk": "Low attendance due to transport or child care barriers.", "mitigation": "Provide on-site peer childcare and micro-stipends for transit fare."},
            {"risk": "Mismatch between training curriculum and local job demand.", "mitigation": "Co-design course syllabi directly with hiring local businesses."},
            {"risk": "Funding exhaustion after initial pilot.", "mitigation": "Tie program to recurring municipal welfare budgets and local cooperative credit unions."}
        ]
    },
    2: {  # Zero Hunger
        "phases": [
            {
                "phase_num": 1,
                "title": "Food Waste Audit & Nutrition Mapping",
                "timeline": "Weeks 1–3",
                "objective": "Quantify local food waste streams from markets/dining halls and identify food-insecure zones regarding {topic}.",
                "steps": [
                    "Conduct a 14-day daily food waste weight audit across local cafeterias, grocery stores, and restaurants.",
                    "Survey student and community populations to identify skip-meal rates and nutrition deficits.",
                    "Inspect available vacant plots or rooftops suitable for localized micro-farming."
                ]
            },
            {
                "phase_num": 2,
                "title": "Cold-Chain Logistics & Donor Agreements",
                "timeline": "Weeks 4–6",
                "objective": "Establish safe redistribution logistics and supply agreements with food businesses.",
                "steps": [
                    "Sign surplus food donation waivers compliant with food safety legislation (e.g. Good Samaritan Food Donation acts).",
                    "Acquire certified food-grade storage containers, temperature coolers, and delivery carts.",
                    "Form a roster of certified student/community food handlers trained in sanitary logistics."
                ]
            },
            {
                "phase_num": 3,
                "title": "Pantry Launch & Composting Installation",
                "timeline": "Weeks 7–12",
                "objective": "Roll out scheduled surplus food distribution and establish organic composting beds for {topic}.",
                "steps": [
                    "Launch bi-weekly anonymous community food pantry distribution sessions.",
                    "Install dual-chamber composting bins to process unavoidable organic scraps into nutrient-rich soil.",
                    "Seed initial organic raised garden beds with drought-tolerant, high-yield vegetable varieties."
                ]
            },
            {
                "phase_num": 4,
                "title": "Circular Supply System & Farm Scaling",
                "timeline": "Weeks 13+",
                "objective": "Integrate urban harvest into community kitchens and automate surplus collection routes.",
                "steps": [
                    "Harvest first vegetable crops and integrate directly into community meals.",
                    "Deploy an automated alert bot notifying registered students when hot surplus food is available.",
                    "Document total metric tons of food diverted from landfill and carbon emissions averted."
                ]
            }
        ],
        "stakeholders": [
            {"name": "Campus Dining & Local Grocers", "role": "Supply safe, unconsumed surplus food and organize daily pickup schedules."},
            {"name": "Public Health & Food Safety Inspectors", "role": "Validate temperature logging, allergen labeling, and sanitary compliance."},
            {"name": "Agronomy / Botany Faculty & Students", "role": "Oversee raised bed soil science, crop rotation, and composting efficiency."},
            {"name": "Community Relief Kitchens & Shelters", "role": "Distribute prepared meals directly to unsheltered and vulnerable residents."}
        ],
        "resources": [
            {"category": "Equipment", "detail": "Refrigerated transport bags, digital food thermometers, aerated compost tumblers, garden tools."},
            {"category": "Human Capital", "detail": "Trained food-safety volunteers, volunteer drivers, urban garden coordinators."},
            {"category": "Funding Channels", "detail": "Campus Green Innovation Fund, zero-waste municipal grants, local grocery sponsorships."},
            {"category": "Policy & Governance", "detail": "Written food liability waiver protocols, strict allergen labeling standards."}
        ],
        "kpis": [
            "Divert at least 500 kg of edible food from municipal landfills every month.",
            "Provide 250+ balanced, nutritious meals monthly to food-insecure community members.",
            "Generate 100 kg of certified organic compost per quarter for community garden beds.",
            "Achieve zero reported food-borne illness incidents through strict temperature logging."
        ],
        "risks": [
            {"risk": "Food spoilage during delayed transportation.", "mitigation": "Establish strict 90-minute maximum transit thresholds with insulated cold bags."},
            {"risk": "Social stigma preventing students from using the food pantry.", "mitigation": "Implement discreet mobile order pickups and locate pantry in neutral student hub."},
            {"risk": "Seasonal crop failure in urban garden.", "mitigation": "Use hardy indigenous perennial greens and automated drip irrigation."}
        ]
    },
    3: {  # Good Health & Well-being
        "phases": [
            {
                "phase_num": 1,
                "title": "Health Risk & Access Assessment",
                "timeline": "Weeks 1–3",
                "objective": "Analyze community epidemiological data, stress indicators, or clinical gaps regarding {topic}.",
                "steps": [
                    "Conduct an anonymous digital mental health and preventative wellness survey.",
                    "Review neighborhood access to certified clinics, counseling services, and recreational green spaces.",
                    "Identify key barrier factors: cost, cultural stigma, language barriers, or scheduling conflicts."
                ]
            },
            {
                "phase_num": 2,
                "title": "Clinical Partnership & Peer Counselor Certification",
                "timeline": "Weeks 4–7",
                "objective": "Mobilize medical advisors, counselors, and train student peer ambassadors.",
                "steps": [
                    "Partner with university health services or local medical charities for clinical oversight.",
                    "Conduct accredited Mental Health First Aid or community health worker training for 20 peer leaders.",
                    "Create multilingual educational infographics and self-care emergency resource directories."
                ]
            },
            {
                "phase_num": 3,
                "title": "Wellness Hub & Mobile Screening Launch",
                "timeline": "Weeks 8–13",
                "objective": "Host free preventative screening clinics, peer drop-in sessions, and awareness campaigns for {topic}.",
                "steps": [
                    "Host monthly free screening days (blood pressure, diabetes, vision, stress audits).",
                    "Open safe, confidential peer-led wellness circles and de-stigmatization workshops.",
                    "Establish active referral pipelines to certified therapists and subsidized pharmacies."
                ]
            },
            {
                "phase_num": 4,
                "title": "Long-Term Integration & Policy Reform",
                "timeline": "Weeks 14+",
                "objective": "Institutionalize wellness breaks, policy accommodations, and longitudinal health tracking.",
                "steps": [
                    "Advocate for institutional mental health days and subsidized tele-health access.",
                    "Publish anonymous wellness outcome data comparing baseline and 6-month wellbeing scores.",
                    "Present findings to public health boards to secure sustained operational grants."
                ]
            }
        ],
        "stakeholders": [
            {"name": "University / Municipal Health Center", "role": "Provide licensed medical supervision, clinical referrals, and diagnostic kits."},
            {"name": "Certified Psychologists & Social Workers", "role": "Supervise peer counselors and manage urgent crisis escalations."},
            {"name": "Student Wellness & Athletic Clubs", "role": "Host group fitness, mindfulness workshops, and active lifestyle events."},
            {"name": "Public Health Authorities", "role": "Supply free immunization doses, preventative educational material, and test kits."}
        ],
        "resources": [
            {"category": "Equipment", "detail": "Automated blood pressure monitors, glucose test strips, quiet counseling space."},
            {"category": "Human Capital", "detail": "Certified peer counselors, volunteer registered nurses, wellness workshop instructors."},
            {"category": "Funding Channels", "detail": "Student health fee allocations, public health innovation grants, philanthropic wellness gifts."},
            {"category": "Policy & Governance", "detail": "Strict patient confidentiality protocols and clear emergency psychological triage protocols."}
        ],
        "kpis": [
            "Engage 300+ unique participants in preventative health screenings or peer support sessions.",
            "Reduce average wait time for urgent counseling referrals from 3 weeks to under 48 hours.",
            "Achieve an 85%+ satisfaction rating regarding safe, non-judgmental community support.",
            "Train at least 25 certified community members in preventative first aid."
        ],
        "risks": [
            {"risk": "Breach of confidentiality damaging participant trust.", "mitigation": "Enforce strict non-identifiable tracking and signed legal privacy agreements."},
            {"risk": "Peer counselors experiencing vicarious burnout.", "mitigation": "Mandate bi-weekly debrief sessions with licensed clinical supervisors."},
            {"risk": "Low male or marginalized group participation due to stigma.", "mitigation": "Tailor outreach with relatable language and anonymous digital screening avenues."}
        ]
    },
    4: {  # Quality Education
        "phases": [
            {
                "phase_num": 1,
                "title": "Learning Gap & Resource Audit",
                "timeline": "Weeks 1–3",
                "objective": "Identify under-resourced classrooms, digital divide challenges, and literacy deficits regarding {topic}.",
                "steps": [
                    "Survey local public schools or student cohorts to pinpoint subjects with high failure/dropout rates.",
                    "Audit availability of textbooks, digital devices, and reliable internet access among students.",
                    "Catalogue open-source curricula and free educational software tools suitable for adaptation."
                ]
            },
            {
                "phase_num": 2,
                "title": "Curriculum Adaptation & Tutor Mobilization",
                "timeline": "Weeks 4–7",
                "objective": "Recruit high-performing student tutors and assemble accessible learning toolkits.",
                "steps": [
                    "Recruit and train 30 university student volunteers in empathetic tutoring and pedagogic techniques.",
                    "Adapt STEM, literacy, or digital skill modules into interactive, bite-sized offline-accessible formats.",
                    "Establish a laptop/tablet collection drive to refurbish disused electronics for underprivileged learners."
                ]
            },
            {
                "phase_num": 3,
                "title": "After-School Tutoring & Device Distribution",
                "timeline": "Weeks 8–14",
                "objective": "Launch weekly peer tutoring labs and disburse refurbished learning tech for {topic}.",
                "steps": [
                    "Run bi-weekly after-school homework clubs and STEM coding bootcamps for 60+ students.",
                    "Distribute 20+ refurbished tablets loaded with offline digital encyclopedias and coding tools.",
                    "Track individual student academic comprehension through weekly self-assessment quizzes."
                ]
            },
            {
                "phase_num": 4,
                "title": "Academic Progress Review & Open-Source Scaling",
                "timeline": "Weeks 15+",
                "objective": "Evaluate exam grade improvements and release curriculum as an open-access toolkit.",
                "steps": [
                    "Compare end-of-term standardized test scores between participating students and historical baseline.",
                    "Open-source the entire tutoring handbook and slide decks under Creative Commons licenses.",
                    "Partner with school districts to integrate the peer-tutoring model into standard extracurricular credit."
                ]
            }
        ],
        "stakeholders": [
            {"name": "Local Public School Principals & Teachers", "role": "Identify struggling students, host study sessions, and review lesson plans."},
            {"name": "University Student Tutor Volunteers", "role": "Provide 1-on-1 and small group mentorship, coaching, and homework support."},
            {"name": "Corporate IT Donors", "role": "Donate decommissioned laptops, monitors, and networking hardware for refurbishment."},
            {"name": "Parent-Teacher Associations (PTAs)", "role": "Ensure parental consent, safe student transit, and continuous feedback."}
        ],
        "resources": [
            {"category": "Equipment", "detail": "Refurbished laptops/tablets, educational stationery, open-source e-readers, projectors."},
            {"category": "Human Capital", "detail": "Volunteer academic tutors, curriculum designers, IT refurbishment technicians."},
            {"category": "Funding Channels", "detail": "Educational equity grants, university alumni donations, student union budget."},
            {"category": "Policy & Governance", "detail": "Background checks for all volunteers working with minors, parental consent waivers."}
        ],
        "kpis": [
            "Demonstrate a minimum 15% grade average improvement among tutored students over 1 semester.",
            "Refurbish and gift 25+ certified working digital learning devices to low-income learners.",
            "Deliver 200+ cumulative volunteer tutoring hours across the pilot term.",
            "Achieve an 80%+ student retention rate over the entire after-school curriculum."
        ],
        "risks": [
            {"risk": "High volunteer tutor drop-out during exam periods.", "mitigation": "Establish a rotating substitute pool and award formal community service academic credits."},
            {"risk": "Students lacking internet connectivity at home.", "mitigation": "Pre-load all devices with offline-first learning platforms (e.g. Kiwix, Kolibri)."},
            {"risk": "Resistance from parents unfamiliar with digital curriculum.", "mitigation": "Host weekend family demo workshops showcasing how the tools help homework."}
        ]
    },
    7: {  # Clean Energy
        "phases": [
            {
                "phase_num": 1,
                "title": "Energy Consumption & Solar Feasibility Audit",
                "timeline": "Weeks 1–4",
                "objective": "Benchmark electricity usage, identify power waste hotspots, and assess solar potential regarding {topic}.",
                "steps": [
                    "Collect and analyze 12 months of electricity bills across campus/facility buildings to identify peak loads.",
                    "Conduct rooftop structural inspections, solar irradiance measurements, and shadow modeling.",
                    "Install temporary IoT smart energy plugs to pinpoint vampire loads in computer labs and offices."
                ]
            },
            {
                "phase_num": 2,
                "title": "Technical Engineering Design & Vendor Bidding",
                "timeline": "Weeks 5–8",
                "objective": "Produce solar PV schematics, financial payback models, and draft procurement tenders.",
                "steps": [
                    "Collaborate with electrical engineering faculty to calculate optimal inverter capacity and battery sizing.",
                    "Draft competitive Request for Proposals (RFP) specifying Tier-1 solar panels and warranty terms.",
                    "Compute levelized cost of energy (LCOE) and financial break-even projections (typically 3–5 years)."
                ]
            },
            {
                "phase_num": 3,
                "title": "Pilot Installation & Campus Energy Contest",
                "timeline": "Weeks 9–16",
                "objective": "Install demo solar microgrid and run behavioral energy conservation campaign for {topic}.",
                "steps": [
                    "Install a 10 kW pilot grid-tied rooftop solar array on a selected high-visibility campus building.",
                    "Deploy real-time digital dashboard in main lobby showcasing current watts generated and CO2 averted.",
                    "Launch inter-dorm / inter-office 'Energy Saver Cup' incentivizing simple power-down habits."
                ]
            },
            {
                "phase_num": 4,
                "title": "Grid Interconnection & Campus-Wide Scaling",
                "timeline": "Weeks 17+",
                "objective": "Formalize net-metering utility interconnection and expand PV arrays across all rooftops.",
                "steps": [
                    "Complete utility net-metering inspection and begin feeding clean surplus electricity to the grid.",
                    "Reinvest electricity bill savings into a revolving green fund to finance phase 2 rooftop installations.",
                    "Publish a peer-reviewed campus decarbonization blueprint to guide other regional institutions."
                ]
            }
        ],
        "stakeholders": [
            {"name": "Campus Facilities & Electrical Maintenance", "role": "Provide building blue-prints, electrical panels access, and engineering approvals."},
            {"name": "Regional Electric Utility Company", "role": "Authorize net-metering agreements, bidirectional meter install, and safety inspections."},
            {"name": "Renewable Energy Engineering Faculty", "role": "Review system load calculations, inverter efficiency, and student research integration."},
            {"name": "Solar Equipment Contractors & Installers", "role": "Supply Tier-1 photovoltaic panels, mounting racks, and perform certified installation."}
        ],
        "resources": [
            {"category": "Equipment", "detail": "Solar PV modules, MPPT inverters, aluminum racking, bidirectional smart meters, IoT monitors."},
            {"category": "Human Capital", "detail": "Licensed electrical contractors, solar design engineers, student energy auditors."},
            {"category": "Funding Channels", "detail": "Revolving green energy fund, government clean energy subsidies, corporate power purchase agreements (PPAs)."},
            {"category": "Policy & Governance", "detail": "Building code compliance, rooftop load engineering sign-off, net-metering interconnection permits."}
        ],
        "kpis": [
            "Generate at least 14,000 kWh of clean renewable solar electricity annually from pilot array.",
            "Reduce facility baseline carbon emissions by 10 metric tons of CO2 equivalent per year.",
            "Cut pilot building grid electricity bills by 15–20% in the first operating quarter.",
            "Engage 500+ campus members through real-time energy dashboards and conservation campaigns."
        ],
        "risks": [
            {"risk": "High initial capital expenditure for solar hardware.", "mitigation": "Utilize Solar Power Purchase Agreements (PPAs) where a vendor installs equipment for zero upfront cost."},
            {"risk": "Unexpected roof repair needs delaying mounting.", "mitigation": "Conduct certified drone-based structural integrity scans before finalizing contracts."},
            {"risk": "Regulatory utility delays approving grid feed-in.", "mitigation": "Design system initially with zero-export smart inverters while utility approval is pending."}
        ]
    },
    12: {  # Responsible Consumption & Production
        "phases": [
            {
                "phase_num": 1,
                "title": "Waste Stream Characterization Audit",
                "timeline": "Weeks 1–3",
                "objective": "Conduct comprehensive physical waste sorting audit to quantify plastic and single-use volumes regarding {topic}.",
                "steps": [
                    "Sort and weigh 100 kg of campus/community waste over 7 consecutive days into 8 material categories.",
                    "Catalog high-volume disposable items: coffee cups, plastic bottles, food takeaway clamshells, packaging.",
                    "Survey local vendors and dining providers on willingness to adopt compostable/reusable alternatives."
                ]
            },
            {
                "phase_num": 2,
                "title": "Reusable Infrastructure & Vendor Pledges",
                "timeline": "Weeks 4–7",
                "objective": "Install standardized 3-stream waste bins and secure vendor commitments to phase out disposables.",
                "steps": [
                    "Design high-contrast visual bin signage with photos showing exactly what goes where.",
                    "Partner with campus cafes to implement a 10% discount for customers bringing reusable mugs/containers.",
                    "Set up a pilot 'Cup Library' or stainless steel container deposit-return checkout system."
                ]
            },
            {
                "phase_num": 3,
                "title": "Zero-Waste Campaign & E-Waste Drive",
                "timeline": "Weeks 8–13",
                "objective": "Launch campus-wide zero waste challenge and specialized electronic waste recycling station for {topic}.",
                "steps": [
                    "Host monthly 'Repair Cafes' where engineering volunteers repair broken electronics and clothing.",
                    "Install secure e-waste drop-off bins partnered with certified R2/e-Stewards recycling processors.",
                    "Distribute 500 branded reusable water bottles and map all free cold-water refilling fountains."
                ]
            },
            {
                "phase_num": 4,
                "title": "Policy Institutionalization & Landfill Diversion",
                "timeline": "Weeks 14+",
                "objective": "Enact official single-use plastic procurement bans and audit diversion progress.",
                "steps": [
                    "Submit formal single-use plastic ban policy to campus administration and event guidelines.",
                    "Conduct follow-up waste audit to measure percentage reduction in landfill-bound tonnage.",
                    "Publish a transparent annual Circular Campus Progress Report with actionable next targets."
                ]
            }
        ],
        "stakeholders": [
            {"name": "Campus / Municipal Waste Management", "role": "Provide standardized 3-stream bins and manage pickup logistics with recycling facilities."},
            {"name": "Dining Services & Commercial Food Vendors", "role": "Transition from single-use plastics to certified compostables and honor reusable discounts."},
            {"name": "Certified E-Waste Recycling Partners", "role": "Safely collect, strip, and recycle electronic waste without toxic export."},
            {"name": "Student Sustainability Coalition", "role": "Staff sorting education stations, run repair cafes, and lead peer outreach."}
        ],
        "resources": [
            {"category": "Equipment", "detail": "Color-coded 3-stream waste stations, heavy-duty scales for waste audits, stainless container deposit kits."},
            {"category": "Human Capital", "detail": "Waste audit volunteer team, repair cafe volunteer technicians, student zero-waste ambassadors."},
            {"category": "Funding Channels", "detail": "Municipal waste reduction grants, container deposit revolving pool, campus sustainability fund."},
            {"category": "Policy & Governance", "detail": "Campus ban on non-essential single-use plastics, green event procurement guidelines."}
        ],
        "kpis": [
            "Achieve at least a 35% reduction in total single-use plastic waste within 6 months.",
            "Divert 5+ metric tons of recyclable paper, metal, and compostables from municipal landfills per semester.",
            "Collect and safely process 500+ kg of hazardous consumer e-waste and batteries.",
            "Repair and return 75+ broken consumer items during student-led Repair Cafe sessions."
        ],
        "risks": [
            {"risk": "Contamination in recycling bins causing entire loads to be landfilled.", "mitigation": "Install prominent photo-based bin lids and deploy peer 'bin monitors' during peak hours."},
            {"risk": "Vendor resistance due to higher cost of compostable packaging.", "mitigation": "Aggregate purchasing across all vendors to negotiate bulk-rate discounts on compostable wares."},
            {"risk": "Customers losing deposit containers.", "mitigation": "Use simple QR-code student ID checkouts tied to existing campus cards."}
        ]
    },
    13: {  # Climate Action
        "phases": [
            {
                "phase_num": 1,
                "title": "Carbon Footprint & Climate Vulnerability Audit",
                "timeline": "Weeks 1–4",
                "objective": "Calculate scope 1, 2, and 3 carbon emissions and map local extreme weather vulnerabilities regarding {topic}.",
                "steps": [
                    "Compile institutional greenhouse gas (GHG) inventory covering fuel, electricity, and commuter transit.",
                    "Map local heat-island hotspots and flood-prone drainage basins using satellite and GIS tools.",
                    "Survey community readiness and awareness regarding severe climate disruption and heatwaves."
                ]
            },
            {
                "phase_num": 2,
                "title": "Climate Action Roadmap & Decarbonization Targets",
                "timeline": "Weeks 5–8",
                "objective": "Draft a Paris-aligned Net-Zero climate action pledge with 2030 and 2040 milestones.",
                "steps": [
                    "Form a Climate Action Taskforce uniting faculty, student leaders, and facilities directors.",
                    "Model cost-benefit pathways: building retrofits, active transit incentives, and green energy sourcing.",
                    "Draft an official Climate Emergency Declaration and Net-Zero Transition Charter for formal signing."
                ]
            },
            {
                "phase_num": 3,
                "title": "High-Impact Pilot Projects & Urban Reforestation",
                "timeline": "Weeks 9–16",
                "objective": "Implement immediate high-visibility mitigation and nature-based adaptation projects for {topic}.",
                "steps": [
                    "Plant 200+ native climate-resilient trees in urban heat-island corridors to expand cooling shade.",
                    "Deploy protected bike parking, repair stands, and transit subsidization to disincentivize single-occupancy driving.",
                    "Install smart programmable thermostats across major facilities to eliminate off-hour HVAC heating/cooling waste."
                ]
            },
            {
                "phase_num": 4,
                "title": "Annual Carbon Reporting & Municipal Advocacy",
                "timeline": "Weeks 17+",
                "objective": "Publish transparent greenhouse gas emissions accounting and lobby for municipal climate policy.",
                "steps": [
                    "Publish the first annual Climate Progress Report tracking exact metric tons of CO2 averted.",
                    "Present findings at city council climate committee to advocate for regional bike corridors and clean grid rules.",
                    "Establish a permanent student-led climate resilience monitoring fellowship."
                ]
            }
        ],
        "stakeholders": [
            {"name": "Municipal Climate & Sustainability Office", "role": "Coordinate local climate adaptation plans and share regional emissions inventory data."},
            {"name": "Campus Facilities & Energy Management", "role": "Implement HVAC efficiency controls, building weatherization, and fleet electrification."},
            {"name": "Environmental Science Faculty & Researchers", "role": "Validate carbon accounting methodology and model local microclimate benefits."},
            {"name": "Youth Climate & Transit Advocacy Groups", "role": "Mobilize student participation, organize tree planting, and lead transit surveys."}
        ],
        "resources": [
            {"category": "Equipment", "detail": "Native climate-hardy saplings, mulch, smart thermostats, commuter bike repair stations."},
            {"category": "Human Capital", "detail": "Carbon accounting student fellows, volunteer tree planters, GIS mapping analysts."},
            {"category": "Funding Channels", "detail": "State / federal climate resilience grants, green revolving funds, private environmental endowments."},
            {"category": "Policy & Governance", "detail": "Institutional Net-Zero commitment pledge, climate-aligned travel and procurement policy."}
        ],
        "kpis": [
            "Plant and maintain 200+ native saplings with an audited 85%+ survival rate after 12 months.",
            "Reduce total institutional facility greenhouse gas emissions by 10% in Year 1.",
            "Increase public transit and bicycle commuting share by 20% across participating campus community.",
            "Publish an open-access annual greenhouse gas emissions inventory complying with GHG Protocol standards."
        ],
        "risks": [
            {"risk": "Tree sapling mortality due to summer drought.", "mitigation": "Install slow-release watering bags and pair each sapling with a student volunteer steward."},
            {"risk": "Institutional pushback against carbon reduction mandates.", "mitigation": "Frame energy efficiency projects through their direct cost-savings and rapid payback periods."},
            {"risk": "Community apathy regarding long-term climate targets.", "mitigation": "Focus initiatives on tangible immediate benefits: cooler streets, cleaner air, and reduced bills."}
        ]
    }
}

# Generic fallback template for any SDG not explicitly overridden above
DEFAULT_ACTION_TEMPLATE = {
    "phases": [
        {
            "phase_num": 1,
            "title": "Baseline Research & Problem Scoping",
            "timeline": "Weeks 1–3",
            "objective": "Map community challenges, audit existing efforts, and collect quantitative baseline data on {topic}.",
            "steps": [
                "Conduct stakeholder interviews and anonymous community surveys to assess immediate priorities.",
                "Review existing local municipal programs and regional data to identify unserved gaps.",
                "Define core measurable success criteria and draft a formal project charter."
            ]
        },
        {
            "phase_num": 2,
            "title": "Coalition Building & Solution Prototyping",
            "timeline": "Weeks 4–7",
            "objective": "Assemble cross-sector partners, secure initial resources, and engineer a prototype solution.",
            "steps": [
                "Form an interdisciplinary steering team uniting students, technical mentors, and community organizers.",
                "Design a small-scale, cost-effective prototype or workflow to address {topic}.",
                "Secure necessary institutional permissions, safety sign-offs, and initial micro-seed funding."
            ]
        },
        {
            "phase_num": 3,
            "title": "Pilot Deployment & Field Feedback",
            "timeline": "Weeks 8–14",
            "objective": "Deploy the pilot intervention with a test user cohort and collect weekly performance feedback.",
            "steps": [
                "Launch the pilot initiative with a target group of 30–50 community participants.",
                "Collect weekly operational telemetry, user feedback, and measure real-world performance.",
                "Iterate rapidly to fix operational bottlenecks and refine project workflows."
            ]
        },
        {
            "phase_num": 4,
            "title": "Impact Evaluation & Sustainable Scaling",
            "timeline": "Weeks 15+",
            "objective": "Measure outcome metrics against baseline, publish results, and transition to permanent operation.",
            "steps": [
                "Analyze final impact metrics and prepare a formal Project Impact Evaluation Report.",
                "Present outcomes to community leaders, sponsors, and academic faculty to unlock ongoing funding.",
                "Package open-source toolkits, documentation, and handover guides for regional replication."
            ]
        }
    ],
    "stakeholders": [
        {"name": "Local Community & Student Leaders", "role": "Drive ground-level engagement, provide user feedback, and lead daily operations."},
        {"name": "Academic Mentors & Domain Experts", "role": "Provide methodological rigor, technical oversight, and independent evaluation."},
        {"name": "Municipal / Public Agency Representatives", "role": "Align project with public development priorities and supply regulatory approvals."},
        {"name": "Private Sector / Non-Profit Sponsors", "role": "Provide in-kind equipment, mentorship, and seed grant funding."}
    ],
    "resources": [
        {"category": "Equipment & Digital Tools", "detail": "Hardware toolkits, digital collaboration workspaces, monitoring and survey software."},
        {"category": "Human Capital", "detail": "Project managers, student researchers, community organizers, technical advisors."},
        {"category": "Funding Channels", "detail": "Student innovation grants, community crowdfunding, university social impact awards."},
        {"category": "Policy & Governance", "detail": "Institutional permissions, risk waivers, and open-source licensing frameworks."}
    ],
    "kpis": [
        "Engage at least 150+ community members directly through workshops, surveys, or pilot services.",
        "Achieve a verified 25% improvement on the primary target indicator within 4 months of rollout.",
        "Document and publicly share 100% of project methodology and operational learnings.",
        "Secure long-term operational commitments to sustain the initiative beyond the initial pilot phase."
    ],
    "risks": [
        {"risk": "Drop in participant engagement over time.", "mitigation": "Incorporate gamification, public recognition, and clear milestone celebrations."},
        {"risk": "Resource constraints delaying timeline.", "mitigation": "Design modular milestones so core phases succeed even with partial funding."},
        {"risk": "Key team members graduating or departing.", "mitigation": "Institute formal peer-shadowing and comprehensive operational documentation for continuity."}
    ]
}


def generate_action_plan(idea_text, sdg_id=None):
    """
    Transforms a sustainability concept or forum idea into a practical,
    4-phase execution roadmap with stakeholders, resource blueprints,
    measurable KPIs, and risk mitigation strategies.
    """
    if not idea_text or not idea_text.strip():
        idea_text = "Sustainable community development initiative"

    # Determine target SDG
    if sdg_id and sdg_id in sdg_details:
        target_sdg_id = sdg_id
    else:
        detected = detect_sdg(idea_text)
        target_sdg_id = detected[0]["sdg_id"] if detected else 12

    sdg_info = next((s for s in sdgs if s["id"] == target_sdg_id), None)
    
    # Extract recognized keywords to personalize phrasing
    recognized_kws = list(extract_post_keywords(idea_text))
    kw_highlight = ", ".join(recognized_kws[:3]) if recognized_kws else sdg_info["name"].lower()

    # Domain template lookup with fallback
    action_data = SDG_ACTION_TEMPLATES.get(target_sdg_id, DEFAULT_ACTION_TEMPLATE)

    # Personalize phases
    personalized_phases = []
    for phase in action_data["phases"]:
        personalized_steps = []
        for step in phase["steps"]:
            p_step = step.replace("{topic}", kw_highlight)
            personalized_steps.append(p_step)
        personalized_phases.append({
            "phase_num": phase["phase_num"],
            "title": phase["title"],
            "timeline": phase["timeline"],
            "objective": phase["objective"].replace("{topic}", kw_highlight),
            "steps": personalized_steps
        })

    return {
        "sdg": sdg_info,
        "idea_text": idea_text,
        "detected_keywords": recognized_kws[:6],
        "phases": personalized_phases,
        "stakeholders": action_data["stakeholders"],
        "resources": action_data["resources"],
        "kpis": [kpi.replace("{topic}", kw_highlight) for kpi in action_data["kpis"]],
        "risks": action_data["risks"]
    }


# =========================================================
# 6. HOMEPAGE
# =========================================================

@app.route("/")
def home():
    return render_template(
        "index.html",
        sdgs=sdgs,
        username=session.get("username")
    )


# =========================================================
# 7. INDIVIDUAL SDG PAGES
# =========================================================

@app.route("/sdg/<int:sdg_id>")
def sdg_page(sdg_id):
    sdg = next((item for item in sdgs if item["id"] == sdg_id), None)
    if sdg is None:
        abort(404)

    db = get_db()
    related_posts = db.execute("""
        SELECT posts.id, posts.title, posts.created_at, users.username,
               COUNT(comments.id) AS comment_count
        FROM posts
        JOIN users ON posts.user_id = users.id
        LEFT JOIN comments ON comments.post_id = posts.id
        WHERE posts.sdg_id = ?
        GROUP BY posts.id, posts.title, posts.created_at, users.username
        ORDER BY posts.created_at DESC
        LIMIT 5
    """, (sdg_id,)).fetchall()

    page_data = {**sdg, **sdg_details[sdg_id]}
    return render_template(
        "sdg.html",
        sdg=page_data,
        related_posts=related_posts,
        username=session.get("username")
    )


# =========================================================
# 8. USER REGISTRATION
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
            flash("Username must be 3–20 characters and contain only letters, numbers or underscores.", "error")
            return render_template("register.html")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email address.", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("register.html")

        db = get_db()
        try:
            new_user_id = insert_returning_id(
                db,
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, generate_password_hash(password))
            )
            db.commit()
        except DB_INTEGRITY_ERRORS:
            db.rollback()
            flash("That username or email is already registered.", "error")
            return render_template("register.html")

        session.clear()
        session["user_id"] = new_user_id
        session["username"] = username
        flash("Your account has been created. Welcome!", "success")
        return redirect(url_for("home"))

    return render_template("register.html")


# =========================================================
# 9. USER LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_db().execute(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(?)",
            (username,)
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Incorrect username or password.", "error")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        session["is_moderator"] = bool(user["is_moderator"] == 1)
        flash("You are now logged in.", "success")
        if user["is_moderator"] == 1:
            return redirect(url_for("moderator_dashboard"))
        return redirect(url_for("home"))

    return render_template("login.html")


# =========================================================
# 9B. FORGOT PASSWORD & RESET PASSWORD
# =========================================================

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    dev_reset_url = None

    if request.method == "POST":
        identifier = request.form.get("email", "").strip()
        if not identifier:
            flash("Please enter your registered email address or username.", "error")
            return render_template("forgot_password.html")

        db = get_db()
        user = db.execute(
            "SELECT id, username, email FROM users WHERE LOWER(email) = LOWER(?) OR LOWER(username) = LOWER(?)",
            (identifier, identifier)
        ).fetchone()

        generic_msg = (
            "If an account matches that email or username, we have sent a password reset link. "
            f"Please check your inbox (and spam folder). The link expires in {RESET_TOKEN_EXPIRY_MINUTES} minutes."
        )

        if user is not None:
            raw_token = secrets.token_urlsafe(32)
            token_hash = hash_reset_token(raw_token)
            expires_at = (
                datetime.now(timezone.utc) + timedelta(minutes=RESET_TOKEN_EXPIRY_MINUTES)
            ).isoformat()

            # Invalidate any earlier unused reset tokens for this user.
            db.execute(
                "UPDATE password_reset_tokens SET used = 1 WHERE user_id = ? AND used = 0",
                (user["id"],)
            )
            db.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, expires_at) VALUES (?, ?, ?)",
                (user["id"], token_hash, expires_at)
            )
            db.commit()

            reset_url = build_reset_url(raw_token)
            sent, method = send_password_reset_email(user["email"], user["username"], reset_url)

            if sent:
                flash(generic_msg, "success")
            elif method == "not_configured":
                flash(generic_msg, "info")
                # Show clickable link ONLY for local development (never on Render production).
                allow_dev_link = (
                    os.environ.get("DEV_SHOW_RESET_LINK") == "1"
                    or not os.environ.get("RENDER")
                )
                if allow_dev_link:
                    dev_reset_url = reset_url
            else:
                flash(
                    "We tried to send a reset email, but the email service returned an error. "
                    "Please verify the email settings on the server and try again.",
                    "error"
                )
        else:
            flash(generic_msg, "success")

        return render_template("forgot_password.html", dev_reset_url=dev_reset_url)

    return render_template("forgot_password.html", dev_reset_url=dev_reset_url)


@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    token_hash = hash_reset_token(token)
    db = get_db()
    record = db.execute(
        """
        SELECT prt.id, prt.user_id, prt.expires_at, prt.used, u.username
        FROM password_reset_tokens prt
        JOIN users u ON u.id = prt.user_id
        WHERE prt.token_hash = ?
        """,
        (token_hash,)
    ).fetchone()

    invalid = False
    if record is None or record["used"] != 0:
        invalid = True
    else:
        try:
            expires_at = datetime.fromisoformat(record["expires_at"])
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) > expires_at:
                invalid = True
        except ValueError:
            invalid = True

    if invalid:
        flash("This password reset link is invalid or has expired. Please request a new one.", "error")
        return redirect(url_for("forgot_password"))

    if request.method == "POST":
        new_password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(new_password) < 8:
            flash("New password must contain at least 8 characters.", "error")
            return render_template("reset_password.html", token=token, reset_username=record["username"])

        if new_password != confirm_password:
            flash("Passwords do not match. Please try again.", "error")
            return render_template("reset_password.html", token=token, reset_username=record["username"])

        db.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (generate_password_hash(new_password), record["user_id"])
        )
        # Mark all reset tokens for this user as used.
        db.execute(
            "UPDATE password_reset_tokens SET used = 1 WHERE user_id = ?",
            (record["user_id"],)
        )
        db.commit()

        session.clear()
        flash("Your password has been updated! You can now log in with your new password.", "success")
        return redirect(url_for("login"))

    return render_template("reset_password.html", token=token, reset_username=record["username"])


# =========================================================
# 10. USER LOGOUT
# =========================================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("home"))


# =========================================================
# 11. COMMUNITY FORUM: SEARCH, FILTER AND SORT
# =========================================================

@app.route("/forum")
def forum():
    db = get_db()
    search_query = request.args.get("q", "").strip()
    selected_sdg = request.args.get("sdg", "").strip()
    selected_tag = request.args.get("tag", "").strip().lstrip("#").lower()
    sort_by = request.args.get("sort", "newest").strip()

    if sort_by not in ("newest", "oldest"):
        sort_by = "newest"

    conditions = []
    params = []

    if search_query:
        conditions.append("(LOWER(posts.title) LIKE LOWER(?) OR LOWER(posts.content) LIKE LOWER(?) OR LOWER(posts.tags) LIKE LOWER(?))")
        pattern = f"%{search_query}%"
        params.extend([pattern, pattern, pattern])

    if selected_sdg:
        try:
            selected_sdg_id = int(selected_sdg)
            if selected_sdg_id in sdg_details:
                conditions.append("posts.sdg_id = ?")
                params.append(selected_sdg_id)
            else:
                selected_sdg = ""
        except ValueError:
            selected_sdg = ""

    if selected_tag:
        # Match a complete comma-separated tag, not just a substring.
        conditions.append("(',' || lower(posts.tags) || ',') LIKE ?")
        params.append(f"%,{selected_tag},%")

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    order_clause = (
        "posts.created_at DESC, posts.id DESC"
        if sort_by == "newest"
        else "posts.created_at ASC, posts.id ASC"
    )

    posts = db.execute(
        f"""
        SELECT
            posts.id, posts.user_id, posts.sdg_id, posts.title,
            posts.content, posts.created_at, posts.tags,
            users.username,
            COUNT(comments.id) AS comment_count
        FROM posts
        JOIN users ON posts.user_id = users.id
        LEFT JOIN comments ON comments.post_id = posts.id
        {where_clause}
        GROUP BY
            posts.id, posts.user_id, posts.sdg_id, posts.title,
            posts.content, posts.created_at, posts.tags, users.username
        ORDER BY {order_clause}
        """,
        params
    ).fetchall()

    # Attach tag lists and (for moderator) pending report counts.
    pending_counts_by_post = {}
    if is_current_user_moderator():
        rep_rows = db.execute(
            "SELECT post_id, COUNT(*) AS cnt FROM post_reports WHERE status = 'pending' GROUP BY post_id"
        ).fetchall()
        for r in rep_rows:
            pending_counts_by_post[r["post_id"]] = r["cnt"]

    post_items = []
    for post in posts:
        item = dict(post)
        item["tag_list"] = tags_as_list(item.get("tags", ""))
        item["pending_report_count"] = pending_counts_by_post.get(item["id"], 0)
        post_items.append(item)

    prefill_sdg = request.args.get("prefill_sdg", selected_sdg)
    prefill_title = request.args.get("prefill_title", "")
    prefill_content = request.args.get("prefill_content", "")
    prefill_tags = request.args.get("prefill_tags", "")

    return render_template(
        "forum.html",
        posts=post_items,
        sdgs=sdgs,
        selected_sdg=selected_sdg,
        selected_tag=selected_tag,
        search_query=search_query,
        sort_by=sort_by,
        prefill_sdg=prefill_sdg,
        prefill_title=prefill_title,
        prefill_content=prefill_content,
        prefill_tags=prefill_tags,
        username=session.get("username")
    )


# =========================================================
# 12. CREATE A POST
# =========================================================

@app.route("/create-post", methods=["GET", "POST"])
@login_required
def create_post():
    if request.method == "GET":
        return redirect(url_for("forum"))
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    sdg_id = request.form.get("sdg_id", type=int)
    tags = clean_tags(request.form.get("tags", ""))

    if not title or len(title) > 120:
        flash("Please enter a title of 1–120 characters.", "error")
        return redirect(url_for("forum"))

    if not content or len(content) > 5000:
        flash("Your post must contain 1–5000 characters.", "error")
        return redirect(url_for("forum"))

    if sdg_id not in sdg_details:
        flash("Please select a valid SDG.", "error")
        return redirect(url_for("forum"))

    db = get_db()
    db.execute(
        "INSERT INTO posts (user_id, sdg_id, title, content, tags) VALUES (?, ?, ?, ?, ?)",
        (session["user_id"], sdg_id, title, content, tags)
    )
    db.commit()

    flash("Your post has been published!", "success")
    return redirect(url_for("forum"))


# =========================================================
# 13. VIEW A SINGLE POST AND ITS COMMENTS
# =========================================================

@app.route("/post/<int:post_id>")
def post_detail(post_id):
    db = get_db()
    post = db.execute(
        """
        SELECT posts.id, posts.user_id, posts.sdg_id, posts.title,
               posts.content, posts.created_at, posts.tags, users.username
        FROM posts
        JOIN users ON posts.user_id = users.id
        WHERE posts.id = ?
        """,
        (post_id,)
    ).fetchone()

    if post is None:
        abort(404)

    comments = db.execute(
        """
        SELECT comments.id, comments.content, comments.created_at, users.username
        FROM comments
        JOIN users ON comments.user_id = users.id
        WHERE comments.post_id = ?
        ORDER BY comments.created_at ASC, comments.id ASC
        """,
        (post_id,)
    ).fetchall()

    sdg = next((item for item in sdgs if item["id"] == post["sdg_id"]), None)
    post_data = dict(post)
    post_data["tag_list"] = tags_as_list(post_data.get("tags", ""))

    # Retrieve other community posts to analyze cross-SDG synergies
    other_posts_rows = db.execute(
        """
        SELECT posts.id, posts.user_id, posts.sdg_id, posts.title,
               posts.content, posts.created_at, posts.tags, users.username
        FROM posts
        JOIN users ON posts.user_id = users.id
        WHERE posts.id != ?
        ORDER BY posts.created_at DESC
        """,
        (post_id,)
    ).fetchall()

    other_posts = [dict(p) for p in other_posts_rows]
    cross_analysis = find_cross_sdg_connections(post_data, other_posts)

    current_uid = session.get("user_id")
    user_has_pending_report = False
    pending_reports_for_post = []
    if current_uid:
        existing_rep = db.execute(
            "SELECT id FROM post_reports WHERE post_id = ? AND reporter_id = ? AND status = 'pending'",
            (post_id, current_uid)
        ).fetchone()
        user_has_pending_report = existing_rep is not None
        if is_current_user_moderator():
            pending_reports_for_post = db.execute(
                """
                SELECT pr.id, pr.reason, pr.details, pr.created_at, u.username AS reporter_username
                FROM post_reports pr
                JOIN users u ON u.id = pr.reporter_id
                WHERE pr.post_id = ? AND pr.status = 'pending'
                ORDER BY pr.created_at DESC
                """,
                (post_id,)
            ).fetchall()

    return render_template(
        "post_detail.html",
        post=post_data,
        comments=comments,
        sdg=sdg,
        cross_analysis=cross_analysis,
        username=session.get("username"),
        current_user_id=current_uid,
        report_reasons=REPORT_REASONS,
        user_has_pending_report=user_has_pending_report,
        pending_reports_for_post=pending_reports_for_post,
    )


# =========================================================
# 13B. REPORT A POST (SENT TO SITE MODERATOR FOR APPROVAL)
# =========================================================

@app.route("/post/<int:post_id>/report", methods=["POST"])
@login_required
def report_post(post_id):
    db = get_db()
    post = db.execute(
        """
        SELECT posts.id, posts.user_id, posts.title, users.username AS author_username
        FROM posts
        JOIN users ON users.id = posts.user_id
        WHERE posts.id = ?
        """,
        (post_id,)
    ).fetchone()

    if post is None:
        abort(404)

    if post["user_id"] == session["user_id"]:
        flash("You cannot report your own post. You can edit or delete it directly.", "error")
        return redirect(url_for("post_detail", post_id=post_id))

    reason = request.form.get("reason", "").strip()
    details = request.form.get("details", "").strip()

    if reason not in REPORT_REASONS:
        flash("Please select a valid reason for reporting this post.", "error")
        return redirect(url_for("post_detail", post_id=post_id))

    if len(details) > 500:
        flash("Additional details must be 500 characters or fewer.", "error")
        return redirect(url_for("post_detail", post_id=post_id))

    already_reported = db.execute(
        "SELECT id FROM post_reports WHERE post_id = ? AND reporter_id = ? AND status = 'pending'",
        (post_id, session["user_id"])
    ).fetchone()
    if already_reported is not None:
        flash("You have already reported this post. It is waiting for moderator review.", "info")
        return redirect(url_for("post_detail", post_id=post_id))

    db.execute(
        """
        INSERT INTO post_reports
            (post_id, reporter_id, reason, details, status, post_title_snapshot, post_author_snapshot)
        VALUES (?, ?, ?, ?, 'pending', ?, ?)
        """,
        (post_id, session["user_id"], reason, details, post["title"], post["author_username"])
    )
    db.commit()

    flash(
        "Report submitted! The site moderator will review it. "
        "Posts are only removed if the moderator approves the report.",
        "success"
    )
    return redirect(url_for("post_detail", post_id=post_id))


# =========================================================
# 14. ADD A COMMENT
# =========================================================

@app.route("/post/<int:post_id>/comment", methods=["POST"])
@login_required
def add_comment(post_id):
    db = get_db()
    post = db.execute("SELECT id FROM posts WHERE id = ?", (post_id,)).fetchone()
    if post is None:
        abort(404)

    content = request.form.get("content", "").strip()
    if not content:
        flash("Please write something before submitting.", "error")
        return redirect(url_for("post_detail", post_id=post_id))
    if len(content) > 2000:
        flash("Comments must be 2000 characters or fewer.", "error")
        return redirect(url_for("post_detail", post_id=post_id))

    db.execute(
        "INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)",
        (post_id, session["user_id"], content)
    )
    db.commit()
    flash("Your comment has been added!", "success")
    return redirect(url_for("post_detail", post_id=post_id))


# =========================================================
# 15. EDIT AN EXISTING POST
# =========================================================

@app.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    db = get_db()
    post = db.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

    if post is None:
        abort(404)
    if post["user_id"] != session["user_id"]:
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        sdg_value = request.form.get("sdg_id", "").strip()
        tags = clean_tags(request.form.get("tags", post["tags"] or ""))
        errors = []

        if not title or len(title) > 120:
            errors.append("The title must contain 1–120 characters.")
        if not content or len(content) > 5000:
            errors.append("The post must contain 1–5000 characters.")

        try:
            sdg_id = int(sdg_value)
            if sdg_id not in sdg_details:
                errors.append("Please select a valid SDG.")
        except (ValueError, TypeError):
            sdg_id = None
            errors.append("Please select a valid SDG.")

        if errors:
            for error in errors:
                flash(error, "error")
            post_data = dict(post)
            post_data["tag_list"] = tags_as_list(request.form.get("tags", post["tags"] or ""))
            return render_template(
                "edit_post.html",
                post=post_data,
                sdgs=sdgs,
                username=session.get("username")
            )

        db.execute(
            """
            UPDATE posts
            SET title = ?, content = ?, sdg_id = ?, tags = ?
            WHERE id = ? AND user_id = ?
            """,
            (title, content, sdg_id, tags, post_id, session["user_id"])
        )
        db.commit()
        flash("Your post has been updated!", "success")
        return redirect(url_for("post_detail", post_id=post_id))

    post_data = dict(post)
    post_data["tag_list"] = tags_as_list(post_data.get("tags", ""))
    return render_template(
        "edit_post.html",
        post=post_data,
        sdgs=sdgs,
        username=session.get("username")
    )


# =========================================================
# 16. DELETE AN EXISTING POST
# =========================================================

@app.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete_post(post_id):
    db = get_db()
    post = db.execute(
        "SELECT id, user_id FROM posts WHERE id = ?",
        (post_id,)
    ).fetchone()

    if post is None:
        abort(404)
    if post["user_id"] != session["user_id"]:
        abort(403)

    db.execute(
        """
        UPDATE post_reports
        SET status = 'dismissed',
            reviewed_at = ?,
            moderator_note = 'Post was deleted by its author.'
        WHERE post_id = ? AND status = 'pending'
        """,
        (datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), post_id)
    )
    db.execute("UPDATE post_reports SET post_id = NULL WHERE post_id = ?", (post_id,))
    db.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
    db.execute(
        "DELETE FROM posts WHERE id = ? AND user_id = ?",
        (post_id, session["user_id"])
    )
    db.commit()
    flash("Your post and its comments have been deleted.", "success")
    return redirect(url_for("forum"))


# =========================================================
# 17. AI SDG PROBLEM DETECTOR
# =========================================================

@app.route("/detect-sdg", methods=["GET", "POST"])
def detect_sdg_page():
    results = []
    user_text = ""
    searched = False
    sectors = []
    top_features = []
    roadmap = []

    if request.method == "POST":
        user_text = request.form.get("problem", "").strip()
        if not user_text:
            flash("Please describe a problem or idea before submitting.", "error")
        elif len(user_text) > 2000:
            flash("Please keep your description to 2000 characters or fewer.", "error")
        else:
            results = detect_sdg(user_text)
            searched = True
            if results:
                sectors = results[0].get("sectors", [])
                top_features = results[0].get("top_features", [])
                top_sdg_id = results[0].get("sdg_id", 1)
                roadmap = ai_engine.generate_action_roadmap(top_sdg_id, user_text)

    return render_template(
        "detect.html",
        results=results,
        user_text=user_text,
        searched=searched,
        sectors=sectors,
        top_features=top_features,
        roadmap=roadmap,
        username=session.get("username"),
    )

@app.route("/api/ai-analyze", methods=["POST"])
def api_ai_analyze():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    if not text:
        return {"error": "No text provided", "results": []}, 400
    results = ai_engine.classify_sustainability_problem(text, top_n=3)
    roadmap = []
    if results:
        roadmap = ai_engine.generate_action_roadmap(results[0]["sdg_id"], text)
    return {
        "status": "success",
        "results": results,
        "roadmap": roadmap
    }


# =========================================================
# 18. CROSS-SDG CONNECTION ENGINE EXPLORER
# =========================================================

@app.route("/connections", methods=["GET", "POST"])
def cross_connections():
    db = get_db()
    
    # Selected pair of SDGs to explore
    sdg_a = request.args.get("sdg_a", type=int) or 7
    sdg_b = request.args.get("sdg_b", type=int) or 13

    if sdg_a not in sdg_details:
        sdg_a = 7
    if sdg_b not in sdg_details:
        sdg_b = 13

    # Custom multi-goal text input
    custom_idea = ""
    custom_detection = []
    if request.method == "POST":
        custom_idea = request.form.get("idea", "").strip()
        if custom_idea:
            if len(custom_idea) > 2000:
                flash("Please keep your idea description under 2000 characters.", "error")
            else:
                custom_detection = detect_sdg(custom_idea)

    # UN synergy between Goal A and Goal B
    synergies_for_a = SDG_SYNERGIES.get(sdg_a, [])
    synergy_match = next((s for s in synergies_for_a if s["target_sdg"] == sdg_b), None)
    if not synergy_match:
        synergies_for_b = SDG_SYNERGIES.get(sdg_b, [])
        synergy_match = next((s for s in synergies_for_b if s["target_sdg"] == sdg_a), None)

    # Enriched list of all direct synergy partners for SDG A
    all_synergies_a = []
    for syn in synergies_for_a:
        t_info = next((s for s in sdgs if s["id"] == syn["target_sdg"]), None)
        all_synergies_a.append({**syn, "target_info": t_info})

    # Find community posts belonging to Goal A or Goal B
    bridging_rows = db.execute(
        """
        SELECT posts.id, posts.user_id, posts.sdg_id, posts.title,
               posts.content, posts.created_at, posts.tags, users.username
        FROM posts
        JOIN users ON posts.user_id = users.id
        WHERE posts.sdg_id IN (?, ?)
        ORDER BY posts.created_at DESC
        """,
        (sdg_a, sdg_b)
    ).fetchall()

    bridging_posts = []
    for row in bridging_rows:
        item = dict(row)
        item["tag_list"] = tags_as_list(item.get("tags", ""))
        item["sdg_info"] = next((s for s in sdgs if s["id"] == item["sdg_id"]), None)
        bridging_posts.append(item)

    sdg_a_info = next((s for s in sdgs if s["id"] == sdg_a), None)
    sdg_b_info = next((s for s in sdgs if s["id"] == sdg_b), None)

    return render_template(
        "connections.html",
        sdgs=sdgs,
        sdg_a=sdg_a,
        sdg_b=sdg_b,
        sdg_a_info=sdg_a_info,
        sdg_b_info=sdg_b_info,
        synergy_match=synergy_match,
        all_synergies_a=all_synergies_a,
        bridging_posts=bridging_posts,
        custom_idea=custom_idea,
        custom_detection=custom_detection,
        username=session.get("username")
    )


# =========================================================
# 19. IDEA-TO-ACTION GENERATOR ROUTE
# =========================================================

@app.route("/idea-to-action", methods=["GET", "POST"])
def action_generator_page():
    db = get_db()
    idea_text = ""
    selected_sdg_id = None
    plan = None

    # Pre-populate from existing forum post if requested
    post_id = request.args.get("post_id", type=int)
    if post_id:
        post = db.execute(
            """
            SELECT posts.id, posts.title, posts.content, posts.sdg_id, users.username
            FROM posts
            JOIN users ON posts.user_id = users.id
            WHERE posts.id = ?
            """,
            (post_id,)
        ).fetchone()
        if post:
            idea_text = f"{post['title']}: {post['content']}"
            selected_sdg_id = post["sdg_id"]
            plan = generate_action_plan(idea_text, selected_sdg_id)

    if request.method == "POST":
        idea_text = request.form.get("idea", "").strip()
        sdg_val = request.form.get("sdg_id", type=int)

        if not idea_text:
            flash("Please describe a sustainability idea to generate an action roadmap.", "error")
        elif len(idea_text) > 4000:
            flash("Please keep your idea description under 4000 characters.", "error")
        else:
            selected_sdg_id = sdg_val if (sdg_val and sdg_val in sdg_details) else None
            plan = generate_action_plan(idea_text, selected_sdg_id)

    return render_template(
        "action_plan.html",
        sdgs=sdgs,
        idea_text=idea_text,
        selected_sdg_id=selected_sdg_id,
        plan=plan,
        username=session.get("username")
    )


# =========================================================
# 20. START THE APPLICATION
# =========================================================



# =========================================================
# 21. SMART COLLABORATION MATCHER ENGINE
# =========================================================

def find_collaborators(current_user_id, all_posts):
    user_profiles = {}
    for post in all_posts:
        uid   = post["user_id"]
        uname = post["username"]
        sdg   = post["sdg_id"]
        text  = (post.get("title", "") + " " + post.get("content", "")).lower()
        tags  = set(tags_as_list(post.get("tags", "")))
        kws   = extract_post_keywords(text)
        if uid not in user_profiles:
            user_profiles[uid] = {
                "user_id":    uid,
                "username":   uname,
                "sdgs":       set(),
                "tags":       set(),
                "keywords":   set(),
                "post_count": 0,
            }
        p = user_profiles[uid]
        p["sdgs"].add(sdg)
        p["tags"].update(tags)
        p["keywords"].update(kws)
        p["post_count"] += 1

    if current_user_id not in user_profiles:
        return []

    me = user_profiles[current_user_id]
    my_synergy_ids = set()
    for sdg_id in me["sdgs"]:
        for s in SDG_SYNERGIES.get(sdg_id, []):
            my_synergy_ids.add(s["target_sdg"])

    results = []
    for uid, profile in user_profiles.items():
        if uid == current_user_id:
            continue
        score = 0
        reasons = []
        shared_kws  = me["keywords"].intersection(profile["keywords"])
        shared_tags = me["tags"].intersection(profile["tags"])
        shared_sdgs = me["sdgs"].intersection(profile["sdgs"])

        if shared_kws:
            score += len(shared_kws) * 20
            reasons.append("shared sustainability interests (" + ", ".join(list(shared_kws)[:3]) + ")")

        if shared_tags:
            score += len(shared_tags) * 25
            reasons.append("matching tags (#" + ", #".join(list(shared_tags)[:3]) + ")")

        synergy_sdgs = profile["sdgs"].intersection(my_synergy_ids)
        if synergy_sdgs:
            score += 30
            sdg_names = []
            for sid in list(synergy_sdgs)[:2]:
                n = next((s["name"] for s in sdgs if s["id"] == sid), None)
                if n:
                    sdg_names.append(n)
            reasons.append("complementary goals (" + ", ".join(sdg_names) + ")")

        if profile["sdgs"] and not shared_sdgs:
            score += 10
            reasons.append("brings a fresh SDG perspective")

        if score >= 20:
            if score >= 1000 and profile["post_count"] >= 10:
                strength = min(99, 96 + int((score - 1000) / 150))
            else:
                strength = max(32, min(68, int(32 + (score / 400.0) * 36.0)))
            sdg_list = []
            for sid in sorted(profile["sdgs"]):
                info = next((s for s in sdgs if s["id"] == sid), None)
                if info:
                    sdg_list.append(info)
            results.append({
                "user_id":    uid,
                "username":   profile["username"],
                "score":      score,
                "strength":   strength,
                "sdgs":       sdg_list,
                "shared_tags": list(shared_tags)[:4],
                "shared_kws":  list(shared_kws)[:4],
                "post_count":  profile["post_count"],
                "reason":      ("; ".join(reasons) + ".") if reasons else "complementary sustainability focus.",
            })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:6]


@app.route("/collaborate")
def collaboration_matcher():
    current_user_id = session.get("user_id")
    db = get_db()

    rows = db.execute(
        """
        SELECT posts.id, posts.user_id, posts.sdg_id,
               posts.title, posts.content, posts.tags, users.username
        FROM posts
        JOIN users ON posts.user_id = users.id
        ORDER BY posts.created_at DESC
        """
    ).fetchall()
    all_posts = [dict(r) for r in rows]

    sdg_counts = {}
    for post in all_posts:
        sid = post["sdg_id"]
        sdg_counts[sid] = sdg_counts.get(sid, 0) + 1
    top_sdgs = sorted(sdg_counts.items(), key=lambda x: x[1], reverse=True)[:6]
    top_sdg_infos = []
    for sid, count in top_sdgs:
        info = next((s for s in sdgs if s["id"] == sid), None)
        if info:
            top_sdg_infos.append({**info, "post_count": count})

    contributor_counts = {}
    contributor_names  = {}
    for post in all_posts:
        uid = post["user_id"]
        contributor_counts[uid] = contributor_counts.get(uid, 0) + 1
        contributor_names[uid]  = post["username"]
    top_contributors = sorted(contributor_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    top_contributors = [
        {"username": contributor_names[uid], "post_count": cnt}
        for uid, cnt in top_contributors
    ]

    collaborators = []
    my_profile    = None
    if current_user_id:
        collaborators = find_collaborators(current_user_id, all_posts)
        my_posts = [p for p in all_posts if p["user_id"] == current_user_id]
        my_sdg_ids  = list({p["sdg_id"] for p in my_posts})
        my_sdg_list = []
        for sid in my_sdg_ids:
            info = next((s for s in sdgs if s["id"] == sid), None)
            if info:
                my_sdg_list.append(info)
        all_my_tags = set()
        all_my_kws  = set()
        for p in my_posts:
            all_my_tags.update(tags_as_list(p.get("tags", "")))
            txt = (p.get("title", "") + " " + p.get("content", "")).lower()
            all_my_kws.update(extract_post_keywords(txt))
        my_profile = {
            "username":   session.get("username"),
            "sdgs":       my_sdg_list,
            "tags":       sorted(list(all_my_tags))[:8],
            "keywords":   sorted(list(all_my_kws))[:8],
            "post_count": len(my_posts),
        }

    return render_template(
        "collaborate.html",
        collaborators=collaborators,
        my_profile=my_profile,
        top_sdg_infos=top_sdg_infos,
        top_contributors=top_contributors,
        sdgs=sdgs,
        username=session.get("username"),
        current_user_id=current_user_id,
    )


# =========================================================
# 22. START THE APPLICATION


# =========================================================
# 22. IMPACT DASHBOARD ANALYTICS ENGINE
# =========================================================

@app.route("/dashboard")
def impact_dashboard():
    db = get_db()

    # 1. Core Platform Metrics
    total_users = db.execute("SELECT COUNT(*) AS count FROM users").fetchone()["count"]
    total_posts = db.execute("SELECT COUNT(*) AS count FROM posts").fetchone()["count"]
    total_comments = db.execute("SELECT COUNT(*) AS count FROM comments").fetchone()["count"]

    # 2. Fetch all posts to compute distribution and tag stats
    posts_query = (
        "SELECT posts.id, posts.sdg_id, posts.title, posts.tags, posts.created_at, users.username, "
        "(SELECT COUNT(*) FROM comments WHERE comments.post_id = posts.id) AS comment_count "
        "FROM posts "
        "JOIN users ON posts.user_id = users.id "
        "ORDER BY posts.created_at DESC"
    )
    posts_rows = db.execute(posts_query).fetchall()
    all_posts = [dict(r) for r in posts_rows]

    # 3. SDG Distribution Breakdown for all 17 goals
    sdg_post_counts = {sdg["id"]: 0 for sdg in sdgs}
    for p in all_posts:
        sid = p["sdg_id"]
        if sid in sdg_post_counts:
            sdg_post_counts[sid] += 1

    goals_with_posts = sum(1 for c in sdg_post_counts.values() if c > 0)
    sdg_coverage_pct = round((goals_with_posts / 17.0) * 100) if 17 else 0

    sdg_distribution = []
    max_count = max(sdg_post_counts.values()) if sdg_post_counts.values() else 1
    max_count = max(max_count, 1)

    for sdg in sdgs:
        cnt = sdg_post_counts[sdg["id"]]
        pct = round((cnt / total_posts * 100), 1) if total_posts > 0 else 0
        bar_pct = round((cnt / max_count) * 100) if max_count > 0 else 0
        sdg_distribution.append({
            **sdg,
            "post_count": cnt,
            "pct": pct,
            "bar_pct": bar_pct,
            "status": "Active Focus" if cnt > 0 else "Needs Innovation"
        })

    # Sort distribution by most active to least active for quick insight
    top_sdgs_ranked = sorted(sdg_distribution, key=lambda x: x["post_count"], reverse=True)

    # 4. Tag frequency cloud
    tag_counter = {}
    for p in all_posts:
        tags = tags_as_list(p.get("tags", ""))
        for t in tags:
            tag_counter[t] = tag_counter.get(t, 0) + 1

    sorted_tags = sorted(tag_counter.items(), key=lambda x: x[1], reverse=True)[:16]
    max_tag_freq = sorted_tags[0][1] if sorted_tags else 1
    tag_cloud = []
    for tag, freq in sorted_tags:
        scale = 0.85 + (0.5 * (freq / max_tag_freq))
        tag_cloud.append({
            "tag": tag,
            "count": freq,
            "scale": round(scale, 2)
        })

    # 5. Cross-SDG Synergy Bridges Count
    synergy_bridges_found = 0
    checked_pairs = set()
    for i in range(len(all_posts)):
        for j in range(i + 1, min(len(all_posts), i + 25)):
            p1, p2 = all_posts[i], all_posts[j]
            if p1["sdg_id"] != p2["sdg_id"]:
                pair = tuple(sorted([p1["sdg_id"], p2["sdg_id"]]))
                if pair not in checked_pairs:
                    synergies = SDG_SYNERGIES.get(p1["sdg_id"], [])
                    if any(s["target_sdg"] == p2["sdg_id"] for s in synergies):
                        synergy_bridges_found += 1
                        checked_pairs.add(pair)

    # 6. Engagement ratio (average comments per post)
    avg_comments_per_post = round(total_comments / total_posts, 1) if total_posts > 0 else 0.0

    return render_template(
        "dashboard.html",
        total_users=total_users,
        total_posts=total_posts,
        total_comments=total_comments,
        goals_with_posts=goals_with_posts,
        sdg_coverage_pct=sdg_coverage_pct,
        avg_comments_per_post=avg_comments_per_post,
        synergy_bridges_found=synergy_bridges_found,
        sdg_distribution=sdg_distribution,
        top_sdgs_ranked=top_sdgs_ranked,
        tag_cloud=tag_cloud,
        recent_posts=all_posts[:5],
        sdgs=sdgs,
        username=session.get("username")
    )


# =========================================================
# 23. SITE MODERATOR DASHBOARD & REPORT APPROVAL
# =========================================================

@app.route("/moderator")
@moderator_required
def moderator_dashboard():
    db = get_db()

    pending_reports = db.execute(
        """
        SELECT
            pr.id, pr.post_id, pr.reason, pr.details, pr.status, pr.created_at,
            pr.post_title_snapshot, pr.post_author_snapshot,
            p.title AS live_title, p.content AS live_content, p.sdg_id AS live_sdg_id,
            p.created_at AS post_created_at,
            rep.username AS reporter_username,
            auth.username AS live_author_username
        FROM post_reports pr
        LEFT JOIN posts p ON p.id = pr.post_id
        JOIN users rep ON rep.id = pr.reporter_id
        LEFT JOIN users auth ON auth.id = p.user_id
        WHERE pr.status = 'pending'
        ORDER BY pr.created_at DESC, pr.id DESC
        """
    ).fetchall()

    reviewed_reports = db.execute(
        """
        SELECT
            pr.id, pr.post_id, pr.reason, pr.details, pr.status, pr.created_at,
            pr.reviewed_at, pr.moderator_note,
            pr.post_title_snapshot, pr.post_author_snapshot,
            rep.username AS reporter_username,
            rev.username AS reviewer_username
        FROM post_reports pr
        JOIN users rep ON rep.id = pr.reporter_id
        LEFT JOIN users rev ON rev.id = pr.reviewed_by
        WHERE pr.status IN ('approved', 'dismissed')
        ORDER BY pr.reviewed_at DESC, pr.id DESC
        LIMIT 50
        """
    ).fetchall()

    recent_posts = db.execute(
        """
        SELECT p.id, p.title, p.sdg_id, p.created_at, u.username,
               (SELECT COUNT(*) FROM comments c WHERE c.post_id = p.id) AS comment_count,
               (SELECT COUNT(*) FROM post_reports pr WHERE pr.post_id = p.id AND pr.status = 'pending') AS pending_reports
        FROM posts p
        JOIN users u ON u.id = p.user_id
        ORDER BY p.created_at DESC, p.id DESC
        LIMIT 30
        """
    ).fetchall()

    community_users = db.execute(
        """
        SELECT u.id, u.username, u.email, u.is_moderator, u.created_at,
               (SELECT COUNT(*) FROM posts p WHERE p.user_id = u.id) AS post_count
        FROM users u
        ORDER BY u.is_moderator DESC, post_count DESC, u.username ASC
        """
    ).fetchall()

    mod_user = db.execute(
        "SELECT id, username, email FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    stats = {
        "pending": db.execute("SELECT COUNT(*) AS c FROM post_reports WHERE status = 'pending'").fetchone()["c"],
        "approved": db.execute("SELECT COUNT(*) AS c FROM post_reports WHERE status = 'approved'").fetchone()["c"],
        "dismissed": db.execute("SELECT COUNT(*) AS c FROM post_reports WHERE status = 'dismissed'").fetchone()["c"],
        "total_posts": db.execute("SELECT COUNT(*) AS c FROM posts").fetchone()["c"],
        "total_users": db.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"],
    }

    mod_reset_info = session.pop("mod_reset_info", None)

    return render_template(
        "moderator.html",
        pending_reports=pending_reports,
        reviewed_reports=reviewed_reports,
        recent_posts=recent_posts,
        community_users=community_users,
        mod_user=mod_user,
        mod_reset_info=mod_reset_info,
        stats=stats,
        sdgs=sdgs,
        username=session.get("username"),
    )


@app.route("/moderator/reports/<int:report_id>/approve", methods=["POST"])
@moderator_required
def approve_report(report_id):
    db = get_db()
    report = db.execute(
        "SELECT * FROM post_reports WHERE id = ?",
        (report_id,)
    ).fetchone()

    if report is None:
        abort(404)
    if report["status"] != "pending":
        flash("That report has already been reviewed.", "info")
        return redirect(url_for("moderator_dashboard"))

    moderator_note = request.form.get("moderator_note", "").strip()[:500]
    reviewed_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    post_id = report["post_id"]
    post_title = report["post_title_snapshot"] or f"Post #{post_id}"

    # Delete the reported post and its comments ONLY upon explicit moderator approval.
    if post_id is not None:
        db.execute(
            """
            UPDATE post_reports
            SET status = 'approved',
                reviewed_by = ?,
                reviewed_at = ?,
                moderator_note = ?
            WHERE post_id = ? AND status = 'pending'
            """,
            (session["user_id"], reviewed_at, moderator_note, post_id)
        )
        db.execute("UPDATE post_reports SET post_id = NULL WHERE post_id = ?", (post_id,))
        db.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
        db.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    else:
        db.execute(
            """
            UPDATE post_reports
            SET status = 'approved',
                reviewed_by = ?,
                reviewed_at = ?,
                moderator_note = ?
            WHERE id = ?
            """,
            (session["user_id"], reviewed_at, moderator_note, report_id)
        )

    db.commit()
    flash(f'Approved! "{post_title}" and its comments have been permanently deleted.', "success")
    return redirect(url_for("moderator_dashboard"))


@app.route("/moderator/reports/<int:report_id>/dismiss", methods=["POST"])
@moderator_required
def dismiss_report(report_id):
    db = get_db()
    report = db.execute(
        "SELECT * FROM post_reports WHERE id = ?",
        (report_id,)
    ).fetchone()

    if report is None:
        abort(404)
    if report["status"] != "pending":
        flash("That report has already been reviewed.", "info")
        return redirect(url_for("moderator_dashboard"))

    moderator_note = request.form.get("moderator_note", "").strip()[:500]
    reviewed_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    db.execute(
        """
        UPDATE post_reports
        SET status = 'dismissed',
            reviewed_by = ?,
            reviewed_at = ?,
            moderator_note = ?
        WHERE id = ?
        """,
        (session["user_id"], reviewed_at, moderator_note, report_id)
    )
    db.commit()
    flash("Report dismissed. The post remains visible on the forum.", "info")
    return redirect(url_for("moderator_dashboard"))


@app.route("/moderator/update-email", methods=["POST"])
@moderator_required
def moderator_update_email():
    new_email = request.form.get("email", "").strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", new_email):
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("moderator_dashboard"))

    db = get_db()
    try:
        db.execute(
            "UPDATE users SET email = ? WHERE id = ?",
            (new_email, session["user_id"])
        )
        db.commit()
        flash("Moderator email updated! Forgot Password emails will now be sent to this address.", "success")
    except DB_INTEGRITY_ERRORS:
        db.rollback()
        flash("That email address is already linked to another account.", "error")
    return redirect(url_for("moderator_dashboard"))


@app.route("/moderator/update-password", methods=["POST"])
@moderator_required
def moderator_update_password():
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    if len(new_password) < 8:
        flash("New Moderator password must contain at least 8 characters.", "error")
        return redirect(url_for("moderator_dashboard"))
    if new_password != confirm_password:
        flash("Moderator passwords do not match.", "error")
        return redirect(url_for("moderator_dashboard"))

    db = get_db()
    db.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (generate_password_hash(new_password), session["user_id"])
    )
    db.execute(
        "UPDATE password_reset_tokens SET used = 1 WHERE user_id = ?",
        (session["user_id"],)
    )
    db.commit()
    flash("Moderator password updated successfully! Remember to also update MODERATOR_PASSWORD in Render Environment if you ever re-seed.", "success")
    return redirect(url_for("moderator_dashboard"))


@app.route("/moderator/users/<int:user_id>/update-email", methods=["POST"])
@moderator_required
def moderator_update_user_email(user_id):
    new_email = request.form.get("email", "").strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", new_email):
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("moderator_dashboard"))

    db = get_db()
    target = db.execute("SELECT id, username FROM users WHERE id = ?", (user_id,)).fetchone()
    if target is None:
        abort(404)

    try:
        db.execute("UPDATE users SET email = ? WHERE id = ?", (new_email, user_id))
        db.commit()
        flash(f"Updated email for {target['username']} to {new_email}.", "success")
    except DB_INTEGRITY_ERRORS:
        db.rollback()
        flash("That email address is already linked to another account.", "error")
    return redirect(url_for("moderator_dashboard"))


@app.route("/moderator/users/<int:user_id>/reset-password", methods=["POST"])
@moderator_required
def moderator_reset_user_password(user_id):
    new_password = request.form.get("new_password", "")
    if len(new_password) < 8:
        flash("Password must contain at least 8 characters.", "error")
        return redirect(url_for("moderator_dashboard"))

    db = get_db()
    target = db.execute("SELECT id, username FROM users WHERE id = ?", (user_id,)).fetchone()
    if target is None:
        abort(404)

    db.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (generate_password_hash(new_password), user_id)
    )
    db.execute(
        "UPDATE password_reset_tokens SET used = 1 WHERE user_id = ?",
        (user_id,)
    )
    db.commit()
    flash(f"Password for {target['username']} has been updated!", "success")
    return redirect(url_for("moderator_dashboard"))


@app.route("/moderator/users/<int:user_id>/reset-link", methods=["POST"])
@moderator_required
def moderator_generate_reset_link(user_id):
    db = get_db()
    target = db.execute("SELECT id, username, email FROM users WHERE id = ?", (user_id,)).fetchone()
    if target is None:
        abort(404)

    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_reset_token(raw_token)
    expires_at = (
        datetime.now(timezone.utc) + timedelta(minutes=RESET_TOKEN_EXPIRY_MINUTES)
    ).isoformat()

    db.execute(
        "UPDATE password_reset_tokens SET used = 1 WHERE user_id = ? AND used = 0",
        (user_id,)
    )
    db.execute(
        "INSERT INTO password_reset_tokens (user_id, token_hash, expires_at) VALUES (?, ?, ?)",
        (user_id, token_hash, expires_at)
    )
    db.commit()

    session["mod_reset_info"] = {
        "username": target["username"],
        "url": build_reset_url(raw_token),
        "expires": RESET_TOKEN_EXPIRY_MINUTES,
    }
    flash(f"Generated a one-time reset link for {target['username']} (shown below).", "success")
    return redirect(url_for("moderator_dashboard"))


# =========================================================
# 24. START THE APPLICATION (SAFE FOR GUNICORN / RENDER)
# =========================================================

# Ensure database tables and the Moderator account exist when imported by Gunicorn on Render.
init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1" and not os.environ.get("RENDER")
    app.run(host="0.0.0.0", port=port, debug=debug)
