import Link from "next/link";

export default function LandingPage() {
  return (
    <main className="flex flex-col items-center justify-center min-h-screen text-center px-6">
      <h1 className="text-5xl font-bold mb-4">
        🐉 Dragon<span className="text-ember">Rise</span>
      </h1>
      <p className="text-white/60 max-w-md mb-10">
        Your habits, given scales and wings. Raise a dragon that remembers
        every good day — and notices the missed ones too.
      </p>
      <div className="flex gap-4">
        <Link href="/signup" className="btn-primary">Hatch your dragon</Link>
        <Link href="/login" className="px-5 py-2.5 rounded-xl border border-white/20 hover:bg-white/5 transition">
          Log in
        </Link>
      </div>
    </main>
  );
}
