from pydantic import BaseModel, Field
from typing import List

class ProductAttributes(BaseModel):
    color: str = Field(description="Product color or 'Not specified'")
    material: str = Field(description="Primary material(s) used")
    assembly_required: str = Field(description="Assembly requirement status")
    dimensions_and_weight: str = Field(description="Assembled/carton dimensions and weight")
    brand: str = Field(description="Brand or vendor name")

class ProductListing(BaseModel):
    sku: str = Field(description="Exact SKU identifier from input.")
    product_title: str = Field(
        description="SEO-optimized marketplace product title (60-120 chars) derived strictly from vendor data."
    )
    product_description: str = Field(
        description="2-3 persuasive, factual paragraphs. No placeholders, no truncated sentences, no hallucinated specs."
    )
    key_features: List[str] = Field(
        min_length=5,
        max_length=5,
        description="Exactly 5 complete, benefit-driven bullet points grounded strictly in vendor data."
    )
    important_attributes: ProductAttributes

class CompetitorBenchmark(BaseModel):
    sku: str
    our_reference_price: float
    pricing_basis: str
    competitor_product: str
    marketplace: str
    competitor_price: float
    price_difference: float = Field(
        description="Calculated as competitor_price - our_reference_price."
    )
    competitive_insight: str = Field(
        description="1-2 sentence actionable insight comparing positioning, material, and price."
    )

class SalesInsightsReport(BaseModel):
    executive_insights: List[str] = Field(
        min_length=3,
        max_length=5,
        description="3 to 5 data-backed business insights with exact numbers from the sales dataset."
    )