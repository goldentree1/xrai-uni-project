from ultralytics import YOLO
from PIL import Image
from datetime import datetime as dt
from pathlib import Path
import argparse


def train(model: YOLO, epoch:int, batchSize: int, base : Path,  out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    dataPath = base/'data.yaml'
    _ = model.train(data= dataPath, epochs= epoch, patience = int(epoch/2) , batch= batchSize)
    model.save(str(out_dir / f"yolo11n-{dt.now().strftime('(%Y-%m-%d)-(%H:%M:%S)')}.pt"))


def get_latest_model(model_dir: Path) -> Path | None:
    model_files = list(model_dir.glob("*.pt"))
    if not model_files:
        return None

    return max(model_files, key=lambda f: f.stat().st_mtime)


def main():
    #Arguments passed when starting
    parser = argparse.ArgumentParser(description=" Training a YOLO model pass --epoch")
    parser.add_argument("--epoch", type=int, default=50)
    parser.add_argument("--batch", type=float, default=16)
    args = parser.parse_args()

    #Path and file management
    base = Path(__file__).parent
    models_dir = base / "models"

    #loads the newest model based on file metadata
    latest_model_path = get_latest_model(models_dir)
    if latest_model_path is None:
        print(f"No model files found in: {models_dir}")
        exit(1)

    print(f"Loading latest model: {latest_model_path.name}")

    #Loads model
    initial_model = YOLO(str(latest_model_path))

    #Begins training
    try:
        train(initial_model, args.epoch,args.batch, base, models_dir)
    except Exception as e:
        print(F"Error during training: {e}")
        exit(1)




if __name__ == "__main__":
    main()