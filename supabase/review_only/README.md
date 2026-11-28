# Manual-Review Supabase Repair Scripts

Files in `supabase/review_only/` are **not** automatic clean-database bootstrap migrations and must never be placed in `supabase/migrations/`.

## `casebrain_security_repair_review_only.sql`

- **Scope:** Targets pre-existing RPC definitions (`claim_next_run_request`, `cleanup_old_jobs`, `create_conversation`, `enqueue_run_request`, `finish_run_request`, `track_operator_event`, `update_conversation_last_message`, `user_has_file_access`) on live project `supabase-backend-ops` (`dyhprklicgewmrimecey`).
- **Why excluded from `supabase/migrations/`:** Clean databases bootstrapped from `supabase/migrations/0001_casebrain_core.sql` do not define those external RPCs, and `public.set_updated_at()` now pins `search_path = pg_catalog, public` directly in `0001_casebrain_core.sql`.
- **Execution rule:** Review against live `pg_proc` signatures and apply manually only after explicit operator approval.
