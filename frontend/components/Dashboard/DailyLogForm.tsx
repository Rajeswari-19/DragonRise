"use client";

import { useState } from "react";
import { apiPost } from "../../lib/api";

type Props = {
  onSubmitted: (result: any) => void;
};

export default function DailyLogForm({ onSubmitted }: Props) {
  const [form, setForm] = useState({
    water_glasses: 8, steps: 6000, sleep_hours: 7.5,
    screen_time_hours: 3, study_hours: 2, distracted_hours: 1,
    coding_hours: 0, reading_minutes: 0, healthy_meals: 2,
    junk_food_servings: 0, mood: "good",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function update(key: string, value: number | string) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const result = await apiPost("/logs", form);
      onSubmitted(result);
    } catch (err: any) {
      setError(err.message ?? "Something went wrong submitting today's log");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="glass-panel p-6 space-y-4">
      <h3 className="font-bold">Today's log</h3>

      <NumberField label="Water (glasses)" value={form.water_glasses} onChange={(v) => update("water_glasses", v)} />
      <NumberField label="Steps" value={form.steps} onChange={(v) => update("steps", v)} step={500} />
      <NumberField label="Sleep (hours)" value={form.sleep_hours} onChange={(v) => update("sleep_hours", v)} step={0.5} />
      <NumberField label="Screen time (hours)" value={form.screen_time_hours} onChange={(v) => update("screen_time_hours", v)} step={0.5} />
      <NumberField label="Study hours" value={form.study_hours} onChange={(v) => update("study_hours", v)} step={0.5} />
      <NumberField label="Distracted hours" value={form.distracted_hours} onChange={(v) => update("distracted_hours", v)} step={0.5} />
      <NumberField label="Coding hours" value={form.coding_hours} onChange={(v) => update("coding_hours", v)} step={0.5} />
      <NumberField label="Reading (minutes)" value={form.reading_minutes} onChange={(v) => update("reading_minutes", v)} step={5} />
      <NumberField label="Healthy meals" value={form.healthy_meals} onChange={(v) => update("healthy_meals", v)} />
      <NumberField label="Junk food servings" value={form.junk_food_servings} onChange={(v) => update("junk_food_servings", v)} />

      <div>
        <label className="text-sm text-white/60 block mb-1">Mood</label>
        <select
          className="input-field w-full"
          value={form.mood}
          onChange={(e) => update("mood", e.target.value)}
        >
          <option value="great">Great</option>
          <option value="good">Good</option>
          <option value="okay">Okay</option>
          <option value="low">Low</option>
          <option value="rough">Rough</option>
        </select>
      </div>

      {error && <p className="text-red-400 text-sm">{error}</p>}
      <button type="submit" disabled={loading} className="btn-primary w-full disabled:opacity-50">
        {loading ? "Submitting..." : "Log today"}
      </button>
    </form>
  );
}

function NumberField({
  label, value, onChange, step = 1,
}: { label: string; value: number; onChange: (v: number) => void; step?: number }) {
  return (
    <div>
      <label className="text-sm text-white/60 block mb-1">{label}</label>
      <input
        type="number" step={step} value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="input-field w-full"
      />
    </div>
  );
}
