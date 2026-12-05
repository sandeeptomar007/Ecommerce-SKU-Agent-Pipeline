import time
from typing import TypedDict, List, Any
from langgraph.graph import StateGraph, END
from nodes.data_loader import load_and_clean_data
from nodes.content_gen import generate_sku_content
from nodes.image_gen import generate_lifestyle_image
from nodes.competitor_agent import benchmark_sku
from nodes.sales_analyst import analyze_sales

class AgentState(TypedDict):
    input_path: str
    image_limit: int
    competitor_limit: int
    vendors: List[dict]
    sales_df: Any
    sales_report: dict
    content_results: List[dict]
    image_results: List[dict]
    competitor_results: List[dict]

def ingest_node(state: AgentState) -> dict:
    print("[1/5] Loading and cleaning input workbook...")
    data = load_and_clean_data(state["input_path"])
    print(f"      Loaded {len(data['vendors'])} vendor SKUs and {len(data['sales_df'])} sales rows.")
    return {"vendors": data["vendors"], "sales_df": data["sales_df"]}

def sales_node(state: AgentState) -> dict:
    print("[2/5] Running sales analysis and filtering cancelled/pending orders...")
    report = analyze_sales(state["sales_df"])
    return {"sales_report": report}

def content_node(state: AgentState) -> dict:
    print("[3/5] Generating marketplace product content via Groq...")
    results = []
    for idx, item in enumerate(state["vendors"], 1):
        try:
            res = generate_sku_content(item)
            res["bullet_1"] = res["key_features"][0]
            res["bullet_2"] = res["key_features"][1]
            res["bullet_3"] = res["key_features"][2]
            res["bullet_4"] = res["key_features"][3]
            res["bullet_5"] = res["key_features"][4]
            attrs = res["important_attributes"]
            res["attributes_formatted"] = (
                f"Color: {attrs['color']} | Material: {attrs['material']} | "
                f"Assembly: {attrs['assembly_required']} | Dimensions/Weight: {attrs['dimensions_and_weight']} | "
                f"Brand: {attrs['brand']}"
            )
            results.append(res)
            print(f"      ({idx}/{len(state['vendors'])}) Generated copy for SKU {item['sku']}")
        except Exception as e:
            print(f"      [ERROR] Content failed for SKU {item['sku']}: {e}")
            results.append({"sku": item["sku"], "error": str(e)})
        # Gentle pacing to respect Groq free-tier RPM/TPM limits
        time.sleep(2.5)
    return {"content_results": results}

def image_node(state: AgentState) -> dict:
    print("[4/5] Generating product-consistent lifestyle images...")
    results = []
    limit = state.get("image_limit") or len(state["vendors"])
    for idx, item in enumerate(state["vendors"]):
        if idx >= limit:
            results.append({"sku": item["sku"], "lifestyle_image_path": "Skipped (configured subset limit)"})
            continue
        try:
            path = generate_lifestyle_image(item, output_dir="images")
            results.append({"sku": item["sku"], "lifestyle_image_path": path})
            print(f"      ({idx + 1}/{limit}) Saved image -> {path}")
        except Exception as e:
            print(f"      [ERROR] Image failed for SKU {item['sku']}: {e}")
            results.append({"sku": item["sku"], "lifestyle_image_path": f"Failed: {e}"})
    return {"image_results": results}

def competitor_node(state: AgentState) -> dict:
    print("[5/5] Running competitor price & positioning research...")
    results = []
    valid_df = state["sales_report"]["valid_df"]
    limit = state.get("competitor_limit") or 10
    target_vendors = state["vendors"][:limit]

    for idx, item in enumerate(target_vendors, 1):
        try:
            res = benchmark_sku(item, valid_df)
            results.append(res)
            print(f"      ({idx}/{len(target_vendors)}) Benchmarked SKU {item['sku']}")
        except Exception as e:
            print(f"      [ERROR] Competitor research failed for SKU {item['sku']}: {e}")
            results.append({"sku": item["sku"], "error": str(e)})
        time.sleep(2.5)
    return {"competitor_results": results}

def build_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("ingest", ingest_node)
    workflow.add_node("sales_analysis", sales_node)
    workflow.add_node("content_gen", content_node)
    workflow.add_node("image_gen", image_node)
    workflow.add_node("competitor_research", competitor_node)

    workflow.set_entry_point("ingest")
    workflow.add_edge("ingest", "sales_analysis")
    workflow.add_edge("sales_analysis", "content_gen")
    workflow.add_edge("content_gen", "image_gen")
    workflow.add_edge("image_gen", "competitor_research")
    workflow.add_edge("competitor_research", END)

    return workflow.compile()