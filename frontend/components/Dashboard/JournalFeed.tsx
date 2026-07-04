type Entry = { log_date: string; content: string };

export default function JournalFeed({ entries }: { entries: Entry[] }) {
  return (
    <div className="glass-panel p-6">
      <h3 className="font-bold mb-4">Journal</h3>
      {entries.length === 0 && (
        <p className="text-white/40 text-sm">No entries yet — log today's habits to get the first one.</p>
      )}
      <div className="space-y-3 max-h-72 overflow-y-auto pr-2">
        {entries.map((e) => (
          <div key={e.log_date} className="border-l-2 border-amethyst/50 pl-3">
            <p className="text-xs text-white/40 mb-1">{e.log_date}</p>
            <p className="text-sm text-white/80 italic">{e.content}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
