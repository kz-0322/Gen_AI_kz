# Live Demo Script (DEMO_SCRIPT.md)

## 1. Automated Smoke Test

Run the automated end-to-end verification script:

```bash
.venv/bin/python3 scripts/smoke_test.py
```

## 2. Interactive Walkthrough (`make demo`)

Start the server (`make demo`) and open `http://localhost:8000/simulator`:

1. **Marathi Crop/Pest Query:**
   - Query (`mr`): `कापूस पिकात पाने पिवळी का पडतात आणि काय उपाय करावा?`
   - Expected: Grounded answer citing vetted cotton advisory sources with safety disclaimer if chemical control is mentioned.
2. **Live Mandi Price Query (M8):**
   - Query (`mr`): `अकोला मार्केट मध्ये कापूस चा काय भाव आहे?`
   - Expected: Structured Agmarknet rate with explicit `data as of` timestamp.
3. **Live Weather Advisory Query (M8):**
   - Query (`hi`): `नागपूर में मौसम कैसा रहेगा क्या बारिश होगी?`
   - Expected: IMD weather advisory with explicit `data as of` timestamp.
4. **Out-of-Scope / Unanswerable Refusal (M10):**
   - Query (`mr`): `मंगळ ग्रहावर शेती कशी करावी?`
   - Expected: Deterministic refusal directing the farmer to **Kisan Call Centre (1800-180-1551)**.
5. **Admin Console & Metrics:**
   - Open `http://localhost:8000/admin` and `http://localhost:8000/metrics` to show governance controls and Prometheus telemetry.
