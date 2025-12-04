import requests
import os
import hashlib
from urllib.parse import urlparse
import time

# Define the directory where images will be stored
IMAGE_DIR = "Fetched_Images"
# File to store hashes of previously downloaded files to prevent duplicates
HASH_LOG_FILE = os.path.join(IMAGE_DIR, "download_history.log")

def create_directory(directory: str):
    """Creates the necessary directory if it doesn't exist."""
    try:
        os.makedirs(directory, exist_ok=True)
        print(f"Directory '{directory}' ensured.")
    except Exception as e:
        print(f"✗ Error creating directory: {e}")
        # Re-raise to stop execution if file saving is impossible
        raise

def get_filename_from_url(url: str) -> str:
    """Extracts a safe filename from the URL path or generates one."""
    parsed_url = urlparse(url)
    
    # Get the basename (e.g., 'image.jpg')
    filename = os.path.basename(parsed_url.path)
    
    # Clean the filename: remove query parameters, limit length, ensure extension
    if '?' in filename:
        filename = filename.split('?')[0]

    # If the extracted path is empty or lacks an extension, generate a unique name
    if not filename or '.' not in filename:
        timestamp = int(time.time())
        extension = '.jpg' # Assume JPG as a fallback standard
        filename = f"downloaded_image_{timestamp}{extension}"
    
    return filename

def calculate_hash(content: bytes) -> str:
    """Calculates the SHA256 hash of the image content."""
    return hashlib.sha256(content).hexdigest()

def is_duplicate(file_hash: str) -> bool:
    """Checks if the given hash exists in the download history log."""
    if not os.path.exists(HASH_LOG_FILE):
        return False
    
    with open(HASH_LOG_FILE, 'r') as f:
        # Check if the hash is in any line of the log file
        return file_hash in f.read()

def log_hash(file_hash: str):
    """Adds a new file hash to the download history log."""
    # Ensure the directory exists before trying to write the log file
    create_directory(IMAGE_DIR)
    
    with open(HASH_LOG_FILE, 'a') as f:
        f.write(file_hash + '\n')
        
def fetch_and_save_image(url: str):
    """
    Fetches an image from a single URL, handles errors, checks for duplicates,
    and saves it to the IMAGE_DIR.
    """
    print(f"\nProcessing URL: {url}")
    
    # Implement Respect: Handle errors gracefully
    try:
        # Fetch the image with a timeout (precaution against hanging)
        response = requests.get(url, timeout=15)
        response.raise_for_status()  # Raise exception for bad status codes

        # Check content type precaution (Important: see Challenge Q4)
        content_type = response.headers.get('Content-Type', '').lower()
        if not content_type.startswith('image/'):
            print(f"✗ Skipping download: URL content type is not an image ({content_type})")
            return

        # Calculate hash for duplicate prevention
        image_hash = calculate_hash(response.content)

        # Implement Duplicate Prevention (Challenge Q3)
        if is_duplicate(image_hash):
            print("✓ Skipped: This image is a duplicate of a previously downloaded file.")
            return

        # Implement Sharing & Practicality: Save the image
        filename = get_filename_from_url(url)
        filepath = os.path.join(IMAGE_DIR, filename)
        
        # Save the image in binary write mode ('wb')
        with open(filepath, 'wb') as f:
            f.write(response.content)
            
        # Log the new hash
        log_hash(image_hash)
            
        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")
        print("\nConnection strengthened. Community enriched.")
        
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP Error ({e.response.status_code}): Could not fetch image. URL might be invalid or resource gone.")
    except requests.exceptions.ConnectionError:
        print("✗ Connection Error: Failed to connect to the server. Check your network or the URL.")
    except requests.exceptions.Timeout:
        print("✗ Timeout Error: The request took too long to respond.")
    except requests.exceptions.RequestException as e:
        # Catch all other requests-related errors
        print(f"✗ An unexpected request error occurred: {e}")
    except Exception as e:
        # Catch non-requests related errors (e.g., file system errors)
        print(f"✗ A general error occurred during processing: {e}")


def main_single_url():
    """Main function for the initial assignment."""
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Create the directory before prompting
    try:
        create_directory(IMAGE_DIR)
    except Exception:
        print("Cannot continue without a valid download location.")
        return
        
    # Get URL from user
    url = input("Please enter the image URL: ")
    fetch_and_save_image(url)

# --- Modification for Challenge Question 1: Handling Multiple URLs ---
def main_multiple_urls():
    """Main function modified to handle multiple URLs."""
    print("Welcome to the Ubuntu Image Fetcher (Multi-URL Mode)")
    print("A tool for mindfully collecting images from the web\n")
    
    # Create the directory first
    try:
        create_directory(IMAGE_DIR)
    except Exception:
        print("Cannot continue without a valid download location.")
        return
        
    print("Enter image URLs, one per line. Type 'done' or press Enter on an empty line to finish.")
    
    urls = []
    while True:
        url_input = input(f"URL #{len(urls) + 1} (or 'done'): ").strip()
        if url_input.lower() == 'done' or url_input == "":
            break
        urls.append(url_input)

    if not urls:
        print("\nNo URLs provided. Exiting.")
        return

    print(f"\n--- Starting Fetch Process for {len(urls)} URL(s) ---")
    
    for url in urls:
        fetch_and_save_image(url)

    print("\nAll processing complete. The community thanks you for mindful sharing.")


if __name__ == "__main__":
    # You can switch between main_single_url and main_multiple_urls here
    main_single_url()
    # To run the challenge version, uncomment the line below:
    # main_multiple_urls()https://www.gettyimages.com/detail/photo/couple-having-a-lunch-break-outdoors-royalty-free-image/2225746102