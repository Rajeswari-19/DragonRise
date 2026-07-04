import { createClient } from "@supabase/supabase-js";

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!;

// This uses the public anon key (safe for the browser) -- Row Level Security
// on every table (see database/schema.sql) is what actually keeps each
// user's data private, not this key.
export const supabase = createClient(supabaseUrl, supabaseAnonKey);
