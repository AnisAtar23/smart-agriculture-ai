import os
import shutil
from pathlib import Path
from PIL import Image

OUT_DIR = Path("frontend/public/samples")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SAMPLES_SRC = {
    "tomato_leaf": Path(r"C:\Users\anisa\Documents\Plant Dataset\archive (6)\New Plant Diseases Dataset(Augmented)\New Plant Diseases Dataset(Augmented)\train\Tomato___Early_blight"),
    "potato_leaf": Path(r"C:\Users\anisa\Documents\Plant Dataset\archive (6)\New Plant Diseases Dataset(Augmented)\New Plant Diseases Dataset(Augmented)\train\Potato___Late_blight"),
    "chilli_leaf": Path(r"C:\Users\anisa\Documents\Plant Dataset\archive (6)\New Plant Diseases Dataset(Augmented)\New Plant Diseases Dataset(Augmented)\train\Pepper,_bell___Bacterial_spot"),
    "rice_leaf": Path(r"C:\Users\anisa\Documents\Plant Dataset\archive (7)\Rice Leaf Disease Images\Bacterialblight"),
    "mango_leaf": Path("mango_test.jpg"),
}

def process_and_save():
    results = {}
    
    # 1. Tomato Leaf
    tomato_files = list(SAMPLES_SRC["tomato_leaf"].glob("*.JPG")) + list(SAMPLES_SRC["tomato_leaf"].glob("*.jpg"))
    im = Image.open(tomato_files[0])
    im = im.convert("RGB").resize((320, 320), Image.Resampling.LANCZOS)
    out_tomato = OUT_DIR / "tomato_leaf.webp"
    im.save(out_tomato, "WEBP", quality=90)
    results["tomato_leaf"] = out_tomato
    print(f"Saved {out_tomato} ({out_tomato.stat().st_size / 1024:.1f} KB)")
    
    # 2. Potato Leaf
    potato_files = list(SAMPLES_SRC["potato_leaf"].glob("*.JPG")) + list(SAMPLES_SRC["potato_leaf"].glob("*.jpg"))
    im = Image.open(potato_files[0])
    im = im.convert("RGB").resize((320, 320), Image.Resampling.LANCZOS)
    out_potato = OUT_DIR / "potato_leaf.webp"
    im.save(out_potato, "WEBP", quality=90)
    results["potato_leaf"] = out_potato
    print(f"Saved {out_potato} ({out_potato.stat().st_size / 1024:.1f} KB)")
    
    # 3. Chilli Leaf
    chilli_files = list(SAMPLES_SRC["chilli_leaf"].glob("*.JPG")) + list(SAMPLES_SRC["chilli_leaf"].glob("*.jpg"))
    im = Image.open(chilli_files[0])
    im = im.convert("RGB").resize((320, 320), Image.Resampling.LANCZOS)
    out_chilli = OUT_DIR / "chilli_leaf.webp"
    im.save(out_chilli, "WEBP", quality=90)
    results["chilli_leaf"] = out_chilli
    print(f"Saved {out_chilli} ({out_chilli.stat().st_size / 1024:.1f} KB)")
    
    # 4. Rice Leaf
    rice_files = list(SAMPLES_SRC["rice_leaf"].glob("*.JPG")) + list(SAMPLES_SRC["rice_leaf"].glob("*.jpg"))
    im = Image.open(rice_files[0])
    im = im.convert("RGB").resize((320, 320), Image.Resampling.LANCZOS)
    out_rice = OUT_DIR / "rice_leaf.webp"
    im.save(out_rice, "WEBP", quality=90)
    results["rice_leaf"] = out_rice
    print(f"Saved {out_rice} ({out_rice.stat().st_size / 1024:.1f} KB)")
    
    # 5. Mango Leaf
    im = Image.open("mango_test.jpg")
    # center crop to square
    w, h = im.size
    min_dim = min(w, h)
    left = (w - min_dim) // 2
    top = (h - min_dim) // 2
    im = im.crop((left, top, left + min_dim, top + min_dim)).resize((320, 320), Image.Resampling.LANCZOS)
    out_mango = OUT_DIR / "mango_leaf.webp"
    im.save(out_mango, "WEBP", quality=90)
    results["mango_leaf"] = out_mango
    print(f"Saved {out_mango} ({out_mango.stat().st_size / 1024:.1f} KB)")
    
    # Cleanup temp
    if Path("mango_test.jpg").exists():
        os.remove("mango_test.jpg")
        
    print("All 5 real leaf samples successfully prepared!")

if __name__ == "__main__":
    process_and_save()
