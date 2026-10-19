"""
Test a trained checkpoint on your own images (one image or a whole folder).

Examples:
    # one image
    python predict.py --checkpoint checkpoints/best_model.pt --image leaf.jpg

    # a folder of photos (searches subfolders too), save results to CSV
    python predict.py --checkpoint checkpoints/best_model.pt --folder my_photos --csv results.csv

    # photos arranged as my_photos/<ClassName>/*.jpg -> also reports accuracy
    python predict.py --checkpoint checkpoints/best_model.pt --folder my_photos --use_folder_labels

Use the SAME --arch and --img_size you trained with.
"""
import argparse
import csv
import json
from pathlib import Path

import torch
from PIL import Image
from torchvision import models, transforms

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def build_model(arch, num_classes):
    if arch == "resnet50":
        model = models.resnet50(weights=None)
        model.fc = torch.nn.Linear(model.fc.in_features, num_classes)
    elif arch == "efficientnet_b0":
        model = models.efficientnet_b0(weights=None)
        model.classifier[1] = torch.nn.Linear(model.classifier[1].in_features, num_classes)
    else:
        raise ValueError(f"Unsupported arch: {arch}")
    return model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--class_map", default=None, help="Defaults to class_to_idx.json next to the checkpoint")
    ap.add_argument("--arch", default="resnet50", choices=["resnet50", "efficientnet_b0"])
    ap.add_argument("--img_size", type=int, default=224)
    ap.add_argument("--image", default=None, help="Path to one image")
    ap.add_argument("--folder", default=None, help="Folder of images (subfolders included)")
    ap.add_argument("--threshold", type=float, default=0.70, help="Below this confidence -> expert review")
    ap.add_argument("--csv", default=None, help="Optional path to save results as CSV")
    ap.add_argument("--use_folder_labels", action="store_true",
                    help="Treat each image's parent folder name as its true class and report accuracy")
    args = ap.parse_args()

    if not args.image and not args.folder:
        raise SystemExit("Give --image or --folder")

    ckpt = Path(args.checkpoint)
    class_map_path = Path(args.class_map) if args.class_map else ckpt.parent / "class_to_idx.json"
    with open(class_map_path) as f:
        class_to_idx = json.load(f)
    idx_to_class = {v: k for k, v in class_to_idx.items()}
    num_classes = len(idx_to_class)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = build_model(args.arch, num_classes)
    state = torch.load(ckpt, map_location=device)
    if state["fc.weight" if args.arch == "resnet50" else "classifier.1.weight"].shape[0] != num_classes:
        raise SystemExit("Class map size does not match the checkpoint. Use the class_to_idx.json saved with it.")
    model.load_state_dict(state)
    model.to(device).eval()

    tf = transforms.Compose([
        transforms.Resize((args.img_size, args.img_size)),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

    if args.image:
        paths = [Path(args.image)]
    else:
        paths = sorted(p for p in Path(args.folder).rglob("*") if p.suffix.lower() in IMG_EXTS)
    if not paths:
        raise SystemExit("No images found.")

    rows, correct, labeled, flagged = [], 0, 0, 0
    for p in paths:
        try:
            img = Image.open(p).convert("RGB")
        except Exception as e:
            print(f"SKIP {p}: cannot read image ({e})")
            continue
        with torch.no_grad():
            probs = torch.softmax(model(tf(img).unsqueeze(0).to(device)), dim=1)[0]
        top = torch.topk(probs, k=min(3, num_classes))
        top3 = [(idx_to_class[i.item()], v.item()) for v, i in zip(top.values, top.indices)]
        conf = top3[0][1]
        margin = conf - top3[1][1] if len(top3) > 1 else conf
        needs_expert = conf < args.threshold
        flagged += int(needs_expert)

        verdict = "EXPERT" if needs_expert else "OK"
        truth = ""
        if args.use_folder_labels:
            truth = p.parent.name
            labeled += 1
            hit = truth == top3[0][0]
            correct += int(hit)
            verdict += " | " + ("correct" if hit else f"WRONG (true: {truth})")
        print(f"{p.name:35s} {top3[0][0]:35s} {conf:6.1%}  margin={margin:5.1%}  [{verdict}]")
        print("      top3: " + ", ".join(f"{n} {s:.1%}" for n, s in top3))
        rows.append({"image": str(p), "true": truth, "top1": top3[0][0], "confidence": round(conf, 4),
                     "margin": round(margin, 4), "top2": top3[1][0] if len(top3) > 1 else "",
                     "top3": top3[2][0] if len(top3) > 2 else "", "needs_expert": needs_expert})

    print(f"\nImages tested: {len(rows)} | below {args.threshold:.0%} confidence: {flagged}")
    if labeled:
        print(f"Accuracy using folder names as labels: {correct}/{labeled} = {correct/labeled:.1%}")
    if args.csv and rows:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"Saved: {args.csv}")


if __name__ == "__main__":
    main()
