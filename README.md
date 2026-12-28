🌍 Nairobi Geospatial Dataset Query AI Agent

A natural-language GIS query agent built with Python, Pydantic AI, Google Gemini, GeoPandas and Shapely.

GeoQuery translates natural-language spatial questions into structured queries, validates spatial parameters and uses geospatial tools to identify nearby features and calculate distances.

This current prototype agent uses strictly validated, parameterized spatial tools to run accurate metric buffer queries, layer schema summaries, and category filtering across Nairobi environmental, infrastructure, and land-use datasets.

✨ Key Engineering & Geomatics Features

• CRS-Accurate Metric Calculations: Automatically transforms geographic coordinates from WGS84 (EPSG:4326) to projected WGS84 / UTM Zone 37S (EPSG:32737) before computing buffer distances in meters—eliminating degree-to-meter distortion errors in Kenya.
• Zero-Hallucination Tool Calling: Uses pydantic-ai with google:gemini-3.8-flash (and gemini-4-hydrogen support) to enforce strict Pydantic input schemas (Literal categories, bounded search radii) and structured JSON output (SpatialQueryResult).
• Local Execution: Uses an in-memory GeoPandas dataset for initial testing without requiring a live PostGIS database.
• Geospatial Data Inspection: Summarizes feature counts, coordinate reference systems and category distributions.

🏗️ Architecture & Project Structure

Registered Agent Tools

1. find_sites_within_radius(longitude, latitude, radius_meters, category)
	• Validates input bounds (1m to 100,000m) and feature categories (pollinator_site, land_conflict_hotspot, road_corridor, or all).
	• Reprojects geometries to EPSG:32737 and returns matching features sorted by exact distance in meters.
2. summarize_layer_schema()
	• Inspects active spatial layers and returns total feature counts, Coordinate Reference System (CRS), category breakdown, and WGS84 bounding box coordinates.

🚀 Quickstart (Local or Google Colab)


1. Clone the Repository

bash
git clone https://github.com/<pauline-wambere>/GeoQuery.git

cd GeoQuery 

2. Install Dependencies

bash
pip install "pydantic-ai-slim[google]" geopandas shapely sqlalchemy geoalchemy2 psycopg2-binary


3. Configure Your Free Google Gemini API Key

Generate a free API key from Google AI Studio and set it as an environment variable (never hardcode keys into your script): [1] (https://pydantic.dev/docs/ai/models/google/), [2] (https://realpython.com/python-project-for-agentic-coding/)
bash
export GOOGLE_API_KEY="your-google-ai-studio-key"

(In Google Colab, add GOOGLE_API_KEY under the left-sidebar Secrets panel and toggle notebook access ON.)

4. Run the Agent

bash
python gis_query_agent.py


📊 Sample Query & Structured Output

User Prompt:
"Which pollinator sites or road corridors are within 3 kilometers of latitude -1.2220, longitude 36.8970 (Kasarani), and how far is each?"
Structured JSON Output (SpatialQueryResult):
json
{
  "answer": "Within 3 kilometers of Kasarani (-1.2220, 36.8970), there are two matching features: Duduville Pollinator Plot (pollinator_site) at 56.8 meters away, and Thika Superhighway Reserve Marker (road_corridor) at 1,840.6 meters away.",
  "matched_records": 2,
  "crs_used": "EPSG:32737 (UTM Zone 37S)",
  "methodology_note": "Reprojected WGS84 (EPSG:4326) point and layer geometries to UTM Zone 37S (EPSG:32737) to compute exact Euclidean buffer distances within a 3,000m radius."
}


🗺️ Roadmap & Future Extensions

• Polygon overlap analysis: Add check_polygon_overlap tool using ST_Intersects for land-use conflicts and overlapping spatial features.
• Live spatial database integration: Connect to a live cloud PostGIS instance with GeoJSON exports support.
• Interactive visualization: Develop a lightweight Streamlit or Framer front-end chat interface for displaying spatial query results, charts and interactive maps.


👩‍💻 Author
Pauline Wambere Ndegwa 
