[README.md](https://github.com/user-attachments/files/36832737/README.md)
# Jarvis: macOS Intelligent Automation Assistant

A personal AI assistant bridging Natural Language Processing (LLM) with macOS native system automation. Built to streamline productivity through voice and text commands.

## Key Capabilities
* **System Control:** Manage system volume, dark mode, and sleep state via voice/text.
* **Intelligent Automation:** Find files, log desktop notes, and execute local Python scripts directly from the chat.
* **Data Integration:** Real-time web search (DuckDuckGo), automated website summarization, and PDF analysis.
* **Vision Integration:** Capture and analyze screen contents using Llama 4 Vision models.
* **Media Generation:** Trigger generative art pipelines and export assets directly to the desktop.

## Tech Stack
* **LLM Engine:** Groq (Llama 3.3-70b, Llama 4 Vision)
* **Frontend:** Streamlit
* **Automation:** Python (subprocess, osascript, webbrowser, PyPDF2, BeautifulSoup)

## Setup
1. Clone this repository.
2. Create a `.env` file and add your `GROQ_API_KEY`.
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `streamlit run Jarvis.py`


> macOS only. Jarvis can run commands and scripts on your computer, so run it locally and do not host it publicly.
