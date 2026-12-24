College Planner

Deploy on Vercel
1. Import this GitHub repository in Vercel. Vercel detects the Flask app from
   app.py and installs the packages in requirements.txt.
2. To enable timetable generation, add ANTHROPIC_API_KEY in the Vercel project
   settings under Environment Variables, then redeploy. API usage is paid.

Planner records are saved in the browser that created them. They are not shared
between browsers or devices. The timetable generator sends its prompt to the
server; keep the Anthropic key in Vercel settings and never put it in the page.

Run locally
1. Install Python 3.9 or newer.
2. In this folder run: pip install -r requirements.txt
3. Optionally set ANTHROPIC_API_KEY for timetable generation:
     Windows (PowerShell): $env:ANTHROPIC_API_KEY="your-key"
     Mac / Linux: export ANTHROPIC_API_KEY="your-key"
4. Run: python app.py
5. Open http://127.0.0.1:5000
