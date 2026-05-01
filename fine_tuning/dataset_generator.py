import json
import random

# Base Instruction
INSTRUCTION_BASE = """You are an intelligent agricultural advisory assistant designed to help farmers with crop management, disease detection, fertilizer usage, irrigation planning, and sustainable farming practices.

Analyze the farmer's question and provide accurate agricultural advice."""

# ============================================================
# Dataset: D:\sanju_65_split\train — 65-Class Produce Classification
# (Fruits & Vegetables — Real World Produce Dataset)
# ============================================================

# Grouped by parent produce type (from actual dataset class_names)
PRODUCE_CLASSES = {
    "Apple": {
        "varieties": ["Fuji", "Golden", "Granny Smith", "Ligol", "Red Delicious", "Spartan"],
        "care_tips": "Requires well-drained loamy soil, full sun, and regular pruning. Susceptible to apple scab and fire blight.",
        "harvest_season": "August–October",
        "fertilizer": "NPK 10-10-10 applied in early spring.",
        "irrigation": "1–2 inches of water per week; drip irrigation recommended."
    },
    "Apricot": {
        "varieties": ["Armenian", "Jerdel"],
        "care_tips": "Needs cold winters and warm dry summers. Prune in late winter. Vulnerable to brown rot and bacterial canker.",
        "harvest_season": "June–August",
        "fertilizer": "Apply balanced 10-10-10 fertilizer in spring.",
        "irrigation": "Deep watering once a week during dry spells."
    },
    "Avocado": {
        "varieties": ["Hass", "Zutano"],
        "care_tips": "Prefers well-draining sandy loam, warm climate. Sensitive to frost. Watch for root rot in waterlogged soil.",
        "harvest_season": "Year-round (Hass: April–June)",
        "fertilizer": "High nitrogen fertilizer every 3 months.",
        "irrigation": "Water deeply 2–3 times a week; reduce in winter."
    },
    "Banana": {
        "varieties": ["Mini", "Yellow Cavendish"],
        "care_tips": "Tropical plant, needs high humidity and temperatures 26–30°C. Susceptible to Panama disease and Sigatoka.",
        "harvest_season": "Year-round in tropics",
        "fertilizer": "Potassium-rich fertilizer (NPK 8-10-36) every 6 weeks.",
        "irrigation": "High water demand; 25–50 mm per week."
    },
    "Beet": {
        "varieties": ["Round"],
        "care_tips": "Grows best in loose, well-drained sandy loam soil. Thin seedlings to 3–4 inches apart.",
        "harvest_season": "50–70 days after sowing",
        "fertilizer": "Phosphorus and potassium based (5-10-10).",
        "irrigation": "1 inch of water per week."
    },
    "Cabbage": {
        "varieties": ["Broccoli", "Cauliflower", "Peking", "White"],
        "care_tips": "Cool season crop. Avoid waterlogging. Watch for cabbage worms and aphids.",
        "harvest_season": "60–90 days after transplanting",
        "fertilizer": "Nitrogen-rich fertilizer (21-0-0) during growth.",
        "irrigation": "1–1.5 inches per week; consistent moisture prevents tip burn."
    },
    "Carrot": {
        "varieties": ["Carrot"],
        "care_tips": "Prefers sandy, loose, deep soil. Avoid heavy clay. Thin to prevent forking.",
        "harvest_season": "70–80 days from sowing",
        "fertilizer": "Low nitrogen, high potassium (5-10-10).",
        "irrigation": "1 inch per week; increase during root formation."
    },
    "Corn (Maize)": {
        "varieties": ["Corn"],
        "care_tips": "Full sun, well-drained fertile soil. Plant in blocks for pollination. Watch for corn borer.",
        "harvest_season": "60–100 days (variety dependent)",
        "fertilizer": "Side-dress with nitrogen (urea) at tasseling stage.",
        "irrigation": "Critical during silking stage; 1–1.5 inches per week."
    },
    "Cucumber": {
        "varieties": ["Long", "Medium"],
        "care_tips": "Warm season crop. Needs trellis support. Susceptible to powdery mildew in high humidity.",
        "harvest_season": "55–65 days after sowing",
        "fertilizer": "Balanced NPK with extra potassium during fruiting.",
        "irrigation": "1–2 inches per week; drip irrigation preferred."
    },
    "Daikon": {
        "varieties": ["Daikon"],
        "care_tips": "Cool season radish. Needs deep, loose soil. Harvest before roots become woody.",
        "harvest_season": "60–70 days from sowing",
        "fertilizer": "Phosphorus-heavy fertilizer at sowing.",
        "irrigation": "Moderate; 1 inch per week."
    },
    "Garlic": {
        "varieties": ["Garlic"],
        "care_tips": "Plant cloves in autumn. Prefers well-drained soil rich in organic matter. Avoid waterlogging.",
        "harvest_season": "June–July (spring planted varieties)",
        "fertilizer": "Nitrogen-rich in early spring; stop before bulb formation.",
        "irrigation": "1 inch per week; stop watering 2 weeks before harvest."
    },
    "Grapefruit": {
        "varieties": ["Grapefruit"],
        "care_tips": "Subtropical citrus. Needs full sun and well-drained soil. Susceptible to citrus canker.",
        "harvest_season": "October–April",
        "fertilizer": "Citrus-specific NPK (8-8-8) three times a year.",
        "irrigation": "Deep watering every 7–14 days."
    },
    "Grape": {
        "varieties": ["Black", "Green", "Pink"],
        "care_tips": "Needs well-drained, slightly acidic soil. Train on trellises. Prune heavily in winter.",
        "harvest_season": "August–October",
        "fertilizer": "Apply potassium sulfate at fruit set.",
        "irrigation": "Drip irrigation; 1 inch per week. Avoid overhead watering."
    },
    "Kiwi": {
        "varieties": ["Kiwi"],
        "care_tips": "Needs sturdy trellis, well-drained soil. Both male and female plants needed for pollination.",
        "harvest_season": "October–November",
        "fertilizer": "High nitrogen in spring, balanced in summer.",
        "irrigation": "1–2 inches per week; avoid waterlogging."
    },
    "Lemon": {
        "varieties": ["Orange Lemon", "Yellow Lemon"],
        "care_tips": "Citrus tree preferring slightly acidic well-drained soil. Protect from frost.",
        "harvest_season": "Year-round in warm climates",
        "fertilizer": "Citrus fertilizer (6-3-3) every 6–8 weeks.",
        "irrigation": "Deep watering every 5–7 days."
    },
    "Lime": {
        "varieties": ["Lime"],
        "care_tips": "Tropical citrus. Sensitive to frost. Needs good drainage and plenty of sunlight.",
        "harvest_season": "Year-round",
        "fertilizer": "Nitrogen-rich fertilizer every 6–8 weeks.",
        "irrigation": "Consistent watering; 1 inch per week."
    },
    "Mango": {
        "varieties": ["Mango"],
        "care_tips": "Tropical tree. Needs dry season to flower. Susceptible to anthracnose in wet conditions.",
        "harvest_season": "May–September",
        "fertilizer": "High potassium during fruiting; NPK 0-0-50.",
        "irrigation": "Avoid waterlogging; deep irrigation fortnightly."
    },
    "Melon": {
        "varieties": ["Torpeda Melon"],
        "care_tips": "Warm season crop. Needs full sun and warm nights. High sugar content needs warm days.",
        "harvest_season": "July–September",
        "fertilizer": "Balanced fertilizer early; switch to potassium at fruit set.",
        "irrigation": "Consistent moisture; reduce near harvest for sweeter fruit."
    },
    "Nectarine": {
        "varieties": ["Flat Nectarine", "Round Nectarine"],
        "care_tips": "Stone fruit similar to peach but without fuzz. Needs chilling hours in winter.",
        "harvest_season": "June–August",
        "fertilizer": "Balanced fertilizer in early spring.",
        "irrigation": "1–2 inches per week."
    },
    "Onion": {
        "varieties": ["Purple Onion", "White Onion"],
        "care_tips": "Cool season crop. Well-drained, fertile soil. Stop watering when tops begin to fall over.",
        "harvest_season": "100–120 days from planting",
        "fertilizer": "High nitrogen early; reduce before bulb formation.",
        "irrigation": "1 inch per week; stop 2 weeks before harvest."
    },
    "Orange": {
        "varieties": ["Orange"],
        "care_tips": "Subtropical citrus. Needs well-drained loamy soil and full sun. Sensitive to frost.",
        "harvest_season": "November–March",
        "fertilizer": "Citrus NPK (8-8-8) three times yearly.",
        "irrigation": "Deep watering every 7–10 days."
    },
    "Pear": {
        "varieties": ["Conference Pear", "Williams Rouge Pear"],
        "care_tips": "Needs cold winters for proper dormancy. Prune annually. Watch for fire blight.",
        "harvest_season": "August–October",
        "fertilizer": "Balanced NPK in early spring.",
        "irrigation": "1 inch per week; avoid waterlogging."
    },
    "Pepper": {
        "varieties": ["Chili", "Sweet Elonged", "Sweet Green", "Sweet Red", "Sweet Yellow"],
        "care_tips": "Warm season crop. Needs support stakes for heavy fruit. Sensitive to frost.",
        "harvest_season": "60–90 days from transplanting",
        "fertilizer": "High phosphorus at planting; potassium at fruit set.",
        "irrigation": "1–2 inches per week; consistent watering prevents blossom end rot."
    },
    "Plum": {
        "varieties": ["Pink Plum", "Purple Plum"],
        "care_tips": "Stone fruit needing cold winters. Prone to brown rot; ensure good air circulation.",
        "harvest_season": "July–September",
        "fertilizer": "Low nitrogen; balanced in spring.",
        "irrigation": "Deep watering every 10–14 days."
    },
    "Pomegranate": {
        "varieties": ["Pomegranate"],
        "care_tips": "Drought tolerant once established. Prefers well-drained soil and full sun.",
        "harvest_season": "September–November",
        "fertilizer": "Balanced NPK after fruit set.",
        "irrigation": "Deep but infrequent; once a week in summer."
    },
    "Pomelo": {
        "varieties": ["Pomelo"],
        "care_tips": "Largest citrus fruit. Needs tropical to subtropical climate, full sun.",
        "harvest_season": "January–February",
        "fertilizer": "Citrus fertilizer 3–4 times per year.",
        "irrigation": "Regular watering; avoid drought stress during fruit development."
    },
    "Potato": {
        "varieties": ["Pink Potato", "Yellow Potato"],
        "care_tips": "Cool season crop. Hill soil around plants. Susceptible to late blight. Rotate annually.",
        "harvest_season": "70–120 days from planting",
        "fertilizer": "High potassium (NPK 5-10-15) for tuber formation.",
        "irrigation": "1–2 inches per week; most critical during tuber initiation."
    },
    "Pumpkin": {
        "varieties": ["Elonged Pumpkin"],
        "care_tips": "Warm season crop. Needs large space and full sun. Mulch to retain moisture.",
        "harvest_season": "90–120 days from sowing",
        "fertilizer": "Balanced NPK; switch to low nitrogen at flowering.",
        "irrigation": "1 inch per week; reduce during fruit maturation for sweeter fruit."
    },
    "Radish": {
        "varieties": ["Elonged Radish", "Round Radish"],
        "care_tips": "Fast-growing cool season crop. Loose soil prevents forking. Harvest before roots crack.",
        "harvest_season": "25–30 days (small types); 60 days (Daikon)",
        "fertilizer": "Phosphorus-based at sowing.",
        "irrigation": "Consistent 1 inch per week."
    },
    "Salad (Lettuce)": {
        "varieties": ["Green Salad"],
        "care_tips": "Cool season crop. Bolt-resistant varieties for warm climates. Harvest outer leaves first.",
        "harvest_season": "45–85 days from sowing",
        "fertilizer": "Nitrogen-rich (21-0-0) for leafy growth.",
        "irrigation": "Consistent moisture; 1 inch per week."
    },
    "Tangerine": {
        "varieties": ["Tangerine"],
        "care_tips": "Small citrus. Prefers subtropical climate and well-drained acidic soil.",
        "harvest_season": "November–January",
        "fertilizer": "Citrus fertilizer every 6 weeks in growing season.",
        "irrigation": "Moderate, deep watering every 7–10 days."
    },
    "Tomato": {
        "varieties": ["Bull Heart", "Cherry Red", "Cherry Yellow", "Pink", "Slivka", "Yellow"],
        "care_tips": "Warm season crop. Stake or cage plants. Highly susceptible to blight and blossom end rot.",
        "harvest_season": "60–80 days from transplanting",
        "fertilizer": "Low nitrogen; high phosphorus and potassium at fruit set.",
        "irrigation": "Consistent 1–2 inches per week; drip irrigation best."
    },
    "Watermelon": {
        "varieties": ["Elonged Watermelon"],
        "care_tips": "Warm season, vine crop. Needs plenty of space and full sun. Sandy loam soil is ideal.",
        "harvest_season": "70–90 days after planting",
        "fertilizer": "High nitrogen early, then switch to potassium when vines run.",
        "irrigation": "Reduce water near harvest for sweeter fruit."
    },
    "Zucchini": {
        "varieties": ["Green Zucchini", "White Zucchini"],
        "care_tips": "Prolific warm season crop. Harvest young for best flavor. Prone to powdery mildew.",
        "harvest_season": "50–65 days from sowing",
        "fertilizer": "Balanced NPK; extra potassium at flowering.",
        "irrigation": "1–2 inches per week at the base; avoid wetting leaves."
    }
}

# Question Templates
QUESTION_TEMPLATES = [
    "How do I grow {produce} ({variety}) successfully?",
    "What fertilizer should I use for {produce} ({variety})?",
    "What is the best irrigation schedule for {produce} ({variety})?",
    "When should I harvest {produce} ({variety})?",
    "What are the common problems with growing {produce} ({variety})?",
    "Give me care tips for {produce} ({variety}) farming.",
    "How much water does {produce} ({variety}) need per week?",
    "What soil is best for {produce} ({variety})?",
    "How can I increase yield for my {produce} ({variety}) crop?",
    "What season is best to plant {produce} ({variety})?"
]


def generate_dataset(num_samples=500):
    dataset = []
    produce_list = list(PRODUCE_CLASSES.keys())
    
    # Track used combinations to ensure uniqueness
    used_combinations = set()

    max_retries = num_samples * 2
    retries = 0

    while len(dataset) < num_samples and retries < max_retries:
        retries += 1
        produce = random.choice(produce_list)
        info = PRODUCE_CLASSES[produce]
        variety = random.choice(info["varieties"])
        
        # Select template
        template_idx = random.randint(0, len(QUESTION_TEMPLATES) - 1)
        question = QUESTION_TEMPLATES[template_idx].format(produce=produce, variety=variety)

        # Unique key based on produce, variety, and template
        combo_key = (produce, variety, template_idx)
        if combo_key in used_combinations:
            continue
        
        used_combinations.add(combo_key)

        # Vary response structure slightly to prevent memorization of rigid patterns
        structures = [
            f"Produce: {produce} ({variety})\n\nCare: {info['care_tips']}\nHarvest: {info['harvest_season']}\nFertilizer: {info['fertilizer']}\nWatering: {info['irrigation']}",
            f"Information for {variety} {produce}:\n\n- Best Soil/Care: {info['care_tips']}\n- Harvesting Window: {info['harvest_season']}\n- Nutrients: {info['fertilizer']}\n- Irrigation Needs: {info['irrigation']}",
            f"Agriculture Advisory for {produce} - {variety}\n\nTips: {info['care_tips']}\nWhen to Harvest: {info['harvest_season']}\nFertilizer Recommendation: {info['fertilizer']}\nWatering Schedule: {info['irrigation']}"
        ]
        
        response_body = random.choice(structures)
        response = f"{response_body}\n\nSustainable Tip: Rotate {produce} crops and use organic mulch to retain moisture."

        dataset.append({
            "instruction": INSTRUCTION_BASE,
            "input": question,
            "output": response
        })

    return dataset


if __name__ == "__main__":
    data = generate_dataset(500)
    with open("train_data.jsonl", "w") as f:
        for entry in data:
            f.write(json.dumps(entry) + "\n")
    print(f" Generated {len(data)} samples in train_data.jsonl")
    print(f"   Covers {len(PRODUCE_CLASSES)} produce types from D:\\sanju_65_split\\train")
