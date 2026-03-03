import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep

# -------------------- CONFIG --------------------

API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
HUGGINGFACE_TOKEN = get_key(".env", "HuggingFaceAPIKey")

headers = {
    "Authorization": f"Bearer {HUGGINGFACE_TOKEN}",
    "Accept": "image/jpeg"
}

# Ensure data folder exists
os.makedirs("Data", exist_ok=True)

# -------------------- FUNCTIONS --------------------

async def query(prompt):
    """Send prompt to HuggingFace & return raw image bytes."""
    try:
        response = await asyncio.to_thread(
            requests.post, API_URL, headers=headers, json={"inputs": prompt}
        )
        response.raise_for_status()
        return response.content  # RAW JPEG BYTES
    except Exception as e:
        print(f"API Error: {e}")
        return None


async def generate_images(prompt: str, count=4):
    """Generate multiple images in parallel."""

    print("Generating Images...")

    # Create async tasks
    tasks = [
        query(f"{prompt}, 4K, ultra realistic, seed={randint(1,9999999)}")
        for _ in range(count)
    ]

    results = await asyncio.gather(*tasks)

    saved_files = []

    for index, img_bytes in enumerate(results, start=1):
        if not img_bytes:
            print(f"❌ Image {index} failed.")
            continue

        filename = f"Data/{prompt.replace(' ', '_')}{index}.jpg"

        try:
            with open(filename, "wb") as f:
                f.write(img_bytes)

            # Verify file is real image
            Image.open(filename).verify()

            saved_files.append(filename)
            print(f"✔ Saved: {filename}")

        except Exception as e:
            print(f"Error saving image {index}: {e}")

    return saved_files


def open_images(prompt):
    """Display saved images."""
    for i in range(1, 5):
        file = f"Data/{prompt.replace(' ', '_')}{i}.jpg"

        if os.path.exists(file):
            try:
                img = Image.open(file)
                print(f"Opening: {file}")
                img.show()
                sleep(1)
            except Exception:
                print(f"⚠ Unable to open corrupted file: {file}")
        else:
            print(f"⚠ File missing: {file}")


def GenerateImages(prompt):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# -------------------- AUTOMATION LOOP --------------------

while True:
    try:
        with open("Frontend/Files/ImageGeneration.data", "r") as f:
            data = f.read().strip()

        prompt, status = data.split(",")
        status = status.strip().lower()

        if status == "true":
            GenerateImages(prompt)

            with open("Frontend/Files/ImageGeneration.data", "w") as f:
                f.write("False, False")

            break

        sleep(1)

    except Exception:
        pass
