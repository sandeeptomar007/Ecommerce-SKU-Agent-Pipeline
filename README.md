# Benzara E-Commerce AI Agent Pipeline
An end-to-end automated AI agent pipeline that ingests raw vendor SKU data and sales logs (test data.xlsx) in a single command to produce marketplace-ready product listings, product-consistent lifestyle images, competitor price benchmarks, and an executive sales report.

## 1. Track & Framework Used
### Track: Track A — Code-Based Agent
### Orchestration: Python + LangGraph (StateGraph) for sequential, state-managed execution across 5 modular nodes.
### LLM & Validation: Groq API (llama-3.3-70b-versatile / openai/gpt-oss-120b via langchain-groq) enforced with strict Pydantic JSON Schema outputs (with_structured_output) so every field is structured and grounded in vendor specs.
### Image & Search Modules: Pillow / Fal.ai (Image URL 1 interior scene compositing) and DuckDuckGo / Tavily Search for live competitor benchmarking.

## Ecommerce-SKU-Agent-Pipeline/
### ├── main.py
### ├── graph.py
### ├── llm_client.py
### ├── schemas.py
### ├── requirements.txt
### ├── .env
### ├── README.md
### ├── nodes/
### │   ├── data_loader.py
### │   ├── content_gen.py
### │   ├── image_gen.py
### │   ├── competitor_agent.py
### │   └── sales_analyst.py
### ├── output/
### └── images/

## 3. How to Run It
### Step 1: Install Dependencies
pip install -r requirements.txt
### Step 2: Set Environment Variables
Copy .env.example to .env and add your Groq API key:
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
FAL_KEY=optional_fal_api_key
TAVILY_API_KEY=optional_tavily_api_key
```

### Step 3: Run the Pipeline
#### Execute the entire workflow from a single command:
#### python main.py --input "test data.xlsx" --image-limit 5 --competitor-limit 10
#### (To run all 25 SKUs without subset limits, change the flags to --image-limit 25 --competitor-limit 25.)

### 3. Generated Outputs
#### output/benzara_agent_output.xlsx: Multi-sheet workbook containing:
#### 1_Product_Content — Titles, descriptions, 5 key features, and formatted attributes for all 25 vendor SKUs.
#### 2_Competitor_Benchmark — Comparable marketplace listings, price deltas, and competitive insights for 10 SKUs.
#### 3_Sales_Summary_Insights — Realized revenue, unit totals, excluded order metrics, and 4 data-backed business insights across ~10,692 order lines.
#### 4_Top_Performing_SKUs — Highest-revenue and highest-volume SKUs.
#### 5_Low_Moving_SKUs — Slowest-moving SKUs requiring inventory/merchandising review.
#### images/: Product-consistent lifestyle images named by SKU (BM349936.png – BM349940.png).

### 4. Data Cleaning & Assumptions
#### Direct Ingestion (Zero Manual Cleaning): test data.xlsx is read directly by nodes/data_loader.py; all cleaning and normalization happen inside the pipeline.
#### Ragged Bullets & Carton Dimensions: Bullet 1–Bullet 20 and multi-carton fields (Dim 1–Dim 8) are dynamically collected, deduplicated, and stripped of nulls/HTML tags before copy generation so no specifications are invented or truncated.
#### Disconnected SKUs & Reference Pricing: Because the 25 vendor SKUs do not overlap with the sales sheet, Our Reference Price is derived as the category-level median unit price from valid completed orders in the sales data (falling back to the overall catalog median unit price when fewer than 5 category matches exist).
#### Sales Filtering (orderStatus & shippingCarrier):
#### Cancelled, Void, and Returned rows are excluded from realized sales and unit totals, and reported separately for audit transparency.
#### Pending orders are excluded from realized sales and tracked separately as pending pipeline value.
#### Blank or unmapped shippingCarrier entries are standardized under "Unmapped Carrier" rather than dropped so total revenue remains accurate.
#### Subset Execution & Resilience: Lifestyle image generation (5 SKUs) and competitor benchmarking (10 SKUs) were run as clearly scoped subsets to stay within API rate limits while the codebase supports full 25-SKU execution via CLI flags. Exponential backoff retries (tenacity) and fallback handlers ensure uninterrupted completion.

