from ultralytics import YOLO
from pathlib import Path
import cv2


def load_labels(label_file: Path, img_width: int, img_height: int):
    """Load YOLO-format labels and convert to pixel coords"""
    boxes = []
    if not label_file.exists():
        return boxes

    with open(label_file, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 5:
                continue  # skip bad lines
            cls, x, y, w, h = map(float, parts[:5])  # only take first 5 values

            # Convert YOLO format (center x,y, w,h normalized) → pixel coords
            x1 = int((x - w / 2) * img_width)
            y1 = int((y - h / 2) * img_height)
            x2 = int((x + w / 2) * img_width)
            y2 = int((y + h / 2) * img_height)
            boxes.append((int(cls), x1, y1, x2, y2))
    return boxes


def evaluate_and_visualize(model_path: Path, test_images: Path, test_labels: Path, out_dir: Path, conf: float = 0.25):
    model = YOLO(str(model_path))
    out_dir.mkdir(parents=True, exist_ok=True)

    image_files = list(test_images.glob("*.jpg")) + list(test_images.glob("*.png"))

    for img_path in image_files:
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        h, w = img.shape[:2]

        # --- Predictions (green) ---
        results = model.predict(str(img_path), conf=conf, verbose=False)
        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls.item())
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)  # green box
                cv2.putText(img, f"Pred {cls_id}", (x1, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # --- Human Labels (red) ---
        label_file = test_labels / (img_path.stem + ".txt")
        gt_boxes = load_labels(label_file, w, h)
        for cls_id, x1, y1, x2, y2 in gt_boxes:
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 2)  # red box
            cv2.putText(img, f"GT {cls_id}", (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        # Save image with overlays
        out_path = out_dir / f"{img_path.stem}_vis.jpg"
        cv2.imwrite(str(out_path), img)


def main():
    base = Path(__file__).parent
    models_dir = base / "models"
    test_images = base / "test" / "images"
    test_labels = base / "test" / "labels"
    vis_dir = base / "vis_results"

    model_files = sorted(models_dir.glob("*.pt"))
    if not model_files:
        print("No models found.")
        return

    for model_path in model_files:
        model_out = vis_dir / model_path.stem  # output folder for this model

        # Skip if results already exist
        if model_out.exists():
            print(f"Skipping {model_path.name}, results already exist in {model_out}")
            continue

        print(f"Evaluating {model_path.name}")
        evaluate_and_visualize(model_path, test_images, test_labels, model_out)

if __name__ == "__main__":
    main()
