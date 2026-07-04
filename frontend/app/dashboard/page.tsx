"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { supabase } from "../../lib/supabaseClient";
import { apiGet } from "../../lib/api";
import DragonAvatar from "../../components/Dragon/DragonAvatar";
import StatsPanel from "../../components/Dashboard/StatsPanel";
import DailyLogForm from "../../components/Dashboard/DailyLogForm";
import JournalFeed from "../../components/Dashboard/JournalFeed";

export default function DashboardPage() {
  const [dragon, setDragon] = useState<any | null>(null);
  const [journal, setJournal] = useState<any[]>([]);
  const [companionMessage, setCompanionMessage] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    (async () => {
      const { data } = await supabase.auth.getSession();
      if (!data.session) {
        router.push("/login");
        return;
      }
      try {
        const [dragonData, journalData] = await Promise.all([
          apiGet("/dragon"),
          apiGet("/journal"),
        ]);
        setDragon(dragonData);
        setJournal(journalData);
      } finally {
        setLoading(false);
      }
    })();
  }, [router]);

  function handleLogSubmitted(result: any) {
    setDragon(result.dragon);
    setCompanionMessage(result.companion_message);
  }

  async function handleLogout() {
    await supabase.auth.signOut();
    router.push("/login");
  }

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center text-white/50">Loading your dragon...</div>;
  }

  return (
    <main className="max-w-5xl mx-auto px-6 py-10">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-2xl font-bold">🐉 DragonRise</h1>
        <button onClick={handleLogout} className="text-white/50 text-sm hover:text-white">
          Log out
        </button>
      </div>

      {companionMessage && (
        <div className="glass-panel p-4 mb-6 border-ember/30">
          <p className="text-sm italic">"{companionMessage}"</p>
        </div>
      )}

      <div className="grid md:grid-cols-3 gap-6">
        <div className="md:col-span-1 space-y-6">
          {dragon && <DragonAvatar dragon={dragon} />}
          {dragon && <StatsPanel dragon={dragon} />}
        </div>
        <div className="md:col-span-1">
          <DailyLogForm onSubmitted={handleLogSubmitted} />
        </div>
        <div className="md:col-span-1">
          <JournalFeed entries={journal} />
        </div>
      </div>
    </main>
  );
}
