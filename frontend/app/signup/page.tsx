"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { supabase } from "../../lib/supabaseClient";

export default function SignupPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  async function handleSignup(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    const { error } = await supabase.auth.signUp({ email, password });
    if (error) {
      setError(error.message);
      return;
    }
    router.push("/dashboard");
  }

  return (
    <main className="flex items-center justify-center min-h-screen px-6">
      <form onSubmit={handleSignup} className="glass-panel p-8 w-full max-w-sm space-y-4">
        <h1 className="text-2xl font-bold mb-2">Hatch your dragon</h1>
        <input
          type="email" placeholder="Email" required
          className="input-field w-full"
          value={email} onChange={(e) => setEmail(e.target.value)}
        />
        <input
          type="password" placeholder="Password" required minLength={6}
          className="input-field w-full"
          value={password} onChange={(e) => setPassword(e.target.value)}
        />
        {error && <p className="text-red-400 text-sm">{error}</p>}
        <button type="submit" className="btn-primary w-full">Create account</button>
      </form>
    </main>
  );
}
