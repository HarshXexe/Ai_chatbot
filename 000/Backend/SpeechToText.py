from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values
import os
import mtranslate as mt

# Load environment variables
env_vars = dotenv_values(".env")
InputLanguage = env_vars.get("InputLanguage", "en")

HtmlCode = '''
<!DOCTYPE html>
<html>
<body>
<button onclick="start()">🎤 Start</button>
<button onclick="stop()">⛔ Stop</button>
<p id="output"></p>
<script>
let recognition;
let output = document.getElementById("output");

function start(){
    recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.lang = "%LANG%";
    recognition.continuous = true;

    recognition.onresult = (event)=>{
        const text = event.results[event.results.length-1][0].transcript;
        output.textContent = text;
    };
    recognition.start();
}

function stop(){
    recognition.stop();
}
</script>
</body>
</html>
'''.replace("%LANG%", InputLanguage)

# Save HTML File
os.makedirs("Data", exist_ok=True)
with open("Data/Voice.html", "w", encoding="utf-8") as f:
    f.write(HtmlCode)

file_path = "file:///" + os.path.abspath("Data/Voice.html")

chrome_options = Options()
chrome_options.add_argument("--use-fake-ui-for-media-stream")
chrome_options.add_argument("--allow-file-access-from-files")

# ❌ Remove headless mode (mandatory for voice recognition)
# chrome_options.add_argument("--headless=new")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)


def QueryModifier(Query):
    Query = Query.strip().lower()
    if not Query.endswith(("?", ".", "!")):
        if Query.split()[0] in ["what", "why", "how", "who", "when", "where"]:
            Query += "?"
        else:
            Query += "."
    return Query.capitalize()


def SpeechRecognition():
    driver.get(file_path)
    driver.find_element(By.TAG_NAME, "button").click()

    while True:
        text = driver.find_element(By.ID, "output").text
        if text.strip():
            driver.find_elements(By.TAG_NAME, "button")[1].click()

            if InputLanguage.startswith("en"):
                return QueryModifier(text)
            else:
                return QueryModifier(mt.translate(text, "en"))


if __name__ == "__main__":
    while True:
        print(SpeechRecognition())
