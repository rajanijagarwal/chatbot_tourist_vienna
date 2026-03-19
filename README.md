# Vienna Tourism Chatbot

A CLI chatbot that answers natural language questions about tourist overnight stays across Vienna's 23 districts (2006–2024).

**Data source:** MA 23 
**Model:** Google Gemini 2.5 Flash

---

## Project Structure

```
wien-tourism-chatbot/
│
├── chatbot.py              # Entry point — CLI and LLM query logic
│
├── src/
│   ├── data_loader.py      # Loads and parses the MA 23 CSV
│   └── context_builder.py  # Prepares data for the LLM (tiered strategy)
│
├── data/
│   └── tab_17_2_5_tourismus_.csv   # Source dataset
│
└── README.md
```

---

## Setup

**1. Install dependencies**

**2. Get a Gemini API key** (free)  
https://aistudio.google.com/app/apikey

**3. Set the environment variable**
```bash
export GEMINI_API_KEY=your_key_here
```

---

## Usage

**Interactive mode**
```bash
python chatbot.py --data data/tab_17.2.5_tourismus_.csv
```

**Single question**
```bash
python chatbot.py --data data/tab_17.2.5_tourismus_.csv -q "Which district grew the most?"
```

**Example questions**
```
Which district had the most overnight stays in 2024?
Which district grew the most since 2006?
Compare Leopoldstadt and Landstraße over the last 5 years.
What percentage of all Vienna overnight stays does the 1st district account for?
```

---

## How It Works

### 1. Data Loading (`src/data_loader.py`)

The MA 23 CSV uses Austrian formatting conventions that require explicit handling:
- **Encoding:** ISO-8859-1 (umlauts: ä, ö, ü)
- **Separator:** semicolon (`;`)
- **Numbers:** German thousand-separator dots (`9.356.044` → `9356044`)
- **Structure:** title row at top and source note at bottom are skipped

### 2. Context Strategy (`src/context_builder.py`)

The LLM has a finite context window. Rather than blindly injecting all data, the dataset is prepared in three tiers based on size:

| Dataset size | Strategy | What the model sees |
|---|---|---|
| ≤ 500 rows | **Full** | Complete table + pre-computed growth columns |
| ≤ 5,000 rows | **Aggregated** | Yearly totals per district (row-level detail dropped) |
| > 5,000 rows | **Profile** | One row per district: total, first/last year value, growth %, peak year |

This dataset (24 rows) always uses **Tier 1**. The other tiers activate automatically if a larger dataset is passed via `--data`.

### 3. Prompt Design (`chatbot.py`)

```
SYSTEM:  Role + rules (grounding, citation, length)
USER:    <data> block + question
```

The system prompt enforces three rules:
- Answer only from the provided data
- Always cite specific numbers
- Say "I can't answer that" rather than guess

Temperature is set to `0.2` (low) for factual, consistent answers.

---

## AI Tools Used

| Tool | Usage |
|---|---|
| Claude (claude.ai) | Scaffolding, CSV parsing logic, iterating the prompt template |
| Human judgment | Context strategy design, grounding rules, tier thresholds |