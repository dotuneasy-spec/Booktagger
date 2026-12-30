# SNLB Farms — December 2026 plan, 1-hectare start

₦20 million opening capital. The farm starts on 1 hectare. Scarcity season is the first cycle in 2027. 100 acres are leased at ₦30,000 per acre. The cost stack, prices, yields, 15% farm-management share, 50/50 remainder and expansion rule are the same formula used for the 2-hectare start.

| Document | Description |
| --- | --- |
| [SNLB_Farms_Comprehensive_Feasibility_Study_1ha.pdf](./SNLB_Farms_Comprehensive_Feasibility_Study_1ha.pdf) | Print-ready study |
| [SNLB_Farms_Comprehensive_Feasibility_Study_1ha.md](./SNLB_Farms_Comprehensive_Feasibility_Study_1ha.md) | Source study |
| [model/financial_model.py](./model/financial_model.py) | 1 ha opening pack and ten-cycle path |
| [model/generate_charts.py](./model/generate_charts.py) | Figures |
| [model/build_pdf.py](./model/build_pdf.py) | PDF |

**Starting point:** 1 hectare. Nursery 1–7 April 2027; transplant 1–7 May 2027; scarcity harvest July–September 2027. After Cycle 1, planted area rises every cycle the reinvestment half can fund. Path: 1 → 3 → 4 → 14 → 18 → 58 → 74 → 100 ha. Section 3.2 lays out where the Cycle 1 ₦20 million goes. Section 5.2 records the NIHORT and APS productivity scenarios. Planning yields stay at 18 t/ha scarcity and 20 t/ha ordinary.

```bash
python3 model/financial_model.py
python3 model/generate_charts.py
python3 model/build_pdf.py
```
