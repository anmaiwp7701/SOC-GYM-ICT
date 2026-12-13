BEGIN;
-- Existing workspace membership is the authorization boundary. No direct client writes.
ALTER TABLE public.memberships ADD COLUMN IF NOT EXISTS active boolean NOT NULL DEFAULT true;
DROP POLICY memberships_read_own ON public.memberships;
CREATE POLICY memberships_read_own ON public.memberships FOR SELECT TO authenticated USING (user_id=(SELECT auth.uid()) AND active);
CREATE TABLE public.gym_challenges (
 id text PRIMARY KEY, module text NOT NULL CHECK(module IN ('log_triage','rule_gym','network_detective')),
 version integer NOT NULL DEFAULT 1 CHECK(version=1), title text NOT NULL, difficulty text NOT NULL,
 evidence text NOT NULL, question text NOT NULL, options jsonb NOT NULL CHECK(jsonb_typeof(options)='array' AND jsonb_array_length(options)=4)
);
CREATE TABLE private.gym_answers (
 challenge_id text PRIMARY KEY REFERENCES public.gym_challenges(id), correct integer NOT NULL CHECK(correct BETWEEN 0 AND 3), hints text[] NOT NULL CHECK(cardinality(hints)=2), explanation text NOT NULL
);
CREATE TABLE public.gym_attempts (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(), user_id uuid NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
 challenge_id text NOT NULL REFERENCES public.gym_challenges(id), mode text NOT NULL CHECK(mode IN ('training','assessment')),
 hints_used integer NOT NULL DEFAULT 0 CHECK(hints_used BETWEEN 0 AND 2), answer integer CHECK(answer BETWEEN 0 AND 3),
 score integer CHECK(score BETWEEN 0 AND 100), created_at timestamptz NOT NULL DEFAULT now(), completed_at timestamptz
);
CREATE UNIQUE INDEX gym_open_attempt ON public.gym_attempts(user_id,challenge_id,mode) WHERE completed_at IS NULL;
CREATE UNIQUE INDEX gym_assessment_once ON public.gym_attempts(user_id,challenge_id) WHERE mode='assessment';
CREATE INDEX gym_attempt_history ON public.gym_attempts(user_id,created_at DESC);
ALTER TABLE public.gym_challenges ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.gym_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE private.gym_answers ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.gym_challenges,public.gym_attempts,private.gym_answers FROM PUBLIC,anon,authenticated;
GRANT SELECT ON public.gym_challenges,public.gym_attempts TO authenticated;
CREATE FUNCTION private.gym_active() RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path='' AS $$
 SELECT EXISTS(SELECT 1 FROM public.memberships m JOIN public.organizations o ON o.id=m.organization_id WHERE m.user_id=auth.uid() AND m.active AND o.slug='soc-gym-ict');
$$;
REVOKE ALL ON FUNCTION private.gym_active() FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION private.gym_active() TO authenticated;
CREATE POLICY gym_catalog_read ON public.gym_challenges FOR SELECT TO authenticated USING ((SELECT private.gym_active()));
CREATE POLICY gym_attempt_read ON public.gym_attempts FOR SELECT TO authenticated USING (user_id=(SELECT auth.uid()) AND (SELECT private.gym_active()));
CREATE FUNCTION public.gym_start(p_challenge text,p_mode text) RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE v_id uuid;
BEGIN
 IF NOT private.gym_active() THEN RAISE EXCEPTION 'denied' USING ERRCODE='42501'; END IF;
 IF p_mode IS NULL OR p_mode NOT IN ('training','assessment') OR NOT EXISTS(SELECT 1 FROM private.gym_answers WHERE challenge_id=p_challenge) THEN RAISE EXCEPTION 'invalid challenge' USING ERRCODE='22023'; END IF;
 -- Serialize starts to avoid duplicate attempts and assessment races.
 PERFORM pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(auth.uid()::text || ':' || p_challenge,0));
 SELECT id INTO v_id FROM public.gym_attempts WHERE user_id=auth.uid() AND challenge_id=p_challenge AND mode=p_mode AND completed_at IS NULL;
 IF v_id IS NOT NULL THEN RETURN v_id; END IF;
 IF p_mode='assessment' AND EXISTS(SELECT 1 FROM public.gym_attempts WHERE user_id=auth.uid() AND challenge_id=p_challenge) THEN RAISE EXCEPTION 'assessment unavailable after prior practice' USING ERRCODE='22023'; END IF;
 IF p_mode='training' AND EXISTS(SELECT 1 FROM public.gym_attempts WHERE user_id=auth.uid() AND challenge_id=p_challenge AND mode='assessment' AND completed_at IS NULL) THEN RAISE EXCEPTION 'finish assessment first' USING ERRCODE='22023'; END IF;
 INSERT INTO public.gym_attempts(user_id,challenge_id,mode) VALUES(auth.uid(),p_challenge,p_mode) RETURNING id INTO v_id;
 RETURN v_id;
END; $$;
CREATE FUNCTION public.gym_hint(p_attempt uuid) RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE a public.gym_attempts%ROWTYPE; h text;
BEGIN
 IF NOT private.gym_active() THEN RAISE EXCEPTION 'denied' USING ERRCODE='42501'; END IF;
 SELECT * INTO a FROM public.gym_attempts WHERE id=p_attempt AND user_id=auth.uid() FOR UPDATE;
 IF NOT FOUND OR a.mode<>'training' OR a.completed_at IS NOT NULL OR a.hints_used>=2 THEN RAISE EXCEPTION 'hint unavailable' USING ERRCODE='22023'; END IF;
 UPDATE public.gym_attempts SET hints_used=hints_used+1 WHERE id=a.id;
 SELECT hints[a.hints_used+1] INTO h FROM private.gym_answers WHERE challenge_id=a.challenge_id;
 RETURN h;
END; $$;
CREATE FUNCTION public.gym_submit(p_attempt uuid,p_answer integer) RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE a public.gym_attempts%ROWTYPE; k private.gym_answers%ROWTYPE; s integer;
BEGIN
 IF NOT private.gym_active() THEN RAISE EXCEPTION 'denied' USING ERRCODE='42501'; END IF;
 IF p_answer IS NULL OR p_answer NOT BETWEEN 0 AND 3 THEN RAISE EXCEPTION 'invalid answer' USING ERRCODE='22023'; END IF;
 SELECT * INTO a FROM public.gym_attempts WHERE id=p_attempt AND user_id=auth.uid() FOR UPDATE;
 IF NOT FOUND OR a.completed_at IS NOT NULL THEN RAISE EXCEPTION 'attempt unavailable' USING ERRCODE='22023'; END IF;
 SELECT * INTO STRICT k FROM private.gym_answers WHERE challenge_id=a.challenge_id;
 s:=CASE WHEN p_answer=k.correct THEN 100-10*a.hints_used ELSE 0 END;
 UPDATE public.gym_attempts SET answer=p_answer,score=s,completed_at=now() WHERE id=a.id;
 RETURN jsonb_build_object('score',s,'explanation',CASE WHEN a.mode='training' THEN k.explanation ELSE 'Assessment hoàn tất.' END);
END; $$;
CREATE FUNCTION private.gym_admin() RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path='' AS $$ SELECT private.gym_active() AND EXISTS(SELECT 1 FROM public.platform_admins WHERE user_id=auth.uid()); $$;
REVOKE ALL ON FUNCTION private.gym_admin() FROM PUBLIC,anon,authenticated;
CREATE FUNCTION public.gym_users() RETURNS TABLE(user_id uuid,email text,display_name text,role text,active boolean,platform_admin boolean) LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
BEGIN
 IF NOT private.gym_admin() THEN RAISE EXCEPTION 'denied' USING ERRCODE='42501'; END IF;
 RETURN QUERY SELECT u.id,u.email::text,p.display_name,m.role,m.active,(pa.user_id IS NOT NULL) FROM auth.users u JOIN public.profiles p ON p.id=u.id LEFT JOIN public.memberships m ON m.user_id=u.id AND m.organization_id=(SELECT id FROM public.organizations WHERE slug='soc-gym-ict') LEFT JOIN public.platform_admins pa ON pa.user_id=u.id ORDER BY u.created_at DESC LIMIT 200;
END; $$;
CREATE FUNCTION public.gym_set_user(p_user uuid,p_name text,p_role text,p_active boolean) RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path='' AS $$
DECLARE org uuid;
BEGIN
 IF NOT private.gym_admin() OR p_user=auth.uid() OR EXISTS(SELECT 1 FROM public.platform_admins WHERE user_id=p_user) THEN RAISE EXCEPTION 'denied' USING ERRCODE='42501'; END IF;
 IF p_role IS NULL OR p_role NOT IN ('analyst','mentor','org_admin') OR p_active IS NULL OR p_name IS NULL OR length(trim(p_name)) NOT BETWEEN 1 AND 100 THEN RAISE EXCEPTION 'invalid input' USING ERRCODE='22023'; END IF;
 SELECT id INTO STRICT org FROM public.organizations WHERE slug='soc-gym-ict';
 UPDATE public.profiles SET display_name=trim(p_name) WHERE id=p_user;
 IF NOT FOUND THEN RAISE EXCEPTION 'user missing' USING ERRCODE='22023'; END IF;
 INSERT INTO public.memberships(organization_id,user_id,role,active) VALUES(org,p_user,p_role,p_active) ON CONFLICT(organization_id,user_id) DO UPDATE SET role=EXCLUDED.role,active=EXCLUDED.active;
 INSERT INTO public.audit_logs(actor_id,organization_id,action,resource_type,resource_id,details) VALUES(auth.uid(),org,'membership.update','user',p_user::text,jsonb_build_object('role',p_role,'active',p_active));
END; $$;
REVOKE ALL ON FUNCTION public.gym_start(text,text),public.gym_hint(uuid),public.gym_submit(uuid,integer),public.gym_users(),public.gym_set_user(uuid,text,text,boolean) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.gym_start(text,text),public.gym_hint(uuid),public.gym_submit(uuid,integer),public.gym_users(),public.gym_set_user(uuid,text,text,boolean) TO authenticated;
CREATE OR REPLACE FUNCTION public.soc_gym_readiness() RETURNS text LANGUAGE sql STABLE SECURITY INVOKER SET search_path='' AS $$ SELECT '0.3.0'::text $$;
NOTIFY pgrst,'reload schema';
COMMIT;
