from ultralytics import YOLO
from PIL import Image
from datetime import datetime as dt
from pathlib import Path


# model = YOLO("yolo11n-300epoch.pt")
#results = model.train(data="data.yaml", epochs=300)
#results = model.val()

#model.save("yolo11n-300epoch.pt")
# # # Export the trained model with a custom name
# # model.export(format="torchscript", name="bone_fracture_detector_v4")

# images_dir = Path("test/images")  # change if your test dir differs
# valid_exts = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
# conf_thresh = 0.25  # adjust as needed

# first_found = None
# for img_path in sorted(images_dir.rglob("*")):
#     if img_path.suffix.lower() not in valid_exts:
#         continue

#     results = model(str(img_path), conf=conf_thresh)
#     r = results[0]
#     if len(r.boxes) > 0:
#         print(f"Detection found in: {img_path}")
#         # Save a visualization of the first detection
#         im_bgr = r.plot()
#         Image.fromarray(im_bgr[..., ::-1]).save("first_detection.jpg")
#         first_found = img_path
#         break

# if first_found is None:
#     print("No detections found in the test/images directory")



# for i, r in enumerate(results):
#     # Plot results image
#     im_bgr = r.plot()  # BGR-order numpy array
#     im_rgb = Image.fromarray(im_bgr[..., ::-1])  # RGB-order PIL image


#     r.show()

#     # Save results to disk
#     r.save(filename=f"results{i}.jpg")

def train(model: YOLO, epoch:int, base : Path,  out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    dataPath = base/'data.yaml'
    _ = model.train(data= dataPath, epochs= epoch, patience = int(epoch/2) , resume = True)
    model.save(str(out_dir / f"yolo11n-{dt.now().strftime('(%Y-%m-%d)-(%H:%M:%S)')}.pt"))


def get_latest_model(model_dir: Path) -> Path | None:
    model_files = list(model_dir.glob("*.pt"))
    if not model_files:
        return None

    return max(model_files, key=lambda f: f.stat().st_mtime)


def main():
    base = Path(__file__).parent
    models_dir = base / "models"

    latest_model_path = get_latest_model(models_dir)
    if latest_model_path is None:
        print(f"No model files found in: {models_dir}")
        exit(1)

    print(f"Loading latest model: {latest_model_path.name}")
    initial_model = YOLO(str(latest_model_path))
    epoch = 100
    train(initial_model, epoch, base, models_dir)




if __name__ == "__main__":
    main()