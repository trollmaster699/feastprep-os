# FeastPrep OS - Asset Pipeline

This repository acts as the single source of truth for the FeastPrep OS Kitchen UI imagery.

The goal is to map **ingredients** + **states** (e.g. `red onion` + `julienned`) to high-fidelity, photorealistic images. This enables the UI generation to immediately fetch the correct visual target without spending API credits generating a new image every time.

## 📁 Structure
- `assets/ingredients/`: Raw image files.
- `db/registry.json`: The database mapping linking an ingredient's state to its file path.
- `scripts/asset_pipeline.py`: The python pipeline.

## 🚀 How it works

To add a new ingredient, run the script:
```bash
python scripts/asset_pipeline.py "red onion" --state "julienned"
```

1. **Cache Check:** The script first checks `db/registry.json`. If `red_onion` -> `julienned` exists, it skips fetching to save API calls/bandwidth.
2. **Web Fetching:** It queries DuckDuckGo Images (free, no API keys) for a high-res, photorealistic image of the ingredient in that specific state.
3. **Storage:** It downloads the image to `assets/ingredients/` and updates the JSON registry.
4. *(Future)* **AI Fallback:** If the web scraper hits a rate limit or fails to find a good image, it can be extended to ping the Gemini API as a fallback.

This pipeline ensures the FeastPrep AI doesn't waste credits generating the same "julienned carrot" photo 1,000 times for different recipes.
