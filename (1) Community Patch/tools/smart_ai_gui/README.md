Smart AI Handicap Editor

Run (dev):
  uv run python main.py

Build one-file exe (later):
  uv pip install pyinstaller
  uv run pyinstaller --onefile --name smart-ai-gui --add-data "data;data" main.py

Notes:
- On launch, select the ZMP_MODSPACK folder
- Edits HANDICAP_AI_SMART_ONLY in CoreDifficultyChanges.xml
