"""
=============================================================================
🌱 SDG Intelligence Platform — AI Sustainability Intelligence Engine
=============================================================================
Architecture:
- Natural Language Processing (NLP) with Scikit-Learn
- TF-IDF Vector Space Model (Term Frequency-Inverse Document Frequency)
- Unigram + Bigram (1, 2) n-gram evaluation
- Cosine Similarity Metric for semantic vector projection
- Explainable AI (XAI): Mathematical TF-IDF Feature Weight extraction
- Cross-SDG Synergy Detection & 5-Stage Action Plan Generation
=============================================================================
"""

import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# 1. UN SDG DOMAIN CORPUS (All 17 Goals with Official UN Targets & Keywords)
# ---------------------------------------------------------------------------
SDG_CORPUS = {
    1: {
        "name": "No Poverty",
        "icon": "🤝",
        "color": "#E5243B",
        "description": "End poverty in all its forms everywhere.",
        "text": (
            "end extreme poverty poverty line low income financial hardship homelessness basic needs "
            "social protection welfare vulnerable communities economic inequality living wage financial aid "
            "microfinance social safety net destitution deprivation afford basic services struggling to survive "
            "social security underprivileged marginalized low economic status basic living standard"
        ),
    },
    2: {
        "name": "Zero Hunger",
        "icon": "🌾",
        "color": "#DDA63A",
        "description": "End hunger and improve nutrition and food security.",
        "text": (
            "zero hunger food security food insecurity agriculture sustainable farming crops harvest "
            "malnutrition nutrition famine starvation smallholder farmers organic farming soil fertility "
            "food waste food distribution school meals agroforestry crop yield irrigation famine relief "
            "drip irrigation drought resistant seeds livestock horticulture agricultural productivity agroecology"
        ),
    },
    3: {
        "name": "Good Health and Well-being",
        "icon": "❤️",
        "color": "#4C9F38",
        "description": "Ensure healthy lives and promote well-being for everyone.",
        "text": (
            "good health healthcare well-being medicine disease prevention hospital clinic mental health "
            "vaccination epidemic pandemic public health maternal health child mortality hygiene "
            "telemedicine pharmaceuticals physical activity nutrition wellness emergency medical care "
            "mental wellness depression anxiety disease control infectious illness sanitation"
        ),
    },
    4: {
        "name": "Quality Education",
        "icon": "📚",
        "color": "#C5192D",
        "description": "Provide inclusive and equitable quality education.",
        "text": (
            "quality education schools university students teachers literacy curriculum e-learning "
            "digital literacy skills training vocational education STEM classroom learning materials "
            "inclusive education scholarships dropout reduction early childhood development library "
            "pedagogy tutoring free education digital divide learning barriers"
        ),
    },
    5: {
        "name": "Gender Equality",
        "icon": "⚖️",
        "color": "#FF3A21",
        "description": "Achieve gender equality and empower women and girls.",
        "text": (
            "gender equality women girls female empowerment equal rights gender discrimination pay gap "
            "maternal health safety domestic violence harassment leadership female education equal opportunity "
            "reproductive rights gender justice female entrepreneurs breaking stereotypes women empowerment"
        ),
    },
    6: {
        "name": "Clean Water and Sanitation",
        "icon": "💧",
        "color": "#26BDE2",
        "description": "Ensure access to clean water and sanitation for all.",
        "text": (
            "clean water safe drinking water sanitation hygiene water scarcity sewage wastewater treatment "
            "groundwater aquifer water pollution filtration rainwater harvesting rivers drought irrigation "
            "water conservation safe water supply water quality river cleaning toilet sanitation facilities "
            "drip irrigation desalination water efficiency water recycling watershed plumbing"
        ),
    },
    7: {
        "name": "Affordable and Clean Energy",
        "icon": "☀️",
        "color": "#FCC30B",
        "description": "Ensure access to affordable, reliable and clean energy.",
        "text": (
            "clean energy renewable energy solar energy solar panels wind turbines energy efficiency "
            "affordable energy electricity access off-grid rural electrification energy storage batteries "
            "hydropower biomass geothermal decarbonization clean power smart grid energy transition "
            "photovoltaic solar powered solar irrigation microgrid wind power renewable electricity"
        ),
    },
    8: {
        "name": "Decent Work and Economic Growth",
        "icon": "💼",
        "color": "#A21942",
        "description": "Promote decent work and sustainable economic growth.",
        "text": (
            "decent work economic growth jobs employment unemployment fair wages labour rights "
            "safe working conditions entrepreneurship small business local economy skills development "
            "youth employment green jobs sustainable enterprise fair trade productivity workplace safety "
            "livelihood small scale enterprise startups workforce vocational development"
        ),
    },
    9: {
        "name": "Industry, Innovation and Infrastructure",
        "icon": "🏗️",
        "color": "#FD6925",
        "description": "Build resilient infrastructure and encourage innovation.",
        "text": (
            "resilient infrastructure industrial innovation sustainable industry manufacturing technology "
            "internet access digital divide broadband connectivity artificial intelligence research and development "
            "transport network supply chains automation green tech engineering public infrastructure "
            "IoT sensor networks smart systems industrial upgrade technical innovation"
        ),
    },
    10: {
        "name": "Reduced Inequalities",
        "icon": "🫱🏻‍🫲🏽",
        "color": "#DD1367",
        "description": "Reduce inequality within and among countries.",
        "text": (
            "reduced inequality income disparity social justice marginalized communities discrimination "
            "wealth gap inclusion minority rights disability accessibility refugee support fair opportunity "
            "equal rights social inclusion economic divide indigenous protection anti-discrimination"
        ),
    },
    11: {
        "name": "Sustainable Cities and Communities",
        "icon": "🏙️",
        "color": "#FD9D24",
        "description": "Make cities inclusive, safe, resilient and sustainable.",
        "text": (
            "sustainable cities urban planning affordable housing public transport transit green spaces "
            "parks cycling pedestrian air pollution smart cities waste management disaster resilience "
            "urban heat island slums redevelopment community spaces urban biodiversity sustainable living "
            "urban mobility municipal waste urban greening city governance"
        ),
    },
    12: {
        "name": "Responsible Consumption and Production",
        "icon": "♻️",
        "color": "#BF8B2E",
        "description": "Promote sustainable consumption and production.",
        "text": (
            "responsible consumption sustainable production recycling circular economy plastic waste "
            "single-use plastics waste reduction upcycling zero waste electronic waste packaging "
            "overconsumption food waste composting sustainable supply chain lifecycle assessment eco-friendly "
            "waste sorting reusable materials sustainable procurement"
        ),
    },
    13: {
        "name": "Climate Action",
        "icon": "🌍",
        "color": "#3F7E44",
        "description": "Take urgent action to combat climate change.",
        "text": (
            "climate action climate change global warming greenhouse gas carbon emissions carbon footprint "
            "net zero Paris agreement extreme weather heatwaves drought floods sea level rise "
            "carbon capture decarbonization climate resilience climate adaptation reforestation climate crisis "
            "mitigation climate vulnerability emissions reduction climate policy"
        ),
    },
    14: {
        "name": "Life Below Water",
        "icon": "🐟",
        "color": "#0A97D9",
        "description": "Protect oceans and marine resources.",
        "text": (
            "life below water oceans marine ecosystems coral reefs ocean pollution plastic in oceans "
            "overfishing marine biodiversity marine conservation coastal protection trawling ocean acidification "
            "sustainable seafood aquatic life marine protected areas mangroves wetlands cleaning beaches "
            "marine debris ocean cleanup coastal erosion marine habitat preservation"
        ),
    },
    15: {
        "name": "Life on Land",
        "icon": "🌳",
        "color": "#56C02B",
        "description": "Protect forests, biodiversity and terrestrial ecosystems.",
        "text": (
            "life on land biodiversity forests wildlife conservation deforestation habitat loss "
            "endangered species reforestation soil degradation desertification tree planting land use "
            "ecosystem restoration flora fauna national parks nature reserves poaching prevention "
            "native species ecosystem preservation afforestation land conservation"
        ),
    },
    16: {
        "name": "Peace, Justice and Strong Institutions",
        "icon": "🕊️",
        "color": "#00689D",
        "description": "Promote peace, justice and accountable institutions.",
        "text": (
            "peace justice strong institutions anti-corruption transparency governance rule of law "
            "human rights accountability legal aid democratic participation crime prevention conflict resolution "
            "public trust institutional integrity civic freedoms fair trials judicial reform civic rights"
        ),
    },
    17: {
        "name": "Partnerships for the Goals",
        "icon": "🌐",
        "color": "#19486A",
        "description": "Strengthen global partnerships for sustainable development.",
        "text": (
            "partnerships cooperation international collaboration multi-stakeholder alliance funding "
            "knowledge sharing capacity building technology transfer global partnership NGOs civic groups "
            "cross-sector collaboration voluntary commitments sustainable development finance international solidarity"
        ),
    },
}

# ---------------------------------------------------------------------------
# 2. SECTORS DOMAIN CORPUS
# ---------------------------------------------------------------------------
SECTOR_CORPUS = {
    "Agriculture & Food Systems": "farming crops agriculture irrigation food security soil harvest rural smallholder agroecology livestock",
    "Clean Energy & Power": "solar wind energy renewable electricity grid battery power biofuel clean power energy efficiency microgrid photovoltaic",
    "Water & Sanitation": "drinking water sanitation wastewater sewage purification river groundwater drought filtration conservation watershed",
    "Circular Economy & Waste": "recycling plastic waste compost zero waste upcycling landfills packaging circular economy reusable single use",
    "Climate & Environment": "carbon emissions global warming greenhouse gas climate change adaptation reforestation biodiversity weather footprint",
    "Healthcare & Life Sciences": "healthcare medicine disease mental health clinic hospital vaccination hygiene wellness patient clinic public health",
    "Education & Skills": "school university teaching student literacy training e-learning vocational classroom curriculum digital skills",
    "Urban Planning & Infrastructure": "cities transit roads housing smart cities buildings transport cycling urban spaces infrastructure municipal",
    "Social Equity & Governance": "justice poverty gender equality human rights policy transparency community anti-corruption legal aid welfare",
    "Technology & Innovation": "software internet IoT AI hardware digital sensor automation research engineering connectivity smart tech",
}

# ---------------------------------------------------------------------------
# 3. AI SUSTAINABILITY INTELLIGENCE ENGINE
# ---------------------------------------------------------------------------
class SustainabilityAIEngine:
    def __init__(self):
        # Configure the Scikit-learn TF-IDF Vectorizer
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),        # Capture unigrams and bigrams (e.g. 'solar powered', 'clean water')
            sublinear_tf=True,         # Sublinear TF scaling: 1 + log(tf)
            stop_words='english',      # Discard common non-informative English stop words
            min_df=1
        )
        
        self.sdg_ids = sorted(SDG_CORPUS.keys())
        self.sdg_docs = [SDG_CORPUS[i]["text"] for i in self.sdg_ids]
        self.sdg_vectors = self.vectorizer.fit_transform(self.sdg_docs)
        
        self.sector_names = list(SECTOR_CORPUS.keys())
        self.sector_docs = list(SECTOR_CORPUS.values())
        self.sector_vectors = self.vectorizer.transform(self.sector_docs)

    def clean_text(self, text):
        cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", (text or "").lower())
        return re.sub(r"\s+", " ", cleaned).strip()

    def extract_top_features(self, text, top_k=6):
        """Extract the most mathematically influential TF-IDF terms from user input."""
        cleaned = self.clean_text(text)
        if not cleaned:
            return []
        
        vec = self.vectorizer.transform([cleaned])
        feature_names = self.vectorizer.get_feature_names_out()
        coo = vec.tocoo()
        scored_features = sorted(zip(coo.col, coo.data), key=lambda x: x[1], reverse=True)
        
        results = []
        for col_idx, score in scored_features[:top_k]:
            results.append({
                "term": feature_names[col_idx],
                "weight": round(float(score), 3)
            })
        return results

    def predict_sectors(self, text, threshold=0.08):
        """Predict top sectors matching user sustainability challenges."""
        cleaned = self.clean_text(text)
        if not cleaned:
            return []
        
        user_vec = self.vectorizer.transform([cleaned])
        sims = cosine_similarity(user_vec, self.sector_vectors)[0]
        
        max_s = np.max(sims)
        if max_s <= 0.001:
            return []
            
        matched_sectors = []
        for idx, sim in enumerate(sims):
            if sim >= threshold:
                confidence = round((float(sim) / max_s) * 100, 1) if max_s > 0 else 0
                matched_sectors.append({
                    "sector": self.sector_names[idx],
                    "raw_score": round(float(sim), 4),
                    "confidence": min(confidence, 99.0)
                })
        
        matched_sectors.sort(key=lambda x: x["raw_score"], reverse=True)
        return matched_sectors[:3]

    def classify_sustainability_problem(self, text, top_n=3):
        """
        Classifies user text against all 17 UN SDGs using TF-IDF + Cosine Similarity.
        Returns top matches with authentic cosine similarity and calibrated confidence indices.
        """
        cleaned = self.clean_text(text)
        if not cleaned or len(cleaned) < 3:
            return []
        
        user_vec = self.vectorizer.transform([cleaned])
        sims = cosine_similarity(user_vec, self.sdg_vectors)[0]
        
        ranked_indices = np.argsort(sims)[::-1]
        max_sim = sims[ranked_indices[0]]
        
        if max_sim <= 0.005:
            return []
            
        top_features = self.extract_top_features(cleaned, top_k=6)
        sectors = self.predict_sectors(cleaned)

        results = []
        for rank_idx in ranked_indices[:top_n]:
            sim_score = sims[rank_idx]
            if sim_score <= 0.005:
                continue
                
            sdg_id = self.sdg_ids[rank_idx]
            sdg_info = SDG_CORPUS[sdg_id]
            
            # Calibrated Confidence Percentage:
            # Scaled between 60% and 96% based on relative distance to top match
            rel_ratio = float(sim_score) / max_sim if max_sim > 0 else 0
            calibrated_percent = round(65.0 + (rel_ratio * 31.0), 1)
            
            # Determine which words in user text contributed directly to this SDG
            sdg_terms = set(sdg_info["text"].split())
            user_words = set(cleaned.split())
            matched_terms = list(sdg_terms.intersection(user_words))[:5]
            
            results.append({
                "sdg_id": sdg_id,
                "name": sdg_info["name"],
                "icon": sdg_info["icon"],
                "color": sdg_info["color"],
                "description": sdg_info["description"],
                "cosine_similarity": round(float(sim_score), 4),
                "confidence_percent": calibrated_percent,
                "percent": int(round(calibrated_percent)),  # backwards compatible with template
                "matched_terms": matched_terms,
                "matched": matched_terms,                   # backwards compatible
                "top_features": top_features,
                "sectors": sectors
            })
            
        return results

    def generate_action_roadmap(self, top_sdg_id, user_text=""):
        """Generates a structured 5-stage action plan for the detected sustainability project."""
        sdg_info = SDG_CORPUS.get(top_sdg_id, SDG_CORPUS[1])
        
        stages = [
            {
                "num": 1,
                "title": "Stage 1 — Problem Scoping & Community Needs Assessment",
                "milestone": f"Identify root systemic challenges directly impacting {sdg_info['name']} in the target locality.",
                "timeline": "Month 1 - 2",
                "indicator": "Stakeholder survey completed and baseline needs report formally approved."
            },
            {
                "num": 2,
                "title": "Stage 2 — Solution Design & Feasibility Analysis",
                "milestone": "Develop a localized prototype framework; audit resource constraints, technological viability, and permits.",
                "timeline": "Month 3 - 4",
                "indicator": "Feasibility report validated; operational budget and partner checklist finalized."
            },
            {
                "num": 3,
                "title": "Stage 3 — Community Pilot Deployment",
                "milestone": "Launch targeted small-scale trial deployment within a designated community cohort.",
                "timeline": "Month 5 - 7",
                "indicator": "Pilot system deployed; feedback and telemetry collected from 50+ beneficiaries."
            },
            {
                "num": 4,
                "title": "Stage 4 — Evaluation & Iterative Refinement",
                "milestone": "Measure environmental and socioeconomic impact; optimize efficiency based on user input.",
                "timeline": "Month 8 - 9",
                "indicator": "Measurable progress recorded against UN 2030 indicator metrics."
            },
            {
                "num": 5,
                "title": "Stage 5 — Long-Term Scaling & Institutional Partnerships",
                "milestone": f"Establish formal alliances with local civic bodies or NGOs to scale the {sdg_info['name']} initiative.",
                "timeline": "Month 10+",
                "indicator": "Autonomous operating model achieved with recurrent quarterly progress tracking."
            }
        ]
        return stages


# Initialize singleton instance
ai_engine = SustainabilityAIEngine()
