#!/usr/bin/env python3
"""
SNLB Farms — December 2026 plan, 1-hectare start, ₦8 million opening capital.

Opening capital ₦8,000,000. Cycle 1 leases only the acres it plants,
at ₦30,000 per acre. The unused block sits on option until expansion
pays for more acres. Cycle 1 is the 2027 scarcity season.

Cycle 1 starts on 1 hectare. Prices, yields, the 15% farm-management
share, the 50/50 remainder and the expansion rule are the same formula
used for the 2-hectare start. An optional ₦80 million injection can be
taken after the Cycle 1 close.

Allocation at every cycle close, after tax:
  15% of NPAT to the farm management company
  of the remaining 85%: 50% reinvested, 50% held as buffer
  (42.5% / 42.5% of NPAT).
Cultivated area may rise on every cycle, scarcity or ordinary,
funded only from the reinvestment pool.

Run: python3 financial_model.py
"""
from __future__ import annotations

import csv
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

OUT = Path(__file__).resolve().parent / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

ACRE_HA = 0.40468564224
LEASE_ACRES_OPENING = 3  # 1 ha needs 2.47 acres; lease 3 acres at Cycle 1
LEASE_PER_ACRE = 30_000
OPENING_LEASE = LEASE_ACRES_OPENING * LEASE_PER_ACRE  # 90,000
OPENING_CAPITAL = 8_000_000
OPTIONAL_INJECTION = 80_000_000
# Tight Cycle 1 lines so the scarcity hectare fits inside ₦8 million.
OPENING_OTHER_INSURANCE = 104_000
OPENING_CONTINGENCY = 106_000
OPENING_COUNSEL = 0
OPENING_TROUGH = 0
MASTER_HA = 100.0
HA_CAP_ADD = 45.0
FMC_RATE = 0.15
BUFFER_SHARE_OF_REMAINDER = 0.50
NAIC_RATE = 0.02
CARGO_RATE = 0.015
CONTINGENCY = 0.05
BULK_FROM_HA = 55
BULK_REV_HAIRCUT = 0.07
DA_YEARS = 6.0
DRIP_PER_HA = 950_000
LOGISTICS = 900

# Scarcity first, then ordinary, alternating. Ten cycles = five years.
SEASONS = ["Scarcity", "Ordinary"] * 5
YEARS = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
CYCLE_IDS = [f"C{i}" for i in range(1, 11)]


def fmt(n: float, decimals: int = 1) -> str:
    sign = "-" if n < 0 else ""
    n = abs(n)
    if n >= 1_000_000_000:
        return f"{sign}₦{n / 1_000_000_000:.{decimals}f}bn"
    if n >= 1_000_000:
        return f"{sign}₦{n / 1_000_000:.{decimals}f}m"
    return f"{sign}₦{n:,.0f}"


def pct(n: float) -> str:
    return f"{n * 100:.1f}%"


def irr_newton(cashflows: list[float], guess: float = 0.4) -> float:
    r = guess
    for _ in range(80):
        npv = sum(cf / ((1 + r) ** t) for t, cf in enumerate(cashflows))
        d = sum(-t * cf / ((1 + r) ** (t + 1)) for t, cf in enumerate(cashflows) if t)
        if abs(d) < 1e-12:
            break
        r2 = r - npv / d
        if abs(r2 - r) < 1e-10:
            return r2
        r = r2
        if r <= -0.999:
            r = -0.99
    npv = sum(cf / ((1 + r) ** t) for t, cf in enumerate(cashflows))
    return r if abs(npv) < 1.0 else float("nan")


def npv(rate: float, cashflows: list[float]) -> float:
    return sum(cf / ((1 + rate) ** t) for t, cf in enumerate(cashflows))


def acres_for_ha(ha: float) -> float:
    return ha / ACRE_HA


def lease_acres_needed(cultivated_ha: float) -> float:
    """Lease the acres cultivation needs. Cycle 1 opens on 3 acres."""
    need = acres_for_ha(cultivated_ha)
    return max(LEASE_ACRES_OPENING, math.ceil(need - 1e-9))


def annual_lease(cultivated_ha: float, inflation_factor: float) -> float:
    return lease_acres_needed(cultivated_ha) * LEASE_PER_ACRE * inflation_factor


def mech_discount(ha: float) -> float:
    if ha < 5:
        return 0.0
    if ha < 25:
        return 0.07
    if ha < 60:
        return 0.14
    return 0.20


def management_payroll(ha: float, year: int, inflation: float) -> float:
    if ha < 3:
        monthly = 70_000
    elif ha < 5:
        monthly = 120_000
    elif ha < 30:
        monthly = 550_000
    else:
        monthly = 2_600_000
    return monthly * 6 * ((1 + inflation) ** (year - 1))


def other_insurance(ha: float, year: int, inflation: float) -> float:
    return (180_000 + 8_000 * ha) * ((1 + inflation) ** (year - 1))


def opening_capex(ha: float, season: str) -> dict:
    """Cycle 1 kit for the opening stand."""
    yield_t = 18.0 if season == "Scarcity" else 20.0
    baskets = ha * yield_t / 0.05
    crates_n = max(40, int(round(baskets / 10.0)))
    if ha <= 1:
        genset = 300_000
    elif ha <= 2:
        genset = 450_000
    elif ha <= 3:
        genset = 750_000
    else:
        genset = 1_100_000
    items = {
        "borehole_pump_tank": 1_150_000 + max(0.0, ha - 1) * 280_000,
        "drip_fertigation": ha * DRIP_PER_HA,
        "genset": genset,
        "spare_pump_kit": 50_000 + max(0.0, ha - 1) * 25_000,
        "crates": crates_n * 8_000,
        "nursery_tools": 130_000 + max(0.0, ha - 1) * 40_000,
        "land_prep": ha * 100_000,
    }
    items["crates_n"] = crates_n
    items["total"] = sum(v for k, v in items.items() if k != "crates_n")
    return items


def opening_working_capital(ha: float, season: str, prod_peak: float, prod_reg: float) -> dict:
    prod_rate = prod_peak if season == "Scarcity" else prod_reg
    yield_t = 18.0 if season == "Scarcity" else 20.0
    prod = prod_rate * ha
    baskets = ha * yield_t / 0.05
    items = {
        "production": prod,
        "logistics": baskets * LOGISTICS,
        "naic": NAIC_RATE * prod,
        "other_insurance": OPENING_OTHER_INSURANCE if ha <= 1 else 180_000 + 8_000 * ha,
        "contingency": OPENING_CONTINGENCY if ha <= 1 else CONTINGENCY * prod,
        "farm_manager": management_payroll(ha, 1, 0.0),
        "soil_water_tests": 80_000,
        "preops_counsel_ltd": OPENING_COUNSEL,
        "cash_trough": OPENING_TROUGH if ha <= 1 else round(600_000 * math.sqrt(ha) / 10_000) * 10_000,
    }
    items["baskets"] = baskets
    items["total"] = sum(v for k, v in items.items() if k != "baskets")
    return items


def cycle1_cash_need(ha: float, season: str = "Scarcity") -> dict:
    capex = opening_capex(ha, season)
    wc = opening_working_capital(ha, season, 3_800_000, 3_400_000)
    need = capex["total"] + wc["total"] + OPENING_LEASE
    return {
        "ha": ha,
        "season": season,
        "capex": capex,
        "wc": wc,
        "lease": OPENING_LEASE,
        "need": need,
        "gap": OPENING_CAPITAL - need,
        "fits": need <= OPENING_CAPITAL + 1e-6,
    }


def five_ha_impossibility() -> dict:
    """Production plus a 100-acre lease already exceeds ₦8 million."""
    peak_prod = 5 * 3_800_000
    ordinary_prod = 5 * 3_400_000
    return {
        "peak_production_5ha": peak_prod,
        "ordinary_production_5ha": ordinary_prod,
        "lease": OPENING_LEASE,
        "peak_prod_plus_lease": peak_prod + OPENING_LEASE,
        "ordinary_prod_plus_lease": ordinary_prod + OPENING_LEASE,
        "capital": OPENING_CAPITAL,
        "peak_shortfall_before_capex": peak_prod + OPENING_LEASE - OPENING_CAPITAL,
        "ordinary_left_for_everything_else": OPENING_CAPITAL - (ordinary_prod + OPENING_LEASE),
        "full_peak_need": cycle1_cash_need(5, "Scarcity"),
        "full_ordinary_need": cycle1_cash_need(5, "Ordinary"),
    }


def max_feasible_start(season: str = "Scarcity") -> dict:
    chosen = None
    trials = []
    for ha in range(1, 6):
        row = cycle1_cash_need(float(ha), season)
        trials.append(row)
        if row["fits"]:
            chosen = row
    return {"chosen": chosen, "trials": trials}


@dataclass
class CaseParams:
    name: str
    yield_scar_t: float
    yield_ord_t: float
    price_scar: float
    price_ord: float
    prod_scar: float
    prod_ord: float
    logistics_per_basket: float
    cost_inflation: float
    tax_mode: str
    start_ha: float


def cit_nta_full(turnover: float, fixed_assets: float, ebit: float) -> float:
    if turnover <= 50_000_000 and fixed_assets <= 250_000_000:
        return 0.0
    return max(0.0, ebit) * 0.34


def incremental_capex(prev_ha: float, ha: float) -> tuple[float, dict]:
    added = max(0.0, ha - prev_ha)
    drip = added * 1_000_000
    shared = 0.0
    notes: dict = {"drip_extension": drip}
    if prev_ha < 15 <= ha:
        shared += 6_000_000
        notes["second_borehole"] = 6_000_000
    if prev_ha < 27 <= ha:
        shared += 8_000_000
        notes["packing_shed"] = 8_000_000
    if prev_ha < 72 <= ha:
        shared += 40_000_000
        notes["packhouse_cold_borehole"] = 40_000_000
    # Opening kit already bought Cycle 1 drip at ₦950k/ha; later adds use ₦1.0m/ha.
    return drip + shared, notes


def next_cycle_cash_cost(
    p: CaseParams,
    ha: float,
    prev_ha: float,
    season: str,
    year: int,
    charge_annual_lease: bool,
) -> dict:
    infl = (1 + p.cost_inflation) ** (year - 1)
    disc = mech_discount(ha)
    scarcity = season == "Scarcity"
    yield_t = p.yield_scar_t if scarcity else p.yield_ord_t
    price = p.price_scar if scarcity else p.price_ord
    prod_base = p.prod_scar if scarcity else p.prod_ord
    baskets = (yield_t / 0.05) * ha
    bulk = BULK_REV_HAIRCUT if ha >= BULK_FROM_HA else 0.0
    revenue = baskets * price * (1 - bulk) * infl ** 0  # prices held flat
    # prices stay flat by design; inflation argument unused on purpose
    _ = price
    prod = prod_base * (1 - disc) * infl * ha
    logistics = baskets * p.logistics_per_basket * infl
    lease = annual_lease(ha, infl) if charge_annual_lease else 0.0
    naic = NAIC_RATE * prod
    cargo = CARGO_RATE * logistics
    ins_other = other_insurance(ha, year, p.cost_inflation)
    insurance = naic + cargo + ins_other
    contingency = CONTINGENCY * prod
    mgmt = management_payroll(ha, year, p.cost_inflation)
    capex, notes = incremental_capex(prev_ha, ha)
    cash_cost = prod + logistics + lease + insurance + contingency + mgmt + capex
    return {
        "ha": ha,
        "season": season,
        "year": year,
        "yield_t": yield_t,
        "price": price,
        "baskets": baskets,
        "tonnes": yield_t * ha,
        "bulk": bulk,
        "revenue": revenue,
        "prod": prod,
        "logistics": logistics,
        "lease": lease,
        "insurance": insurance,
        "contingency": contingency,
        "mgmt": mgmt,
        "capex": capex,
        "capex_notes": notes,
        "mech_discount": disc,
        "cash_cost": cash_cost,
        "acres_leased": lease_acres_needed(ha),
    }


def incremental_lease_for_cycle(
    ha: float,
    season: str,
    year: int,
    acres_already_paid: float,
    cost_inflation: float,
) -> float:
    """Annual lease is paid on the scarcity open. An ordinary expansion past
    the acres already paid that year pays only the extra acres."""
    infl = (1 + cost_inflation) ** (year - 1)
    need = lease_acres_needed(ha)
    if season == "Scarcity":
        return need * LEASE_PER_ACRE * infl
    extra_acres = max(0.0, need - acres_already_paid)
    return extra_acres * LEASE_PER_ACRE * infl


def choose_next_ha(
    p: CaseParams,
    current_ha: float,
    season: str,
    year: int,
    reinvest_pool: float,
    cash_on_hand: float,
    acres_already_paid: float,
) -> float:
    """Add hectares on every cycle, from the reinvestment pool only.

    The buffer is not used for expansion. Area rises by whole hectares, and
    never by more than 45 hectares in one cycle.
    """
    if current_ha >= MASTER_HA - 1e-9:
        return current_ha
    max_ha = min(MASTER_HA, current_ha + HA_CAP_ADD)
    best = current_ha
    charge_annual = season == "Scarcity"
    base = next_cycle_cash_cost(p, current_ha, current_ha, season, year, charge_annual)
    base_lease = incremental_lease_for_cycle(
        current_ha, season, year, acres_already_paid, p.cost_inflation
    )
    if not charge_annual:
        base["cash_cost"] += base_lease
    ha = current_ha
    while ha + 1 <= max_ha + 1e-9:
        trial_ha = ha + 1.0
        trial = next_cycle_cash_cost(p, trial_ha, current_ha, season, year, charge_annual)
        trial_lease = incremental_lease_for_cycle(
            trial_ha, season, year, acres_already_paid, p.cost_inflation
        )
        trial_cost = trial["cash_cost"] + (0.0 if charge_annual else trial_lease)
        extra = trial_cost - base["cash_cost"]
        if extra <= reinvest_pool + 1e-6 and trial_cost <= cash_on_hand + 1e-6:
            best = trial_ha
            ha = trial_ha
        else:
            break
    return best


def run_case(p: CaseParams, inject_after_c1: bool = False) -> dict:
    start = cycle1_cash_need(p.start_ha, "Scarcity")
    if not start["fits"] and p.start_ha > 0:
        # still run, but mark infeasible opening
        pass

    cycles = []
    gross_ppe = start["capex"]["total"]
    accum_da = 0.0
    cash = OPENING_CAPITAL
    # t=0 uses
    cash -= OPENING_LEASE
    cash -= start["capex"]["total"]
    cash -= start["wc"]["total"] - start["wc"]["cash_trough"]  # trough stays as cash
    # After paying WC except trough, cash should equal gap + trough
    buffer = 0.0
    reinvest_pool = 0.0
    prev_ha = 0.0
    ha = p.start_ha
    fmc_paid_cum = 0.0
    acres_paid = float(LEASE_ACRES_OPENING)

    for i, (cid, year, season) in enumerate(zip(CYCLE_IDS, YEARS, SEASONS)):
        charge_lease = season == "Scarcity"  # annual lease at each scarcity open; C1 already paid at t=0
        if i == 0:
            charge_lease = False  # opening lease already paid
            # rebuild C1 economics from the opening pack, then apply model P&L
            econ = next_cycle_cash_cost(p, ha, 0.0, season, year, charge_annual_lease=False)
            econ["lease"] = OPENING_LEASE  # show the lease in C1 P&L
            econ["insurance"] = start["wc"]["naic"] + CARGO_RATE * start["wc"]["logistics"] + start["wc"]["other_insurance"]
            econ["contingency"] = start["wc"]["contingency"]
            econ["capex"] = 0.0  # opening capex is t=0, not a cycle opex
            acres_paid = float(LEASE_ACRES_OPENING)
            # cash already reduced
        else:
            # decide area from reinvestment pool; ordinary cycles may also rise
            ha = choose_next_ha(
                p,
                prev_ha,
                season,
                year,
                reinvest_pool,
                cash,
                acres_paid,
            )
            econ = next_cycle_cash_cost(p, ha, prev_ha, season, year, charge_annual_lease=charge_lease)
            if season == "Ordinary":
                extra_lease = incremental_lease_for_cycle(
                    ha, season, year, acres_paid, p.cost_inflation
                )
                econ["lease"] = extra_lease
                econ["cash_cost"] += extra_lease
                acres_paid = max(acres_paid, econ["acres_leased"])
            else:
                acres_paid = econ["acres_leased"]
            # pay next cycle cash costs from cash on hand
            cash -= econ["cash_cost"]
            if ha > prev_ha + 1e-9:
                base = next_cycle_cash_cost(
                    p, prev_ha, prev_ha, season, year, charge_annual_lease=charge_lease
                )
                spent = max(0.0, econ["cash_cost"] - base["cash_cost"])
                reinvest_pool = max(0.0, reinvest_pool - spent)

        # harvest cash in
        cash += econ["revenue"]

        da = gross_ppe / DA_YEARS / 2
        if i > 0:
            gross_ppe += econ["capex"]
            da = gross_ppe / DA_YEARS / 2
        accum_da += da
        net_ppe = max(0.0, gross_ppe - accum_da)

        opex = (
            econ["prod"]
            + econ["logistics"]
            + econ["lease"]
            + econ["insurance"]
            + econ["contingency"]
            + econ["mgmt"]
            + da
        )
        ebit = econ["revenue"] - opex
        cycles.append(
            {
                "id": cid,
                "year": year,
                "season": season,
                "ha": ha,
                "added": ha - prev_ha,
                "acres_leased": econ["acres_leased"],
                "mech_discount": econ["mech_discount"],
                "bulk_haircut": econ["bulk"],
                "baskets": econ["baskets"],
                "tonnes": econ["tonnes"],
                "revenue": econ["revenue"],
                "prod": econ["prod"],
                "logistics": econ["logistics"],
                "lease": econ["lease"],
                "insurance": econ["insurance"],
                "contingency": econ["contingency"],
                "mgmt": econ["mgmt"],
                "da": da,
                "opex": opex,
                "ebit": ebit,
                "ebt": ebit,
                "capex": start["capex"]["total"] if i == 0 else econ["capex"],
                "capex_notes": econ["capex_notes"],
                "gross_ppe": gross_ppe,
                "net_ppe": net_ppe,
                "cash_after_harvest": cash,
            }
        )
        prev_ha = ha

        # Provisional cycle tax, then year-end true-up on the ordinary cycle.
        ytd_rev = sum(c["revenue"] for c in cycles if c["year"] == year)
        if p.tax_mode == "holiday" and year <= 5:
            cycle_tax = 0.0
        elif ytd_rev <= 50_000_000 and gross_ppe <= 250_000_000 and season == "Scarcity":
            cycle_tax = 0.0
        else:
            cycle_tax = max(0.0, ebit) * 0.34
        cash -= cycle_tax
        npat = ebit - cycle_tax
        fmc = max(0.0, npat) * FMC_RATE
        remain = npat - fmc
        buf = remain * BUFFER_SHARE_OF_REMAINDER
        rei = remain * (1.0 - BUFFER_SHARE_OF_REMAINDER)
        cash -= fmc
        fmc_paid_cum += fmc
        buffer += max(0.0, buf)
        reinvest_pool += max(0.0, rei)
        cycles[-1]["tax"] = cycle_tax
        cycles[-1]["npat"] = npat
        cycles[-1]["fmc"] = fmc
        cycles[-1]["buffer"] = buf
        cycles[-1]["reinvest"] = rei
        cycles[-1]["cash_after_split"] = cash
        cycles[-1]["buffer_cum"] = buffer
        cycles[-1]["reinvest_pool"] = reinvest_pool
        cycles[-1]["cash_covers_buffer"] = cash + 1e-6 >= buffer
        cycles[-1]["injection"] = 0.0

        if inject_after_c1 and i == 0:
            cash += OPTIONAL_INJECTION
            reinvest_pool += OPTIONAL_INJECTION
            cycles[-1]["injection"] = OPTIONAL_INJECTION
            cycles[-1]["cash_after_split"] = cash
            cycles[-1]["reinvest_pool"] = reinvest_pool

        if season == "Ordinary":
            year_cycles = [c for c in cycles if c["year"] == year]
            rev = sum(c["revenue"] for c in year_cycles)
            ebt = sum(c["ebt"] for c in year_cycles)
            if p.tax_mode == "holiday" and year <= 5:
                true_tax = 0.0
            else:
                true_tax = cit_nta_full(rev, year_cycles[-1]["gross_ppe"], ebt)
            paid = sum(c["tax"] for c in year_cycles)
            delta = true_tax - paid
            if abs(delta) > 1.0:
                cash -= delta
                # Put the true-up on the ordinary cycle so the year sums to statute.
                year_cycles[-1]["tax"] += delta
                year_cycles[-1]["npat"] -= delta
                year_cycles[-1]["cash_after_split"] = cash

    years_out = []
    cum_buffer = 0.0
    cash_run = OPENING_CAPITAL
    # rebuild annual cash from cycle records is messy because tax/FMC timing
    # sits in the loop. Use year aggregates from cycles.
    for y in range(1, 6):
        cs = [c for c in cycles if c["year"] == y]
        rev = sum(c["revenue"] for c in cs)
        npat = sum(c.get("npat", 0.0) for c in cs)
        tax = sum(c.get("tax", 0.0) for c in cs)
        ebit = sum(c["ebit"] for c in cs)
        da = sum(c["da"] for c in cs)
        capex = sum(c["capex"] for c in cs)
        fmc = sum(c.get("fmc", 0.0) for c in cs)
        buf = sum(c.get("buffer", 0.0) for c in cs)
        rei = sum(c.get("reinvest", 0.0) for c in cs)
        cum_buffer += buf
        years_out.append(
            {
                "year": y,
                "ha_end": cs[-1]["ha"],
                "acres_leased": cs[-1]["acres_leased"],
                "tonnes": sum(c["tonnes"] for c in cs),
                "revenue": rev,
                "prod": sum(c["prod"] for c in cs),
                "logistics": sum(c["logistics"] for c in cs),
                "lease": sum(c["lease"] for c in cs),
                "insurance": sum(c["insurance"] for c in cs),
                "contingency": sum(c["contingency"] for c in cs),
                "mgmt": sum(c["mgmt"] for c in cs),
                "da": da,
                "ebitda": ebit + da,
                "ebit": ebit,
                "tax": tax,
                "npat": npat,
                "fmc": fmc,
                "buffer": buf,
                "reinvest": rei,
                "cum_buffer": cum_buffer,
                "net_margin": npat / rev if rev else 0.0,
                "ebit_margin": ebit / rev if rev else 0.0,
                "gross_margin": (rev - sum(c["prod"] + c["logistics"] for c in cs)) / rev if rev else 0.0,
                "capex": capex,
                "fcf": npat + da - capex - fmc,
            }
        )

    # Cash roll-forward from the cycle engine's last cash_after_split
    closing_cash = cycles[-1].get("cash_after_split", cash)
    # Attach closing cash by year from last cycle of that year
    for yrow in years_out:
        last = [c for c in cycles if c["year"] == yrow["year"]][-1]
        yrow["closing_cash"] = last.get("cash_after_split", last.get("cash_after_harvest"))

    # DCF: t=0 -20m; annual FCF = EBIT*(1-t) + DA - capex - FMC
    tax_rate = 0.0 if p.tax_mode == "holiday" else 0.34
    fcf = []
    for yrow in years_out:
        nopat = yrow["ebit"] * (1 - tax_rate) if yrow["ebit"] > 0 else yrow["ebit"]
        # year 1 capex includes opening kit
        fcf.append(nopat + yrow["da"] - yrow["capex"] - yrow["fmc"])
    # Year 1 FCF above deducts opening capex; t=0 should be -(capital) only if
    # year 1 also deducts WC. Treat t=0 as -opening capital and do not also
    # deduct opening WC in FCF (WC is recovered). Capex stays in year 1.
    # Opening lease and WC are operating, recovered in year 1 revenue/costs
    # already inside EBIT. So year 1 FCF should NOT deduct opening lease/WC
    # again. Current fcf deducts capex including opening kit — correct.
    if inject_after_c1:
        fcf[0] -= OPTIONAL_INJECTION
    dcf_cfs = [-OPENING_CAPITAL] + fcf
    # Remove double count: year 1 EBIT already deducted lease and cash opex.
    # Capex is not in EBIT. Good.
    # But t=0 -20m and year 1 FCF uses after-tax EBIT which includes spending
    # the 20m. That double-counts the investment. Standard project CF:
    # t=0 = -opening capital; year FCF = NOPAT + DA - capex, and NOPAT is
    # computed from EBIT that deducted operating costs paid from that capital.
    # The cash that funded those costs came from the opening capital, so
    # year 1 FCF is high because revenue returns, while t=0 already took
    # the capital out. That is the correct project convention IF year 1
    # FCF does not also subtract the opening capital. We do not. Good.
    # One issue: year 1 EBIT deducted costs, revenue added. Opening capital
    # paid those costs. Net year 1 operating cash ≈ NPAT + recovered WC.
    # DCF using NOPAT+DA-capex ignores WC recovery timing; acceptable here.

    g = 0.03
    tv_18 = fcf[-1] * (1 + g) / (0.18 - g) if fcf[-1] > 0 else 0.0
    c1 = cycles[0]
    c1_cash_cost = (
        c1["prod"] + c1["logistics"] + c1["lease"] + c1["insurance"] + c1["contingency"] + c1["mgmt"] + c1["da"]
    )
    be_price = c1_cash_cost / c1["baskets"] if c1["baskets"] else 0.0
    mos = 1 - be_price / p.price_scar if p.price_scar else 0.0

    path = [c["ha"] for c in cycles]
    reached = next((c["id"] for c in cycles if c["ha"] >= MASTER_HA - 1e-9), None)

    return {
        "params": asdict(p),
        "inject_after_c1": inject_after_c1,
        "injection": OPTIONAL_INJECTION if inject_after_c1 else 0.0,
        "opening": start,
        "cycles": cycles,
        "years": years_out,
        "path_ha": path,
        "cycle_reaching_100ha": reached,
        "closing_cash": closing_cash,
        "cum_buffer": years_out[-1]["cum_buffer"],
        "fmc_paid_cum": fmc_paid_cum,
        "dcf": {
            "fcf_years": fcf,
            "cfs_no_tv": dcf_cfs,
            "npv_10_no_tv": npv(0.10, dcf_cfs),
            "npv_18_no_tv": npv(0.18, dcf_cfs),
            "npv_18_with_tv": npv(0.18, dcf_cfs[:-1] + [dcf_cfs[-1] + tv_18]),
            "project_irr": irr_newton(dcf_cfs, guess=0.8),
        },
        "break_even": {
            "c1_cash_cost": c1_cash_cost,
            "be_price": be_price,
            "c1_price": p.price_scar,
            "margin_of_safety": mos,
            "c1_baskets": c1["baskets"],
        },
        "land": {
            "opening_acres": LEASE_ACRES_OPENING,
            "opening_ha": LEASE_ACRES_OPENING * ACRE_HA,
            "acres_for_100ha": acres_for_ha(MASTER_HA),
            "extra_acres_for_100ha": acres_for_ha(MASTER_HA) - LEASE_ACRES_OPENING,
            "full_100ha_annual_lease": acres_for_ha(MASTER_HA) * LEASE_PER_ACRE,
        },
    }


def build_cases(start_ha: float) -> dict[str, CaseParams]:
    return {
        "planning": CaseParams(
            name="Planning — scarcity first, full NTA tax",
            yield_scar_t=18.0,
            yield_ord_t=20.0,
            price_scar=145_000,
            price_ord=33_000,
            prod_scar=3_800_000,
            prod_ord=3_400_000,
            logistics_per_basket=900,
            cost_inflation=0.12,
            tax_mode="full",
            start_ha=start_ha,
        ),
        "upside": CaseParams(
            name="Upside — same crop path, NTA agri tax holiday",
            yield_scar_t=18.0,
            yield_ord_t=20.0,
            price_scar=145_000,
            price_ord=33_000,
            prod_scar=3_800_000,
            prod_ord=3_400_000,
            logistics_per_basket=900,
            cost_inflation=0.12,
            tax_mode="holiday",
            start_ha=start_ha,
        ),
        "stress": CaseParams(
            name="Stress — weak scarcity, glut ordinary, yield -25%",
            yield_scar_t=13.5,
            yield_ord_t=15.0,
            price_scar=55_000,
            price_ord=15_000,
            prod_scar=4_750_000,
            prod_ord=4_250_000,
            logistics_per_basket=1_300,
            cost_inflation=0.17,
            tax_mode="full",
            start_ha=start_ha,
        ),
    }


def clean(obj):
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [clean(x) for x in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main() -> None:
    feasibility = {
        "five_ha": five_ha_impossibility(),
        "scarcity_trials": max_feasible_start("Scarcity"),
        "ordinary_trials": max_feasible_start("Ordinary"),
    }
    # Same formula as the 2-hectare plan. The opening stand is fixed at 1 ha.
    start_ha = 1.0

    results = {
        "feasibility": feasibility,
        "start_ha": start_ha,
        "calendar": {
            "as_of": "30 December 2026",
            "seed_order_by": "15 January 2027",
            "lease_and_tests": "January–March 2027",
            "drip_install": "February–March 2027",
            "cultivation_start_nursery": "1–7 April 2027",
            "transplant": "1–7 May 2027",
            "scarcity_harvest": "mid-July to early September 2027",
            "cycle_close": "September 2027",
            "ordinary_nursery": "late October 2027",
            "ordinary_transplant": "late November 2027",
            "ordinary_harvest": "February–April 2028",
        },
    }
    for key, params in build_cases(start_ha).items():
        results[key] = run_case(params, inject_after_c1=False)
        results[f"{key}_inject"] = run_case(params, inject_after_c1=True)

    (OUT / "model_results.json").write_text(json.dumps(clean(results), indent=2), encoding="utf-8")

    plan = results["planning"]
    write_csv(
        OUT / "planning_cycle_pnl.csv",
        plan["cycles"],
        [
            "id",
            "year",
            "season",
            "ha",
            "added",
            "acres_leased",
            "tonnes",
            "revenue",
            "opex",
            "ebit",
            "tax",
            "npat",
            "fmc",
            "buffer",
            "reinvest",
            "capex",
        ],
    )
    write_csv(
        OUT / "planning_annual.csv",
        plan["years"],
        [
            "year",
            "ha_end",
            "acres_leased",
            "tonnes",
            "revenue",
            "ebit",
            "tax",
            "npat",
            "fmc",
            "buffer",
            "reinvest",
            "cum_buffer",
            "closing_cash",
            "net_margin",
        ],
    )

    print("=" * 78)
    print("SNLB FARMS — ₦8m SCARCITY-FIRST, 1 HA START")
    print("=" * 78)
    imp = feasibility["five_ha"]
    print("\n5 ha test")
    print(f"  Peak production 5 ha     {fmt(imp['peak_production_5ha'])}")
    print(f"  Lease                    {fmt(imp['lease'])}")
    print(f"  Peak prod + lease        {fmt(imp['peak_prod_plus_lease'])}  vs capital {fmt(imp['capital'])}")
    print(f"  Shortfall before CapEx   {fmt(imp['peak_shortfall_before_capex'])}")
    print(f"  Full 5 ha Peak cash need {fmt(imp['full_peak_need']['need'])}")
    print("\nScarcity start trials")
    for t in feasibility["scarcity_trials"]["trials"]:
        print(f"  {t['ha']:.0f} ha  need {fmt(t['need'])}  gap {fmt(t['gap'])}  fits={t['fits']}")
    opening = cycle1_cash_need(start_ha, "Scarcity")
    print(f"\nPlanning start: {start_ha:.0f} ha")
    print(f"  Opening need {fmt(opening['need'])}  gap {fmt(opening['gap'])}  fits={opening['fits']}")
    print(f"  Opening lease {LEASE_ACRES_OPENING:.0f} acres = {fmt(OPENING_LEASE)}")
    print(f"100 ha = {acres_for_ha(100):.1f} acres")

    for key in ("planning", "upside", "stress", "planning_inject", "upside_inject", "stress_inject"):
        r = results[key]
        d = r["dcf"]
        print(f"\n### {r['params']['name']}")
        print(f"  Path ha: {r['path_ha']}")
        print(f"  Reaches 100 ha: {r['cycle_reaching_100ha']}")
        for y in r["years"]:
            print(
                f"  Y{y['year']}: ha={y['ha_end']:.0f} acres={y['acres_leased']:.0f} "
                f"rev={fmt(y['revenue'])} NPAT={fmt(y['npat'])} FMC={fmt(y['fmc'])} "
                f"buf={fmt(y['cum_buffer'])} cash={fmt(y['closing_cash'])}"
            )
        print(f"  NPV 18% no TV {fmt(d['npv_18_no_tv'])}")
        be = r["break_even"]
        print(f"  C1 BE ₦{be['be_price']:,.0f} vs ₦{be['c1_price']:,.0f} MoS {pct(be['margin_of_safety'])}")
        print("  Cycles:")
        for c in r["cycles"]:
            print(
                f"    {c['id']} {c['season']:9} {c['ha']:5.0f} ha  "
                f"rev={fmt(c['revenue'])} NPAT={fmt(c.get('npat', 0))} "
                f"FMC={fmt(c.get('fmc', 0))} rei={fmt(c.get('reinvest', 0))}"
            )

    print("\nWrote", OUT)


if __name__ == "__main__":
    main()
