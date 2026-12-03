#!/usr/bin/env python3
"""Plants the flaws of flaws.yaml into the generated dataset.

The script never generates data: it reads the workbooks that generate.py wrote, applies
every flaw of the catalogue, writes the files back in place and leaves flaws-applied.yaml
behind - the answer key, listing the keys of the rows it touched.

With --only S1,V4 it plants just the flaws named, on the same rows a full run would use.

Run generate.py to get the clean data back.
"""

from __future__ import annotations

import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import load_workbook

from generate import OUT, SEED, resolve_today, use_shared_strings

CATALOGUE = Path(__file__).resolve().parent / "flaws.yaml"
ANSWER_KEY = OUT / "flaws-applied.yaml"

# The flaws that need a particular kind of row choose first. A flaw that needs a claim on a
# cancelled policy, or a policy with no claim at all, has few candidates; the ones that take
# any row would otherwise leave it nothing to choose from.
APPLY_ORDER = ["D6", "D5",
               "B1", "B5", "B4", "B9", "B3", "B10", "B2", "B6", "B12", "B8", "B13", "B7", "B11",
               "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8",
               "S3", "S1", "S2"]

MISSING_POLICY = "POL-2019-000901"
MISSING_VIN = "ZZ9XX88W7KK654321"
MISSING_CLAIM = "CLM-2019-09901"


def load_catalogue(path: Path) -> list[dict]:
    """Reads the flaw catalogue.

    A hand-written reader on purpose: the catalogue is a flat list of key and value pairs,
    and the scripts then need no YAML library beside openpyxl.
    """
    entries: list[dict] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("- "):
            entries.append({})
            line = line[2:]
        key, _, value = line.partition(":")
        entries[-1][key.strip()] = value.strip().strip("'\"")
    return entries


class Table:
    """One worksheet, addressable by column name, with the rows it has to lose or gain."""

    def __init__(self, worksheet, key_column: str):
        self.worksheet = worksheet
        headers = [cell.value for cell in worksheet[1]]
        self.column = {name: index + 1 for index, name in enumerate(headers)}
        self.formats = {name: worksheet.cell(2, index + 1).number_format
                        for index, name in enumerate(headers)}
        self.rows = []
        for number in range(2, worksheet.max_row + 1):
            row = {name: as_date(worksheet.cell(number, self.column[name]).value) for name in headers}
            row["_row"] = number
            self.rows.append(row)
        self.by_key = {row[key_column]: row for row in self.rows}
        self.deleted: set[int] = set()

    def set(self, row: dict, column: str, value, number_format: str | None = None) -> None:
        cell = self.worksheet.cell(row["_row"], self.column[column])
        cell.value = value
        cell.number_format = number_format or self.formats[column]
        row[column] = value

    def append(self, values: dict) -> None:
        number = self.worksheet.max_row + 1
        for name, position in self.column.items():
            cell = self.worksheet.cell(number, position)
            cell.value = values.get(name)
            cell.number_format = self.formats[name]

    def delete(self, row: dict) -> None:
        self.deleted.add(row["_row"])

    def rename_column(self, column: str, header: str) -> None:
        self.worksheet.cell(1, self.column[column]).value = header

    def drop_column(self, column: str) -> None:
        # The column map is stale afterwards, so a column is dropped once every other flaw of
        # the sheet is planted. Row numbers are untouched, so rows can still be deleted after.
        self.worksheet.delete_cols(self.column[column])
        del self.column[column]

    def apply_deletions(self) -> None:
        # From the bottom up, so the rows still to delete keep their numbers.
        for number in sorted(self.deleted, reverse=True):
            self.worksheet.delete_rows(number)
        self.deleted.clear()


def as_date(value):
    return value.date() if isinstance(value, datetime) else value


class Dataset:
    """The generated files, plus what every flaw has already taken."""

    def __init__(self, today: date, plan: dict[str, list[list[int]]] | None = None):
        self.today = today
        self.rng = random.Random(SEED)
        # plan is set when only some flaws are planted: it says which worksheet rows every
        # pick took in a full run, so a flaw lands on the same rows either way.
        self.plan = plan
        self.picks: dict[str, list[list[int]]] = {}
        # The three exports, never Reference_Tables.xlsx: the code lists and the expected
        # columns are the yardstick the tests hold the exports against, so they stay clean.
        self.books = {name: load_workbook(OUT / name)
                      for name in ("PolicyAdmin_Export.xlsx", "Claims_Export.xlsx", "Agency_Extract.xlsx")}
        policy_admin = self.books["PolicyAdmin_Export.xlsx"]
        claims_export = self.books["Claims_Export.xlsx"]
        self.policyholders = Table(policy_admin["Policyholders"], "PolicyholderId")
        self.policies = Table(policy_admin["Policies"], "PolicyNumber")
        self.vehicles = Table(policy_admin["Vehicles"], "VIN")
        self.coverages = Table(policy_admin["Coverages"], "CoverageId")
        self.claims = Table(claims_export["Claims"], "Claim No")
        self.payments = Table(claims_export["Payments"], "Payment Id")
        self.agents = Table(self.books["Agency_Extract.xlsx"]["Agents"], "Agent Code")
        self.tables = [self.policyholders, self.policies, self.vehicles, self.coverages,
                       self.claims, self.payments, self.agents]

        self.claims_of: dict[str, list[dict]] = {}
        self.coverages_of: dict[str, list[dict]] = {}
        self.payments_of: dict[str, list[dict]] = {}
        self.policies_of_agent: dict[str, list[dict]] = {}
        for claim in self.claims.rows:
            self.claims_of.setdefault(claim["Policy No"], []).append(claim)
        for coverage in self.coverages.rows:
            self.coverages_of.setdefault(coverage["PolicyNumber"], []).append(coverage)
        for payment in self.payments.rows:
            self.payments_of.setdefault(payment["Claim No"], []).append(payment)
        for policy in self.policies.rows:
            self.policies_of_agent.setdefault(policy["AgentCode"], []).append(policy)

        # Rows that make the data look current are never touched: without them the freshness
        # test would fail, and that failure belongs to no flaw.
        self.taken: set[tuple[str, str]] = set()
        self.reserved_policies: set[str] = set()
        for policy in self.policies.rows:
            if policy["EffectiveDate"] >= today - timedelta(days=14):
                self.reserved_policies.add(policy["PolicyNumber"])
        for claim in self.claims.rows:
            if claim["ReportDate"] >= today - timedelta(days=7):
                self.taken.add(("Claims", claim["Claim No"]))
        for payment in self.payments.rows:
            if payment["PaymentDate"] >= today - timedelta(days=7):
                self.taken.add(("Payments", payment["Payment Id"]))
                self.taken.add(("Claims", payment["Claim No"]))

    # -- picking ---------------------------------------------------------------------------

    def free(self, table: str, key: str) -> bool:
        return (table, key) not in self.taken

    def take(self, table: str, key: str) -> None:
        self.taken.add((table, key))

    def policy_free(self, policy_number: str) -> bool:
        return policy_number not in self.reserved_policies

    def reserve(self, policy_number: str) -> None:
        self.reserved_policies.add(policy_number)

    def pick(self, flaw_id: str, candidates: list, count: int) -> list:
        taken_before = self.picks.setdefault(flaw_id, [])
        if self.plan is not None:
            wanted = self.plan[flaw_id][len(taken_before)]
            available = {row["_row"]: row for row in candidates}
            missing = [number for number in wanted if number not in available]
            if missing:
                raise SystemExit(f"Flaw {flaw_id}: the rows a full run picks ({missing}) are not "
                                 f"among its candidates. Generate the data again.")
            chosen = [available[number] for number in wanted]
        else:
            if len(candidates) < count:
                raise SystemExit(f"Flaw {flaw_id}: only {len(candidates)} rows fit its conditions, "
                                 f"{count} are needed. Generate the data again or lower its row count.")
            chosen = self.rng.sample(candidates, count)
        taken_before.append([row["_row"] for row in chosen])
        return chosen

    def free_policies(self, condition=lambda policy: True) -> list[dict]:
        return [policy for policy in self.policies.rows
                if self.policy_free(policy["PolicyNumber"]) and condition(policy)]

    def free_claims(self, condition=lambda claim: True) -> list[dict]:
        return [claim for claim in self.claims.rows
                if self.free("Claims", claim["Claim No"])
                and self.policy_free(claim["Policy No"])
                and condition(claim)]

    def claim_policy(self, claim: dict) -> dict:
        return self.policies.by_key[claim["Policy No"]]


def flaw_d6(data: Dataset, rows: int) -> list[str]:
    candidates = [agent for agent in data.agents.rows
                  if len(data.policies_of_agent.get(agent["Agent Code"], [])) > 0]
    keys = []
    for agent in data.pick("D6", candidates, rows):
        data.agents.set(agent, "Agent Code", agent["Agent Code"] + " ")
        for policy in data.policies_of_agent[agent["Agent Code"].strip()]:
            data.reserve(policy["PolicyNumber"])
        keys.append(agent["Agent Code"].strip())
    return keys


def flaw_d5(data: Dataset, rows: int) -> list[str]:
    keys = []
    for claim in data.pick("D5", data.free_claims(), rows):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        data.claims.set(claim, "Policy No", claim["Policy No"].lower())
        keys.append(claim["Claim No"])
    return keys


def flaw_b1(data: Dataset, rows: int) -> list[str]:
    keys = []
    for number, claim in enumerate(data.pick("B1", data.free_claims(), rows), start=1):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        data.claims.set(claim, "Policy No", f"{MISSING_POLICY[:-1]}{number}")
        data.claims.set(claim, "VIN", f"{MISSING_VIN[:-1]}{number}")
        keys.append(claim["Claim No"])
    return keys


def flaw_b5(data: Dataset, rows: int) -> list[str]:
    def cancelled_long_ago(claim):
        policy = data.claim_policy(claim)
        cancellation = policy["CancellationDate"]
        return (cancellation is not None
                and cancellation + timedelta(days=11) <= data.today - timedelta(days=14)
                and cancellation + timedelta(days=10) <= policy["ExpirationDate"])

    keys = []
    for claim in data.pick("B5", data.free_claims(cancelled_long_ago), rows):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        loss = data.claim_policy(claim)["CancellationDate"] + timedelta(days=10)
        data.claims.set(claim, "LossDate", loss)
        if claim["ReportDate"] < loss:
            data.claims.set(claim, "ReportDate", loss + timedelta(days=1))
        keys.append(claim["Claim No"])
    return keys


def flaw_b4(data: Dataset, rows: int) -> list[str]:
    keys = []
    for claim in data.pick("B4", data.free_claims(), rows):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        effective = data.claim_policy(claim)["EffectiveDate"]
        data.claims.set(claim, "LossDate", effective - timedelta(days=45))
        keys.append(claim["Claim No"])
    return keys


def flaw_b9(data: Dataset, rows: int) -> list[str]:
    all_types = ["Liability", "Collision", "Comprehensive", "PersonalInjury"]

    def partly_covered(claim):
        covered = {c["CoverageType"] for c in data.coverages_of[claim["Policy No"]]}
        return len(covered) < len(all_types)

    keys = []
    for claim in data.pick("B9", data.free_claims(partly_covered), rows):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        covered = {c["CoverageType"] for c in data.coverages_of[claim["Policy No"]]}
        data.claims.set(claim, "ClaimType", sorted(set(all_types) - covered)[0])
        keys.append(claim["Claim No"])
    return keys


def flaw_b3(data: Dataset, rows: int) -> list[str]:
    keys = []
    for claim in data.pick("B3", data.free_claims(), rows):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        donors = [vehicle for vehicle in data.vehicles.rows
                  if data.policy_free(vehicle["PolicyNumber"])]
        donor = data.pick("B3", donors, 1)[0]
        data.reserve(donor["PolicyNumber"])
        data.claims.set(claim, "VIN", donor["VIN"])
        keys.append(claim["Claim No"])
    return keys


def flaw_b10(data: Dataset, rows: int) -> list[str]:
    # Older claims only: a closed claim settled this week without a payment would also be the
    # newest row of the payment sheet, which the freshness test watches.
    def settled_long_ago(claim):
        return (claim["Status"] == "Closed"
                and (data.today - claim["ReportDate"]).days > 30
                and data.payments_of.get(claim["Claim No"])
                and all(data.free("Payments", payment["Payment Id"])
                        for payment in data.payments_of[claim["Claim No"]]))

    keys = []
    for claim in data.pick("B10", data.free_claims(settled_long_ago), rows - 1):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        for payment in data.payments_of[claim["Claim No"]]:
            data.take("Payments", payment["Payment Id"])
            data.payments.delete(payment)
        keys.append(claim["Claim No"])

    denied = data.free_claims(lambda claim: claim["Status"] == "Denied")
    claim = data.pick("B10", denied, 1)[0]
    data.take("Claims", claim["Claim No"])
    data.reserve(claim["Policy No"])
    last_id = max(payment["Payment Id"] for payment in data.payments.rows)
    paid = min(claim["ReportDate"] + timedelta(days=9), data.today)
    data.payments.append({"Payment Id": f"PAY-{int(last_id[4:]) + 1:06d}",
                          "Claim No": claim["Claim No"],
                          "PaymentDate": paid,
                          "Amount": 640.00,
                          "PaymentType": "Indemnity"})
    keys.append(claim["Claim No"])
    return keys


def flaw_b2(data: Dataset, rows: int) -> list[str]:
    # From claims that keep at least one other payment, so that no claim loses all of them -
    # that is what B10 is for.
    candidates = [payment for payment in data.payments.rows
                  if data.free("Payments", payment["Payment Id"])
                  and len(data.payments_of[payment["Claim No"]]) > 1
                  and data.free("Claims", payment["Claim No"])]
    keys = []
    for number, payment in enumerate(data.pick("B2", candidates, rows), start=1):
        data.take("Payments", payment["Payment Id"])
        data.take("Claims", payment["Claim No"])
        data.payments.set(payment, "Claim No", f"{MISSING_CLAIM[:-1]}{number}")
        keys.append(payment["Payment Id"])
    return keys


def flaw_b6(data: Dataset, rows: int) -> list[str]:
    def payable_twice(claim):
        indemnity = [payment for payment in data.payments_of.get(claim["Claim No"], [])
                     if payment["PaymentType"] == "Indemnity"
                     and data.free("Payments", payment["Payment Id"])]
        limits = [coverage["CoverageLimit"] for coverage in data.coverages_of[claim["Policy No"]]
                  if coverage["CoverageType"] == claim["ClaimType"]]
        return len(indemnity) >= rows and limits and limits[0] <= 50000

    claim = data.pick("B6", data.free_claims(payable_twice), 1)[0]
    data.take("Claims", claim["Claim No"])
    data.reserve(claim["Policy No"])
    limit = [coverage["CoverageLimit"] for coverage in data.coverages_of[claim["Policy No"]]
             if coverage["CoverageType"] == claim["ClaimType"]][0]
    keys = []
    indemnity = [payment for payment in data.payments_of[claim["Claim No"]]
                 if payment["PaymentType"] == "Indemnity"]
    for payment in indemnity[:rows]:
        data.take("Payments", payment["Payment Id"])
        data.payments.set(payment, "Amount", round(limit * 0.7, 2))
        keys.append(payment["Payment Id"])
    # The failing test reports the claim, so the answer key leads with it.
    return [f"{claim['Claim No']} ({' '.join(keys)})"]


def flaw_b12(data: Dataset, rows: int) -> list[str]:
    # Policies with no claims: with the dates swapped, every claim of the policy would fall
    # outside the term and fail the loss date test as well.
    candidates = data.free_policies(lambda p: not data.claims_of.get(p["PolicyNumber"]))
    keys = []
    for policy in data.pick("B12", candidates, rows):
        data.reserve(policy["PolicyNumber"])
        effective, expiration = policy["EffectiveDate"], policy["ExpirationDate"]
        data.policies.set(policy, "EffectiveDate", expiration)
        data.policies.set(policy, "ExpirationDate", effective)
        keys.append(policy["PolicyNumber"])
    return keys


def flaw_b8(data: Dataset, rows: int) -> list[str]:
    keys = []
    for policy in data.pick("B8", data.free_policies(), rows):
        data.reserve(policy["PolicyNumber"])
        coverage = data.coverages_of[policy["PolicyNumber"]][0]
        data.take("Coverages", coverage["CoverageId"])
        data.coverages.set(coverage, "Premium", round(coverage["Premium"] + 50.0, 2))
        # The failing test reports the policy; the coverage that carries the flaw follows it.
        keys.append(f"{policy['PolicyNumber']} ({coverage['CoverageId']})")
    return keys


def flaw_b13(data: Dataset, rows: int) -> list[str]:
    candidates = [coverage for coverage in data.coverages.rows
                  if coverage["CoverageType"] == "Collision"
                  and data.policy_free(coverage["PolicyNumber"])]
    keys = []
    for coverage in data.pick("B13", candidates, rows):
        data.reserve(coverage["PolicyNumber"])
        data.take("Coverages", coverage["CoverageId"])
        data.coverages.set(coverage, "Deductible", coverage["CoverageLimit"] + 250.0)
        keys.append(coverage["CoverageId"])
    return keys


def flaw_b7(data: Dataset, rows: int) -> list[str]:
    candidates = [coverage for coverage in data.coverages.rows
                  if data.policy_free(coverage["PolicyNumber"]) and coverage["Deductible"] > 0]
    keys = []
    for coverage in data.pick("B7", candidates, rows):
        data.reserve(coverage["PolicyNumber"])
        data.take("Coverages", coverage["CoverageId"])
        data.coverages.set(coverage, "Deductible", -coverage["Deductible"])
        keys.append(coverage["CoverageId"])
    return keys


def flaw_b11(data: Dataset, rows: int) -> list[str]:
    total = round(sum(coverage["Premium"] for coverage in data.coverages.rows
                      if coverage["_row"] not in data.coverages.deleted), 2)
    data.coverages.append({"CoverageId": "TOTAL", "Premium": total})
    return ["TOTAL"]


def flaw_v1(data: Dataset, rows: int) -> list[str]:
    # Policies with no claims, so that a claim of a duplicated policy is not listed twice by
    # the tests that join claims to policies.
    candidates = data.free_policies(lambda p: not data.claims_of.get(p["PolicyNumber"]))
    keys = []
    for policy in data.pick("V1", candidates, rows):
        data.reserve(policy["PolicyNumber"])
        data.policies.append({name: value for name, value in policy.items() if name != "_row"})
        keys.append(policy["PolicyNumber"])
    return keys


def flaw_v2(data: Dataset, rows: int) -> list[str]:
    candidates = data.free_policies(lambda p: not data.claims_of.get(p["PolicyNumber"]))
    keys = []
    for policy in data.pick("V2", candidates, rows):
        data.reserve(policy["PolicyNumber"])
        copy = {name: value for name, value in policy.items() if name != "_row"}
        copy["PaymentFrequency"] = "Monthly" if policy["PaymentFrequency"] == "Annual" else "Annual"
        data.policies.append(copy)
        keys.append(policy["PolicyNumber"])
    return keys


def flaw_v3(data: Dataset, rows: int) -> list[str]:
    written = {"Active": ["active", "ACTIVE "], "Cancelled": [" Cancelled"]}
    keys = []
    for status, variants in written.items():
        candidates = data.free_policies(lambda p, status=status: p["Status"] == status)
        chosen = data.pick("V3", candidates, rows // 3 * len(variants))
        for number, policy in enumerate(chosen):
            data.reserve(policy["PolicyNumber"])
            data.policies.set(policy, "Status", variants[number % len(variants)])
            keys.append(policy["PolicyNumber"])
    return keys


def flaw_v4(data: Dataset, rows: int) -> list[str]:
    # Only where the policy has no Comprehensive claim: a misspelt type on a policy that has
    # one would leave that claim uncovered, which is another flaw's test.
    def spare(coverage):
        if coverage["CoverageType"] != "Comprehensive":
            return False
        claims = data.claims_of.get(coverage["PolicyNumber"], [])
        return (data.policy_free(coverage["PolicyNumber"])
                and not any(claim["ClaimType"] == "Comprehensive" for claim in claims))

    variants = ["Comprehensiv", "COMP", "comprehensive "]
    keys = []
    candidates = [coverage for coverage in data.coverages.rows if spare(coverage)]
    for number, coverage in enumerate(data.pick("V4", candidates, rows)):
        data.reserve(coverage["PolicyNumber"])
        data.take("Coverages", coverage["CoverageId"])
        data.coverages.set(coverage, "CoverageType", variants[number % len(variants)])
        keys.append(coverage["CoverageId"])
    return keys


def flaw_v5(data: Dataset, rows: int) -> list[str]:
    variants = ["NORTH", "north", "N."]
    candidates = [holder for holder in data.policyholders.rows
                  if holder["Region"] == "North" and data.free("Policyholders", holder["PolicyholderId"])]
    keys = []
    for number, holder in enumerate(data.pick("V5", candidates, rows)):
        data.take("Policyholders", holder["PolicyholderId"])
        data.policyholders.set(holder, "Region", variants[number % len(variants)])
        keys.append(holder["PolicyholderId"])
    return keys


def flaw_v6(data: Dataset, rows: int) -> list[str]:
    candidates = [payment for payment in data.payments.rows
                  if data.free("Payments", payment["Payment Id"])
                  and data.free("Claims", payment["Claim No"])]
    keys = []
    for payment in data.pick("V6", candidates, rows):
        data.take("Payments", payment["Payment Id"])
        data.payments.set(payment, "Amount", f"€{payment['Amount']:,.2f}", number_format="@")
        keys.append(payment["Payment Id"])
    return keys


def flaw_v7(data: Dataset, rows: int) -> list[str]:
    keys = []
    for claim in data.pick("V7", data.free_claims(), rows):
        data.take("Claims", claim["Claim No"])
        data.reserve(claim["Policy No"])
        data.claims.set(claim, "LossDate", None)
        keys.append(claim["Claim No"])
    return keys


def flaw_v8(data: Dataset, rows: int) -> list[str]:
    variants = ["N/A", "-", "NULL"]
    candidates = [holder for holder in data.policyholders.rows
                  if data.free("Policyholders", holder["PolicyholderId"])]
    keys = []
    for number, holder in enumerate(data.pick("V8", candidates, rows)):
        data.take("Policyholders", holder["PolicyholderId"])
        data.policyholders.set(holder, "Email", variants[number % len(variants)])
        keys.append(holder["PolicyholderId"])
    return keys


def flaw_s3(data: Dataset, rows: int) -> list[str]:
    # Vehicles with no claim: a shortened VIN on a claimed vehicle would also break the join
    # that matches a claim to its vehicle, and that test belongs to another flaw.
    claimed = {claim["VIN"] for claim in data.claims.rows}
    candidates = [vehicle for vehicle in data.vehicles.rows
                  if data.policy_free(vehicle["PolicyNumber"]) and vehicle["VIN"] not in claimed]
    keys = []
    for vehicle in data.pick("S3", candidates, rows):
        data.reserve(vehicle["PolicyNumber"])
        data.vehicles.set(vehicle, "VIN", vehicle["VIN"][:-1])
        keys.append(vehicle["VIN"])
    return keys


def flaw_s1(data: Dataset, columns: int) -> list[str]:
    data.policyholders.rename_column("PostalCode", "PostCode")
    return ["PostalCode written as PostCode"]


def flaw_s2(data: Dataset, columns: int) -> list[str]:
    data.claims.drop_column("Description")
    return ["Description"]


FLAWS = {"V1": flaw_v1, "V2": flaw_v2, "V3": flaw_v3, "V4": flaw_v4, "V5": flaw_v5,
         "V6": flaw_v6, "V7": flaw_v7, "V8": flaw_v8,
         "B1": flaw_b1, "B2": flaw_b2, "B3": flaw_b3, "B4": flaw_b4, "B5": flaw_b5,
         "B6": flaw_b6, "B7": flaw_b7, "B8": flaw_b8, "B9": flaw_b9, "B10": flaw_b10,
         "B11": flaw_b11, "B12": flaw_b12, "B13": flaw_b13,
         "D5": flaw_d5,
         "D6": flaw_d6,
         "S1": flaw_s1, "S2": flaw_s2, "S3": flaw_s3}


def chosen_flaws(catalogue: list[dict], only: list[str] | None) -> list[dict]:
    """The flaws to plant, always in catalogue order whatever order --only names them in."""
    known = [entry["id"] for entry in catalogue]
    if only is None:
        return list(catalogue)
    unknown = [flaw_id for flaw_id in only if flaw_id not in known]
    if unknown:
        sys.exit(f"--only: {', '.join(unknown)} is not a flaw. The catalogue holds "
                 f"{', '.join(known)}.")
    return [entry for entry in catalogue if entry["id"] in only]


def full_run_rows(today: date, catalogue: list[dict]) -> dict[str, list[list[int]]]:
    """Which worksheet rows a full run picks, flaw by flaw.

    A flaw chooses among the rows the flaws before it left alone, so planting one flaw on
    its own would land it somewhere else. The whole catalogue is therefore rehearsed on a
    throw-away copy of the data first; nothing is written, and the rows it picked are then
    replayed. Dropping a flaw only frees rows, so every rehearsed row is still available.
    """
    rehearsal = Dataset(today)
    for flaw_id in APPLY_ORDER:
        flaw = next(entry for entry in catalogue if entry["id"] == flaw_id)
        FLAWS[flaw_id](rehearsal, int(flaw["rows"]))
    return rehearsal.picks


def parse_only(arguments: list[str]) -> list[str] | None:
    """Reads --only S1,V4 - the ids may be separated by commas or spaces, in any order."""
    if not arguments:
        return None
    if arguments[0] != "--only" or len(arguments) < 2:
        sys.exit("Usage: make_it_bad.py [--only ID[,ID...]]  (for example: --only S1,V4)")
    listed = [flaw_id.strip().upper()
              for argument in arguments[1:] for flaw_id in argument.split(",")]
    return [flaw_id for flaw_id in listed if flaw_id]


def write_answer_key(path: Path, today: date, catalogue: list[dict], keys: dict[str, list[str]]) -> None:
    lines = ["# The answer key: what make_it_bad.py planted, and in which rows.",
             "# Look a failing test up by its name to see which rows it must report.",
             f"generated_for: {today.isoformat()}",
             "flaws:"]
    for flaw in catalogue:
        lines.append(f"- id: {flaw['id']}")
        for field in ("description", "target", "change", "test"):
            lines.append(f"  {field}: '{flaw[field].replace(chr(39), chr(39) * 2)}'")
        lines.append("  keys: [" + ", ".join(sorted(keys[flaw["id"]])) + "]")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    only = parse_only(sys.argv[1:])
    if ANSWER_KEY.exists():
        sys.exit("The data is already broken - flaws-applied.yaml is here. "
                 "Run generate.py first to get the clean data back.")
    if not (OUT / "PolicyAdmin_Export.xlsx").exists():
        sys.exit("There is no data to break. Run generate.py first.")

    today = resolve_today()
    catalogue = load_catalogue(CATALOGUE)
    chosen = chosen_flaws(catalogue, only)
    plan = full_run_rows(today, catalogue) if only is not None else None
    data = Dataset(today, plan)

    planted: dict[str, list[str]] = {}
    for flaw_id in [entry for entry in APPLY_ORDER if entry in {flaw["id"] for flaw in chosen}]:
        flaw = next(entry for entry in catalogue if entry["id"] == flaw_id)
        planted[flaw_id] = FLAWS[flaw_id](data, int(flaw["rows"]))

    for table in data.tables:
        table.apply_deletions()
    for name, book in data.books.items():
        book.save(OUT / name)
        use_shared_strings(OUT / name)
    write_answer_key(ANSWER_KEY, today, chosen, planted)

    print(f"Flaws planted in {OUT}:")
    for flaw in chosen:
        print(f"  {flaw['id']:<4} {flaw['description']:<62} {', '.join(planted[flaw['id']])}")
    print(f"\nThe answer key is in {ANSWER_KEY.name}.")
    print("Then run the CAT project: the tests that fail are the flaws above.")


if __name__ == "__main__":
    main()
