CREATE TABLE IF NOT EXISTS public.schema_versions (version integer PRIMARY KEY);
DO $migration$
BEGIN
    IF NOT EXISTS (SELECT FROM public.schema_versions WHERE version = 1) THEN
        CREATE TABLE public.tickets (
            id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            title varchar(150) NOT NULL CHECK (length(trim(title)) > 0),
            description varchar(4000) NOT NULL,
            category varchar(60) NOT NULL,
            assigned_to varchar(100) NOT NULL,
            priority text NOT NULL CHECK (priority IN ('Low','Medium','High','Critical')),
            status text NOT NULL CHECK (status IN ('Open','In Progress','Resolved','Closed')),
            created_at timestamptz NOT NULL DEFAULT now()
        );
        INSERT INTO public.schema_versions VALUES (1);
    END IF;
END
$migration$;
GRANT CONNECT ON DATABASE opspulse TO opspulse_app;
GRANT USAGE ON SCHEMA public TO opspulse_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.tickets TO opspulse_app;
GRANT USAGE ON SEQUENCE public.tickets_id_seq TO opspulse_app;
