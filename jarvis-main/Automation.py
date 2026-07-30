from webbrowser import open as webopen

from pywhatkit import search, playonyt
from dotenv import load_dotenv
from bs4 import BeautifulSoup  # for scraping content
from rich import print as rprint  # for styled console output
from groq import Groq

import subprocess  # for running commands
import requests  # for making HTTP requests
import pyautogui  # for automating GUI interactions
import asyncio  # for asynchronous programming
import os

# Load environment variables from .env
load_dotenv(".env")
GROQ_API_KEY = os.getenv("GroqAPIKey")

# Define a user-agent string for macOS
useragent = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
             "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36")

classes = [
    "te-Bata-text te-text-small tw-ta",
    "webanswer's-webanswers table weanswers-table", "D(n)--i D(f) ai", "ae",
    "serp-result__snippet",
    "Morilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36"
]

client = Groq(api_key=GROQ_API_KEY)  # Initialize Groq client

professional_responses = [
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can help you with.",
    "I'm at your service for any additional questions or support you may need—don't hesitate to ask.",
]

messages = []

SystemChatbot_ouins = {
    "role": "system",
    "content": "Hello, I am os.emvicon Username 11, You're a content writer. You have to write content like letters, codes, applications, essays, notes, songs, poems etc."
}

# Function to perform a Google search (placeholder)
def googleSearch(T):
    return True  # placeholder

def writeContent(Topic):
    def openNotepad(file_path):
        # On macOS, open the file with TextEdit
        subprocess.Popen(["open", "-a", "TextEdit", file_path])

    def contentWriterAI(prompt):
        messages.append({"role": "user", "content": prompt})
        # Generate a streamed response from the Groq AI client
        completion = client.chat.completions.create(
            model="mixtral-8x7b-32768",  # Specify the AI model.
            messages=[SystemChatbot_ouins] + messages,  # System instructions and chat history.
            max_tokens=2048,  # Maximum tokens
            temperature=0.7,  # Response randomness
            top_p=1,  # Nucleus sampling parameter
            stream=True,  # Enable streaming response
            stop=None  # Let the model decide stopping conditions.
        )

        Answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content
        Answer = Answer.replace("</s>", "")
        messages.append({"role": "assistant", "content": Answer})
        return Answer

    ContentByAI = contentWriterAI(Topic)
    Topic = Topic.replace("Content", "")  # Remove unwanted substring if present.
    # Save the generated content to a text file using macOS-compatible paths.
    file_path = os.path.join("Data", f"{Topic.lower().replace(' ', '')}.txt")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(ContentByAI)
    openNotepad(file_path)
    return True

# Function to search for a topic on YouTube.
def YouTubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
    webopen(Url4Search)
    return True

# Function to play a video on YouTube.
def PlayYoutube(query):
    playonyt(query)
    return True

def OpenApp(app, sess=requests.Session()):
    try:
        # Use subprocess to open the application on macOS
        subprocess.run(["open", "-a", app], check=True)
        return True
    except Exception as e:
        # If opening fails, attempt to perform a Google search and open the first link.
        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html.parser')
            links = soup.find_all('a', {'jsname': 'UWckNb'})
            return [link.get('href') for link in links]

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent": useragent}
            response = sess.get(url, headers=headers)
            if response.status_code == 200:
                return response.text
            else:
                print("Failed to retrieve search results.")
                return None

        html = search_google(app)
        if html:
            links = extract_links(html)
            if links:
                link = links[0]
                webopen(link)
                return True

def CloseApp(app):
    if "chrome" in app.lower():
        pass  # Skip closing Chrome
    else:
        try:
            # Use AppleScript to quit the application gracefully
            subprocess.run(["osascript", "-e", f'tell application "{app}" to quit'], check=True)
            return True
        except Exception as e:
            return False

# Function to execute system-level commands using macOS commands.
def System(command):
    # Use AppleScript via osascript to control system volume on macOS.
    def mute():
        subprocess.run(["osascript", "-e", "set volume output muted true"])

    def unmute():
        subprocess.run(["osascript", "-e", "set volume output muted false"])

    def volume_up():
        # Increase volume to a higher fixed level (adjust as needed)
        subprocess.run(["osascript", "-e", "set volume output volume 75"])

    def volume_down():
        # Decrease volume to a lower fixed level (adjust as needed)
        subprocess.run(["osascript", "-e", "set volume output volume 25"])

    if command.strip() == "mute":
        mute()
    elif command.strip() == "unmute":
        unmute()
    elif command.strip() == "volume up":
        volume_up()
    elif command.strip() == "volume down":
        volume_down()

    return True

async def TranslateAndExecute(commands: list[str]):
    funcs = []

    for command in commands:
        if command.startswith("open"):
            # Ignore commands like "open it" or "open file"
            if "open it" in command or "open file" in command:
                pass
            else:
                fun = asyncio.to_thread(OpenApp, command.removeprefix("open").strip())
                funcs.append(fun)
        elif command.startswith("general"):
            pass
        elif command.startswith("realtime "):
            pass
        elif command.startswith("close"):
            fun = asyncio.to_thread(CloseApp, command.removeprefix("close").strip())
            funcs.append(fun)
        elif command.startswith("play"):
            fun = asyncio.to_thread(PlayYoutube, command.removeprefix("play").strip())
            funcs.append(fun)
        elif command.startswith("content"):
            fun = asyncio.to_thread(writeContent, command.removeprefix("content").strip())
            funcs.append(fun)
        elif command.startswith("google search"):
            fun = asyncio.to_thread(googleSearch, command.removeprefix("google search").strip())
            funcs.append(fun)
        elif command.startswith("youtube search"):
            fun = asyncio.to_thread(YouTubeSearch, command.removeprefix("youtube search").strip())
            funcs.append(fun)
        elif command.startswith("system"):
            fun = asyncio.to_thread(System, command.removeprefix("system").strip())
            funcs.append(fun)
        else:
            print(f"No Function Found for command: {command}")

    results = await asyncio.gather(*funcs)
    for result in results:
        if isinstance(result, str):
            yield result
        else:
            yield result

async def Automation(commands: list[str]):
    async for result in TranslateAndExecute(commands):
        pass
    return True

# Example usage:
# if __name__ == "__main__":
#     # For testing, you might run:
#     test_commands = [
#         "open Calculator",          # Adjust the app name as needed on macOS.
#         "play Never Gonna Give You Up",
#         "youtube search cute kittens",
#         "content Generate a short poem about spring",
#         "system volume up"
#     ]
#     asyncio.run(Automation(test_commands))
