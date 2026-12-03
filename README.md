# Job Swipe

Collects remote jobs from several boards, scores them (vibe coding, no-experience logic work, virtual assistant, unusual), and shows them as swipeable cards.

- `sources/`, `core/`, `scoring/`: collectors (RemoteOK, Remotive, We Work Remotely, Jobicy, Himalayas, ATS boards), SQLite storage, scoring with a self-test.
- `app/static/`: serverless swipe app (localStorage).
- `demo/`: English demo with 45 real public postings. Open `demo/index.html`.
- Letters are drafts only. Nothing is sent automatically.

Run: `python run.py` to collect, then open `app/static/index.html` (start.cmd on Windows).
Config is not included: copy your own `config.json`.
