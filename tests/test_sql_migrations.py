from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS_DIR = ROOT / "supabase" / "migrations"
REVIEW_ONLY_DIR = ROOT / "supabase" / "review_only"

TABLE_UNIQUE_EXPR_RE = re.compile(
    r"\bunique\s*\([^;\n]*\bcoalesce\s*\(",
    re.IGNORECASE,
)


def _normalize_sql_whitespace(sql: str) -> str:
    return re.sub(r"\s+", " ", sql).strip().lower()


def _docker_available() -> bool:
    if not shutil.which("docker"):
        return False
    probe = subprocess.run(
        ["docker", "info"],
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    return probe.returncode == 0


def _pglite_dir() -> Path | None:
    configured = os.environ.get("AKOS_PGLITE_DIR")
    if configured:
        candidate = Path(configured)
        if (candidate / "node_modules" / "@electric-sql" / "pglite").exists():
            return candidate
    return None


def _run_postgres_docker_verification(migration_files: list[Path]) -> None:
    container_name = f"akos-pg-migration-test-{os.getpid()}"
    subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "-d",
            "--name",
            container_name,
            "-e",
            "POSTGRES_PASSWORD=akos_test",
            "-e",
            "POSTGRES_DB=casebrain_bootstrap",
            "postgres:16-alpine",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    try:
        ready = False
        consecutive_ok = 0
        for _ in range(60):
            probe = subprocess.run(
                [
                    "docker",
                    "exec",
                    container_name,
                    "psql",
                    "-U",
                    "postgres",
                    "-d",
                    "casebrain_bootstrap",
                    "-c",
                    "SELECT 1;",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if probe.returncode == 0:
                consecutive_ok += 1
                if consecutive_ok >= 2:
                    ready = True
                    break
            else:
                consecutive_ok = 0
            time.sleep(0.5)
        assert ready, "postgres:16-alpine container did not become ready"

        for sql_file in migration_files:
            subprocess.run(
                [
                    "docker",
                    "exec",
                    "-i",
                    container_name,
                    "psql",
                    "-v",
                    "ON_ERROR_STOP=1",
                    "-U",
                    "postgres",
                    "-d",
                    "casebrain_bootstrap",
                ],
                input=sql_file.read_text(encoding="utf-8"),
                check=True,
                capture_output=True,
                text=True,
            )

        seed_sql = """
        insert into public.casebrain_objects (casebrain_id, object_type, case_id, title)
        values ('CBR-EVIDENCE-001', 'evidence', '1FDV-23-0001009', 'Bootstrap Proof');

        insert into public.source_objects (casebrain_id, source_system, source_uri, sha256)
        values ('CBR-EVIDENCE-001', 'court', 'court://1FDV/dkt-215', null);

        insert into public.connector_crosswalk (
          casebrain_id, connector, remote_object_id, remote_parent_id, payload_hash
        )
        values ('CBR-EVIDENCE-001', 'notion', 'remote-1', null, 'hash-1');
        """
        subprocess.run(
            [
                "docker",
                "exec",
                "-i",
                container_name,
                "psql",
                "-v",
                "ON_ERROR_STOP=1",
                "-U",
                "postgres",
                "-d",
                "casebrain_bootstrap",
            ],
            input=seed_sql,
            check=True,
            capture_output=True,
            text=True,
        )

        dup_source = subprocess.run(
            [
                "docker",
                "exec",
                "-i",
                container_name,
                "psql",
                "-v",
                "ON_ERROR_STOP=1",
                "-U",
                "postgres",
                "-d",
                "casebrain_bootstrap",
            ],
            input=(
                "insert into public.source_objects "
                "(casebrain_id, source_system, source_uri, sha256) "
                "values ('CBR-EVIDENCE-001', 'court', 'court://1FDV/dkt-215', null);"
            ),
            capture_output=True,
            text=True,
            check=False,
        )
        assert dup_source.returncode != 0
        assert "source_objects_system_uri_sha256_uidx" in dup_source.stderr

        dup_crosswalk = subprocess.run(
            [
                "docker",
                "exec",
                "-i",
                container_name,
                "psql",
                "-v",
                "ON_ERROR_STOP=1",
                "-U",
                "postgres",
                "-d",
                "casebrain_bootstrap",
            ],
            input=(
                "insert into public.connector_crosswalk "
                "(casebrain_id, connector, remote_object_id, remote_parent_id, payload_hash) "
                "values ('CBR-EVIDENCE-001', 'notion', 'remote-2', null, 'hash-2');"
            ),
            capture_output=True,
            text=True,
            check=False,
        )
        assert dup_crosswalk.returncode != 0
        assert "connector_crosswalk_cb_conn_parent_uidx" in dup_crosswalk.stderr
    finally:
        subprocess.run(
            ["docker", "stop", container_name],
            capture_output=True,
            text=True,
            check=False,
        )


def _run_pglite_verification(pglite_dir: Path, migration_files: list[Path]) -> None:
    node_bin = shutil.which("node")
    assert node_bin is not None, "node is required for PGlite verification"
    script = """
import fs from "node:fs";
import { PGlite } from "@electric-sql/pglite";
import { pgcrypto } from "@electric-sql/pglite/contrib/pgcrypto";

const files = JSON.parse(process.env.MIGRATION_FILES);
const db = new PGlite({ extensions: { pgcrypto } });
try {
  for (const file of files) {
    const sql = fs.readFileSync(file, "utf8");
    await db.exec(sql);
  }

  await db.exec(`
    insert into public.casebrain_objects (casebrain_id, object_type, case_id, title)
    values ('CBR-EVIDENCE-001', 'evidence', '1FDV-23-0001009', 'Bootstrap Proof');

    insert into public.source_objects (casebrain_id, source_system, source_uri, sha256)
    values ('CBR-EVIDENCE-001', 'court', 'court://1FDV/dkt-215', null);

    insert into public.connector_crosswalk (
      casebrain_id, connector, remote_object_id, remote_parent_id, payload_hash
    )
    values ('CBR-EVIDENCE-001', 'notion', 'remote-1', null, 'hash-1');
  `);

  let dupSourceCode = null;
  try {
    await db.exec(`
      insert into public.source_objects (casebrain_id, source_system, source_uri, sha256)
      values ('CBR-EVIDENCE-001', 'court', 'court://1FDV/dkt-215', null);
    `);
  } catch (err) {
    dupSourceCode = err.code ?? String(err.message);
  }
  if (dupSourceCode !== "23505") {
    throw new Error(
      "Expected 23505 on source_objects NULL sha256, got: " + dupSourceCode
    );
  }

  let dupCrosswalkCode = null;
  try {
    await db.exec(`
      insert into public.connector_crosswalk (
        casebrain_id, connector, remote_object_id, remote_parent_id, payload_hash
      )
      values ('CBR-EVIDENCE-001', 'notion', 'remote-2', null, 'hash-2');
    `);
  } catch (err) {
    dupCrosswalkCode = err.code ?? String(err.message);
  }
  if (dupCrosswalkCode !== "23505") {
    throw new Error(
      "Expected 23505 on connector_crosswalk NULL parent, got: " + dupCrosswalkCode
    );
  }

  const proc = await db.query(`
    select proconfig
    from pg_proc p
    join pg_namespace n on n.oid = p.pronamespace
    where n.nspname = 'public' and p.proname = 'set_updated_at'
  `);
  const proconfig = proc.rows[0]?.proconfig ?? [];
  const hasPinnedPath = proconfig.some(
    (entry) => entry.replace(/\\s+/g, "") === "search_path=pg_catalog,public"
  );
  if (!hasPinnedPath) {
    throw new Error(
      "Expected pinned search_path on set_updated_at, got: " + JSON.stringify(proconfig)
    );
  }
} finally {
  await db.close();
}
"""
    env = {
        **os.environ,
        "MIGRATION_FILES": json.dumps([str(path) for path in migration_files]),
    }
    completed = subprocess.run(
        [node_bin, "--input-type=module", "-e", script],
        cwd=pglite_dir,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, (
        f"Real PostgreSQL migration bootstrap failed:\n{completed.stderr}\n{completed.stdout}"
    )


def _run_static_sql_ddl_fallback(migration_files: list[Path]) -> None:
    bare_ident_list_re = re.compile(
        r"^[a-z_][a-z0-9_]*(?:\s*,\s*[a-z_][a-z0-9_]*)*$",
        re.IGNORECASE,
    )
    unique_constraint_re = re.compile(
        r"\bunique\s*\(([^()]*|\([^()]*\))*\)",
        re.IGNORECASE,
    )
    for sql_file in migration_files:
        content = sql_file.read_text(encoding="utf-8")
        for table_match in re.finditer(
            r"create\s+table\s+(?:if\s+not\s+exists\s+)?([a-z0-9_.]+)\s*\((.*?)\)\s*;",
            content,
            re.IGNORECASE | re.DOTALL,
        ):
            table_name = table_match.group(1)
            body = table_match.group(2)
            for unique_match in unique_constraint_re.finditer(body):
                raw_clause = unique_match.group(0)
                inside = raw_clause[raw_clause.find("(") + 1 : -1].strip()
                assert bare_ident_list_re.fullmatch(inside), (
                    f"{sql_file.name}:{table_name} has invalid UNIQUE expression: {inside!r}"
                )


def test_migrations_directory_excludes_review_only_files_and_retains_review_bundle() -> None:
    migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    assert migration_files, "supabase/migrations must contain executable bootstrap SQL"

    for sql_file in migration_files:
        assert "review_only" not in sql_file.name.lower(), (
            f"review-only SQL must not live inside supabase/migrations: {sql_file.name}"
        )
        header = "\n".join(sql_file.read_text(encoding="utf-8").splitlines()[:10]).lower()
        assert "review only" not in header, f"{sql_file.name} is marked review-only"
        assert "has not been applied" not in header, f"{sql_file.name} is an unapplied repair draft"

    review_sql = REVIEW_ONLY_DIR / "casebrain_security_repair_review_only.sql"
    review_readme = REVIEW_ONLY_DIR / "README.md"
    assert review_sql.is_file(), "review-only repair SQL must exist in supabase/review_only/"
    assert review_readme.is_file(), "supabase/review_only/README.md must document review scope"
    assert "claim_next_run_request" in review_sql.read_text(encoding="utf-8")


def test_core_migration_uses_unique_expression_indexes_and_pinned_search_path() -> None:
    core_sql = (MIGRATIONS_DIR / "0001_casebrain_core.sql").read_text(encoding="utf-8")
    assert not TABLE_UNIQUE_EXPR_RE.search(core_sql), (
        "PostgreSQL forbids function expressions inside table UNIQUE(...) constraints"
    )

    normalized = _normalize_sql_whitespace(core_sql)
    assert (
        "create unique index if not exists source_objects_system_uri_sha256_uidx "
        "on public.source_objects (source_system, source_uri, coalesce(sha256, ''));"
    ) in normalized
    assert (
        "create unique index if not exists connector_crosswalk_cb_conn_parent_uidx "
        "on public.connector_crosswalk (casebrain_id, connector, coalesce(remote_parent_id, ''));"
    ) in normalized
    assert (
        "create or replace function public.set_updated_at() "
        "returns trigger language plpgsql set search_path = pg_catalog, public as $$"
    ) in normalized


def test_clean_database_bootstrap_and_null_coalesce_uniqueness_enforcement() -> None:
    migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    assert migration_files, "expected at least one SQL migration file"

    _run_static_sql_ddl_fallback(migration_files)

    if _docker_available():
        _run_postgres_docker_verification(migration_files)
        return

    pglite = _pglite_dir()
    if pglite is not None:
        _run_pglite_verification(pglite, migration_files)
