# Inter-Source Discrepancies & Conflicts Audit Log

**Governance Policy**: Non-Negotiable Source Grounding Rule  
> *"If a university or IPM source names a chemical that is NOT in the CIB&RC rows for that crop and pest, or is banned, do not recommend it; list it in a conflicts report for agronomist review. CIB&RC wins for doses and legality; university sources win for local cultural practice."*

---

## Conflict Record Log

### Conflict 1: Soybean — Girdle beetle (Triazophos 40% EC)
- **Primary Source (Legal/Dose Authority)**: `CIBRC-BANNED-RESTRICTED-2026` (Gazette Notification S.O. 3951 (E))
- **Conflicting Source**: `NIPHM-IPM-SOYBEAN` (Page 28, Situation 1 & 2)
- **Conflicting Text**: *"Alternatively, spray Triazophos 40% EC @ 625 ml/ha. Spray of this insecticide will be effective if used within 7-10 days of girdling symptoms..."*
- **Discrepancy Details**: NIPHM package references Triazophos 40% EC, but Triazophos was placed on the statutory phased restriction/ban list under S.O. 3951(E).
- **Automated Resolution**: **CIB&RC Statutory Prohibition Prevails**. Triazophos is automatically flagged and suppressed from synthetic chemical recommendations. Safer registered alternatives (Chlorantraniliprole 18.5% SC or Bacillus thuringiensis) are recommended instead.

---

### Conflict 2: Vegetable Crops — Sucking Pests (Monocrotophos 36% SL)
- **Primary Source (Legal/Dose Authority)**: `CIBRC-BANNED-RESTRICTED-2026` (Gazette S.O. 1482 (E) & S.O. 4294(E))
- **Conflicting Source**: Legacy State Extension Circulars & Historical PoP Advisories
- **Discrepancy Details**: Historical university advisories listed Monocrotophos for sucking pest complexes on brinjal, tomato, and chilli.
- **Automated Resolution**: **CIB&RC Statutory Vegetable Ban Prevails**. S.O. 1482(E) strictly bans Monocrotophos on all vegetables. The system rejects Monocrotophos across all solanaceous, cucurbit, and malvaceous vegetables, issuing CIB&RC registered alternatives (e.g. Acetamiprid 20% SP, Neem formulations).

---

### Conflict 3: Cotton — Sucking Pests (Carbofuran / Phorate Granules)
- **Primary Source (Legal/Dose Authority)**: `CIBRC-BANNED-RESTRICTED-2026` (Gazette S.O. 3951 (E))
- **Conflicting Source**: Historical IPM Soil Treatment Recommendations
- **Discrepancy Details**: Soil application of Phorate 10G or Carbofuran 3G occasionally cited in older pest management literature for early-season aphid/jassid control.
- **Automated Resolution**: **CIB&RC Ban Prevails**. Both substances are banned under S.O. 3951(E). Replaced with approved seed treatments (Thiamethoxam 30% FS) or biological neem-based foliar sprays.

---

## Conflict Handling Protocol in Code
1. Every candidate chemical is checked against `chemical_registry_row.banned_flag` and `chemical_registry_row.restricted_flag`.
2. Any chemical not matched in CIB&RC Major Uses rows for that specific host crop and target pest is dropped.
3. Every dropped conflict is logged to this document with timestamp, sources, and automated resolution.

