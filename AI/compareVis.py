from pathlib import Path
import cv2
import numpy as np


def compare_visualizations(vis_dir: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)

    # Collect all models and their visualization files
    model_dirs = [d for d in vis_dir.iterdir() if d.is_dir()]
    if not model_dirs:
        print("No model results found.")
        return

    # Gather all unique image stems across models
    img_groups = {}
    for model_dir in model_dirs:
        for img_path in model_dir.glob("*.jpg"):
            img_groups.setdefault(img_path.name, []).append((model_dir.name, img_path))

    # For each image, combine results from all models
    for img_name, model_imgs in img_groups.items():
        loaded_imgs = []
        labels = []
        for model_name, img_path in sorted(model_imgs):
            img = cv2.imread(str(img_path))
            if img is None:
                continue
            loaded_imgs.append(img)
            labels.append(model_name)

        if not loaded_imgs:
            continue

        # Resize all to same height
        heights = [im.shape[0] for im in loaded_imgs]
        min_h = min(heights)
        resized = [cv2.resize(im, (int(im.shape[1] * min_h / im.shape[0]), min_h)) for im in loaded_imgs]

        # Add model labels above each image
        labeled_imgs = []
        for im, label in zip(resized, labels):
            canvas = np.ones((40 + im.shape[0], im.shape[1], 3), dtype=np.uint8) * 255
            canvas[40:, :, :] = im
            cv2.putText(canvas, label, (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
            labeled_imgs.append(canvas)

        # Concatenate horizontally
        combined = cv2.hconcat(labeled_imgs)

        out_path = out_dir / img_name
        cv2.imwrite(str(out_path), combined)
        print(f"Saved {out_path}")


def main():
    base = Path(__file__).parent
    vis_dir = base / "vis_results"
    out_dir = base / "vis_compare"

    compare_visualizations(vis_dir, out_dir)


if __name__ == "__main__":
    main()
