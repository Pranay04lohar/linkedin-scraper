import csv
import os
from datetime import datetime


def _ensure_parent_dir(path):
    parent = os.path.dirname(path)
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)


def _write_header_if_needed(file_path, header):
    exists = os.path.exists(file_path)
    _ensure_parent_dir(file_path)
    if not exists or os.path.getsize(file_path) == 0:
        with open(file_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)


def export_person(person, profiles_csv="profiles.csv", experiences_csv="experiences.csv", educations_csv="educations.csv"):
    """
    Writes one row to profiles.csv and multiple rows to experiences.csv and educations.csv
    for the provided person. Files are created with headers if missing.
    """
    timestamp = datetime.utcnow().isoformat()

    # profiles.csv
    profiles_header = [
        "timestamp",
        "name",
        "linkedin_url",
        "headline",
        "company",
        "job_title",
        "about",
        "num_experiences",
        "num_educations",
    ]
    _write_header_if_needed(profiles_csv, profiles_header)

    profiles_row = [
        timestamp,
        getattr(person, "name", None) or "",
        getattr(person, "linkedin_url", None) or "",
        getattr(person, "headline", None) or "",
        getattr(person, "company", None) or "",
        getattr(person, "job_title", None) or "",
        (person.about or "") if isinstance(person.about, str) else (" ".join(person.about) if person.about else ""),
        len(getattr(person, "experiences", []) or []),
        len(getattr(person, "educations", []) or []),
    ]
    with open(profiles_csv, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(profiles_row)

    # experiences.csv
    exp_header = [
        "timestamp",
        "person_name",
        "linkedin_url",
        "position_title",
        "institution_name",
        "from_date",
        "to_date",
        "duration",
        "location",
        "description",
    ]
    _write_header_if_needed(experiences_csv, exp_header)

    for exp in getattr(person, "experiences", []) or []:
        row = [
            timestamp,
            getattr(person, "name", "") or "",
            getattr(person, "linkedin_url", "") or "",
            getattr(exp, "position_title", None) or "",
            getattr(exp, "institution_name", None) or "",
            getattr(exp, "from_date", None) or "",
            getattr(exp, "to_date", None) or "",
            getattr(exp, "duration", None) or "",
            getattr(exp, "location", None) or "",
            getattr(exp, "description", None) or "",
        ]
        with open(experiences_csv, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)

    # educations.csv
    edu_header = [
        "timestamp",
        "person_name",
        "linkedin_url",
        "degree",
        "institution_name",
        "from_date",
        "to_date",
        "description",
    ]
    _write_header_if_needed(educations_csv, edu_header)

    for edu in getattr(person, "educations", []) or []:
        row = [
            timestamp,
            getattr(person, "name", "") or "",
            getattr(person, "linkedin_url", "") or "",
            getattr(edu, "degree", None) or "",
            getattr(edu, "institution_name", None) or "",
            getattr(edu, "from_date", None) or "",
            getattr(edu, "to_date", None) or "",
            getattr(edu, "description", None) or "",
        ]
        with open(educations_csv, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)


