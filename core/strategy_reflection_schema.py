"""``strategy_reflections`` / ``strategy_policy_candidates`` 建表 DDL（版本化 Python 常量）。

本项目不保留 .sql 文件（quality_gate --check-no-sql 会拦），Supabase Python SDK 走 REST
不支持 DDL，故 schema 以 Python 常量形式存放，由脚本打印后在 SQL Editor 执行一次。

2026-12-13 背景：signal_feedback 周度反思（WYCKOFF_STRATEGY_REFLECTION=shadow）写这两张表，
但生产库一直没有建 -> PGRST205 整个 run 失败。本文件即建表语句。
"""

from __future__ import annotations

STRATEGY_REFLECTION_TABLES_DDL: tuple[tuple[str, str], ...] = (
    (
        "strategy_reflections",
        """
create table if not exists public.strategy_reflections (
  id bigint generated always as identity primary key,
  market text not null default 'cn',
  as_of_date date not null,
  horizon_days integer not null default 5,
  status text default 'shadow',
  summary jsonb,
  reflection_text text,
  created_at timestamptz default now(),
  updated_at timestamptz default now(),
  unique (market, as_of_date, horizon_days)
)
""",
    ),
    (
        "strategy_policy_candidates",
        """
create table if not exists public.strategy_policy_candidates (
  id bigint generated always as identity primary key,
  market text not null default 'cn',
  as_of_date date not null,
  status text default 'shadow',
  source_reflection_date date,
  candidate_policy jsonb,
  validation_summary jsonb,
  created_at timestamptz default now(),
  updated_at timestamptz default now(),
  unique (market, as_of_date)
)
""",
    ),
)

RLS_ENABLE: tuple[str, ...] = (
    "alter table public.strategy_reflections enable row level security;",
    "alter table public.strategy_policy_candidates enable row level security;",
)

RLS_PUBLIC_READ: tuple[str, ...] = (
    # create policy if not exists 不被 Postgres 支持，用 DO 块幂等创建
    """
do $$ begin
  if not exists (select 1 from pg_policies where tablename='strategy_reflections' and policyname='public_read') then
    create policy public_read on public.strategy_reflections for select to anon, authenticated using (true);
  end if;
  if not exists (select 1 from pg_policies where tablename='strategy_policy_candidates' and policyname='public_read') then
    create policy public_read on public.strategy_policy_candidates for select to anon, authenticated using (true);
  end if;
end $$;
""",
)


def build_ddl() -> str:
    parts = [ddl.strip() + ";" for _, ddl in STRATEGY_REFLECTION_TABLES_DDL]
    parts.extend(s.strip() + (";" if not s.strip().endswith("$$;") else "") for s in RLS_ENABLE)
    parts.extend(s.strip() for s in RLS_PUBLIC_READ)
    return "\n".join(parts)
