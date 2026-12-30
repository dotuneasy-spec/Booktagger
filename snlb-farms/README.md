# SNLB Farms — Comprehensive Feasibility Study

Commercial tomato production on a leased block in Ogun State, Nigeria, supplying Mile 12 International Market, Lagos.

**The 1-hectare start (30 December 2026):** [v3-1ha/](./v3-1ha/) — the same ₦20 million formula as the 2-hectare plan, with Cycle 1 started on 1 hectare. Scarcity first in 2027, 100-acre lease, 15% farm-management share, road to 100 hectares.

**The 2-hectare start (24 December 2026):** [v2-20m/](./v2-20m/) — ₦20 million, scarcity first in 2027, 100-acre lease, 15% farm-management share, road to 100 hectares. The farm starts on 2 hectares, and planted area then rises every funded cycle.

| Document | Description |
| --- | --- |
| [v3-1ha/SNLB_Farms_Comprehensive_Feasibility_Study_1ha.pdf](./v3-1ha/SNLB_Farms_Comprehensive_Feasibility_Study_1ha.pdf) | December 2026 plan, 1-hectare start |
| [v3-1ha/SNLB_Farms_Comprehensive_Feasibility_Study_1ha.md](./v3-1ha/SNLB_Farms_Comprehensive_Feasibility_Study_1ha.md) | Source study, 1-hectare start |
| [v3-1ha/model/financial_model.py](./v3-1ha/model/financial_model.py) | 1 ha opening pack and ten-cycle path |
| [v2-20m/SNLB_Farms_Comprehensive_Feasibility_Study_20m.pdf](./v2-20m/SNLB_Farms_Comprehensive_Feasibility_Study_20m.pdf) | December 2026 plan, 2-hectare start |
| [v2-20m/SNLB_Farms_Comprehensive_Feasibility_Study_20m.md](./v2-20m/SNLB_Farms_Comprehensive_Feasibility_Study_20m.md) | Source study, 2-hectare start |
| [v2-20m/model/financial_model.py](./v2-20m/model/financial_model.py) | 2 ha opening pack and ten-cycle path |
| [legal/SNLB_ENTERPRISE_CAC_BN_6922259.pdf](./legal/SNLB_ENTERPRISE_CAC_BN_6922259.pdf) | CAC business-name certificate (31 March 2023) |

**Prepared:** 30 December 2026  
**Entity:** SNLB ENTERPRISE (CAC BN 6922259) → proposed **SNLB Farms Limited**  
**Opening capital:** ₦20,000,000, of which ₦3,000,000 leases 100 acres  
**Starting point:** 1 hectare, scarcity harvest July–September 2027  
**Planning case:** 18/20 t/ha, ₦145,000 / ₦33,000 baskets, full cost stack, NTA 2025 tax

```bash
python3 v3-1ha/model/financial_model.py
python3 v3-1ha/model/generate_charts.py
python3 v3-1ha/model/build_pdf.py
```
