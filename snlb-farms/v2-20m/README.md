# SNLB Farms — December 2026 rework

₦20 million opening capital, scarcity season as the first cycle in 2027, 100 acres leased at ₦30,000 per acre.

| Document | Description |
| --- | --- |
| [SNLB_Farms_Comprehensive_Feasibility_Study_20m.pdf](./SNLB_Farms_Comprehensive_Feasibility_Study_20m.pdf) | Print-ready study |
| [SNLB_Farms_Comprehensive_Feasibility_Study_20m.md](./SNLB_Farms_Comprehensive_Feasibility_Study_20m.md) | Source memorandum |
| [model/financial_model.py](./model/financial_model.py) | 5 ha cash test and ten-cycle path |
| [model/generate_charts.py](./model/generate_charts.py) | Figures |
| [model/build_pdf.py](./model/build_pdf.py) | PDF |

**Verdict:** a 5-hectare start is not possible on ₦20 million. Planning start is 2 hectares. Nursery 1–7 April 2027; transplant 1–7 May 2027; scarcity harvest July–September 2027. After Cycle 1, planted area rises every cycle the reinvestment half can fund. Planning path: 2 → 6 → 9 → 29 → 40 → 85 → 100 ha. Section 3.2 of the study lays out where the Cycle 1 ₦20 million goes.

The August 2026 study in the parent folder is unchanged.

```bash
python3 model/financial_model.py
python3 model/generate_charts.py
python3 model/build_pdf.py
```
