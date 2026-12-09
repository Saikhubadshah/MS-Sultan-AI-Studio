# MS Sultan AI Studio V2

Lightweight Windows desktop production workspace using Python Tkinter and standard-library UI.

## Included
- Dashboard; create/open/save/export projects
- Gemini story generation and exact six-scene batches
- Each scene: detailed English video prompt immediately followed by selected-language voice-over
- Text-to-video and image-to-video prompt workspaces
- First/last frame and ingredients-to-video prompt builders
- Character consistency bible and reference-sheet prompt helper
- Scene builder and prompt batch queue
- Gemini TTS WAV generation (requires model access/quota)
- AI Avatar TTS and Universal Speech preparation workspaces
- Local media library/import; FFmpeg video concatenation if installed
- Google Flow, YouTube Studio, Gemini and AI Studio launch links
- GitHub Actions Windows EXE build

## Build
Upload all files preserving paths to the repository's `main` branch. Open Actions and download artifact `MS-Sultan-AI-Studio-V2-Windows`.

## Requirements
Windows 10/11. Gemini API key/model access for AI and TTS; charges may apply. FFmpeg in PATH for video merge. Python is not needed on the PC when using the GitHub-built EXE.

## Important limitations
This is a desktop production companion, not a clone of Google Flow. Flow has no generally available public API for this app to automate its interface. The app prepares prompts and opens Flow; the user generates videos in Flow. Text/image video workspaces do not themselves render video. Avatar video/lip-sync vendor generation is not connected. TTS requires Google model access. Test the built EXE on the target PC; GitHub build success alone does not guarantee runtime compatibility.
