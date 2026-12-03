#!/usr/bin/env python3
"""Writes the clean auto-insurance dataset.

Three workbooks (policy administration, claims, agency) and the reference workbook. Every
date is derived from TODAY - the day the script runs - so the data is always current; the
random seed is fixed, so two runs on the same day produce the same data.

Run it again at any time to return the folder to its clean state.
"""

from __future__ import annotations

import os
import random
import xml.etree.ElementTree as ElementTree
import zipfile
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

SHEET_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
SHARED_STRINGS_PART = "xl/sharedStrings.xml"

SEED = 20260922
# The dataset lives beside the scripts, never in the current directory, so the script can be
# started from any folder.
OUT = Path(__file__).resolve().parent.parent / "data"

POLICYHOLDER_COUNT = 400
POLICY_COUNT = 520
CLAIM_COUNT = 320
AGENT_COUNT = 24

REGIONS = ["North", "South", "East", "West", "Central"]
COVERAGE_TYPES = ["Liability", "Collision", "Comprehensive", "PersonalInjury"]
POLICY_STATUSES = ["Active", "Cancelled", "Expired"]
PAYMENT_FREQUENCIES = ["Annual", "Monthly"]

FIRST_NAMES = [
    "Adam", "Anna", "Beata", "Clara", "Cyril", "Dana", "Elena", "Emil", "Erik", "Freya",
    "Gustav", "Hana", "Henrik", "Igor", "Ingrid", "Jana", "Jonas", "Julia", "Karel",
    "Lena", "Lukas", "Marek", "Maria", "Martin", "Milos", "Nadia", "Nela", "Nora",
    "Oskar", "Otto", "Paula", "Pavel", "Petra", "Rafael", "Sara", "Sofia", "Tomas",
    "Viktor", "Zofia", "Klara",
]
LAST_NAMES = [
    "Almeida", "Andersen", "Bakker", "Berg", "Bianchi", "Costa", "Dahl", "Devries",
    "Dubois", "Ferrari", "Girard", "Greco", "Horvath", "Ivanov", "Jansen", "Koskinen",
    "Kovac", "Kowalski", "Laine", "Larsen", "Lefevre", "Lindgren", "Marin", "Meier",
    "Moreau", "Nilsson", "Novak", "Nowak", "Petrov", "Popescu", "Rossi", "Santos",
    "Schmidt", "Silva", "Sokolov", "Toth", "Varga", "Virtanen", "Visser", "Zielinski",
]
# Every city belongs to one region, so the two columns stay consistent.
CITIES = [
    ("Nordhavn", "North"), ("Bergstad", "North"), ("Lindvik", "North"), ("Ostermark", "North"),
    ("Solano", "South"), ("Marzano", "South"), ("Valverde", "South"), ("Portela", "South"),
    ("Estgrad", "East"), ("Rivnica", "East"), ("Dunaj", "East"), ("Krasno", "East"),
    ("Westfeld", "West"), ("Arlon", "West"), ("Baymont", "West"), ("Corville", "West"),
    ("Mitteldorf", "Central"), ("Karlstadt", "Central"), ("Novigrad", "Central"), ("Prasten", "Central"),
]
AGENCIES = [
    "Lindgren & Partners", "Vantia Insurance Agency", "Meridia Brokers", "Castell Agency",
    "Nordwind Assurance", "Orvala Brokers", "Kestrel Agency", "Solaris Insurance Partners",
]
VEHICLES = [
    ("Volkswagen", ["Golf", "Passat", "Polo", "Tiguan"]),
    ("Skoda", ["Octavia", "Fabia", "Superb", "Kodiaq"]),
    ("Renault", ["Clio", "Megane", "Captur"]),
    ("Fiat", ["Panda", "Tipo", "500"]),
    ("Opel", ["Astra", "Corsa", "Insignia"]),
    ("Peugeot", ["208", "308", "3008"]),
    ("Toyota", ["Yaris", "Corolla", "RAV4"]),
    ("Ford", ["Focus", "Fiesta", "Kuga"]),
    ("Seat", ["Ibiza", "Leon", "Ateca"]),
    ("Volvo", ["V40", "XC60", "S60"]),
]
# VIN characters: I, O and Q are never used in a real VIN.
VIN_CHARS = "ABCDEFGHJKLMNPRSTUVWXYZ0123456789"

DESCRIPTIONS = {
    "Liability": [
        "Damage to a third party vehicle at a junction",
        "Third party property damaged while parking",
        "Gate of a private house hit while reversing",
    ],
    "Collision": [
        "Rear-end collision in slow traffic",
        "Collision with a barrier on a wet road",
        "Side impact at a roundabout",
    ],
    "Comprehensive": [
        "Hail damage to the roof and the bonnet",
        "Windscreen cracked by a stone",
        "Vehicle stolen from a car park",
        "Fire damage in the engine bay",
    ],
    "PersonalInjury": [
        "Driver treated for a neck injury after a collision",
        "Passenger injured in a side impact",
        "Cyclist injured, treatment and rehabilitation",
    ],
}

# limit choices, deductible choices, premium range
COVERAGE_PARAMETERS = {
    "Liability": ([1000000, 2000000, 5000000], [0], (180, 520)),
    "Collision": ([10000, 20000, 30000, 50000], [250, 500, 1000], (140, 480)),
    "Comprehensive": ([10000, 20000, 30000], [150, 300, 500], (90, 320)),
    "PersonalInjury": ([50000, 100000], [0, 100], (60, 190)),
}


def resolve_today() -> date:
    pinned = os.environ.get("INSURANCE_DEMO_TODAY")
    return date.fromisoformat(pinned) if pinned else date.today()


def add_years(value: date, years: int) -> date:
    try:
        return value.replace(year=value.year + years)
    except ValueError:  # 29 February
        return value.replace(year=value.year + years, day=28)


def add_months(value: date, months: int) -> date:
    month_index = value.year * 12 + (value.month - 1) + months
    year, month = divmod(month_index, 12)
    day = min(value.day, [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
                          31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month])
    return date(year, month + 1, day)


def random_date(rng: random.Random, start: date, end: date) -> date:
    return start + timedelta(days=rng.randint(0, (end - start).days))


def money(rng: random.Random, low: float, high: float) -> float:
    return round(rng.uniform(low, high), 2)


def make_agents(rng: random.Random, today: date) -> list[dict]:
    agents = []
    for index in range(AGENT_COUNT):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        agency = AGENCIES[index % len(AGENCIES)]
        domain = agency.split()[0].lower().strip("&") + ".example"
        # Every agent starts well before the oldest policy, so any agent can sell any policy;
        # the few who left are the reason the generator checks the date when it picks one.
        # The letter in the code keeps the column text. A column of plain numbers is read as
        # numbers, and a trailing space planted in it would then be thrown away instead of
        # breaking the join it is meant to break.
        active_from = random_date(rng, add_months(today, -96), add_months(today, -40))
        active_to = None
        if index % 8 == 3:
            active_to = random_date(rng, add_months(today, -18), add_months(today, -6))
        agents.append({
            "Agent Code": f"AG{1001 + index}",
            "Agent Name": f"{first} {last}",
            "Agency": agency,
            "Region": REGIONS[index % len(REGIONS)],
            "Email": f"{first.lower()}.{last.lower()}@{domain}",
            "Active From": active_from,
            "Active To": active_to,
        })
    return agents


def make_policyholders(rng: random.Random, today: date) -> list[dict]:
    holders = []
    for index in range(1, POLICYHOLDER_COUNT + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        city, region = rng.choice(CITIES)
        holders.append({
            "PolicyholderId": f"PH{index:05d}",
            "FirstName": first,
            "LastName": last,
            "DateOfBirth": random_date(rng, add_years(today, -75), add_years(today, -21)),
            "Email": f"{first.lower()}.{last.lower()}{index}@mailbox.example",
            # 000 is not a prefix any operator has, so no generated number can be somebody's.
            "Phone": f"+420 000 {rng.randint(100, 999)} {rng.randint(100, 999)}",
            "City": city,
            "Region": region,
            "PostalCode": f"{rng.randint(100, 799)} {rng.randint(10, 99)}",
        })
    return holders


def make_policies(rng: random.Random, today: date, holders: list[dict], agents: list[dict]) -> list[dict]:
    # Most policies are effective within the last year and therefore still active; the rest
    # are older, which is where the expired ones come from.
    recent_start = today - timedelta(days=364)
    effective_dates = [random_date(rng, recent_start, today - timedelta(days=1)) for _ in range(364)]
    effective_dates += [random_date(rng, add_months(today, -30), recent_start - timedelta(days=1))
                        for _ in range(POLICY_COUNT - 364)]
    # Two policies carry the freshness guarantee for the newest effective date.
    effective_dates[0] = today - timedelta(days=rng.randint(2, 13))
    effective_dates[1] = today - timedelta(days=rng.randint(2, 13))
    effective_dates.sort()

    owners = list(holders) + rng.sample(holders, POLICY_COUNT - len(holders))
    rng.shuffle(owners)

    policies = []
    for index, effective in enumerate(effective_dates):
        expiration = add_years(effective, 1)
        candidates = [a for a in agents
                      if a["Active From"] <= effective and (a["Active To"] is None or a["Active To"] >= effective)]
        policies.append({
            "PolicyNumber": f"POL-{effective.year}-{index + 1:06d}",
            "PolicyholderId": owners[index]["PolicyholderId"],
            "AgentCode": rng.choice(candidates)["Agent Code"],
            "EffectiveDate": effective,
            "ExpirationDate": expiration,
            "Status": "Expired" if expiration < today else "Active",
            "CancellationDate": None,
            "TotalPremium": 0.0,
            "PaymentFrequency": rng.choice(PAYMENT_FREQUENCIES),
        })

    # 12 % are cancelled during their term. A policy needs a few weeks of life before it can
    # be cancelled, so the very freshest ones are never picked - which also protects the
    # freshness guarantee above.
    cancellable = [p for p in policies if (today - p["EffectiveDate"]).days >= 30]
    for policy in rng.sample(cancellable, round(POLICY_COUNT * 0.12)):
        last = min(policy["ExpirationDate"], today)
        policy["CancellationDate"] = random_date(rng, policy["EffectiveDate"] + timedelta(days=15), last)
        policy["Status"] = "Cancelled"
    return policies


def make_coverages(rng: random.Random, policies: list[dict]) -> list[dict]:
    coverages = []
    for policy in policies:
        types = ["Liability"] + rng.sample([t for t in COVERAGE_TYPES if t != "Liability"],
                                           rng.choice([1, 1, 2, 2, 3]))
        for coverage_type in types:
            limits, deductibles, premium_range = COVERAGE_PARAMETERS[coverage_type]
            coverages.append({
                "CoverageId": f"COV-{len(coverages) + 1:06d}",
                "PolicyNumber": policy["PolicyNumber"],
                "CoverageType": coverage_type,
                "CoverageLimit": float(rng.choice(limits)),
                "Deductible": float(rng.choice(deductibles)),
                "Premium": money(rng, *premium_range),
            })
        policy["TotalPremium"] = round(sum(c["Premium"] for c in coverages
                                           if c["PolicyNumber"] == policy["PolicyNumber"]), 2)
    return coverages


def make_vehicles(rng: random.Random, today: date, policies: list[dict]) -> list[dict]:
    seen: set[str] = set()

    def new_vin() -> str:
        while True:
            vin = "".join(rng.choice(VIN_CHARS) for _ in range(17))
            if vin not in seen:
                seen.add(vin)
                return vin

    vehicles = []
    for policy in policies:
        for _ in range(2 if rng.random() < 0.08 else 1):
            make, models = rng.choice(VEHICLES)
            vehicles.append({
                "VIN": new_vin(),
                "PolicyNumber": policy["PolicyNumber"],
                "Make": make,
                "Model": rng.choice(models),
                "ModelYear": rng.randint(today.year - 15, today.year),
                "VehicleValue": money(rng, 2500, 48000),
            })
    return vehicles


def make_claims_and_payments(rng: random.Random, today: date, policies: list[dict],
                             coverages: list[dict], vehicles: list[dict]) -> tuple[list[dict], list[dict]]:
    types_of = {}
    limit_of = {}
    for coverage in coverages:
        types_of.setdefault(coverage["PolicyNumber"], []).append(coverage["CoverageType"])
        limit_of[(coverage["PolicyNumber"], coverage["CoverageType"])] = coverage["CoverageLimit"]
    vins_of = {}
    for vehicle in vehicles:
        vins_of.setdefault(vehicle["PolicyNumber"], []).append(vehicle["VIN"])

    # Three claims reported in the last few days keep the freshness test green. They sit on
    # policies that are running and are old enough to have a loss date before today.
    running = [p for p in policies
               if p["CancellationDate"] is None
               and p["ExpirationDate"] > today
               and (today - p["EffectiveDate"]).days >= 45]

    # Drawing the status per claim would let the mix drift from run to run; dealing from a
    # deck of the right size keeps 60 / 30 / 10 whatever day the generator runs.
    dealt = CLAIM_COUNT - 3
    closed_count = round(dealt * 0.60)
    open_count = round(dealt * 0.30)
    deck = (["Closed"] * closed_count + ["Open"] * open_count
            + ["Denied"] * (dealt - closed_count - open_count))
    rng.shuffle(deck)

    claims = []
    for index in range(CLAIM_COUNT):
        if index < 3:
            policy = rng.choice(running)
            loss = today - timedelta(days=rng.randint(2, 6))
            report = min(loss + timedelta(days=rng.randint(0, 2)), today)
            status = "Open"
        else:
            policy = rng.choice(policies)
            last = min(policy["ExpirationDate"], today)
            if policy["CancellationDate"] is not None:
                last = min(last, policy["CancellationDate"])
            loss = random_date(rng, policy["EffectiveDate"], last)
            report = min(loss + timedelta(days=rng.randint(0, 30)), today)
            status = deck.pop()
        claim_type = rng.choice(types_of[policy["PolicyNumber"]])
        claims.append({
            "Claim No": "",  # numbered once the claims are sorted by loss date
            "Policy No": policy["PolicyNumber"],
            "VIN": rng.choice(vins_of[policy["PolicyNumber"]]),
            "LossDate": loss,
            "ReportDate": report,
            "ClaimType": claim_type,
            "Status": status,
            "ReserveAmount": money(rng, 500, 15000) if status == "Open" else 0.0,
            "Description": rng.choice(DESCRIPTIONS[claim_type]),
        })

    claims.sort(key=lambda c: (c["LossDate"], c["Policy No"]))
    for index, claim in enumerate(claims, start=1):
        claim["Claim No"] = f"CLM-{claim['LossDate'].year}-{index:05d}"

    payments = []
    for claim in claims:
        if claim["Status"] == "Closed":
            count = rng.randint(2, 4)
        elif claim["Status"] == "Open":
            count = rng.randint(0, 2)
        else:
            count = 0
        # Indemnity never adds up to more than the limit of the coverage that pays the claim.
        remaining = limit_of[(claim["Policy No"], claim["ClaimType"])]
        for number in range(count):
            indemnity = number == 0 or rng.random() < 0.6
            if indemnity:
                amount = money(rng, 150, min(remaining, 4500))
                remaining = round(remaining - amount, 2)
            else:
                amount = money(rng, 60, 600)
            payments.append({
                "Payment Id": "",  # numbered once the payments are sorted by date
                "Claim No": claim["Claim No"],
                "PaymentDate": random_date(rng, claim["ReportDate"], today),
                "Amount": amount,
                "PaymentType": "Indemnity" if indemnity else "Expense",
            })

    # Five payments made in the last few days keep the freshness test green.
    settled = [c["Claim No"] for c in claims
               if c["Status"] == "Closed" and (today - c["ReportDate"]).days >= 30]
    for claim_no in rng.sample(settled, 5):
        last = [p for p in payments if p["Claim No"] == claim_no][-1]
        last["PaymentDate"] = today - timedelta(days=rng.randint(0, 5))

    payments.sort(key=lambda p: (p["PaymentDate"], p["Claim No"]))
    for index, payment in enumerate(payments, start=1):
        payment["Payment Id"] = f"PAY-{index:06d}"
    return claims, payments


# "mm-dd-yy" is Excel's built-in format 14, which Excel renders in the reader's own locale.
# The built-in id matters: a custom date format is written under an id of its own, and readers
# that recognise dates by the built-in ids alone then take the column for plain numbers.
COLUMN_FORMATS = {
    "date": ("mm-dd-yy", 12),
    "money": ("#,##0.00", 14),
    "text": ("@", 16),
    "number": ("0", 10),
}

# The three exports: the name the CAT project gives the workbook as a data source, the file,
# and the sheets with their columns. The ExpectedColumns sheet of the reference workbook is
# written from this same list, so the structure test always expects what the generator wrote.
EXPORTS = [
    ("PolicyAdmin", "PolicyAdmin_Export.xlsx", [
        ("Policyholders", [("PolicyholderId", "text"), ("FirstName", "text"), ("LastName", "text"),
                           ("DateOfBirth", "date"), ("Email", "text"), ("Phone", "text"),
                           ("City", "text"), ("Region", "text"), ("PostalCode", "text")]),
        ("Policies", [("PolicyNumber", "text"), ("PolicyholderId", "text"), ("AgentCode", "text"),
                      ("EffectiveDate", "date"), ("ExpirationDate", "date"), ("Status", "text"),
                      ("CancellationDate", "date"), ("TotalPremium", "money"),
                      ("PaymentFrequency", "text")]),
        ("Vehicles", [("VIN", "text"), ("PolicyNumber", "text"), ("Make", "text"), ("Model", "text"),
                      ("ModelYear", "number"), ("VehicleValue", "money")]),
        ("Coverages", [("CoverageId", "text"), ("PolicyNumber", "text"), ("CoverageType", "text"),
                       ("CoverageLimit", "money"), ("Deductible", "money"), ("Premium", "money")]),
    ]),
    ("Claims", "Claims_Export.xlsx", [
        ("Claims", [("Claim No", "text"), ("Policy No", "text"), ("VIN", "text"), ("LossDate", "date"),
                    ("ReportDate", "date"), ("ClaimType", "text"), ("Status", "text"),
                    ("ReserveAmount", "money"), ("Description", "text")]),
        ("Payments", [("Payment Id", "text"), ("Claim No", "text"), ("PaymentDate", "date"),
                      ("Amount", "money"), ("PaymentType", "text")]),
    ]),
    ("Agency", "Agency_Extract.xlsx", [
        ("Agents", [("Agent Code", "text"), ("Agent Name", "text"), ("Agency", "text"),
                    ("Region", "text"), ("Email", "text"), ("Active From", "date"),
                    ("Active To", "date")]),
    ]),
]


def write_workbook(path: Path, sheets: list[tuple[str, list[tuple[str, str]], list[dict]]]) -> None:
    book = Workbook()
    book.remove(book.active)
    for name, columns, rows in sheets:
        sheet = book.create_sheet(name)
        sheet.append([header for header, _ in columns])
        for cell in sheet[1]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal="left")
        for row in rows:
            sheet.append([row[header] for header, _ in columns])
        for index, (header, kind) in enumerate(columns, start=1):
            number_format, width = COLUMN_FORMATS[kind]
            letter = get_column_letter(index)
            sheet.column_dimensions[letter].width = max(width, len(header) + 2)
            if kind == "text":
                continue  # strings need no number format; Excel keeps them as text
            for cell in sheet[letter][1:]:
                cell.number_format = number_format
        sheet.freeze_panes = "A2"
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)
    use_shared_strings(path)


def use_shared_strings(path: Path) -> None:
    """Rewrites the workbook so its text cells point into a shared string table.

    openpyxl writes every text cell as an inline string. That is valid xlsx, but some
    readers only implement the shared string table and then see empty cells, so the workbook
    is converted after saving. Leading and trailing spaces are kept with xml:space, because the flaw script
    plants some on purpose.
    """
    with zipfile.ZipFile(path) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}

    ElementTree.register_namespace("", SHEET_NS)
    strings: dict[str, int] = {}
    references = 0
    for name in [n for n in parts if n.startswith("xl/worksheets/") and n.endswith(".xml")]:
        sheet = ElementTree.fromstring(parts[name])
        for cell in sheet.iter(f"{{{SHEET_NS}}}c"):
            if cell.get("t") != "inlineStr":
                continue
            inline = cell.find(f"{{{SHEET_NS}}}is")
            text = "".join(node.text or "" for node in inline.iter(f"{{{SHEET_NS}}}t"))
            cell.remove(inline)
            cell.set("t", "s")
            index = strings.setdefault(text, len(strings))
            references += 1
            ElementTree.SubElement(cell, f"{{{SHEET_NS}}}v").text = str(index)
        parts[name] = ElementTree.tostring(sheet, encoding="UTF-8", xml_declaration=True)

    table = ElementTree.Element(f"{{{SHEET_NS}}}sst",
                                {"count": str(references), "uniqueCount": str(len(strings))})
    for text in strings:
        item = ElementTree.SubElement(table, f"{{{SHEET_NS}}}si")
        node = ElementTree.SubElement(item, f"{{{SHEET_NS}}}t")
        node.text = text
        if text != text.strip():
            node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    parts[SHARED_STRINGS_PART] = ElementTree.tostring(table, encoding="UTF-8", xml_declaration=True)

    content_types = parts["[Content_Types].xml"].decode("utf-8")
    parts["[Content_Types].xml"] = content_types.replace(
        "</Types>",
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-'
        'officedocument.spreadsheetml.sharedStrings+xml"/></Types>').encode("utf-8")
    relationships = parts["xl/_rels/workbook.xml.rels"].decode("utf-8")
    parts["xl/_rels/workbook.xml.rels"] = relationships.replace(
        "</Relationships>",
        '<Relationship Id="rIdSharedStrings" Type="http://schemas.openxmlformats.org/'
        'officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
        "</Relationships>").encode("utf-8")

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in parts.items():
            archive.writestr(name, content)


def expected_columns() -> list[dict]:
    """One row per column of every sheet of the three exports, spelt as in the header row."""
    return [{"Workbook": source, "Sheet": sheet, "Column": header}
            for source, _, sheets in EXPORTS
            for sheet, columns in sheets
            for header, _ in columns]


def reference_sheets() -> list[tuple[str, list[tuple[str, str]], list[dict]]]:
    """The reference workbook: the code lists and the structure the exports must have.

    It is the mapping table - the kind of workbook a team keeps beside its exports -
    and the tests read their allowed values and their expected columns from it instead of
    carrying them in SQL. make_it_bad.py never touches it, so it stays the yardstick.
    """
    return [
        ("Regions", [("Region", "text")],
         [{"Region": region} for region in REGIONS]),
        ("CoverageTypes", [("CoverageType", "text")],
         [{"CoverageType": coverage_type} for coverage_type in COVERAGE_TYPES]),
        ("PolicyStatuses", [("Status", "text")],
         [{"Status": status} for status in POLICY_STATUSES]),
        ("ExpectedColumns", [("Workbook", "text"), ("Sheet", "text"), ("Column", "text")],
         expected_columns()),
    ]


def main() -> None:
    today = resolve_today()
    rng = random.Random(SEED)

    agents = make_agents(rng, today)
    holders = make_policyholders(rng, today)
    policies = make_policies(rng, today, holders, agents)
    coverages = make_coverages(rng, policies)
    vehicles = make_vehicles(rng, today, policies)
    claims, payments = make_claims_and_payments(rng, today, policies, coverages, vehicles)

    rows_of = {"Policyholders": holders, "Policies": policies, "Vehicles": vehicles,
               "Coverages": coverages, "Claims": claims, "Payments": payments, "Agents": agents}
    for _, file_name, sheets in EXPORTS:
        write_workbook(OUT / file_name,
                       [(sheet, columns, rows_of[sheet]) for sheet, columns in sheets])
    write_workbook(OUT / "Reference_Tables.xlsx", reference_sheets())

    applied = OUT / "flaws-applied.yaml"
    if applied.exists():
        applied.unlink()  # the data is clean again, so the answer key no longer describes it

    print(f"Clean data written to {OUT} for {today.isoformat()}.")
    print(f"  PolicyAdmin_Export.xlsx  {len(holders)} policyholders, {len(policies)} policies, "
          f"{len(vehicles)} vehicles, {len(coverages)} coverages")
    print(f"  Claims_Export.xlsx       {len(claims)} claims, {len(payments)} payments")
    print(f"  Agency_Extract.xlsx      {len(agents)} agents")
    print(f"  Reference_Tables.xlsx    the code lists and {len(expected_columns())} expected columns")
    print("Run the CAT project - all tests pass.")


if __name__ == "__main__":
    main()
