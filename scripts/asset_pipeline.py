import os
import json
import requests
from ddgs import DDGS
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets" / "ingredients"
REGISTRY_FILE = BASE_DIR / "db" / "registry.json"

# Ensure directories exist
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
(BASE_DIR / "db").mkdir(parents=True, exist_ok=True)

def load_registry():
    if REGISTRY_FILE.exists():
        with open(REGISTRY_FILE, "r") as f:
            return json.load(f)
    return {}

def save_registry(registry):
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f, indent=4)

def fetch_image_url(query):
    """Fetches the top image URL for a given query using DuckDuckGo."""
    print(f"Searching web for: {query}")
    try:
        with DDGS() as ddgs:
            results = list(ddgs.images(
                query,
                region="wt-wt",
                safesearch="on",
                size="Medium",
                max_results=1
            ))
            if results:
                return results[0]['image']
    except Exception as e:
        print(f"Search failed: {e}")
    return None

def download_image(url, save_path):
    """Downloads an image from a URL to the specified path."""
    try:
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()
        with open(save_path, "wb") as f:
            for chunk in response.iter_content(1024):
                f.write(chunk)
        return True
    except Exception as e:
        print(f"Failed to download image {url}: {e}")
        return False

def get_or_create_asset(ingredient_name, state="whole"):
    """
    Main pipeline function.
    Checks if asset exists in registry. If not, fetches from Web.
    """
    registry = load_registry()
    
    # Normalize keys
    ingredient_key = ingredient_name.lower().replace(" ", "_")
    state_key = state.lower().replace(" ", "_")
    
    if ingredient_key not in registry:
        registry[ingredient_key] = {}
        
    if state_key in registry[ingredient_key]:
        print(f"[CACHE HIT] Found {ingredient_name} ({state}) in registry: {registry[ingredient_key][state_key]}")
        return registry[ingredient_key][state_key]
        
    # Not found, let's fetch it
    query = f"{state} {ingredient_name} close up photorealistic"
    if state == "whole":
        query = f"whole {ingredient_name} ingredient isolated close up"
        
    image_url = fetch_image_url(query)
    
    if not image_url:
        print(f"[ERROR] Could not find an image for {ingredient_name} ({state}). Falling back to text placeholder.")
        # TODO: Implement AI Image Generation Fallback here if needed
        return None
        
    # Generate filename and download
    ext = image_url.split(".")[-1].split("?")[0]
    if ext not in ["jpg", "jpeg", "png", "webp"]:
        ext = "jpg" # Default fallback
        
    filename = f"{ingredient_key}_{state_key}.{ext}"
    save_path = ASSETS_DIR / filename
    
    print(f"[DOWNLOADING] {image_url} -> {save_path}")
    success = download_image(image_url, save_path)
    
    if success:
        # Save relative path to registry
        rel_path = f"assets/ingredients/{filename}"
        registry[ingredient_key][state_key] = rel_path
        save_registry(registry)
        print(f"[SUCCESS] Saved to registry.")
        return rel_path
    else:
        return None

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="FeastPrep Asset Pipeline")
    parser.add_argument("ingredient", help="Name of the ingredient (e.g., 'red onion')")
    parser.add_argument("--state", default="whole", help="State of the ingredient (e.g., 'julienned', 'chopped', 'whole')")
    
    args = parser.parse_args()
    get_or_create_asset(args.ingredient, args.state)
