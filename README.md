# 🎓 ScholarX
 
**A multi-agent AI research assistant with an animated Streamlit interface.**
 
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://scholarx.streamlit.app)
 
🔗 **Live demo:** [https://scholarx.streamlit.app](https://scholarx.streamlit.app)
 
Give ScholarX a topic and four AI agents work together: one searches the web, one reads the best source, one writes a structured report, and one reviews it and gives it a quality score. You get a sourced report you can download.
 
---
 
## ✨ Features
 
- **Four-agent pipeline** built with LangChain: Scout, Reader, Writer and Critic
- **Live web search** using the Tavily API
- **Page scraping** with BeautifulSoup for deeper content than search snippets
- **Structured reports** with an introduction, key findings, conclusion and sources
- **Critic score** out of 10, with strengths, areas to improve and a one-line verdict
- **Animated Streamlit UI**: animated title, a live progress relay showing which agent is working and how long each step took, an animated score ring, and a glassmorphism look
- **Results in tabs**: Report, Review, Sources (clickable links) and Agent notes (raw search and scrape output)
- **Download** the report as a Markdown file
- **Session history** in the sidebar so you can reopen earlier reports
- Command-line mode if you prefer the terminal
 
---
 
## 🧠 How it works
 
```mermaid
flowchart LR
    A[Topic] --> B[Scout<br/>web search agent]
    B --> C[Reader<br/>scraper agent]
    C --> D[Writer<br/>report chain]
    D --> E[Critic<br/>review chain]
    E --> F[Report + score]
```
 
| Step | Component | What it does |
|------|-----------|--------------|
| 1 | **Scout** (`build_search_agent`) | Calls the Tavily search tool and returns titles, URLs and snippets |
| 2 | **Reader** (`build_reader_agent`) | Picks the most relevant URL from the results and scrapes its text |
| 3 | **Writer** (`writer_chain`) | Turns the search results and scraped text into a structured report |
| 4 | **Critic** (`critic_chain`) | Scores the report and lists strengths and improvements |
 
---
 
## 🗂 Project structure
 
```
ScholarX/
├── app.py              # Streamlit user interface
├── agents.py           # LLM setup, search and reader agents, writer and critic chains
├── tools.py            # Tavily search tool and web scraper tool
├── pipeline.py         # Command-line version of the pipeline
├── requirements.txt    # Python dependencies
├── .env                # Your API keys for local use (not committed)
└── README.md
```
 
---
 
## 🛠 Tech stack
 
- Python 3.10+
- [Streamlit](https://streamlit.io/) for the interface
- [LangChain](https://www.langchain.com/) for agents and chains
- [Google Gemini](https://ai.google.dev/) as the language model (via `langchain-google-genai`)
- [Tavily](https://tavily.com/) for web search
- BeautifulSoup and Requests for scraping
 
---
 
## 🚀 Getting started
 
### 1. Clone the repository
 
```bash
git clone https://github.com/lakshayuppal779/ScholarX.git
cd ScholarX
```
 
### 2. Create a virtual environment (recommended)
 
```bash
python -m venv venv
 
# Windows
venv\Scripts\activate
 
# macOS / Linux
source venv/bin/activate
```
 
### 3. Install dependencies
 
```bash
pip install -r requirements.txt
```
 
Make sure `streamlit` and `langchain-google-genai` are listed in `requirements.txt`. If they are not, add them or run:
 
```bash
pip install streamlit langchain-google-genai
```
 
### 4. Add your API keys
 
Create a file named `.env` in the project folder:
 
```env
GOOGLE_API_KEY=your_google_ai_studio_key
TAVILY_API_KEY=your_tavily_key
```
 
- Get a Gemini key from [Google AI Studio](https://aistudio.google.com/)
- Get a Tavily key from the [Tavily dashboard](https://tavily.com/)
 
> ⚠️ Never commit your `.env` file. Add it to `.gitignore`.
 
### 5. Run the app
 
```bash
streamlit run app.py
```
 
Open the address shown in the terminal (usually `http://localhost:8501`), type a topic or pick an example, and press **Enter** or click **Start research**.
 
### Command-line mode
 
```bash
python pipeline.py
```
 
You will be asked for a topic, and each step prints its output in the terminal.
 
---
 
## ☁️ Deployment (Streamlit Community Cloud)
 
The live demo is hosted on [Streamlit Community Cloud](https://streamlit.io/cloud). To deploy your own copy:
 
1. Push the project to a GitHub repository (without your `.env` file).
2. Go to [share.streamlit.io](https://share.streamlit.io), click **Create app**, and choose your repository, branch and `app.py` as the main file.
3. Open **Advanced settings → Secrets** and add your keys:
 
   ```toml
   GOOGLE_API_KEY = "your_google_ai_studio_key"
   TAVILY_API_KEY = "your_tavily_key"
   ```
 
4. Click **Deploy**.
 
Top-level secrets are available to the app as environment variables, so the existing `os.getenv(...)` and `load_dotenv()` code works without changes.
 
> 💡 Free apps can go to sleep after a period of inactivity. If the live demo shows a sleeping screen, click the wake-up button and wait a few seconds.
 
---
 
## ⚙️ Configuration
 
### Changing the model
 
The model is set in `agents.py`:
 
```python
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)
```
 
Google retires older model names over time. If a model stops working, replace the name with a current one from the [Gemini models page](https://ai.google.dev/gemini-api/docs/models).
 
### Using a different provider
 
`agents.py` only needs an `llm` object. You can swap in another LangChain chat model, such as `ChatOpenAI`, without changing `app.py` or `pipeline.py`.
 
---
 
## 🩹 Troubleshooting
 
| Problem | Fix |
|---------|-----|
| `404 NOT_FOUND ... model is no longer available` | The model name in `agents.py` is retired. Change it to a current model name. |
| `ModuleNotFoundError: agents` or `tools` | Run `streamlit run app.py` from the project folder, and keep `agents.py` and `tools.py` next to `app.py`. |
| Authentication or `API key` errors | Check `GOOGLE_API_KEY` and `TAVILY_API_KEY` in `.env`, and restart the app after editing it. |
| Works locally but fails on Streamlit Cloud | Check that both keys are set under **Secrets** and that `requirements.txt` includes `streamlit` and `langchain-google-genai`. |
| Reader returns very little text | Some sites block scrapers or load content with JavaScript. Try another topic or source. |
| Agent stops early or returns empty output | Try a more capable model, for example `gemini-3.5-flash`. |
 
---
 
## ⚠️ Limitations
 
- The Reader scrapes **one page** and keeps only the first 3,000 characters, so the report depends heavily on the search snippets and that single page.
- Only the first 800 characters of the search results are passed to the Reader when it chooses a URL.
- Scraping is basic and cannot read pages that need JavaScript or a login.
- The Critic's score is generated by an AI model. It is useful feedback, not an objective measure of quality.
- Reports can contain mistakes. Always check important claims against the linked sources.
 
---
 
## 🔮 Ideas for the future
 
- Scrape several URLs and combine them
- Stream the report text as it is written
- Export reports to PDF or Word
- Let the Writer revise the report using the Critic's feedback
- Save research history to disk
 
---
 
## 🤝 Contributing
 
Issues and pull requests are welcome. For larger changes, please open an issue first to discuss what you would like to change.
 
---
 
