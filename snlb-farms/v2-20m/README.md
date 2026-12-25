# SNLB Farms — December 2026 plan

₦20 million opening capital. The farm starts on 2 hectares. Scarcity season is the first cycle in 2027. 100 acres are leased at ₦30,000 per acre.

| Document | Description |
| --- | --- |
| [SNLB_Farms_Comprehensive_Feasibility_Study_20m.pdf](./SNLB_Farms_Comprehensive_Feasibility_Study_20m.pdf) | Print-ready study |
| [SNLB_Farms_Comprehensive_Feasibility_Study_20m.md](./SNLB_Farms_Comprehensive_Feasibility_Study_20m.md) | Source study |
| [model/financial_model.py](./model/financial_model.py) | 2 ha opening pack and ten-cycle path |
| [model/generate_charts.py](./model/generate_charts.py) | Figures |
| [model/build_pdf.py](./model/build_pdf.py) | PDF |

**Starting point:** 2 hectares. Nursery 1–7 April 2027; transplant 1–7 May 2027; scarcity harvest July–September 2027. After Cycle 1, planted area rises every cycle the reinvestment half can fund. Path: 2 → 6 → 9 → 29 → 40 → 85 → 100 ha. Section 3.2 lays out where the Cycle 1 ₦20 million goes. Section 5.2 records the NIHORT and APS productivity scenarios. Planning yields stay at 18 t/ha scarcity and 20 t/ha ordinary.

```bash
python3 model/financial_model.py
python3 model/generate_charts.py
python3 model/build_pdf.py
```
