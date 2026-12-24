# Secret Scan Audit Report (Working Tree & Full Git History)

- **Tracked .env files in git:** 0
  - None (All .env files are properly excluded/ignored by git).

- **Working Tree Findings:** 0
  - Zero secret leaks found in working tree.

- **Git History Findings across All Commits:** 4
  - Commit `Git Commit 1f1cd31084` in `backend/app/core/config.py` — PlantNet Live Key Detected (Masked: `2b10***S8Pe`)
  - Commit `Git Commit 1f1cd31084` in `backend/app/core/config.py` — OpenAI / Perenual Secret Key Pattern (Masked: `sk-h***0337`)
  - Commit `Git Commit 1f1cd31084` in `backend/app/services/botanical_api_service.py` — PlantNet Live Key Detected (Masked: `2b10***S8Pe`)
  - Commit `Git Commit 1f1cd31084` in `backend/app/services/botanical_api_service.py` — OpenAI / Perenual Secret Key Pattern (Masked: `sk-h***0337`)
