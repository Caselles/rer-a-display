# rer a display

a little fullscreen board for the next paris-bound trains from nanterre-ville. built for a raspberry pi.

## run it

install `requirements.txt` if you need `requests`. put your prim api key in `prim_api_key.txt` next to `script.py`, or set `PRIM_API_KEY`.

```bash
./launch.sh
```

open http://localhost:8001/display.html and go fullscreen. the launcher fetches the first schedule. run `rer_a_horaire.sh` every minute for fresh times.
