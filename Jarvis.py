import streamlit as st
from groq import Groq
import os
import webbrowser
import shlex
import subprocess
from duckduckgo_search import DDGS
from dotenv import load_dotenv
import datetime  
import pandas as pd     
import requests         
import base64           
import PyPDF2           
from bs4 import BeautifulSoup 

# ==========================================
# 1. SETUP & UI INITIALIZATION
# ==========================================
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Missing GROQ_API_KEY environment variable. Please check your .env file.")
    st.stop()

client = Groq(api_key=api_key)

st.title("Jarvis")

# Hide Avatars with clean Streamlit custom CSS inject
st.markdown("""
    <style>
        div[data-testid="stChatMessageAvatar"] { display: none; }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. STATE & MEMORY MANAGEMENT
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render persistent historical context logs
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ==========================================
# 3. INTERACTIVE CORE PROCESSING LOOP
# ==========================================
user_input = st.chat_input("Command me, sir.")

if user_input:
    # Display and cache human payload
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    command = user_input.lower().strip()
    response = ""

    # Custom browser headers to prevent getting blocked by anti-scraping firewalls
    browser_headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}

    # ------------------------------------------
    # 🚀 DEVELOPER UTILITIES (Code, PDF, Web Parsing)
    # ------------------------------------------
    if command.startswith("review code"):
        file_path = os.path.expanduser(command.replace("review code", "").strip().strip("'\""))
        with st.spinner(f"Reviewing file: {os.path.basename(file_path)}..."):
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    code_content = file.read()
                prompt = f"Review this Python code. Point out any bugs, explain what it does, and suggest 1 or 2 improvements:\n\n{code_content}"
                chat = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model="llama-3.3-70b-versatile"
                )
                response = chat.choices[0].message.content
            except Exception as e:
                response = f"Could not open or parse the system file safely. Error details: {e}"

    elif command.startswith("read pdf"):
        file_path = os.path.expanduser(command.replace("read pdf", "").strip().strip("'\""))
        with st.spinner("Analyzing document structure..."):
            try:
                pdf_text = ""
                with open(file_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    # Limit parsing scope safely to avoid hitting LLM token ceilings
                    max_pages = min(3, len(reader.pages))
                    for page in range(max_pages):
                        extracted = reader.pages[page].extract_text()
                        if extracted:
                            pdf_text += extracted + "\n"
                
                if not pdf_text.strip():
                    response = "The target document appears to contain no processable or extractable text layers."
                else:
                    prompt = f"Summarize the core concepts of this document:\n\n{pdf_text}"
                    chat = client.chat.completions.create(
                        messages=[{"role": "user", "content": prompt}],
                        model="llama-3.3-70b-versatile"
                    )
                    response = chat.choices[0].message.content
            except Exception as e:
                response = f"Failed to securely execute PDF pipeline operation. Details: {e}"

    elif command.startswith("read website"):
        url = command.replace("read website", "").strip()
        if not url.startswith("http"): 
            url = "https://" + url 
        with st.spinner("Scraping remote DOM elements..."):
            try:
                # 🚀 DEEP CONFIGURATION: Advanced headers to blend in as a human browser
                stealth_headers = {
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Referer": "https://www.google.com/",
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
                }
                
                # Request the page using our stealth header bundle and a 7-second safety limit
                html = requests.get(url, headers=stealth_headers, timeout=7)
                html.raise_for_status()
                
                # Check if Amazon served an empty bot block page
                if "automated access" in html.text.lower() or "captcha" in html.text.lower():
                    response = "I reached the site, but Amazon's advanced automated defense wall challenged my connection. To fully parse this data, we would need to route through a rotating residential proxy pool."
                else:
                    soup = BeautifulSoup(html.text, 'html.parser')
                    page_text = soup.get_text(separator=' ', strip=True)[:5000] 
                    
                    if not page_text.strip():
                        response = "The target webpage elements downloaded successfully, but zero text layers could be safely extracted."
                    else:
                        prompt = f"Summarize the main points of this webpage content:\n\n{page_text}"
                        chat = client.chat.completions.create(
                            messages=[{"role": "user", "content": prompt}],
                            model="llama-3.3-70b-versatile"
                        )
                        response = chat.choices[0].message.content
                        
            except requests.exceptions.Timeout:
                response = "The target server failed to drop a response packet inside the 7-second window."
            except Exception as e:
                response = f"Target network scraping pipeline failure: {e}"
    # ------------------------------------------
    # 🤖 AI SUBSYSTEM INTERFACES (Vision, Gen AI, Data)
    # ------------------------------------------
    elif command.startswith("draw "):
        prompt = command.replace("draw ", "").strip()
        with st.spinner(f"Compiling visual asset generation for '{prompt}'..."):
            try:
                encoded_prompt = requests.utils.quote(prompt)
                image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}"
                img_data = requests.get(image_url, timeout=15).content
                
                clean_filename = "".join([c for c in prompt[:10] if c.isalnum() or c in (' ', '_')]).rstrip()
                save_path = os.path.expanduser(f"~/Desktop/{clean_filename.replace(' ', '_')}_art.jpg")
                
                with open(save_path, 'wb') as handler:
                    handler.write(img_data)
                response = f"Successfully generated asset matrix and exported to desktop: `{os.path.basename(save_path)}`."
            except Exception as e:
                response = f"Media delivery framework returned a rendering error: {e}"

    elif command.startswith("analyze data"):
        file_path = os.path.expanduser(command.replace("analyze data", "").strip().strip("'\""))
        with st.spinner("Ingesting dataset metrics..."):
            try:
                df = pd.read_csv(file_path)
                summary = f"Rows: {len(df)}, Columns: {len(df.columns)}. Columns are: {', '.join(df.columns)}."
                chat = client.chat.completions.create(
                    messages=[{"role": "user", "content": f"I have a dataset. {summary}. Briefly tell me what kind of machine learning model I could build with this."}],
                    model="llama-3.3-70b-versatile"
                )
                response = f"Dataset loaded successfully.\n\n{chat.choices[0].message.content}"
            except Exception as e:
                response = f"Pandas IO layer could not bind to target structural schema. Error: {e}"

    elif "look at screen" in command:
        with st.spinner("Capturing display buffers..."):
            try:
                screenshot_path = os.path.expanduser("~/Desktop/vision_temp.png")
                # Invoke secure native system screencapture safely via subprocess
                subprocess.run(["screencapture", "-x", screenshot_path], check=True)
                
                with open(screenshot_path, "rb") as img_file:
                    base64_image = base64.b64encode(img_file.read()).decode('utf-8')
                    
                chat = client.chat.completions.create(
                    # 🔄 UPDATED: Set to Groq's current active Llama 4 Vision Model ID
                    model="meta-llama/llama-4-scout-17b-16e-instruct",
                    messages=[{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Describe exactly what is on this screen in 2 short sentences."},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                        ]
                    }]
                )
                response = chat.choices[0].message.content
                if os.path.exists(screenshot_path):
                    os.remove(screenshot_path)
            except Exception as e:
                response = f"System graphics acceleration layer tracing failed: {e}"
    # ------------------------------------------
    # 🌐 EXPLORATION LAYER (Browsing & Targeting)
    # ------------------------------------------
    elif command.startswith("open ") and " and search for " in command and "app" not in command:
        parts = command.replace("open ", "").split(" and search for ")
        website = parts[0].strip()
        search_item = parts[1].strip().replace('"', '')
        url_query = requests.utils.quote(search_item)
        
        if "amazon" in website:
            url = f"https://www.amazon.in/s?k={url_query}" 
        elif "youtube" in website:
            url = f"https://www.youtube.com/results?search_query={url_query}"
        else:
            url = f"https://www.google.com/search?q={url_query}"
            
        webbrowser.open(url)
        response = f"Searching {website.title()} for context: '{search_item}'."

    elif command.startswith("open ") and "app" not in command:
        website = command.replace("open ", "").strip()
        special_urls = {
            "gmail": "https://mail.google.com", 
            "youtube": "https://www.youtube.com",
            "github": "https://github.com",
            "chatgpt": "https://chat.openai.com"
        }
        url = special_urls.get(website, f"https://www.{website}.com")
        webbrowser.open(url)
        response = f"Routing active browser context to: {website.title()}."

    elif command.startswith("open app "):
        app_name = command.replace("open app ", "").strip()
        try:
            # Secure application execution mapping via explicit argument lists (no shell injection path)
            subprocess.run(["open", "-a", app_name], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            response = f"Launching background process ecosystem for: {app_name.title()}."
        except subprocess.CalledProcessError:
            response = f"System process supervisor could not find an application signature matching '{app_name}'."

    # ------------------------------------------
    # 💻 DARWIN OS CONTROLS & ENVIRONMENT ACCESS
    # ------------------------------------------
    elif command in ["stop talking", "quiet", "stop voice", "shut up"]:
        try:
            subprocess.run(["killall", "say"], check=True)
            response = "Voice output synthesizer terminated successfully."
        except subprocess.CalledProcessError:
            response = "No active voice synthesis pipelines found running."

    elif "dark mode" in command or "light mode" in command:
        try:
            apple_script = 'tell app "System Events" to tell appearance preferences to set dark mode to not dark mode'
            subprocess.run(["osascript", "-e", apple_script], check=True)
            response = "System UI theme configuration inversion complete."
        except subprocess.CalledProcessError as e:
            response = f"Unable to reach global UI accessibility engine: {e}"

    elif "clipboard" in command:
        with st.spinner("Extracting process clipboard buffers..."):
            try:
                # Safely intercept OS clipboard piping without spawning shell interpreters
                proc = subprocess.run(["pbpaste"], capture_output=True, text=True, check=True)
                clipboard_text = proc.stdout.strip()
                if clipboard_text:
                    prompt = f"Summarize this copied text briefly: {clipboard_text}"
                    chat = client.chat.completions.create(
                        messages=[{"role": "user", "content": prompt}],
                        model="llama-3.3-70b-versatile"
                    )
                    response = chat.choices[0].message.content
                else:
                    response = "Your clipboard ecosystem is currently empty."
            except Exception as e:
                response = f"Could not securely access IPC system clipboard registers: {e}"

    elif command.startswith("find file"):
        filename = command.replace("find file", "").strip()
        with st.spinner(f"Querying storage index for targets matching '{filename}'..."):
            try:
                # Safe native metadata indexing query limits paths safely
                proc = subprocess.run(["mdfind", "-name", filename], capture_output=True, text=True, check=True)
                paths = "\n".join(proc.stdout.splitlines()[:3])
                response = f"System index matching logs:\n\n{paths}" if paths else f"Zero entities recorded matching token '{filename}'."
            except Exception as e:
                response = f"Spotlight search index connection drop: {e}"

    elif command.startswith("run script"):
        script_name = command.replace("run script", "").strip().strip("'\"")
        if not script_name.endswith(".py"): 
            script_name += ".py"
        
        current_folder = os.getcwd()
        script_full_path = os.path.join(current_folder, script_name)
        
        if not os.path.exists(script_full_path):
            response = f"Execution halted. Target python module file not found: `{script_name}`"
        else:
            response = f"Spawning execution thread context for execution tracking of: `{script_name}`."
            try:
                # Pass clean string commands safely using structured arguments into the AppleScript engine
                terminal_script = f'tell app "Terminal" to do script "cd {shlex.quote(current_folder)} && python3 {shlex.quote(script_name)}"'
                subprocess.Popen(["osascript", "-e", terminal_script])
                subprocess.Popen(["say", f"Executing {script_name}"])
            except Exception as e:
                response = f"System automation manager rejected the execution call: {e}"

    elif command.startswith("weather"):
        location = command.replace("weather", "").strip() or "Surat"
        with st.spinner("Tracing microclimate atmospheric telemetry..."):
            try:
                # Pass directly via url encoding parameter instead of executing unsafe curl injection strings
                weather_url = f"https://wttr.in/{requests.utils.quote(location)}?format=%l:+%C,+%t"
                weather_data = requests.get(weather_url, timeout=5).text.strip()
                response = f"Atmospheric readout: {weather_data}." if weather_data else "Telemetry logs returned zero values."
            except Exception as e:
                response = f"Weather array telemetry lost connectivity: {e}"

    elif "battery" in command:
        try:
            # Capturing clean system telemetry output metrics without pipes
            proc = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, check=True)
            import re
            battery_match = re.search(r'[0-9]+%', proc.stdout)
            battery_level = battery_match.group(0) if battery_match else "Unknown status"
            response = f"Hardware battery reserve registration indicates: {battery_level} capacity."
        except Exception as e:
            response = f"Failed to probe system PMU telemetry fields: {e}"

    elif "note" in command:
        with st.spinner("Writing to desktop memory files..."):
            # Step 1: Safely isolate text written after the word "note"
            note_text = ""
            if "note " in command:
                # Find exactly where "note " starts, add 5 to skip it, and grab the rest
                start_index = command.find("note ") + 5
                note_text = user_input[start_index:].strip()

            # Step 2: Handle cases where the command word was typed alone
            if not note_text:
                response = "I heard the keyword, sir, but your command contains no note text payload to log. What would you like me to write down?"
            else:
                desktop_path = os.path.expanduser("~/Desktop/Jarvis_Notes.txt")
                try:
                    # 'a' is append mode - it adds a new line instead of deleting old stuff
                    with open(desktop_path, "a", encoding="utf-8") as file:
                        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
                        file.write(f"- [{timestamp}] {note_text}\n")
                    
                    # 🚀 CRITICAL FIX: Assign a real response string so Jarvis speaks and prints it on screen!
                    response = f"Note successfully added to your desktop file: \"*{note_text}*\""
                except Exception as e:
                    response = f"File system I/O operation blocked: {e}"
    elif "time" in command or "date" in command:
        now = datetime.datetime.now()
        response = f"System clock registers indicate {now.strftime('%I:%M %p')} on {now.strftime('%B %d, %Y')}."

    elif "screenshot" in command:
        try:
            screenshot_path = os.path.expanduser("~/Desktop/Jarvis_Screenshot.png")
            subprocess.run(["screencapture", "-x", screenshot_path], check=True)
            response = "Active display workspace captured and saved to Desktop context path."
        except Exception as e:
            response = f"Unable to safely pull target frame buffer stream: {e}"

    elif "sleep" in command and "mac" in command:
        response = "Suspending active runtime threads. Activating system sleep matrices."
        try:
            subprocess.Popen(["say", response])
            subprocess.run(["pmset", "sleepnow"], check=True)
        except Exception as e:
            response = f"Power manager matrix execution call trace failed: {e}"

    elif "volume up" in command:
        try:
            subprocess.run(["osascript", "-e", "set volume output volume ((output volume of (get volume settings)) + 10)"], check=True)
            response = "Hardware audio monitoring arrays scaled up."
        except Exception as e:
            response = f"CoreAudio register sync exception: {e}"

    elif "volume down" in command:
        try:
            subprocess.run(["osascript", "-e", "set volume output volume ((output volume of (get volume settings)) - 10)"], check=True)
            response = "Hardware audio monitoring arrays adjusted down."
        except Exception as e:
            response = f"CoreAudio register sync exception: {e}"
        
    elif "unmute" in command:
        try:
            subprocess.run(["osascript", "-e", "set volume without output muted"], check=True)
            response = "CoreAudio execution hardware pipeline unmuted."
        except Exception as e:
            response = f"CoreAudio mixer access denied: {e}"

    elif "mute" in command:
        try:
            subprocess.run(["osascript", "-e", "set volume with output muted"], check=True)
            response = "CoreAudio execution hardware pipeline muted."
        except Exception as e:
            response = f"CoreAudio mixer access denied: {e}"

    # ------------------------------------------
    # 🔍 CORE RETRIEVAL LAYER & FALLBACKS
    # ------------------------------------------
    elif "search" in command:
        search_query = command.replace("search ", "").strip()
        with st.spinner("Querying open search indexes..."):
            try:
                results = DDGS().text(search_query, max_results=2)
                web_info = "".join([r.get('body', '') for r in results])
                
                if not web_info:
                    response = "Search index processing returned zero data arrays."
                else:
                    chat = client.chat.completions.create(
                        messages=[{"role": "user", "content": f"Using this info: {web_info}, answer: {search_query}. No emojis."}],
                        model="llama-3.3-70b-versatile"
                    )
                    response = chat.choices[0].message.content
            except Exception as e:
                response = f"Index traversal network engine exception: {e}"

    else:
        with st.spinner("Processing deep network inference clusters..."):
            try:
                # Sanitize context stream history array
                clean_history = [msg for msg in st.session_state.messages if msg.get("content")]
                clean_history.append({"role": "system", "content": "Do not use emojis under any context."})
                
                chat = client.chat.completions.create(
                    messages=clean_history,
                    model="llama-3.3-70b-versatile"
                )
                response = chat.choices[0].message.content
            except Exception as e:
                response = f"Inference engine returned an endpoint tracking error: {e}"

    # ==========================================
    # 4. CHAT OUTPUT DELIVERY & AUDIO PIPES
    # ==========================================
    with st.chat_message("assistant"):
        st.markdown(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})

    # Asynchronous voice execution utilizing non-blocking system threads safely
    silent_commands = ["sleep mac", "run script", "find file", "look at screen", "draw", "review code", "read pdf", "read website", "stop talking", "quiet", "stop voice", "shut up"]
    if not any(cmd in command for cmd in silent_commands):
        try:
            # 🚀 Change "Serena" to "Samantha" or "Aman" depending on the personality you prefer!
            subprocess.Popen(["say", "-v", "Samantha", "-r", "185", response])
        except Exception:
            pass

    # Smooth UI trick: Force viewport anchor to always slide to bottom content automatically
    st.components.v1.html(
        """
        <script>
            var chatContainer = window.parent.document.querySelector(".main");
            if(chatContainer) { chatContainer.scrollTop = chatContainer.scrollHeight; }
        </script>
        """,
        height=0,
    )