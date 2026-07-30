import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import load_dotenv
import os
from time import sleep

# Load environment variables from .env file
load_dotenv()

# Function to open and display images
def open_images(prompt):
    folder_path = "Data"  # macOS uses forward slashes
    prompt = prompt.replace(" ", "_")  # Use underscores for filenames

    # Generate the filenames for the images
    files = [f"{prompt}{i}.jpg" for i in range(1, 5)]
    for jpg_file in files:
        image_path = os.path.join(folder_path, jpg_file)
        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()  # This will use macOS's default image viewer
            sleep(1)
        except IOError:
            print(f"Unable to open {image_path}")

# API details - using os.getenv() to retrieve the API key
API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": f"Bearer {os.getenv('HuggingFaceAPIKey')}"}

async def query(payload):
    try:
        response = await asyncio.to_thread(requests.post, API_URL, headers=headers, json=payload)
        if response.status_code != 200:
            print(f"API Error: {response.status_code}, {response.text}")
            return None
        return response.content
    except Exception as e:
        print(f"Query Error: {str(e)}")
        return None

async def generate_images(prompt: str):
    tasks = []
    prompt_clean = prompt.replace(" ", "_")
    
    # Create directory if it doesn't exist
    os.makedirs("Data", exist_ok=True)

    for i in range(4):
        payload = {
            "inputs": f"{prompt}, quality=4K, sharpness maximum, Ultra High details, high resolution, seed {randint(0, 1000000)}",
        }
        tasks.append(asyncio.create_task(query(payload)))

    image_bytes_list = await asyncio.gather(*tasks)

    for i, image_bytes in enumerate(image_bytes_list):
        if image_bytes:
            filename = os.path.join("Data", f"{prompt_clean}{i+1}.jpg")
            with open(filename, "wb") as f:
                f.write(image_bytes)
        else:
            print(f"Failed to generate image {i+1}")

def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# Main loop with macOS-compatible paths
while True:
    try:
        data_file = os.path.join("Frontend", "Files", "ImageGeneration.data")
        
        # Check if the data file exists
        if not os.path.exists(data_file):
            print("Data file not found, retrying...")
            sleep(1)
            continue

        with open(data_file, "r") as f:
            data = f.read()

        if "," in data:
            prompt, status = data.split(",", 1)
            
            if status.strip() == "True":
                print("Generating Images ...")
                GenerateImages(prompt.strip())
                
                # Write back to the data file
                with open(data_file, "w") as f:
                    f.write("False,False")
                break
        else:
            print("Invalid data format in file, retrying...")
            sleep(1)
    except FileNotFoundError:
        print("Data file not found, retrying...")
        sleep(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sleep(1)
