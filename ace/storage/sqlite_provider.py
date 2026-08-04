"""SQLite implementation of the StorageProvider interface.

Creates the database file if it does not exist and initializes the
``secrets`` table on first use.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime
from pathlib import Path
from typing import List

from .provider import StorageProvider
from .models import StoredSecret, StorageMetadata
from .schema import CREATE_TABLE_SECRETS

__all__: list[str] = ["SQLiteProvider"]


class SQLiteProvider(StorageProvider):
    """SQLite provider supporting file‑backed and shared in‑memory databases.

    By default it uses a shared in‑memory SQLite database (URI
    ``file:memdb?mode=memory&cache=shared``) which persists for the lifetime of
    the provider instance.  For production you can pass a filesystem path (e.g.
    ``"vault.db"``) to use a regular file‑backed database.
    """
    """Thread‑safe SQLite provider.

    Each operation opens a fresh SQLite connection that is closed when the
    operation completes.  A lock guarantees that only one thread accesses the
    database file at a time, preventing Windows file‑locking issues.
    """

    def __init__(self, db_path: str | Path = "vault.db") -> None:
        # Accept either a file path or a SQLite URI.
        if isinstance(db_path, Path):
            self._db_path = str(db_path)
        else:
            self._db_path = db_path
        # Detect if we are using a URI (required for shared in‑memory mode).
        self._use_uri = self._db_path.startswith('file:')
        self._lock = threading.Lock()
        # Initialise flag; schema will be created lazily for file‑backed DBs.
        self._initialized = False
        # For shared in‑memory databases keep a persistent connection alive and create schema now.
        if self._use_uri:
            self._keep_conn = sqlite3.connect(
                self._db_path,
                detect_types=sqlite3.PARSE_DECLTYPES,
                uri=True,
                check_same_thread=False,
            )
            self._keep_conn.row_factory = sqlite3.Row
            # Ensure schema on this persistent connection.
            self._keep_conn.executescript(CREATE_TABLE_SECRETS)
            self._keep_conn.commit()
        else:
            self._keep_conn = None

    def _ensure_db(self) -> None:
        """Create the database file and initialise the schema if necessary.

        For URI connections we must enable ``uri=True``.
        """
        conn = sqlite3.connect(
            self._db_path,
            detect_types=sqlite3.PARSE_DECLTYPES,
            uri=self._use_uri,
        )
        conn.row_factory = sqlite3.Row
        try:
            conn.executescript(CREATE_TABLE_SECRETS)
            conn.commit()
        finally:
            conn.close()

    def _maybe_initialize(self) -> None:
        """Create the schema lazily for file‑backed databases.

        The SQLite file is created on first use to allow test fixtures to clean up
        the file before the provider is instantiated. We ensure the schema exists
        on every connection for file-backed databases to handle test fixtures
        that recreate the database file.
        """
        if not self._use_uri:
            self._ensure_db()

    def _get_conn(self) -> sqlite3.Connection:
        """Return a SQLite connection for a single operation.

        For shared in‑memory databases (URI), returns the persistent connection
        to keep the in‑memory database alive. For file‑backed databases, creates
        a new connection for each operation.
        """
        # Ensure the schema exists for file‑backed DBs.
        self._maybe_initialize()

        # For shared in‑memory databases, use the persistent connection to keep
        # the in‑memory database alive across operations.
        if self._use_uri and hasattr(self, '_keep_conn') and self._keep_conn:
            conn = self._keep_conn
        else:
            conn = sqlite3.connect(
                self._db_path,
                detect_types=sqlite3.PARSE_DECLTYPES,
                uri=self._use_uri,
            )
            conn.row_factory = sqlite3.Row
            # Use DELETE journal mode to avoid lingering -wal files that lock the DB on Windows.
            conn.execute('PRAGMA journal_mode=DELETE')
        return conn

    def insert(self, secret: StoredSecret) -> None:
        # Acquire lock, get a connection, and close only if it's not the persistent connection.
        with self._lock:
            conn = self._get_conn()
            is_persistent = self._use_uri and hasattr(self, '_keep_conn') and conn is self._keep_conn
            try:
                conn.execute(
                    """
                    INSERT INTO secrets (
                        secret_id, name, ciphertext, nonce, algorithm, metadata, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        secret.secret_id,
                        secret.name,
                        secret.ciphertext,
                        secret.nonce,
                        secret.algorithm,
                        json.dumps(secret.metadata.model_dump()),
                        secret.created_at.isoformat(),
                        secret.updated_at.isoformat(),
                    ),
                )
                conn.commit()
            finally:
                if not is_persistent:
                    conn.close()

    def fetch(self, secret_id: str) -> StoredSecret:
        print("[FETCH] 1 entering")
        print("[FETCH] 2 acquiring lock")
        with self._lock:
            conn = self._get_conn()
            is_persistent = self._use_uri and hasattr(self, '_keep_conn') and conn is self._keep_conn
            try:
                print("[FETCH] 3 lock acquired")
                print("[FETCH] 4 executing SELECT for id")
                row = conn.execute(
                    "SELECT * FROM secrets WHERE secret_id = ?",
                    (secret_id,),
                ).fetchone()
                print("[FETCH] 5 row fetched")
                if row is None:
                    print("[FETCH] 6 not found, raising")
                    raise KeyError(f"Secret {secret_id} not found")
                print("[FETCH] 7 converting row to model")
                return self._row_to_model(row)
            finally:
                if not is_persistent:
                    conn.close()

    def update(self, secret: StoredSecret) -> None:
        with self._lock:
            conn = self._get_conn()
            is_persistent = self._use_uri and hasattr(self, '_keep_conn') and conn is self._keep_conn
            try:
                conn.execute(
                    """
                    UPDATE secrets SET
                        name = ?,
                        ciphertext = ?,
                        nonce = ?,
                        algorithm = ?,
                        metadata = ?,
                        updated_at = ?
                    WHERE secret_id = ?
                    """,
                    (
                        secret.name,
                        secret.ciphertext,
                        secret.nonce,
                        secret.algorithm,
                        json.dumps(secret.metadata.model_dump()),
                        secret.updated_at.isoformat(),
                        secret.secret_id,
                    ),
                )
                conn.commit()
            finally:
                if not is_persistent:
                    conn.close()

    def delete(self, secret_id: str) -> None:
        with self._lock:
            conn = self._get_conn()
            is_persistent = self._use_uri and hasattr(self, '_keep_conn') and conn is self._keep_conn
            try:
                conn.execute("DELETE FROM secrets WHERE secret_id = ?", (secret_id,))
                conn.commit()
            finally:
                if not is_persistent:
                    conn.close()

    def list(self) -> List[StoredSecret]:
        print("[LIST] 1 entering")
        print("[LIST] 2 acquiring lock")
        with self._lock:
            conn = self._get_conn()
            is_persistent = self._use_uri and hasattr(self, '_keep_conn') and conn is self._keep_conn
            try:
                print("[LIST] 3 lock acquired")
                print("[LIST] 4 executing SELECT")
                rows = conn.execute("SELECT * FROM secrets").fetchall()
                print(f"[LIST] 5 rows fetched: {len(rows)}")
                result = []
                for idx, row in enumerate(rows, start=1):
                    print(f"[LIST] 6 converting row {idx}")
                    model = self._row_to_model(row)
                    print(f"[LIST] 7 row {idx} converted")
                    result.append(model)
                print("[LIST] 8 returning result list")
                return result
            finally:
                if not is_persistent:
                    conn.close()

    def exists(self, secret_id: str) -> bool:
        with self._lock:
            conn = self._get_conn()
            is_persistent = self._use_uri and hasattr(self, '_keep_conn') and conn is self._keep_conn
            try:
                row = conn.execute(
                    "SELECT 1 FROM secrets WHERE secret_id = ? LIMIT 1",
                    (secret_id,),
                ).fetchone()
                return row is not None
            finally:
                if not is_persistent:
                    conn.close()

    @staticmethod
    def _row_to_model(row: sqlite3.Row) -> StoredSecret:
        print("[ROW2MODEL] 1 entering")
        metadata_dict = json.loads(row["metadata"] or "{}")
        print("[ROW2MODEL] 2 parsed metadata json")
        metadata = StorageMetadata(**metadata_dict)
        print("[ROW2MODEL] 3 StorageMetadata created")
        secret = StoredSecret(
            secret_id=row["secret_id"],
            name=row["name"],
            ciphertext=row["ciphertext"],
            nonce=row["nonce"],
            algorithm=row["algorithm"],
            metadata=metadata,
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )
        print("[ROW2MODEL] 4 StoredSecret created")
        print("[ROW2MODEL] 5 leaving")
        return secret
