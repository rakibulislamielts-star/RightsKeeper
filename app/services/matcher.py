from PIL import Image
import imagehash
import requests
import io

def compare_images(url1: str, url2: str) -> bool:
    """
    Downloads two images and compares them using Average Hash.
    Returns True if the hash difference (Hamming distance) is <= 5.
    
    Args:
        url1: URL of the first image.
        url2: URL of the second image.
        
    Returns:
        bool: True if images match visually, False otherwise.
    """
    try:
        # Download images into memory
        img1 = _download_image(url1)
        img2 = _download_image(url2)
        
        if not img1 or not img2:
            return False
            
        # Calculate hashes
        hash1 = imagehash.average_hash(img1)
        hash2 = imagehash.average_hash(img2)
        
        # Calculate difference
        diff = hash1 - hash2
        
        # Match if difference is small (<= 5 is a common threshold for variations)
        return diff <= 5
        
    except Exception as e:
        print(f"Error comparing images: {e}")
        return False

def _download_image(url: str) -> Image.Image:
    """Helper to download an image and open it with Pillow."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return Image.open(io.BytesIO(response.content))
    except (requests.RequestException, IOError):
        return None
