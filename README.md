# MS Sultan AI Studio v0.2 — Story to Video

## Features
- Enter a story topic and generate a complete story with Google Gemini.
- Generate chronological batches of 6 scenes.
- Every scene is designed for exactly 10 seconds.
- Each English video prompt is immediately followed by its matching Hindi voice-over in Devanagari.
- Open Google Flow, then copy/use the generated prompts manually.
- Save a project as JSON and export generated output as TXT.
- Windows EXE is built remotely by GitHub Actions. Python is not required on your PC.

## Build on GitHub
Upload/replace these repository files while preserving paths:
- `ms_sultan_ai_studio.py`
- `.github/workflows/build-windows.yml`
- `README.md`

Then open Actions → Build MS Sultan AI Studio for Windows → Run workflow.
When the run succeeds, download artifact `MS-Sultan-AI-Studio-Windows-v0.2`.

## Setup
1. Launch the EXE.
2. Paste your Google Gemini API key and save it locally.
3. Enter a story title, word count and language.
4. Click Generate complete story.
5. Click Generate next 6 scenes + voice-over as needed.
6. Click Open Google Flow and manually use each English video prompt in Flow.

## Important limitations and key safety
- Gemini API is used only to write the story, scene prompts and voice-over.
- Google Flow is used separately for video generation. This is a companion app, NOT an official Google Flow integration.
- It does not sign into Flow, automate clicks, submit prompts, or bypass quotas/credits.
- A Gemini API key is required; API usage may incur charges according to the user's Google AI Studio account and current terms.
- The key is stored in a local text file in the Windows user profile. Use this only on a trusted personal computer and never share the key or EXE configuration folder.
- Keep API keys private. If a key is exposed, revoke it and create a new one.

## PC
The application uses Python's standard library and Tkinter. The EXE is compiled by GitHub Actions, not on your PC. Actual runtime performance depends on Windows and available RAM.
