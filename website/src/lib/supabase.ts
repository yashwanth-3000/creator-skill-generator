import { createClient, type SupabaseClient } from "@supabase/supabase-js";

let client: SupabaseClient | null = null;

/** Created on first use, so the site builds and runs without a database. */
function database(): SupabaseClient {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
  if (!url || !key) throw new Error("No database is connected to this site.");
  client ??= createClient(url, key);
  return client;
}

export type SkillRow = {
  id: string;
  skill_name: string;
  display_name: string | null;
  description: string | null;
  source_mode: string;
  has_zip: boolean;
  file_count: number;
  created_at: string;
  source_metadata: Record<string, unknown>;
};

export type SkillFileRow = {
  id: string;
  skill_id: string;
  relative_path: string;
  content: string;
  size_bytes: number;
  created_at: string;
};

export type SkillWithFiles = SkillRow & {
  skill_files: SkillFileRow[];
};

export async function fetchSkillsFromSupabase(): Promise<SkillRow[]> {
  const { data, error } = await database()
    .from("skills")
    .select("id, skill_name, display_name, description, source_mode, has_zip, file_count, created_at, source_metadata")
    .order("created_at", { ascending: false });

  if (error) throw new Error(error.message);
  return data ?? [];
}

export async function fetchSkillDetailFromSupabase(
  skillName: string,
): Promise<SkillWithFiles | null> {
  const { data, error } = await database()
    .from("skills")
    .select("*, skill_files(*)")
    .eq("skill_name", skillName)
    .maybeSingle();

  if (error) throw new Error(error.message);
  return data;
}

export async function deleteSkillFromSupabase(skillName: string): Promise<boolean> {
  const { error } = await database()
    .from("skills")
    .delete()
    .eq("skill_name", skillName);

  if (error) throw new Error(error.message);
  return true;
}
