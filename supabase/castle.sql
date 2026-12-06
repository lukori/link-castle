-- 2026-12-06: the kingdom (link-castle) shows the same cards as the forest and the sea (the forest's Supabase project).
-- It keeps its own positions; adding, editing and deleting use the forest's rules (link-forest/supabase/open-editing.sql).
alter table public.cards add column if not exists castle_x real check (castle_x between -6000 and 6000);
alter table public.cards add column if not exists castle_z real check (castle_z between -6000 and 6000);
create or replace function public.move_card_castle(p_id uuid, p_x real, p_z real) returns boolean
language plpgsql security definer set search_path = '' as $$
begin
  update public.cards set castle_x = p_x, castle_z = p_z where id = p_id; return found;
end $$;
revoke all on function public.move_card_castle(uuid, real, real) from public;
grant execute on function public.move_card_castle(uuid, real, real) to anon, authenticated;
