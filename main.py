import argparse
import os
import pandas as pd
from dotenv import load_dotenv
from graph import build_graph

load_dotenv()

def export_results_to_excel(final_state: dict, output_path: str):
    output_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(output_dir, exist_ok=True)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        # Tab 1: Generated Product Content + Lifestyle Image Status
        content_df = pd.DataFrame(final_state["content_results"])
        image_df = pd.DataFrame(final_state["image_results"])
        if not content_df.empty and not image_df.empty:
            merged_df = pd.merge(content_df, image_df, on="sku", how="left")
            drop_nested = [c for c in ["key_features", "important_attributes"] if c in merged_df.columns]
            merged_df = merged_df.drop(columns=drop_nested)
            merged_df.to_excel(writer, sheet_name="1_Product_Content", index=False)

        # Tab 2: Competitor Analysis
        comp_df = pd.DataFrame(final_state["competitor_results"])
        comp_df.to_excel(writer, sheet_name="2_Competitor_Benchmark", index=False)

        # Tab 3: Sales Executive Summary & Business Insights
        sr = final_state["sales_report"]
        summary_rows = []
        for k, v in sr["metrics"].items():
            summary_rows.append({"Metric / Finding": k, "Value": str(v)})
        for idx, insight in enumerate(sr["insights"], 1):
            summary_rows.append({"Metric / Finding": f"Business Insight #{idx}", "Value": insight})
        pd.DataFrame(summary_rows).to_excel(writer, sheet_name="3_Sales_Summary_Insights", index=False)

        # Tab 4: Top Performing SKUs
        pd.DataFrame(sr["top_skus"]).to_excel(writer, sheet_name="4_Top_Performing_SKUs", index=False)

        # Tab 5: Low & Non-Moving SKUs
        pd.DataFrame(sr["low_skus"]).to_excel(writer, sheet_name="5_Low_Moving_SKUs", index=False)

def main():
    parser = argparse.ArgumentParser(description="Benzara AI E-Commerce Agent Pipeline (Groq API)")
    parser.add_argument("--input", required=True, help="Path to input Excel file (e.g., test_data.xlsx)")
    parser.add_argument("--output", default="output/benzara_agent_output.xlsx", help="Output Excel path")
    parser.add_argument("--image-limit", type=int, default=5, help="Max SKUs for lifestyle image generation")
    parser.add_argument("--competitor-limit", type=int, default=10, help="Max SKUs for competitor benchmarking")
    args = parser.parse_args()

    app = build_graph()
    final_state = app.invoke({
        "input_path": args.input,
        "image_limit": args.image_limit,
        "competitor_limit": args.competitor_limit,
    })

    export_results_to_excel(final_state, args.output)
    print(f"\nPipeline finished successfully. Final deliverable written to: {args.output}")

if __name__ == "__main__":
    main()
