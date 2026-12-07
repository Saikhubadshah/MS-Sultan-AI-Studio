# MS Sultan AI Studio — GitHub Build Edition

This repository contains a lightweight Windows prompt-management starter app and a GitHub Actions workflow that builds its `.exe` on a GitHub-hosted Windows runner.

## You do NOT need Python installed on your own computer

Python and PyInstaller are installed only on the temporary GitHub Actions build machine.

## Upload this project to GitHub

1. Sign in at https://github.com/
2. Create a new repository named `MS-Sultan-AI-Studio`.
3. Upload the files and folders from this ZIP, keeping the folder structure:
   - `ms_sultan_ai_studio.py`
   - `.github/workflows/build-windows.yml`
   - `README.md`
4. Commit the files to the `main` branch.
5. Open the repository's **Actions** tab.
6. Select **Build MS Sultan AI Studio for Windows**.
7. Wait for the workflow to finish successfully.
8. Open the completed workflow run, scroll to **Artifacts**, and download `MS-Sultan-AI-Studio-Windows`.
9. Extract the downloaded artifact ZIP. It contains `MS Sultan AI Studio.exe`.

The workflow also runs automatically when you push changes to `main`.

## Current starter features

- Open Google Flow in the default browser
- Add and manage scene prompts
- Copy prompts to clipboard
- Import/export prompt text files
- Save/open project JSON files
- Track prompt status locally

## Important limitation

This is a Flow companion app, not an official Google Flow integration. It does not automatically sign in, bypass credits, or click Generate in Flow. Use Google Flow through its official website and follow its current terms and supported features.

## PC requirements

The app is designed to be lightweight, but actual performance depends on Windows version and available memory. The EXE is built remotely by GitHub Actions, so no local Python installation or local build tools are required.
