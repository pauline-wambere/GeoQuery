import os
from dataclasses import dataclass
from typing import Literal
import geopandas as gpd
from shapely.geometry import Point
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

# Make sure GOOGLE_API_KEY is set in your environment / Colab Secrets
# os.environ["GOOGLE_API_KEY"] = "AIzaSy..."  # <-- Never commit your raw key to GitHub!

@dataclass
class SpatialDeps:
    fallback_gdf: gpd.GeoDataFrame

class SpatialQueryResult(BaseModel):
    answer: str = Field(..., description="Clear, plain-English answer to the user's spatial question.")
    matched_records: int = Field(..., description="Number of spatial features matched.")
    crs_used: str = Field(..., description="Coordinate Reference System used for metric calculations.")
    methodology_note: str = Field(..., description="Brief explanation of the spatial operation performed.")

# Swapped from OpenAI to Google Gemini Free Tier ('google:gemini-3.8-flash' or 'google:gemini-4-hydrogen')
gis_agent = Agent(
    "google:gemini-3.8-flash",
    deps_type=SpatialDeps,
    output_type=SpatialQueryResult,
    system_prompt=(
        "You are a Geospatial & GIS Data Assistant specializing in Nairobi spatial datasets. "
        "Always use the provided spatial tools to query features, calculate metric buffers, "
        "or inspect layer metadata. Never guess coordinates, distances, or feature counts."
    ),
)

@gis_agent.tool
def find_sites_within_radius(
    ctx: RunContext[SpatialDeps],
    longitude: float,
    latitude: float,
    radius_meters: float,
    category: Literal["all", "pollinator_site", "land_conflict_hotspot", "road_corridor"] = "all"
) -> list[dict]:
    """
    Find spatial features within a given radius (in meters) of a WGS84 (EPSG:4326) coordinate.
    Reprojects to UTM Zone 37S (EPSG:32737) for accurate metric distance calculation in Kenya.
    """
    if radius_meters <= 0 or radius_meters > 100_000:
        return [{"error": "Radius must be between 1 and 100,000 meters."}]

    gdf = ctx.deps.fallback_gdf.copy()
    if category != "all":
        gdf = gdf[gdf["category"] == category]

    # Reproject to EPSG:32737 (UTM Zone 37S) for accurate metric distances in Nairobi
    gdf_utm = gdf.to_crs(epsg=32737)
    query_pt_utm = gpd.GeoSeries([Point(longitude, latitude)], crs="EPSG:4326").to_crs(epsg=32737).iloc[0]

    gdf_utm["distance_m"] = gdf_utm.geometry.distance(query_pt_utm).round(1)
    matches = gdf_utm[gdf_utm["distance_m"] <= radius_meters].sort_values("distance_m")

    return matches[["site_id", "name", "category", "distance_m"]].to_dict(orient="records")

@gis_agent.tool
def summarize_layer_schema(ctx: RunContext[SpatialDeps]) -> dict:
    """Return available spatial categories, total feature count, and bounding box of the dataset."""
    gdf = ctx.deps.fallback_gdf
    bounds = [round(x, 4) for x in gdf.total_bounds]
    return {
        "total_features": len(gdf),
        "crs": str(gdf.crs),
        "categories": gdf["category"].value_counts().to_dict(),
        "wgs84_bbox": bounds,
    }

if __name__ == "__main__":
    sample_data = gpd.GeoDataFrame(
        {
            "site_id": ["ICIPE-01", "ICIPE-02", "LULC-01", "LULC-02", "KENHA-01"],
            "name": [
                "Duduville Pollinator Plot",
                "Karura Forest Edge Transect",
                "Kitengela Agro-Pastoral Hotspot",
                "Ruai Urban Expansion Zone",
                "Thika Superhighway Reserve Marker",
            ],
            "category": [
                "pollinator_site",
                "pollinator_site",
                "land_conflict_hotspot",
                "land_conflict_hotspot",
                "road_corridor",
            ],
        },
        geometry=[
            Point(36.8965, -1.2219),
            Point(36.8260, -1.2415),
            Point(36.9580, -1.4750),
            Point(36.9950, -1.2750),
            Point(36.9120, -1.2150),
        ],
        crs="EPSG:4326",
    )

    deps = SpatialDeps(fallback_gdf=sample_data)
    question = (
        "Which pollinator sites or road corridors are within 3 kilometers of "
        "latitude -1.2220, longitude 36.8970 (Kasarani), and how far is each?"
    )
    result = gis_agent.run_sync(question, deps=deps)
    print(result.output.model_dump_json(indent=2))
