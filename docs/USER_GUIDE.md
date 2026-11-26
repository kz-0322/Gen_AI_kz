# User Guide (USER_GUIDE.md)

## 1. Web Simulator (`/simulator`)

1. Start the server with `make demo` and open `http://localhost:8000/simulator`.
2. Select the target language (`mr` for Marathi or `hi` for Hindi) and enter a farmer phone number.
3. Type a text query or upload/record an audio clip and submit.
4. Inspect the grounded answer, cited ICAR/SAU/KVK sources, confidence score, step latency trace, and synthesized audio reply.

## 2. Admin Console (`/admin`)

1. Open `http://localhost:8000/admin` to manage:
   - **Document Approval & Versioning:** Upload and approve/reject agricultural advisory documents (`APPROVED` documents only are retrievable).
   - **Glossary Management:** Review and update Hindi/Marathi/English agricultural terminology in `data/glossary.csv`.
   - **Low-Confidence Review:** Inspect flagged or refused queries and curate corrections for the evaluation dataset.

## 3. Privacy & DPDP Controls

- View the DPDP Act privacy policy: `docs/PRIVACY_POLICY.md`
- View the compliance audit log: `GET /api/v1/privacy/audit-log`
- Delete user data by phone hash: `DELETE /api/v1/privacy/user/{phone_hash}`
