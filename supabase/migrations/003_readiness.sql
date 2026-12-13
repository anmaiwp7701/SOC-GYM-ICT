BEGIN;
-- Không trả dữ liệu người dùng, chỉ kiểm tra Data API và migration.
CREATE OR REPLACE FUNCTION public.soc_gym_readiness()
RETURNS text LANGUAGE sql STABLE SECURITY INVOKER SET search_path = ''
AS $$ SELECT '0.2.0'::text $$;
REVOKE ALL ON FUNCTION public.soc_gym_readiness() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.soc_gym_readiness() TO anon, authenticated;
NOTIFY pgrst, 'reload schema';
COMMIT;
