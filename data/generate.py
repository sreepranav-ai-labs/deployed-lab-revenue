"""Generate the synthetic State Revenue Department dataset.

    python data/generate.py            # writes data/*.jsonl and data/land_records.csv

Everything here is invented. Names, villages and districts are fictional;
phone and ID numbers are deliberately invalid (see deployed_kit.synth).
The same seed always produces the same files, so answer keys stay stable.

Planted quirks, as a real grievance channel would have them (Chapter 6):
  - very short or vague grievances
  - two issues in one grievance (the label is the first issue raised)
  - code-mixed English and romanised Hindi
  - resubmissions of the same grievance
  - personal identifiers that must be masked before any model sees them
  - grievances that are not revenue matters at all
  - text scanned from letters, with OCR noise
"""

from __future__ import annotations

import csv
import json
from datetime import date
from pathlib import Path

from deployed_kit.synth import Synth

SEED = 2026
OUT = Path(__file__).resolve().parent

DISTRICTS = ["Pragati", "Sahyadri", "Godavari Vale", "Nallamala", "Krishna Tir"]
VILLAGES = ["Kesavapuram", "Nandigrama", "Velugonda", "Ramatirtham", "Pedda Cheruvu", "Mallapalli",
            "Chintalavalasa", "Bhimavaram Peta", "Annapurna Nagar", "Sitarampalli"]
CHANNELS = ["portal", "portal", "portal", "messaging", "messaging", "walk-in", "letter-scanned"]

TEMPLATES = {
    "RECORD_CORRECTION": [
        "My name is spelt wrong in the land record for survey number {survey} in {village}. It says {wrong} instead of {name}. Please correct it.",
        "The extent of my land in survey no. {survey}, {village}, is shown as {small} acres but my sale deed says {big} acres. Kindly correct the record.",
        "Land in {village} survey {survey} is wrongly classified as government land in the online record. It is my ancestral patta land.",
        "Father's name is wrong in the record of rights for survey number {survey}. Please fix it so I can get a crop loan.",
        "Survey number of my plot is entered as {other} instead of {survey} in the land record of {village}.",
        "online land record shows wrong owner name for my field {survey} {village}, please update",
        "The portal shows someone else as the owner of the field my family has cultivated for three generations in {village}.",
        "My passbook entries do not match my sale deed, so the bank refused my crop loan. Plot {survey}, {village}.",
        "The portal lists my plot under the wrong village. It is in {village}, not the next village.",
        "Half of my land is missing from the online record after the last update. Survey {survey}.",
    ],
    "MUTATION_PENDING": [
        "I bought land in survey number {survey}, {village}, {months} months ago. The registration is done but the mutation is still not done in the revenue record.",
        "My father passed away last year. The land in {village} survey {survey} should be transferred to my name as legal heir, but the application is pending for {months} months.",
        "Applied for mutation after the gift deed from my mother. No action for {months} months. Survey no {survey}, {village}.",
        "Title transfer after purchase not reflected in the online record. Paid the fee in {village} office {months} months back.",
        "succession mutation pending since {months} months for survey {survey}, please do it fast",
        "I sold my plot in {village} to my cousin last year, but the record still shows me as owner and he cannot get a loan.",
        "After my grandfather died the land in {village} is still in his name. All four of us heirs have signed the papers.",
        "We bought this house site in {village} {months} months ago and the online record still shows the seller.",
    ],
    "SURVEY_BOUNDARY": [
        "My neighbour has moved the boundary stones of survey number {survey} in {village}. I request a survey to measure my land.",
        "I applied for demarcation of my land in {village}, survey {survey}, but no surveyor has come for {months} months.",
        "There is a dispute with the adjoining owner about the boundary of my field in {village}. Please send the survey team.",
        "Please measure my plot in survey no. {survey}. The fence put up by the panchayat road work has taken part of my land.",
        "boundary problem with neighbour field {village}, need survey sir",
        "The adjoining farmer has ploughed two feet into my field in {village} and refuses to stop.",
        "I need an official sketch of my plot with the stones fixed, so my children can divide it.",
        "A new compound wall next to my land in {village} seems to have been built on my side.",
    ],
    "REGISTRATION_ENCUMBRANCE": [
        "I need an encumbrance certificate for survey number {survey}, {village}, for a bank loan. The online application keeps failing.",
        "The registration office in {village} has charged a higher registration fee than the stamp duty notice. Please check.",
        "My sale deed was registered {months} months ago but I have not received the registered document back.",
        "Encumbrance certificate shows an old mortgage that was already cleared. The bank will not release my loan.",
        "The sub-registrar's office has kept my original sale deed for {months} months.",
        "Need an EC copy for my housing loan. The site says the service is unavailable.",
        "I paid the stamp duty twice for the same deed and nobody will refund the extra amount.",
    ],
    "CERTIFICATE_ISSUANCE": [
        "I applied for an income certificate {months} months ago for my daughter's scholarship. It is still pending.",
        "My residence certificate application was rejected without any reason. I have lived in {village} for {years} years.",
        "Need income certificate urgently for college admission. The application status has not moved for weeks.",
        "Residence certificate is required for a job application. The office in {village} asked me to come again and again.",
        "income certificate not issued yet, scholarship last date coming",
        "My son's scholarship form needs proof of family earnings and the office keeps saying come next week.",
        "I need proof that I live in {village} for a job application, but the office has not given it for {months} months.",
    ],
    "OFFICER_CONDUCT": [
        "The village revenue officer in {village} asked me for money to process my mutation. I refused and now my file is not moving.",
        "The official at the {village} revenue office is never present during office hours. I have come {times} times.",
        "An officer behaved rudely and threw my application papers when I asked about the delay.",
        "I was told to pay extra to the clerk to get my certificate faster. This is not right.",
        "The clerk said my file would move faster if I brought a gift for him.",
        "Nobody sits in the {village} office after lunch. People wait all afternoon for nothing.",
    ],
    "NOT_REVENUE": [
        "There has been no drinking water supply in {village} for {days} days. Please take action.",
        "The road from {village} to the main road is full of potholes and buses have stopped coming.",
        "My old age pension has not been credited for {months} months.",
        "Street lights in our colony in {village} are not working for a month.",
        "Electricity bill is very high this month, please check the meter.",
        "Our ration card has not been renewed for {months} months.",
        "Sewage is overflowing near the school in {village}.",
        "The bus to {village} has stopped running since last month.",
    ],
}

HIGH_CUES = [
    " I have received an eviction notice and the hearing is next week.",
    " The court hearing is in {days} days and I need this document before it.",
    " I am {age} years old and cannot keep travelling to the office.",
    " I am a widow and this land is my only income.",
    " I have a disability and it is very hard for me to visit the office.",
]
CODE_MIX = [" Kripya jaldi madad karein.", " Bahut pareshani ho rahi hai sir.", " Sir please help, kaam jaldi karwa dijiye.", " Main bahut baar aa chuka hoon."]
SECOND_ISSUE = {
    "RECORD_CORRECTION": " Also the mutation of my brother's plot is pending.",
    "MUTATION_PENDING": " Also my income certificate has not come.",
    "SURVEY_BOUNDARY": " Also my name is wrong in the record.",
    "REGISTRATION_ENCUMBRANCE": " Also the water supply is irregular.",
    "CERTIFICATE_ISSUANCE": " Also the road near our house is broken.",
    "OFFICER_CONDUCT": " Also my mutation is pending.",
    "NOT_REVENUE": " Also the village officer is never available.",
}


def ocr_noise(s: Synth, text: str) -> str:
    swaps = {"o": "0", "l": "1", "e": "c", "s": "5"}
    chars = list(text)
    for i, ch in enumerate(chars):
        if ch in swaps and s.chance(0.04):
            chars[i] = swaps[ch]
    return "".join(chars)


def make_grievance(s: Synth, gid: int) -> tuple[dict, dict, dict]:
    category = s.pick(list(TEMPLATES))
    name = s.name()
    slots = {
        "name": name, "wrong": name.replace("a", "e", 1), "village": s.pick(VILLAGES),
        "survey": f"{s.rng.randint(11, 499)}/{s.pick(['A', 'B', '1', '2'])}", "other": str(s.rng.randint(11, 499)),
        "small": s.pick(["0.5", "1.0", "1.5"]), "big": s.pick(["2.0", "2.5", "3.0"]), "months": s.rng.randint(2, 14),
        "years": s.rng.randint(5, 40), "times": s.rng.randint(3, 9), "days": s.rng.randint(3, 20), "age": s.rng.randint(68, 85),
    }
    text = s.pick(TEMPLATES[category]).format(**slots)
    quirks = []

    priority = "HIGH" if category == "OFFICER_CONDUCT" else "NORMAL"
    if category != "NOT_REVENUE" and s.chance(0.18):
        text += s.pick(HIGH_CUES).format(**slots)
        priority = "HIGH"
        quirks.append("high_priority_cue")
    if s.chance(0.12):
        text += SECOND_ISSUE[category]
        quirks.append("two_issues")
    if s.chance(0.15):
        text += s.pick(CODE_MIX)
        quirks.append("code_mixed")
    if s.chance(0.10):
        text += f" My phone number is {s.fake_phone()}."
        quirks.append("pii_phone")
    if s.chance(0.06):
        text += f" ID number {s.fake_national_id()}."
        quirks.append("pii_id")
    channel = s.pick(CHANNELS)
    if channel == "letter-scanned":
        text = ocr_noise(s, text)
        quirks.append("ocr_noise")

    record = {
        "grievance_id": f"GRV-{gid:05d}",
        "received_on": s.day(date(2026, 4, 1), date(2026, 9, 30)).isoformat(),
        "channel": channel,
        "district": s.pick(DISTRICTS),
        "citizen_name": name,
        "text": text,
    }
    label = {"grievance_id": record["grievance_id"], "category": category, "priority": priority}
    meta = {"grievance_id": record["grievance_id"], "quirks": quirks}
    return record, label, meta


def build(n: int = 600, golden: int = 200) -> None:
    s = Synth(SEED)
    records, labels, metas = [], [], []
    gid = 1
    while len(records) < n:
        rec, lab, meta = make_grievance(s, gid)
        gid += 1
        records.append(rec); labels.append(lab); metas.append(meta)
        if len(records) < n and s.chance(0.04):  # a resubmission of the same grievance
            dup = dict(rec, grievance_id=f"GRV-{gid:05d}", text="Second request. " + rec["text"])
            gid += 1
            records.append(dup)
            labels.append(dict(lab, grievance_id=dup["grievance_id"]))
            metas.append({"grievance_id": dup["grievance_id"], "quirks": meta["quirks"] + ["resubmission"]})

    # The golden set is the last `golden` records; the rest are for development.
    splits = {"dev": slice(0, n - golden), "golden": slice(n - golden, n)}
    for split, sl in splits.items():
        _write_jsonl(OUT / f"{split}.jsonl", records[sl])
        _write_jsonl(OUT / f"{split}_labels.jsonl", labels[sl])
        _write_jsonl(OUT / f"{split}_quirks.jsonl", metas[sl])

    with (OUT / "land_records.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")  # same bytes on Windows, Mac and Linux
        w.writerow(["survey_number", "village", "district", "owner_name", "extent_acres", "classification", "mutation_status", "last_updated"])
        for _ in range(300):
            w.writerow([f"{s.rng.randint(11, 499)}/{s.pick(['A', 'B', '1', '2'])}", s.pick(VILLAGES), s.pick(DISTRICTS), s.name(),
                        s.pick(["0.5", "1.0", "1.5", "2.0", "2.5", "3.0"]), s.pick(["patta", "patta", "patta", "government", "assigned"]),
                        s.pick(["recorded", "recorded", "recorded", "pending", "under objection"]),
                        s.day(date(2018, 1, 1), date(2026, 9, 30)).isoformat()])
    print(f"wrote {n - golden} dev and {golden} golden grievances, and 300 land records, to {OUT}")


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:  # LF on every OS
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    build()
