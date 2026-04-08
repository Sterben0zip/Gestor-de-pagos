from __future__ import annotations

from backend.repositories import JsonDataRepository
from backend.services import PaymentService
from backend.storage_paths import get_data_file_path, get_legacy_candidate_paths
from frontend.app import PaymentManagerApp


def main() -> None:
    data_file = get_data_file_path()
    legacy_files = get_legacy_candidate_paths()
    repository = JsonDataRepository(data_file=data_file, legacy_files=legacy_files)
    payment_service = PaymentService(repository)

    app = PaymentManagerApp(payment_service)
    app.mainloop()


if __name__ == "__main__":
    main()
