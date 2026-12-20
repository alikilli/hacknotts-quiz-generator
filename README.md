# HackNotts 2026 | Quiz generator

I worked in a team of four at HackNotts in October 2026 at the University of Nottingham. We built a study tool that turns notes into quizzes.

I remade the part of the backend I worked on. This repo only covers my contribution. The original team project and frontend aren't included.

I used FastAPI to take in the notes and OpenAI Structured Outputs to get the questions back as JSON. I also added input checks, a cooldown and one retry if the API temporarily fails.

## How to run it

Use Python 3.11 or newer and run these commands in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Add your OpenAI API key to the local `.env` file. Keep that file private. OpenAI receives the notes and may charge for API calls.

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open [the interactive docs](http://127.0.0.1:8000/docs), expand **POST /quiz**, select **Try it out** and submit this example.

```json
{
  "notes": "The SI unit of force is the newton. One newton accelerates a mass of one kilogram by one metre per second squared.",
  "count": 1
}
```

This is what the response looks like

```json
{
  "questions": [
    {
      "question": "What is the SI unit of force?",
      "options": ["Joule", "Newton", "Watt", "Pascal"],
      "correct_index": 1,
      "explanation": "Force is measured in newtons."
    }
  ]
}
```

The options start at 0 so 1 means Newton.

## What I set for the remake

You can ask for 1 to 10 questions. If you leave out the count you get 5. Notes need at least one letter or number and can be up to 12,000 characters.

I set a 10 second cooldown per IP. Invalid notes don't start the timer. The timers reset when you restart the server.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The tests use fake API responses so you don't need a key to run them.
