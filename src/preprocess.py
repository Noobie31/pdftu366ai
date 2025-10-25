from torchvision import transforms
from PIL import Image
import torch

def preprocess_image(pil_img):
    """
    Resizes to 336×336, converts to tensor, and normalizes using ImageNet stats.
    Returns both tensor and resized PIL image.
    """
    transform = transforms.Compose([
        transforms.Resize((336, 336)),
        transforms.Grayscale(num_output_channels=3),  # for uniform channels
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    tensor = transform(pil_img)
    return tensor, pil_img.resize((336, 336), Image.LANCZOS)
