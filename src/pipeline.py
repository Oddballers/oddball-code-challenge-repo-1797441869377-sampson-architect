import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class AccountRecord:
    account_id: str
    account_name: str
    email_masked: str
    region: str
    consent: bool
    status: str
    source_updated_at: str
    processed_at: str


class FileApiClient:
    def __init__(self, source_path: Path) -> None:
        self.source_path = source_path

    def fetch_accounts(self) -> List[Dict[str, Any]]:
        with self.source_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        return payload.get("accounts", [])


class DatabaseClient:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self._initialize()

    def _initialize(self) -> None:
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                account_id TEXT PRIMARY KEY,
                account_name TEXT NOT NULL,
                email_masked TEXT NOT NULL,
                region TEXT NOT NULL,
                consent INTEGER NOT NULL,
                status TEXT NOT NULL,
                source_updated_at TEXT NOT NULL,
                processed_at TEXT NOT NULL
            )
            """
        )
        self.connection.commit()

    def upsert_account(self, record: AccountRecord) -> None:
        self.connection.execute(
            """
            INSERT INTO accounts (
                account_id,
                account_name,
                email_masked,
                region,
                consent,
                status,
                source_updated_at,
                processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(account_id) DO UPDATE SET
                account_name = excluded.account_name,
                email_masked = excluded.email_masked,
                region = excluded.region,
                consent = excluded.consent,
                status = excluded.status,
                source_updated_at = excluded.source_updated_at,
                processed_at = excluded.processed_at
            """,
            (
                record.account_id,
                record.account_name,
                record.email_masked,
                record.region,
                int(record.consent),
                record.status,
                record.source_updated_at,
                record.processed_at,
            ),
        )
        self.connection.commit()


class EventPublisher:
    def __init__(self, sink_path: Path) -> None:
        self.sink_path = sink_path

    def publish(self, event: Dict[str, Any]) -> None:
        with self.sink_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")


def mask_email(email: str) -> str:
    if "@" not in email:
        return "redacted"
    local_part, domain = email.split("@", 1)
    if not local_part:
        return f"***@{domain}"
    visible = local_part[0]
    return f"{visible}***@{domain}"


def normalize_record(raw: Dict[str, Any]) -> AccountRecord:
    now = datetime.now(timezone.utc).isoformat()
    account_id = str(raw["account_id"]).strip()
    account_name = str(raw["account_name"]).strip()
    email = str(raw["email"]).strip().lower()
    region = str(raw["region"]).strip().upper()
    consent = bool(raw["consent"])
    status = str(raw.get("status", "active")).strip().lower()
    source_updated_at = str(raw["updated_at"]).strip()

    return AccountRecord(
        account_id=account_id,
        account_name=account_name,
        email_masked=mask_email(email),
        region=region,
        consent=consent,
        status=status,
        source_updated_at=source_updated_at,
        processed_at=now,
    )


def validate_record(raw: Dict[str, Any]) -> None:
    required_fields = [
        "account_id",
        "account_name",
        "email",
        "region",
        "consent",
        "updated_at",
    ]
    missing = [field for field in required_fields if field not in raw or raw[field] in (None, "")]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")


def build_event(record: AccountRecord) -> Dict[str, Any]:
    return {
        "account_id": record.account_id,
        "status": "processed",
        "region": record.region,
        "processed_at": record.processed_at,
    }


def run_pipeline(
    api_client: FileApiClient,
    db_client: DatabaseClient,
    event_publisher: EventPublisher,
) -> Dict[str, int]:
    raw_records = api_client.fetch_accounts()
    summary = {
        "processed": 0,
        "stored": 0,
        "events_published": 0,
        "errors": 0,
    }

    for raw in raw_records:
        try:
            validate_record(raw)
            normalized = normalize_record(raw)
            db_client.upsert_account(normalized)
            event_publisher.publish(build_event(normalized))
            summary["processed"] += 1
            summary["stored"] += 1
            summary["events_published"] += 1
        except Exception:
            summary["errors"] += 1

    return summary
