type Dragon = Record<string, number | string>;

const ATTRS: { key: string; label: string; color: string }[] = [
  { key: "health", label: "Health", color: "bg-moss" },
  { key: "energy", label: "Energy", color: "bg-frost" },
  { key: "strength", label: "Strength", color: "bg-ember" },
  { key: "stamina", label: "Stamina", color: "bg-ember" },
  { key: "intelligence", label: "Intelligence", color: "bg-amethyst" },
  { key: "discipline", label: "Discipline", color: "bg-amethyst" },
  { key: "magic", label: "Magic", color: "bg-amethyst" },
  { key: "happiness", label: "Happiness", color: "bg-gold" },
  { key: "friendship", label: "Friendship", color: "bg-gold" },
  { key: "confidence", label: "Confidence", color: "bg-frost" },
];

export default function StatsPanel({ dragon }: { dragon: Dragon }) {
  return (
    <div className="glass-panel p-6">
      <h3 className="font-bold mb-4">Attributes</h3>
      <div className="grid grid-cols-2 gap-4">
        {ATTRS.map((a) => {
          const value = Number(dragon[a.key] ?? 0);
          return (
            <div key={a.key}>
              <div className="flex justify-between text-xs text-white/60 mb-1">
                <span>{a.label}</span>
                <span>{Math.round(value)}</span>
              </div>
              <div className="h-2 rounded-full bg-white/10 overflow-hidden">
                <div
                  className={`h-full rounded-full ${a.color} transition-all duration-500`}
                  style={{ width: `${value}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
