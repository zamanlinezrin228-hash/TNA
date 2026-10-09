-- Təhlükəsizlik düzəlişləri — 2026-10-09
-- Supabase SQL Editor-da işlədin. Hamısı bir tranzaksiyadadır: bir sətir
-- xəta versə, heç nə dəyişmir. SQL Editor (postgres) və service_role
-- açarı auth.uid() = NULL olduğu üçün aşağıdakı qorumalardan TƏSİRLƏNMİR —
-- yəni siz admin kimi əvvəlki kimi hər şeyi dəyişə bilərsiniz.
--
-- Əvvəlcə 0-cı hissəni (yalnız oxuma) işlədin və yüksək hüquqlu
-- hesabların hamısının qanuni olduğunu təsdiqləyin.

-- ---------------------------------------------------------------------------
-- 0. YOXLAMA (yalnız oxuma) — kimin yüksək hüququ var?
-- ---------------------------------------------------------------------------
-- select p.full_name_az, u.email, p.role, p.dashboard_full_access, p.skip_approval,
--        u.created_at, u.last_sign_in_at
--   from profiles p join auth.users u on u.id = p.id
--  where p.role in ('ld','hr') or p.dashboard_full_access or p.skip_approval
--  order by u.created_at desc;

begin;

-- ---------------------------------------------------------------------------
-- 1. KRİTİK: istifadəçi öz profilində rolunu/hüququnu dəyişə bilməsin.
--    Hazırda "Öz profilini tamamlaya bilər" siyasəti BÜTÜN sütunlara icazə
--    verir: istənilən işçi brauzer konsolundan role='ld' yazıb bütün
--    məlumatı görə və İzləmə cədvəlini dəyişə/silə bilər.
--    Qeydiyyat ekranı (dept/sube/position/manager_id boş olanda doldurur) və
--    last_seen_* yeniləmələri işləməyə davam edir.
-- ---------------------------------------------------------------------------
create or replace function public.trg_guard_profile_self_edit()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  -- pg_trigger_depth() > 1: dəyişiklik başqa trigger-dən gəlir (məs.
  -- profile_propagate profil dəyişəndə əlaqəli sətirləri yeniləyir).
  if auth.uid() is null or pg_trigger_depth() > 1 or public.my_role() in ('ld', 'hr') then
    return new;
  end if;
  if new.id is distinct from old.id
     or new.role is distinct from old.role
     or new.scope_level is distinct from old.scope_level
     or new.dashboard_full_access is distinct from old.dashboard_full_access
     or new.skip_approval is distinct from old.skip_approval
     or new.is_active is distinct from old.is_active
     or (old.manager_id is not null and new.manager_id is distinct from old.manager_id)
     or (old.dept is not null and new.dept is distinct from old.dept)
     or (old.sube is not null and new.sube is distinct from old.sube)
     or (old.position is not null and new.position is distinct from old.position)
     or (old.full_name_az is not null and new.full_name_az is distinct from old.full_name_az)
  then
    raise exception 'Bu profil sahələrini yalnız L&D/HR dəyişə bilər.' using errcode = '42501';
  end if;
  return new;
end $$;

drop trigger if exists aa_guard_profile_self_edit on public.profiles;
create trigger aa_guard_profile_self_edit
  before update on public.profiles
  for each row execute function public.trg_guard_profile_self_edit();

-- ---------------------------------------------------------------------------
-- 2. YÜKSƏK: sorğu statusu — "Approved"/"In Review" yalnız L&D/HR-dədir.
--    Hazırda işçi öz sorğusunu birbaşa 'Approved' statusu ilə yarada və ya
--    "Needs Revision"dan 'Approved'a keçirə bilər; rəhbər də L&D-ni keçib
--    'Approved' yaza bilər. Tətbiqin öz düymələri bu statusları rəhbərə
--    vermir, yəni normal axın pozulmur.
-- ---------------------------------------------------------------------------
create or replace function public.trg_guard_request_status()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  -- pg_trigger_depth() > 1: dəyişiklik başqa trigger-dən gəlir (məs.
  -- profile_propagate profil dəyişəndə əlaqəli sətirləri yeniləyir).
  if auth.uid() is null or pg_trigger_depth() > 1 or public.my_role() in ('ld', 'hr') then
    return new;
  end if;
  if tg_op = 'INSERT' then
    if new.status not in ('Pending Manager Review', 'Pending') then
      raise exception 'Yeni sorğu yalnız gözləmə statusu ilə yaradıla bilər.' using errcode = '42501';
    end if;
    return new;
  end if;
  if old.status in ('Approved', 'In Review') then
    raise exception 'L&D mərhələsindəki sorğunu yalnız L&D dəyişə bilər.' using errcode = '42501';
  end if;
  if new.status in ('Approved', 'In Review') then
    raise exception 'Bu statusu yalnız L&D təyin edə bilər.' using errcode = '42501';
  end if;
  return new;
end $$;

drop trigger if exists aa_guard_request_status on public.training_requests;
create trigger aa_guard_request_status
  before insert or update on public.training_requests
  for each row execute function public.trg_guard_request_status();

-- ---------------------------------------------------------------------------
-- 3. YÜKSƏK: rəhbər komandasının təlim sətrində YALNIZ qiymətləndirmə
--    sahələrini dəyişə bilsin. Hazırda "Rəhbər öz komandasının təlimini
--    qiymətləndirə bilər" siyasəti büdcə, status, tarix və s. daxil bütün
--    sütunları açır.
-- ---------------------------------------------------------------------------
create or replace function public.trg_guard_training_eval_only()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  allowed text[] := array['post_training_skill_level', 'evaluation_comment', 'evaluated_by', 'evaluated_at', 'updated_at'];
begin
  -- pg_trigger_depth() > 1: dəyişiklik başqa trigger-dən gəlir (məs.
  -- profile_propagate profil dəyişəndə əlaqəli sətirləri yeniləyir).
  if auth.uid() is null or pg_trigger_depth() > 1 or public.my_role() in ('ld', 'hr') then
    return new;
  end if;
  if (to_jsonb(new) - allowed) is distinct from (to_jsonb(old) - allowed)
     or (new.evaluated_by is distinct from old.evaluated_by and new.evaluated_by is distinct from auth.uid())
  then
    raise exception 'Rəhbər yalnız qiymətləndirmə sahələrini dəyişə bilər.' using errcode = '42501';
  end if;
  return new;
end $$;

drop trigger if exists aa_guard_training_eval_only on public.trainings;
create trigger aa_guard_training_eval_only
  before update on public.trainings
  for each row execute function public.trg_guard_training_eval_only();

-- ---------------------------------------------------------------------------
-- 4. ORTA: girişsiz (anon) istifadəçi məlumatı dəyişən funksiyaları
--    çağıra bilməsin. relink_employees() və normalize_texts() RLS-i keçib
--    bütün trainings/training_requests cədvəlini yeniləyir və hazırda
--    internetdəki hər kəs tərəfindən /rest/v1/rpc/... ilə çağırıla bilər.
--    Tətbiq bu ikisini çağırmır — yalnız SQL Editor-dan işlədilir.
--    my_role / is_full_access / my_scope_* RLS siyasətlərində istifadə
--    olunduğu üçün onlara toxunulmur (girişsiz istifadəçiyə boş qaytarırlar).
-- ---------------------------------------------------------------------------
revoke execute on function public.relink_employees()  from public, anon, authenticated;
revoke execute on function public.normalize_texts()   from public, anon, authenticated;

revoke execute on function public.get_dashboard_trainings()        from public, anon;
revoke execute on function public.get_my_scope_profiles()          from public, anon;
revoke execute on function public.resolve_employee_id(text, text)  from public, anon;
revoke execute on function public.canonical_dept(text)             from public, anon;
revoke execute on function public.canonical_text(text, text)       from public, anon;
grant  execute on function public.get_dashboard_trainings()        to authenticated;
grant  execute on function public.get_my_scope_profiles()          to authenticated;
grant  execute on function public.resolve_employee_id(text, text)  to authenticated;
grant  execute on function public.canonical_dept(text)             to authenticated;
grant  execute on function public.canonical_text(text, text)       to authenticated;

-- Trigger funksiyaları heç vaxt birbaşa çağırılmamalıdır (trigger kimi
-- işləməsi EXECUTE icazəsindən asılı deyil).
revoke execute on function public.handle_new_user()       from public, anon, authenticated;
revoke execute on function public.trg_link_employee()     from public, anon, authenticated;
revoke execute on function public.trg_profile_propagate() from public, anon, authenticated;
revoke execute on function public.trg_skip_approver()     from public, anon, authenticated;
revoke execute on function public.trg_guard_profile_self_edit()  from public, anon, authenticated;
revoke execute on function public.trg_guard_request_status()     from public, anon, authenticated;
revoke execute on function public.trg_guard_training_eval_only() from public, anon, authenticated;

-- ---------------------------------------------------------------------------
-- 5. AŞAĞI: search_path-i sabit olmayan funksiyalar (Supabase xəbərdarlığı).
-- ---------------------------------------------------------------------------
do $$
declare f record;
begin
  for f in
    select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
     where n.nspname = 'public'
       and p.proname in ('handle_new_user', 'my_role', 'competency_norm', 'resolve_competency_area',
                         'norm_txt', 'clean_txt', 'trg_dept_from_sube', 'trg_touch_updated_at')
  loop
    execute format('alter function %s set search_path = public', f.sig);
  end loop;
end $$;

commit;

-- ---------------------------------------------------------------------------
-- 6. YALNIZ açıq qeydiyyatı (Sign up) bağladıqdan SONRA işlədin:
--    Supabase → Authentication → Sign In / Providers → "Allow new users to
--    sign up" = OFF. Bundan sonra qeydiyyat ekranına ehtiyac qalmır və
--    işçilərin ad/departament siyahısını internetə açan "directory"
--    görünüşünü girişsiz istifadəçidən bağlamaq olar. (Qeydiyyat açıq
--    qalırsa, bunu işlətməyin — qeydiyyat ekranında siyahı boş görünər.)
-- ---------------------------------------------------------------------------
-- revoke select on public.directory from anon;

-- ---------------------------------------------------------------------------
-- 7. Yoxlama (işlətdikdən sonra, yalnız oxuma)
-- ---------------------------------------------------------------------------
-- select tgrelid::regclass, tgname from pg_trigger where tgname like 'aa_guard_%';
-- select proname, has_function_privilege('anon', oid, 'execute') as anon_can_run
--   from pg_proc where proname in ('relink_employees','normalize_texts','get_dashboard_trainings');
