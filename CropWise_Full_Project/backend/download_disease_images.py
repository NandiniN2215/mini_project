
from huggingface_hub import snapshot_download

snapshot_download(
    repo_id="DigiGreen/Crop_Disease_Images",
    repo_type="dataset",
    local_dir="ml/disease/dataset/image_dataset",
    allow_patterns=["images/**"]
)

print("Image download completed!")
