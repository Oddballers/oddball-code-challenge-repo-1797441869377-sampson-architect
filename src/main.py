from pathlib import Path
from pipeline import (
    DatabaseClient,
    EventPublisher,
    FileApiClient,
    run_pipeline,
)


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    output_dir = base_dir / "output"
    output_dir.mkdir(exist_ok=True)

    api_client = FileApiClient(data_dir / "sample_api_response.json")
    db_client = DatabaseClient(output_dir / "accounts.db")
    event_publisher = EventPublisher(output_dir / "events.jsonl")

    summary = run_pipeline(api_client, db_client, event_publisher)
    print(
        f"Processed={summary['processed']} InsertedOrUpdated={summary['stored']} Events={summary['events_published']} Errors={summary['errors']}"
    )


if __name__ == "__main__":
    main()
