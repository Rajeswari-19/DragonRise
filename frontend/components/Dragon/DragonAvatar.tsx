"use client";

import { motion } from "framer-motion";

type Dragon = {
  name: string;
  stage: string;
  health: number;
  energy: number;
  happiness: number;
};

const STAGE_SCALE: Record<string, number> = {
  egg: 0.7, baby: 0.85, teen: 1.0, adult: 1.15,
  ancient: 1.3, legendary: 1.45, celestial: 1.6,
};

const STAGE_EMOJI: Record<string, string> = {
  egg: "🥚", baby: "🐣", teen: "🐉", adult: "🐉",
  ancient: "🐉", legendary: "🐉", celestial: "✨🐉✨",
};

export default function DragonAvatar({ dragon }: { dragon: Dragon }) {
  const vitality = (dragon.health + dragon.energy + dragon.happiness) / 3;
  const sleepy = vitality < 30;
  const scale = STAGE_SCALE[dragon.stage] ?? 1;

  return (
    <div className="glass-panel p-8 flex flex-col items-center text-center">
      <motion.div
        animate={sleepy ? { y: [0, 4, 0] } : { y: [0, -8, 0] }}
        transition={{ repeat: Infinity, duration: sleepy ? 3 : 2.2, ease: "easeInOut" }}
        style={{ fontSize: `${scale * 6}rem`, filter: sleepy ? "grayscale(40%) brightness(0.8)" : "none" }}
      >
        {STAGE_EMOJI[dragon.stage] ?? "🐉"}
      </motion.div>
      <h2 className="text-xl font-bold mt-2">{dragon.name}</h2>
      <p className="text-white/50 text-sm capitalize">{dragon.stage} stage</p>
      {sleepy && (
        <p className="text-amethyst text-sm mt-2 italic">
          {dragon.name} seems low on energy — a few good habits today would help.
        </p>
      )}

      {/* NOTE: this emoji-based avatar is a placeholder. Swap this component's
          render for actual illustrated/animated dragon art per stage once you
          have assets -- the stage/vitality logic above is what should drive it. */}
    </div>
  );
}
